#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tuxdex – Messwerte für das Plasma-Widget (ohne Qt, nur Standardbibliothek).

Gibt eine JSON-Zeile mit CPU, RAM, GPU und Netzwerk aus: `python3 tuxdex_metrics.py [--sample SEKUNDEN]`;
`python3 tuxdex_metrics.py updates` gibt die ausstehenden Pacman-Updates aus (für das Updates-Widget).
Nicht verfügbare Werte sind `null`. Alles wird nur gelesen (/proc, /sys, optional `nvidia-smi`).
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

CPU_TEMP_CHIPS = ("k10temp", "zenpower", "coretemp", "cpu_thermal", "acpitz")


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return ""


def _num(text):
    try:
        return float(text)
    except ValueError:
        return None


def cpu_times(proc="/proc"):
    """(Summe, Leerlauf) aus der ersten Zeile von /proc/stat."""
    parts = _read(f"{proc}/stat").split("\n", 1)[0].split()[1:]
    vals = [int(p) for p in parts if p.isdigit()]
    if len(vals) < 5:
        return 0, 0
    return sum(vals[:8]), vals[3] + vals[4]            # idle + iowait


def cpu_percent(a, b):
    total, idle = b[0] - a[0], b[1] - a[1]
    return None if total <= 0 else round(max(0.0, min(100.0, 100.0 * (total - idle) / total)), 1)


def memory(proc="/proc"):
    """{used_percent, used_gb, total_gb} aus /proc/meminfo."""
    info = {}
    for line in _read(f"{proc}/meminfo").splitlines():
        k, _, v = line.partition(":")
        if v.split():
            info[k] = int(v.split()[0]) if v.split()[0].isdigit() else 0
    total, avail = info.get("MemTotal", 0), info.get("MemAvailable", 0)
    if not total:
        return {"used_percent": None, "used_gb": None, "total_gb": None}
    used = total - avail
    return {"used_percent": round(100.0 * used / total, 1), "used_gb": round(used / 1048576, 1),
            "total_gb": round(total / 1048576, 1)}


def hwmon_temp(hwmon_dir):
    """Beste Temperatur eines hwmon-Verzeichnisses in °C (bevorzugt „Tctl“/„Package“/„edge“)."""
    best = None
    for tfile in sorted(glob.glob(f"{hwmon_dir}/temp*_input")):
        label = _read(tfile.replace("_input", "_label"))
        v = _num(_read(tfile))
        if v is None:
            continue
        if any(k in label for k in ("Tctl", "Tdie", "Package", "edge")):
            return round(v / 1000, 1)
        if best is None:
            best = round(v / 1000, 1)
    return best


def cpu_temperature(sys_root="/sys"):
    chips = {}
    for d in glob.glob(f"{sys_root}/class/hwmon/hwmon*"):
        chips.setdefault(_read(f"{d}/name"), d)
    for name in CPU_TEMP_CHIPS:
        if name in chips:
            t = hwmon_temp(chips[name])
            if t is not None:
                return t
    return None


def rapl_uj(sys_root="/sys"):
    """(Mikrojoule gesamt, Überlauf-Grenze) der CPU-Pakete (RAPL) oder None, wenn nicht lesbar."""
    total = wrap = 0
    for d in glob.glob(f"{sys_root}/class/powercap/*-rapl:[0-9]*"):
        if d.count(":") != 1:
            continue                                        # nur Pakete, keine Unterzonen
        e, m = _num(_read(f"{d}/energy_uj")), _num(_read(f"{d}/max_energy_range_uj"))
        if e is None or not m:
            return None
        total += int(e)
        wrap += int(m)
    return (total, wrap) if wrap else None


def estimate_power(cpu_w, gpu_w, bat_w, bat_status, has_battery, base_w=None):
    """Gesamtverbrauch in Watt (gleiche Regeln wie in tuxdex.py): am Akku gemessen, sonst CPU + GPU + Grundlast."""
    if has_battery and bat_status == "Discharging" and bat_w:
        return {"total": round(bat_w, 1), "source": "measured"}
    if cpu_w is None and gpu_w is None:
        return {"total": None, "source": "none"}
    base = base_w if base_w is not None else (12.0 if has_battery else 35.0)
    return {"total": round((cpu_w or 0) + (gpu_w or 0) + base, 1), "source": "estimate"}


