#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tuxdex – automatische Updates (ohne Qt, nur Standardbibliothek).

Wird von den systemd-Timern gestartet (`tuxdex-autoupdate.service` als root, `tuxdex-autoupdate-user.service`
als Benutzer) und von der Oberfläche für die Einstellungen benutzt.

Grundregeln:
- Es gibt nie ein Teil-Update: Enthält die Liste Kernel/System-Pakete oder Hauptversions-Sprünge und sind diese
  „angehalten“, läuft das Update der Quelle gar nicht – es wird nur gemeldet.
- Nichts läuft auf Akku (Standard), solange pacman gesperrt ist, oder ohne Netz.
- Jeder Lauf schreibt einen Status (JSON), den Tuxdex anzeigt.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

SYSTEM_CONFIG = "/etc/tuxdex/autoupdate.json"
SYSTEM_STATE = "/var/lib/tuxdex/autoupdate-status.json"
USER_CONFIG = os.path.expanduser("~/.config/tuxdex/autoupdate.json")
USER_STATE = os.path.expanduser("~/.local/state/tuxdex/autoupdate-status.json")
PACMAN_LOCK = "/var/lib/pacman/db.lck"

SYSTEM_TIMER = "tuxdex-autoupdate.timer"
USER_TIMER = "tuxdex-autoupdate-user.timer"
SYSTEM_UNIT_FILE = "/usr/lib/systemd/system/tuxdex-autoupdate.service"
USER_UNIT_FILE = "/usr/lib/systemd/user/tuxdex-autoupdate-user.service"

AUR_HELPERS = ("paru", "yay", "pikaur")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
DEFAULTS = {"pacman": False, "flatpak": False, "aur": False, "aur_helper": "",
            "hold_system": True, "hold_major": True, "only_ac": True,
            "frequency": "daily", "weekday": "Sun", "hour": 4, "minute": 0}

# ---- Einstufung (identisch zu tuxdex.py – ein Test vergleicht beide) ---------------------------------

CRITICAL_PKGS = {
    "linux", "linux-lts", "linux-zen", "linux-hardened", "linux-rt", "linux-firmware",
    "systemd", "systemd-libs", "glibc", "gcc-libs", "grub", "mkinitcpio", "pacman", "sudo",
    "filesystem", "openssl", "mesa", "nvidia", "nvidia-open", "nvidia-dkms", "nvidia-utils",
    "nvidia-lts", "xorg-server", "wayland", "plasma-workspace", "kwin", "gnome-shell", "mutter",
    "python", "efibootmgr", "systemd-boot", "shim",
}
RAPID_RELEASE = {"firefox", "firefox-developer-edition", "librewolf", "chromium", "google-chrome",
                 "brave-bin", "vivaldi", "opera", "thunderbird", "microsoft-edge-stable-bin",
                 "zen-browser-bin", "ungoogled-chromium", "discord", "signal-desktop", "spotify"}
MINOR_IS_MAJOR = {"python", "perl", "ruby", "php", "llvm", "llvm-libs", "qt6-base", "qt5-base",
                  "boost", "boost-libs", "icu", "protobuf"}
KERNEL_RE = re.compile(r"linux(-(lts|zen|hardened|rt|rt-lts|cachyos(-[a-z0-9]+)*))?")


def is_kernel_pkg(name):
    return bool(KERNEL_RE.fullmatch(name)) and not re.search(r"-(headers|docs|dbg|api-headers)$", name)


def _version_key(v, depth=1):
    epoch, rest = v.split(":", 1) if ":" in v else ("0", v)
    nums = re.findall(r"\d+", rest.split("-")[0])[:depth]
    return epoch, (tuple(int(n) for n in nums) if nums else None)


