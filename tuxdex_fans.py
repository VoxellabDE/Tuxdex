#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 PyloGER (Voxellab)
"""Lüftersteuerung von Tuxdex: Erkennung über /sys/class/hwmon, Lüfterkurven und der kleine Dienst, der sie umsetzt.

Diese Datei kommt ohne Qt aus und wird auf zwei Wegen benutzt:
  * tuxdex.py (Modul „Lüfter“) liest damit Lüfter und Temperaturen und schreibt die Einstellungen,
  * `python3 tuxdex_fans.py daemon` läuft als systemd-Dienst (tuxdex-fans.service) als root und regelt die Lüfter.

Sicherheit:
  * Die Konfiguration (/etc/tuxdex/fans.json, root-Datei) nennt Lüfter und Fühler nur als „Chip:Nummer:Datei“ –
    nie als Pfad. Der Dienst baut die Pfade selbst unter /sys/class/hwmon und akzeptiert nur pwmN und tempN_input.
  * Fällt ein Temperaturfühler aus oder wird die Notfalltemperatur erreicht, läuft der Lüfter mit 100 %.
  * Beim Beenden des Dienstes (auch bei SIGTERM) bekommt jeder Lüfter seinen ursprünglichen Modus zurück
    (meist „automatisch“ durch die Firmware).
"""
import json
import os
import re
import signal
import sys
import threading

HWMON_ROOT = os.environ.get("TUXDEX_HWMON_ROOT", "/sys/class/hwmon")
CONFIG_PATH = os.environ.get("TUXDEX_FAN_CONFIG", "/etc/tuxdex/fans.json")
PROFILE_PATH = os.environ.get("TUXDEX_PLATFORM_PROFILE", "/sys/firmware/acpi/platform_profile")
ASUS_WMI_DIR = os.environ.get("TUXDEX_ASUS_WMI_DIR", "/sys/devices/platform/asus-nb-wmi")

EMERGENCY_DEFAULT = 90          # °C – ab hier immer 100 %
RAMP_DOWN = 4                   # Prozentpunkte pro Durchlauf, um die der Lüfter höchstens langsamer wird
MODES = ("auto", "manual", "curve")

_CHIP_RE = re.compile(r"^[\w.-]{1,40}$")
_PWM_RE = re.compile(r"^pwm\d+$")
_TEMP_RE = re.compile(r"^temp\d+_input$")
_PROFILE_RE = re.compile(r"^[a-z][a-z-]{0,30}$")


# ---------------------------------------------------------------------------
# Lesen
# ---------------------------------------------------------------------------