def battery_watts(sys_root="/sys"):
    """(Watt, Status) des ersten Akkus aus power_now oder Strom × Spannung, sonst (None, "")."""
    for d in sorted(glob.glob(f"{sys_root}/class/power_supply/BAT*")):
        status = _read(f"{d}/status")
        p = _num(_read(f"{d}/power_now"))
        if p is None:
            c, v = _num(_read(f"{d}/current_now")), _num(_read(f"{d}/voltage_now"))
            p = c * v / 1e6 if c is not None and v else None
        return (abs(p) / 1e6 if p else None), status
    return None, ""


def amd_gpu(sys_root="/sys"):
    """Erste AMD-Grafikkarte: {name, percent, temp, vram_used_gb, vram_total_gb} oder None."""
    for dev in sorted(glob.glob(f"{sys_root}/class/drm/card[0-9]*/device")):
        if _read(f"{dev}/vendor") != "0x1002":
            continue
        busy = _num(_read(f"{dev}/gpu_busy_percent"))
        if busy is None:
            continue
        used, total = _num(_read(f"{dev}/mem_info_vram_used")), _num(_read(f"{dev}/mem_info_vram_total"))
        temp = None
        for h in glob.glob(f"{dev}/hwmon/hwmon*"):
            temp = hwmon_temp(h)
            break
        power = None
        for h in glob.glob(f"{dev}/hwmon/hwmon*"):
            pw = _num(_read(f"{h}/power1_average")) or _num(_read(f"{h}/power1_input"))
            power = round(pw / 1e6, 1) if pw else None
            break
        return {"name": "AMD", "percent": busy, "temp": temp, "power": power,
                "vram_used_gb": round(used / 1024 ** 3, 1) if used is not None else None,
                "vram_total_gb": round(total / 1024 ** 3, 1) if total else None}
    return None


def parse_nvidia_smi(text):
    """Ausgabe von `nvidia-smi --query-gpu=name,utilization.gpu,temperature.gpu,memory.used,memory.total
    --format=csv,noheader,nounits` (erste Karte) → Dict oder None."""
    for line in (text or "").splitlines():
        cols = [c.strip() for c in line.split(",")]
        if len(cols) < 5:
            continue
        pct, temp, used, total = (_num(c) for c in cols[1:5])
        return {"name": cols[0], "percent": pct, "temp": temp, "power": _num(cols[5]) if len(cols) > 5 else None,
                "vram_used_gb": round(used / 1024, 1) if used is not None else None,
                "vram_total_gb": round(total / 1024, 1) if total else None}
    return None