def classify_update(name, old, new):
    """'major' = Hauptversion/Epoch springt, 'system' = kritisches Paket, '' = normal."""
    if old and new and old != "—" and name not in RAPID_RELEASE:
        depth = 2 if name in MINOR_IS_MAJOR else 1
        e1, m1 = _version_key(old, depth)
        e2, m2 = _version_key(new, depth)
        if e1 != e2 or (m1 is not None and m2 is not None and m1 != m2):
            return "major"
    if name in CRITICAL_PKGS or is_kernel_pkg(name):
        return "system"
    return ""


# ---- Einstellungen ----------------------------------------------------------------------------------

def validate_config(raw):
    """Unbekanntes/Ungültiges wird verworfen → immer ein vollständiges, sicheres Dict."""
    cfg = dict(DEFAULTS)
    if not isinstance(raw, dict):
        return cfg
    for k in ("pacman", "flatpak", "aur", "hold_system", "hold_major", "only_ac"):
        if isinstance(raw.get(k), bool):
            cfg[k] = raw[k]
    if raw.get("aur_helper") in AUR_HELPERS:
        cfg["aur_helper"] = raw["aur_helper"]
    if raw.get("frequency") in ("daily", "weekly"):
        cfg["frequency"] = raw["frequency"]
    if raw.get("weekday") in WEEKDAYS:
        cfg["weekday"] = raw["weekday"]
    for k, hi in (("hour", 23), ("minute", 59)):
        v = raw.get(k)
        if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= hi:
            cfg[k] = v
    return cfg


def calendar_spec(cfg):
    """systemd-OnCalendar-Wert aus den Einstellungen."""
    cfg = validate_config(cfg)
    t = f"{cfg['hour']:02d}:{cfg['minute']:02d}:00"
    return f"{cfg['weekday']} *-*-* {t}" if cfg["frequency"] == "weekly" else f"*-*-* {t}"


def timer_dropin(cfg):
    return f"[Timer]\nOnCalendar=\nOnCalendar={calendar_spec(cfg)}\n"


def load_config(path):
    try:
        with open(path, encoding="utf-8") as f:
            return validate_config(json.load(f))
    except (OSError, ValueError):
        return validate_config(None)


