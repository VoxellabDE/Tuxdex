#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tuxdex – Messwerte für das Plasma-Widget (ohne Qt, nur Standardbibliothek).

Gibt eine JSON-Zeile mit CPU, RAM, GPU und Netzwerk aus: `python3 tuxdex_metrics.py [--sample SEKUNDEN]`.
Nicht verfügbare Werte sind `null`. Alles wird nur gelesen (/proc, /sys, optional `nvidia-smi`).
"""
import glob
import json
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
        return {"name": "AMD", "percent": busy, "temp": temp,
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
        return {"name": cols[0], "percent": pct, "temp": temp,
                "vram_used_gb": round(used / 1024, 1) if used is not None else None,
                "vram_total_gb": round(total / 1024, 1) if total else None}
    return None


def nvidia_gpu(run=subprocess.run, have=shutil.which):
    if not have("nvidia-smi"):
        return None
    try:
        p = run(["nvidia-smi", "--query-gpu=name,utilization.gpu,temperature.gpu,memory.used,memory.total",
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


def collect(sample=0.3, proc="/proc", sys_root="/sys", sleep=time.sleep, nvidia=nvidia_gpu):
    c0, n0 = cpu_times(proc), net_bytes(proc)
    sleep(sample)
    c1, n1 = cpu_times(proc), net_bytes(proc)
    gpu = amd_gpu(sys_root) or nvidia()
    secs = max(sample, 0.001)
    return {"time": int(time.time()),
            "cpu": {"percent": cpu_percent(c0, c1), "temp": cpu_temperature(sys_root)},
            "memory": memory(proc),
            "gpu": gpu,
            "net": {"down": round(max(0, n1[0] - n0[0]) / secs), "up": round(max(0, n1[1] - n0[1]) / secs)}}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sample = 0.3
    if argv[:1] == ["--sample"] and len(argv) > 1:
        v = _num(argv[1])
        sample = min(max(v, 0.05), 5.0) if v is not None else sample
    print(json.dumps(collect(sample)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