def nvidia_gpu(run=subprocess.run, have=shutil.which):
    if not have("nvidia-smi"):
        return None
    try:
        p = run(["nvidia-smi", "--query-gpu=name,utilization.gpu,temperature.gpu,memory.used,memory.total,power.draw",
                 "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=3)
    except (OSError, subprocess.SubprocessError):
        return None
    return parse_nvidia_smi(p.stdout) if p.returncode == 0 else None


def net_bytes(proc="/proc"):
    """(empfangen, gesendet) aller Schnittstellen außer lo."""
    rx = tx = 0
    for line in _read(f"{proc}/net/dev").splitlines()[2:]:
        name, _, rest = line.partition(":")
        cols = rest.split()
        if name.strip() == "lo" or len(cols) < 9:
            continue
        rx += int(cols[0])
        tx += int(cols[8])
    return rx, tx


def battery(sys_root="/sys"):
    """Erster Akku: {percent, charging} oder None."""
    for d in sorted(glob.glob(f"{sys_root}/class/power_supply/BAT*")):
        cap = _num(_read(f"{d}/capacity"))
        if cap is not None:
            return {"percent": cap, "charging": _read(f"{d}/status") in ("Charging", "Full")}
    return None


def fan_rpm(sys_root="/sys"):
    """Höchste Lüfterdrehzahl aller hwmon-Geräte (U/min) oder None."""
    best = None
    for f in glob.glob(f"{sys_root}/class/hwmon/hwmon*/fan*_input"):
        v = _num(_read(f))
        if v is not None and (best is None or v > best):
            best = int(v)
    return best


HOST_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.:-]{0,100}$")


def parse_ping(text):
    """Ausgabe von `ping` → {avg, min, max, jitter, loss} (ms bzw. %); fehlende Werte None."""
    out = {"avg": None, "min": None, "max": None, "jitter": None, "loss": None}
    m = re.search(r"([\d.]+)% packet loss", text or "")
    if m:
        out["loss"] = float(m.group(1))
    m = re.search(r"= ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms", text or "")
    if m:
        out["min"], out["avg"], out["max"], out["jitter"] = (float(x) for x in m.groups())
    return out


def ping_host(host, run=subprocess.run, have=shutil.which):
    """Latenz zu `host` (3 Pakete). Nur Hostnamen/IPs ohne Sonderzeichen werden angepingt."""
    res = {"time": int(time.time()), "host": host, "avg": None, "min": None, "max": None, "jitter": None,
           "loss": None, "error": None}
    if not HOST_RE.match(host or ""):
        res["error"] = "Ungültiger Host"
        return res
    if not have("ping"):
        res["error"] = "ping fehlt (Paket iputils)"
        return res
    try:
        p = run(["ping", "-n", "-c", "3", "-i", "0.2", "-W", "2", host], capture_output=True, text=True, timeout=10,
                env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.SubprocessError):
        res["loss"] = 100.0
        res["error"] = "Zeitüberschreitung"
        return res
    res.update(parse_ping(p.stdout))
    if res["avg"] is None:
        res["loss"] = 100.0 if res["loss"] is None else res["loss"]
        res["error"] = "Keine Antwort"
    return res


def parse_mangohud_csv(text):
    """Letzte Messzeile eines MangoHud-Logs → {fps, frametime} oder None."""
    lines = [l.strip() for l in (text or "").splitlines() if l.strip()]
    for i, line in enumerate(lines):
        if line.startswith("fps,"):
            cols = line.split(",")
            for row in reversed(lines[i + 1:]):
                vals = row.split(",")
                if len(vals) != len(cols):
                    continue
                d = dict(zip(cols, vals))
                fps, ft = _num(d.get("fps", "")), _num(d.get("frametime", ""))
                if fps is not None:
                    return {"fps": round(fps), "frametime": ft}
            return None
    return None


MANGOHUD_DIRS = ("~/.cache/tuxdex/mangohud", "/tmp/MangoHud")


def read_fps(dirs=MANGOHUD_DIRS, now=time.time, max_age=6.0):
    """FPS des laufenden Spiels aus dem neuesten MangoHud-Log (nur wenn er gerade noch beschrieben wird)."""
    res = {"time": int(now()), "fps": None, "frametime": None, "error": None}
    files = []
    for d in dirs:
        for f in glob.glob(os.path.join(os.path.expanduser(d), "*.csv")):
            if not f.endswith("_summary.csv"):
                try:
                    files.append((os.path.getmtime(f), f))
                except OSError:
                    pass
    if not files:
        res["error"] = "Kein MangoHud-Log gefunden"
        return res
    mtime, newest = max(files)
    if now() - mtime > max_age:
        res["error"] = "Kein Spiel aktiv"
        return res
    try:
        with open(newest, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - 65536))
            tail = f.read().decode("utf-8", "replace")
            f.seek(0)
            head = f.read(4096).decode("utf-8", "replace")
    except OSError:
        res["error"] = "Log nicht lesbar"
        return res
    header = next((l for l in head.splitlines() if l.startswith("fps,")), "")
    got = parse_mangohud_csv(header + "\n" + "\n".join(tail.splitlines()[1:]))
    if got:
        res.update(got)
    else:
        res["error"] = "Noch keine Messwerte"
    return res


MANGOHUD_CONF = "~/.config/MangoHud/MangoHud.conf"
MANGOHUD_WANTED = {"output_folder": "~/.cache/tuxdex/mangohud", "autostart_log": "1", "log_interval": "500"}