def load_status(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def write_json(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


# ---- Umgebung ---------------------------------------------------------------------------------------

def on_ac():
    """True, wenn Netzteil angesteckt (oder kein Akku vorhanden / unbekannt)."""
    mains = [p for p in glob.glob("/sys/class/power_supply/*") if _read(p + "/type").strip() == "Mains"]
    if not mains:
        return True
    return any(_read(p + "/online").strip() == "1" for p in mains)


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def default_runner(cmd, timeout=3 * 3600):
    """(Rückgabecode, Ausgabe) – Fehler beim Start gelten als Code 127."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "LC_ALL": "C"})
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "Zeitüberschreitung"
    except OSError as e:
        return 127, str(e)


def parse_update_list(text):
    """Zeilen „name alt -> neu“ (checkupdates / paru -Qua) → [(name, alt, neu)]."""
    out = []
    for line in (text or "").splitlines():
        m = re.match(r"^(\S+)\s+(\S+)\s+->\s+(\S+)", line.strip())
        if m:
            out.append(m.groups())
    return out


def held_packages(updates, cfg):
    """Pakete, die laut Einstellung ein automatisches Update verhindern."""
    held = []
    for name, old, new in updates:
        kind = classify_update(name, old, new)
        if (kind == "system" and cfg["hold_system"]) or (kind == "major" and cfg["hold_major"]):
            held.append(name)
    return held


def _result(state, detail="", **extra):
    return {"state": state, "detail": detail, **extra}


# ---- Läufe ------------------------------------------------------------------------------------------

def _check_and_update(label, list_cmd, update_cmd, cfg, runner, none_rc=(2,)):
    """Liste holen, bei Haltegrund nichts tun, sonst aktualisieren."""
    rc, out = runner(list_cmd, 900)
    if rc in none_rc and not out.strip():
        return _result("none", "Keine Updates", count=0)
    if rc != 0:
        return _result("error", f"Prüfung fehlgeschlagen ({rc}): {out.strip()[-200:]}")
    ups = parse_update_list(out)
    if not ups:
        return _result("none", "Keine Updates", count=0)
    held = held_packages(ups, cfg)
    if held:
        return _result("held", "Angehalten – bitte in Tuxdex manuell aktualisieren", count=len(ups), held=held[:20])
    rc, out = runner(update_cmd, 3 * 3600)
    if rc != 0:
        return _result("error", f"{label} fehlgeschlagen ({rc}): {out.strip()[-300:]}", count=len(ups))
    return _result("ok", f"{len(ups)} Pakete aktualisiert", count=len(ups))


def run_system(cfg, runner=default_runner, ac=None, lock=PACMAN_LOCK, have=shutil.which):
    """Läuft als root: pacman und System-Flatpaks."""
    res = {}
    if ac is None:
        ac = on_ac()
    if cfg["only_ac"] and not ac:
        return {k: _result("skipped", "Läuft auf Akku") for k in ("pacman", "flatpak") if cfg[k]}
    if cfg["pacman"]:
        if os.path.exists(lock):
            res["pacman"] = _result("skipped", "pacman ist gerade in Benutzung (db.lck)")
        elif not have("checkupdates"):
            res["pacman"] = _result("error", "checkupdates fehlt (Paket pacman-contrib)")
        else:
            res["pacman"] = _check_and_update("pacman", ["checkupdates"], ["pacman", "-Syu", "--noconfirm"],
                                              cfg, runner)
    if cfg["flatpak"]:
        res["flatpak"] = _flatpak(["--system"], runner, have)
    return res


def _flatpak(scope, runner, have):
    if not have("flatpak"):
        return _result("error", "flatpak ist nicht installiert")
    rc, out = runner(["flatpak", "update", *scope, "-y", "--noninteractive"], 3 * 3600)
    if rc != 0:
        return _result("error", f"flatpak fehlgeschlagen ({rc}): {out.strip()[-300:]}")
    return _result("ok", "Flatpak aktualisiert")


def run_user(cfg, runner=default_runner, ac=None, have=shutil.which):
    """Läuft als Benutzer: AUR (braucht sudo ohne Passwort) und Benutzer-Flatpaks."""
    res = {}
    if ac is None:
        ac = on_ac()
    if cfg["only_ac"] and not ac:
        return {k: _result("skipped", "Läuft auf Akku") for k in ("aur", "flatpak") if cfg[k]}
    if cfg["aur"]:
        helper = cfg["aur_helper"] if cfg["aur_helper"] in AUR_HELPERS else next((h for h in AUR_HELPERS if have(h)), "")
        if not helper or not have(helper):
            res["aur"] = _result("error", "Kein AUR-Helper gefunden")
        elif runner(["sudo", "-n", "true"], 20)[0] != 0:
            res["aur"] = _result("error", "sudo verlangt ein Passwort – AUR-Updates ohne Rückfrage sind nicht möglich")
        else:
            res["aur"] = _check_and_update(helper, [helper, "-Qua"], [helper, "-Sua", "--noconfirm"], cfg, runner,
                                           none_rc=(1,))
    if cfg["flatpak"]:
        res["flatpak"] = _flatpak(["--user"], runner, have)
    return res


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["--system"], ["--user"]):
        print("Aufruf: tuxdex_autoupdate.py --system | --user", file=sys.stderr)
        return 2
    system = argv[0] == "--system"
    cfg = load_config(SYSTEM_CONFIG if system else USER_CONFIG)
    results = run_system(cfg) if system else run_user(cfg)
    status = {"time": int(time.time()), "mode": "system" if system else "user", "results": results}
    write_json(SYSTEM_STATE if system else USER_STATE, status)
    for src, r in results.items():
        print(f"{src}: {r['state']} – {r['detail']}")
    return 1 if any(r["state"] == "error" for r in results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