def _read(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return None


def _int(path):
    v = _read(path)
    try:
        return int(v) if v is not None else None
    except ValueError:
        return None


def _write(path, value):
    with open(path, "w") as f:
        f.write(str(value))


def chips(root=None):
    """[(Verzeichnis, Chipname, laufende Nummer unter gleichnamigen Chips)] – stabil über Neustarts hinweg,
    weil die hwmon-Nummern selbst es nicht sind."""
    root = root or HWMON_ROOT
    try:
        names = sorted(os.listdir(root), key=lambda n: (len(n), n))
    except OSError:
        return []
    seen, out = {}, []
    for d in names:
        name = _read(os.path.join(root, d, "name"))
        if not name:
            continue
        idx = seen.get(name, 0)
        seen[name] = idx + 1
        out.append((os.path.join(root, d), name, idx))
    return out


def resolve(ref, kind, root=None):
    """„chip:index:datei“ → Pfad unter dem hwmon-Ordner, oder None. kind: „pwm“ oder „temp“.
    Prüft Namen streng; so kann eine Konfiguration nie auf andere Dateien zeigen."""
    parts = str(ref).split(":")
    if len(parts) != 3 or not _CHIP_RE.match(parts[0]) or not parts[1].isdigit():
        return None
    chip, index, fname = parts[0], int(parts[1]), parts[2]
    if not (_PWM_RE if kind == "pwm" else _TEMP_RE).match(fname):
        return None
    for path, name, idx in chips(root):
        if name == chip and idx == index:
            full = os.path.join(path, fname)
            return full if os.path.exists(full) else None
    return None


def discover_fans(root=None):
    """Alle Lüfter: [{id, chip, label, rpm, pct, mode, controllable, reason}]. `id` = „chip:index:pwmN“.
    controllable heißt: Linux bietet PWM-Regelung an (pwmN und pwmN_enable sind vorhanden)."""
    fans = []
    for path, chip, idx in chips(root):
        try:
            files = os.listdir(path)
        except OSError:
            continue
        nums = sorted({int(m.group(1)) for f in files for m in [re.match(r"(?:fan|pwm)(\d+)(?:_input)?$", f)] if m})
        for n in nums:
            has_fan, has_pwm = f"fan{n}_input" in files, f"pwm{n}" in files
            if not has_fan and not has_pwm:
                continue
            rpm = _int(os.path.join(path, f"fan{n}_input")) if has_fan else None
            raw = _int(os.path.join(path, f"pwm{n}")) if has_pwm else None
            enable = _int(os.path.join(path, f"pwm{n}_enable")) if f"pwm{n}_enable" in files else None
            controllable = has_pwm and f"pwm{n}_enable" in files
            reason = ""
            if not controllable:
                reason = ("Der Treiber meldet nur die Drehzahl – Linux kann diesen Lüfter nicht regeln."
                          if has_fan else "Der Treiber bietet keine Regelung (pwmN_enable fehlt).")
            label = _read(os.path.join(path, f"fan{n}_label")) or ""
            fans.append({"id": f"{chip}:{idx}:pwm{n}", "chip": chip, "index": idx, "num": n, "label": label,
                         "rpm": rpm, "pct": None if raw is None else round(raw * 100 / 255),
                         "enable": enable, "controllable": controllable, "reason": reason})
    return fans


def discover_profile(path=None):
    """Energie-/Lüfterprofil der Firmware (ACPI platform_profile): {current, choices} oder None.
    Viele Notebooks (ASUS, Lenovo, HP, Dell …) lassen den Lüfter nicht regeln, aber dieses Profil wählen –
    „leise“ bedeutet dort einen ruhigeren Lüfter bei weniger Leistung."""
    path = path or PROFILE_PATH
    cur, choices = _read(path), _read(path + "_choices")
    if not cur or not choices:
        return None
    return {"current": cur, "choices": choices.split()}


def diagnose(root=None):
    """Was bietet dieses Gerät an? [(Bezeichnung, Text)] – für das Modul und für Fehlerberichte."""
    rows = []
    prof = discover_profile()
    rows.append(("Energieprofil (platform_profile)",
                 f"{prof['current']} (Auswahl: {', '.join(prof['choices'])})" if prof else "nicht vorhanden"))
    names = [name for _p, name, _i in chips(root)]
    rows.append(("Lüfter-Chips", ", ".join(sorted({f['chip'] for f in discover_fans(root)})) or "keine"))
    rows.append(("Firmware-Lüfterkurve (asus_custom_fan_curve)",
                 "vorhanden" if "asus_custom_fan_curve" in names else "nicht vorhanden"))
    for f in ("fan_boost_mode", "throttle_thermal_policy"):
        v = _read(os.path.join(ASUS_WMI_DIR, f))
        if v is not None:
            rows.append((f"asus-nb-wmi/{f}", v))
    return rows


def discover_temps(root=None):
    """Alle Temperaturfühler: [{id, chip, label, celsius}]. `id` = „chip:index:tempN_input“."""
    temps = []
    for path, chip, idx in chips(root):
        try:
            files = sorted(f for f in os.listdir(path) if _TEMP_RE.match(f))
        except OSError:
            continue
        for f in files:
            milli = _int(os.path.join(path, f))
            if milli is None:
                continue
            label = _read(os.path.join(path, f.replace("_input", "_label"))) or ""
            temps.append({"id": f"{chip}:{idx}:{f}", "chip": chip, "label": label, "celsius": milli / 1000})
    return temps


def temp_title(t):
    """Anzeigename eines Fühlers, z. B. „k10temp · Tctl“."""
    return f"{t['chip']} · {t['label']}" if t["label"] else f"{t['chip']} · {t['id'].rsplit(':', 1)[-1]}"


# ---------------------------------------------------------------------------
# Kurven und Konfiguration
# ---------------------------------------------------------------------------

def curve_pct(points, temp):
    """Lüftergeschwindigkeit (0–100 %) für `temp` auf einer Kurve [(°C, %), …]: dazwischen gerade verbunden,
    unter dem ersten Punkt der erste Wert, über dem letzten der letzte."""
    pts = sorted((float(t), float(p)) for t, p in points)
    if not pts:
        return 100.0
    if temp <= pts[0][0]:
        return pts[0][1]
    if temp >= pts[-1][0]:
        return pts[-1][1]
    for (t0, p0), (t1, p1) in zip(pts, pts[1:]):
        if t0 <= temp <= t1:
            return p0 if t1 == t0 else p0 + (p1 - p0) * (temp - t0) / (t1 - t0)
    return pts[-1][1]


def validate_config(cfg):
    """Prüft eine Konfiguration und gibt die bereinigte Fassung zurück; wirft ValueError mit einer Erklärung."""
    if not isinstance(cfg, dict):
        raise ValueError("Die Konfiguration muss ein Objekt sein.")
    out = {"version": 1, "interval": 2.0, "emergency_c": EMERGENCY_DEFAULT, "fans": []}
    if cfg.get("profile") is not None:
        if not isinstance(cfg["profile"], str) or not _PROFILE_RE.match(cfg["profile"]):
            raise ValueError(f"Ungültiges Profil: {cfg['profile']!r}")
        out["profile"] = cfg["profile"]
    try:
        out["interval"] = min(30.0, max(0.5, float(cfg.get("interval", 2.0))))
        out["emergency_c"] = min(110, max(60, int(cfg.get("emergency_c", EMERGENCY_DEFAULT))))
    except (TypeError, ValueError):
        raise ValueError("interval/emergency_c sind keine Zahlen.")
    seen = set()
    for entry in cfg.get("fans", []):
        if not isinstance(entry, dict):
            raise ValueError("Ein Lüfter-Eintrag ist kein Objekt.")
        fan = str(entry.get("fan", ""))
        if not _valid_ref(fan, _PWM_RE) or fan in seen:
            raise ValueError(f"Ungültiger oder doppelter Lüfter: {fan!r}")
        seen.add(fan)
        mode = entry.get("mode", "auto")
        if mode not in MODES:
            raise ValueError(f"Unbekannter Modus: {mode!r}")
        item = {"fan": fan, "mode": mode}
        try:
            item["min_pct"] = min(100, max(0, int(entry.get("min_pct", 0))))
            if mode == "manual":
                item["pct"] = min(100, max(0, int(entry.get("pct", 100))))
            if mode == "curve":
                sensor = str(entry.get("sensor", ""))
                if not _valid_ref(sensor, _TEMP_RE):
                    raise ValueError(f"Ungültiger Temperaturfühler: {sensor!r}")
                pts = [(float(t), float(p)) for t, p in entry.get("curve", [])]
                if len(pts) < 2 or len(pts) > 16:
                    raise ValueError("Eine Kurve braucht 2 bis 16 Punkte.")
                if any(not (0 <= t <= 130) or not (0 <= p <= 100) for t, p in pts):
                    raise ValueError("Kurvenpunkte müssen zwischen 0–130 °C und 0–100 % liegen.")
                item["sensor"] = sensor
                item["curve"] = [[round(t, 1), round(p, 1)] for t, p in sorted(pts)]
        except TypeError:
            raise ValueError("Ungültiger Wert in der Konfiguration.")
        out["fans"].append(item)
    return out


def _valid_ref(ref, file_re):
    parts = ref.split(":")
    return len(parts) == 3 and bool(_CHIP_RE.match(parts[0])) and parts[1].isdigit() and bool(file_re.match(parts[2]))


def load_config(path=None):
    """Konfiguration lesen und prüfen. Fehlt die Datei: leere Konfiguration (alle Lüfter automatisch)."""
    path = path or CONFIG_PATH
    try:
        with open(path) as f:
            return validate_config(json.load(f))
    except FileNotFoundError:
        return validate_config({})
    except (OSError, ValueError) as e:
        raise ValueError(f"{path}: {e}")


# ---------------------------------------------------------------------------
# Der Dienst
# ---------------------------------------------------------------------------

def target_pct(entry, temps, emergency_c, previous=None):
    """Zielwert in Prozent für einen Konfigurationseintrag; `temps` = {Fühler-Kennung: °C oder None}.
    Hochfahren geschieht sofort, Herunterfahren höchstens um RAMP_DOWN pro Durchlauf (ruhigerer Lauf)."""
    if entry["mode"] == "manual":
        pct = float(entry["pct"])
    else:
        t = temps.get(entry["sensor"])
        if t is None or t >= emergency_c:
            return 100.0                       # Fühler fehlt oder zu heiß → volle Kraft, kein Hochfahren verzögern
        pct = curve_pct(entry["curve"], t)
    pct = max(pct, float(entry.get("min_pct", 0)))
    if previous is not None and pct < previous - RAMP_DOWN:
        pct = previous - RAMP_DOWN
    return max(0.0, min(100.0, pct))


class FanDaemon:
    def __init__(self, root=None, config_path=None, log=None, profile_path=None):
        self.root = root or HWMON_ROOT
        self.config_path = config_path or CONFIG_PATH
        self.profile_path = profile_path or PROFILE_PATH
        self._profile_done = None
        self.log = log or (lambda msg: print(msg, flush=True))
        self.config = validate_config({})
        self._mtime = None
        self._orig = {}            # pwmN_enable-Datei → ursprünglicher Wert
        self._last = {}            # Lüfter-Kennung → zuletzt gesetzter Prozentwert
        self._stop = threading.Event()

    # -- Konfiguration --
    def reload_if_changed(self):
        try:
            mtime = os.stat(self.config_path).st_mtime
        except FileNotFoundError:
            mtime = -1
        except OSError:
            return
        if mtime == self._mtime:
            return
        self._mtime = mtime
        self._profile_done = None              # Profil nach jeder Änderung der Konfiguration neu setzen
        try:
            self.config = load_config(self.config_path)
            self.log(f"Konfiguration geladen: {len(self.config['fans'])} Lüfter")
        except ValueError as e:
            self.log(f"Konfiguration fehlerhaft, alle Lüfter bleiben/werden automatisch: {e}")
            self.config = validate_config({})

    # -- Schreiben --
    def _take_over(self, pwm_path):
        enable = pwm_path + "_enable"
        if os.path.exists(enable) and enable not in self._orig:
            orig = _int(enable)
            if orig is not None:
                self._orig[enable] = orig
        if os.path.exists(enable):
            _write(enable, 1)

    def _set(self, fan_id, pwm_path, pct):
        self._take_over(pwm_path)
        raw = max(0, min(255, round(pct * 255 / 100)))
        _write(pwm_path, raw)
        self._last[fan_id] = pct

    def _release(self):
        """Alle Lüfter an die Firmware zurückgeben (beim Beenden)."""
        for enable, orig in list(self._orig.items()):
            try:
                _write(enable, orig)
            except OSError as e:
                self.log(f"Konnte {enable} nicht zurücksetzen: {e}")
            del self._orig[enable]
        self._last.clear()

    def _apply_profile(self):
        """Gewünschtes Energieprofil einmal setzen (nach Start und nach jeder Konfigurationsänderung)."""
        want = self.config.get("profile")
        if not want or want == self._profile_done:
            return
        self._profile_done = want
        info = discover_profile(self.profile_path)
        if not info or want not in info["choices"]:
            self.log(f"Profil {want!r} wird von diesem Gerät nicht angeboten")
            return
        if info["current"] != want:
            try:
                _write(self.profile_path, want)
                self.log(f"Energieprofil auf {want} gesetzt")
            except OSError as e:
                self.log(f"Konnte das Energieprofil nicht setzen: {e}")

    # -- Durchlauf --
    def tick(self):
        self.reload_if_changed()
        self._apply_profile()
        cfg = self.config
        temps = {}
        for entry in cfg["fans"]:
            if entry["mode"] == "curve" and entry["sensor"] not in temps:
                p = resolve(entry["sensor"], "temp", self.root)
                v = _int(p) if p else None
                temps[entry["sensor"]] = None if v is None else v / 1000
        active = set()
        for entry in cfg["fans"]:
            fan_id = entry["fan"]
            path = resolve(fan_id, "pwm", self.root)
            if path is None:
                self.log(f"Lüfter {fan_id} nicht gefunden")
                continue
            if entry["mode"] == "auto":
                self._release_path(path)          # nur dieser Lüfter geht zurück an die Firmware
                self._last.pop(fan_id, None)
                continue
            active.add(fan_id)
            pct = target_pct(entry, temps, cfg["emergency_c"], self._last.get(fan_id))
            try:
                self._set(fan_id, path, pct)
            except OSError as e:
                self.log(f"Schreiben nach {path} fehlgeschlagen: {e}")
        for fan_id in [f for f in self._last if f not in active]:     # aus der Konfiguration entfernt → zurückgeben
            path = resolve(fan_id, "pwm", self.root)
            if path:
                self._release_path(path)
            self._last.pop(fan_id, None)

    def _release_path(self, pwm_path):
        enable = pwm_path + "_enable"
        if enable in self._orig:
            try:
                _write(enable, self._orig[enable])
            except OSError as e:
                self.log(f"Konnte {enable} nicht zurücksetzen: {e}")
            del self._orig[enable]

    def run(self):
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda *_: self._stop.set())
        self.log("Tuxdex-Lüftersteuerung gestartet")
        try:
            while not self._stop.is_set():
                try:
                    self.tick()
                except Exception as e:                  # ein Fehler darf den Dienst nie beenden, die Lüfter laufen weiter
                    self.log(f"Fehler im Durchlauf: {e}")
                self._stop.wait(self.config["interval"])
        finally:
            self._release()
            self.log("Lüfter zurück an die Firmware gegeben, Dienst beendet")

    def stop(self):
        self._stop.set()


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "daemon":
        FanDaemon().run()
        return 0
    if cmd == "status":
        print(json.dumps({"fans": discover_fans(), "temps": discover_temps()}, indent=1, ensure_ascii=False))
        return 0
    print("Aufruf: tuxdex_fans.py daemon | status")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