def setup_mangohud(conf=MANGOHUD_CONF):
    """Trägt in die MangoHud-Konfiguration ein, dass jedes Spiel ein Log in Tuxdex' Ordner schreibt. Vorhandene
    Zeilen anderer Einstellungen bleiben; abweichende Werte der eigenen Schlüssel werden ersetzt (Sicherung .bak)."""
    conf = os.path.expanduser(conf)
    wanted = dict(MANGOHUD_WANTED)
    wanted["output_folder"] = os.path.expanduser(wanted["output_folder"])
    try:
        old = open(conf, encoding="utf-8").read() if os.path.exists(conf) else ""
        lines, seen = [], set()
        for line in old.splitlines():
            key = line.split("=", 1)[0].strip()
            if key in wanted and not line.lstrip().startswith("#"):
                if key not in seen:
                    lines.append(f"{key}={wanted[key]}")
                    seen.add(key)
                continue
            lines.append(line)
        lines += [f"{k}={v}" for k, v in wanted.items() if k not in seen]
        os.makedirs(os.path.dirname(conf), exist_ok=True)
        os.makedirs(wanted["output_folder"], exist_ok=True)
        if old and not os.path.exists(conf + ".tuxdex.bak"):
            with open(conf + ".tuxdex.bak", "w", encoding="utf-8") as f:
                f.write(old)
        with open(conf, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except OSError as e:
        return {"ok": False, "error": str(e)[:100]}
    return {"ok": True, "conf": conf}


def _autoupdate():
    """tuxdex_autoupdate.py (liegt daneben) für die Einstufung der Updates laden."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tuxdex_autoupdate.py")
    spec = importlib.util.spec_from_file_location("tuxdex_autoupdate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tuxdex_settings(path="~/.config/tuxdex/settings.json"):
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def update_sources(settings=None):
    """Quellen, die in Tuxdex unter „Quellen“ angehakt sind: {'pacman': bool, 'aur': bool, 'flatpak': bool} (Standard: alle)."""
    st = tuxdex_settings() if settings is None else settings
    saved = st.get("update_sources") if isinstance(st.get("update_sources"), dict) else {}
    return {k: bool(saved.get(k, True)) for k in ("pacman", "aur", "flatpak")}


def tuxdex_language(path="~/.config/tuxdex/settings.json"):
    """Sprache aus den Tuxdex-Einstellungen ('de' | 'en'), sonst leer (dann nimmt das Widget die Systemsprache)."""
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as f:
            lang = json.load(f).get("lang")
    except (OSError, ValueError, AttributeError):
        return ""
    return lang if lang in ("de", "en") else ""


def aur_updates(run, have, au, preferred=None):
    """AUR-Updates über paru/yay -Qua (nur Abfrage) → [(name, alt, neu)]; ohne Helfer oder bei Fehler leer."""
    helper = next((h for h in ([preferred] if preferred else []) + ["paru", "yay"] if have(h)), None)
    if not helper:
        return []
    try:
        p = run([helper, "-Qua"], capture_output=True, text=True, timeout=90, env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.SubprocessError):
        return []
    return au.parse_update_list(p.stdout) if p.returncode in (0, 1) else []


def flatpak_updates(run, have):
    """Ausstehende Flatpak-Updates → [(App-ID, '—', Version)]; ohne flatpak oder bei Fehler leer."""
    if not have("flatpak"):
        return []
    try:
        p = run(["flatpak", "remote-ls", "--updates", "--columns=application,version"], capture_output=True,
                text=True, timeout=90, env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.SubprocessError):
        return []
    out = []
    if p.returncode == 0:
        for line in p.stdout.splitlines():
            parts = line.split("\t")
            if parts and re.fullmatch(r"[A-Za-z0-9._-]+", parts[0].strip()):
                out.append((parts[0].strip(), "\u2014", (parts[1].strip() if len(parts) > 1 and parts[1].strip() else "new")))
    return out


def check_updates(run=subprocess.run, have=shutil.which, limit=300, sources=None, settings=None):
    """Ausstehende Updates der in Tuxdex angehakten Quellen (pacman über `checkupdates`, AUR, Flatpak; ändert nichts
    am System): {time, count, pacman, aur, flatpak, kernel, major, items[{name, old, new, kind, source}], error}."""
    st = tuxdex_settings() if settings is None else settings
    src = update_sources(st) if sources is None else sources
    out = {"time": int(time.time()), "count": 0, "kernel": [], "major": [], "items": [], "error": None,
           "lang": tuxdex_language(), "sources": src}
    au = _autoupdate()
    if src["pacman"]:
        if not have("checkupdates"):
            out["error"] = "checkupdates fehlt (Paket pacman-contrib)"
            return out
        try:
            p = run(["checkupdates"], capture_output=True, text=True, timeout=180, env={**os.environ, "LC_ALL": "C"})
        except (OSError, subprocess.SubprocessError) as e:
            out["error"] = str(e)[:100]
            return out
        if p.returncode not in (0, 2):
            out["error"] = (p.stderr or p.stdout or "Fehler").strip()[-100:]
            return out
        for name, old, new in au.parse_update_list(p.stdout):
            kind = au.classify_update(name, old, new)
            out["count"] += 1
            if kind == "system":
                out["kernel"].append(name)
            elif kind == "major":
                out["major"].append(name)
            if len(out["items"]) < limit:
                out["items"].append({"name": name, "old": old, "new": new, "kind": kind, "source": "pacman"})
    out["pacman"] = out["count"]
    extra = (("aur", lambda: aur_updates(run, have, au, st.get("aur_helper"))), ("flatpak", lambda: flatpak_updates(run, have)))
    for source, fetch in extra:
        entries = fetch() if src[source] else []
        out[source] = len(entries)
        out["count"] += len(entries)
        for name, old, new in entries:
            if len(out["items"]) < limit:
                out["items"].append({"name": name, "old": old, "new": new, "kind": "", "source": source})
    rank = {"major": 0, "system": 1}          # wichtigste zuerst: major (rot), Kernel/System (gelb), dann der Rest
    out["items"].sort(key=lambda i: (rank.get(i["kind"], 2), i["name"]))
    return out


def collect(sample=0.3, proc="/proc", sys_root="/sys", sleep=time.sleep, nvidia=nvidia_gpu):
    c0, n0, r0 = cpu_times(proc), net_bytes(proc), rapl_uj(sys_root)
    sleep(sample)
    c1, n1, r1 = cpu_times(proc), net_bytes(proc), rapl_uj(sys_root)
    gpu = amd_gpu(sys_root) or nvidia()
    cpu_w = None
    if r0 and r1 and sample > 0:
        d = r1[0] - r0[0]
        cpu_w = round((d + (r1[1] if d < 0 else 0)) / 1e6 / sample, 1)
    bat_w, bat_status = battery_watts(sys_root)
    bat = battery(sys_root)
    power = estimate_power(cpu_w, (gpu or {}).get("power"), bat_w, bat_status, bat is not None)
    power.update({"cpu": cpu_w, "gpu": (gpu or {}).get("power")})
    secs = max(sample, 0.001)
    return {"time": int(time.time()),
            "cpu": {"percent": cpu_percent(c0, c1), "temp": cpu_temperature(sys_root)},
            "memory": memory(proc),
            "gpu": gpu, "power": power, "battery": bat, "fan": fan_rpm(sys_root),
            "net": {"down": round(max(0, n1[0] - n0[0]) / secs), "up": round(max(0, n1[1] - n0[1]) / secs)}}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["updates"]:
        print(json.dumps(check_updates()))
        return 0
    if argv[:1] == ["sources"]:          # Kennung der in Tuxdex gewählten Update-Quellen: das Widget prüft damit, ob neu geprüft werden muss
        src = update_sources()
        print("".join("1" if src[k] else "0" for k in ("pacman", "aur", "flatpak")) + ":" + (tuxdex_settings().get("aur_helper") or ""))
        return 0
    if argv[:1] == ["ping"]:
        print(json.dumps(ping_host(argv[1] if len(argv) > 1 else "1.1.1.1")))
        return 0
    if argv[:1] == ["setup-mangohud"]:
        print(json.dumps(setup_mangohud()))
        return 0
    if argv[:1] == ["fps"]:
        print(json.dumps(read_fps()))
        return 0
    sample = 0.3
    if argv[:1] == ["--sample"] and len(argv) > 1:
        v = _num(argv[1])
        sample = min(max(v, 0.05), 5.0) if v is not None else sample
    print(json.dumps(collect(sample)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
