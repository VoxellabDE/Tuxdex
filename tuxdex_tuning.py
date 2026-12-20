#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tuxdex Tuning: CPU- und GPU-Einstellungen (AMD, Intel, NVIDIA) lesen und – bewusst eng begrenzt – setzen.

Reine Logik ohne Qt (nur Standardbibliothek). Geschrieben wird ausschließlich über eine Positivliste von
sysfs-Pfaden mit geprüften Werten (plus `nvidia-smi -pl`); alles andere wird abgelehnt. Die Treiber begrenzen Werte
zusätzlich selbst. Änderungen gelten bis zum Neustart – nur wer es ausdrücklich will, lässt sie beim Start anwenden
(`python3 tuxdex_tuning.py apply`, aufgerufen vom Dienst tuxdex-tuning.service)."""
import glob
import json
import os
import re
import subprocess
import sys

CONFIG_FILE = "/etc/tuxdex/tuning.json"

# Erlaubte sysfs-Ziele: Regex auf den Pfad (ohne Wurzel) -> Regex auf den Wert
_ALLOWED = (
    (re.compile(r"^/devices/system/cpu/cpu\d+/cpufreq/scaling_governor$"), re.compile(r"^[a-z_]{3,20}$")),
    (re.compile(r"^/devices/system/cpu/cpu\d+/cpufreq/energy_performance_preference$"), re.compile(r"^[a-z_]{3,30}$")),
    (re.compile(r"^/devices/system/cpu/cpu\d+/cpufreq/scaling_max_freq$"), re.compile(r"^\d{5,8}$")),
    (re.compile(r"^/devices/system/cpu/intel_pstate/no_turbo$"), re.compile(r"^[01]$")),
    (re.compile(r"^/devices/system/cpu/cpufreq/boost$"), re.compile(r"^[01]$")),
    (re.compile(r"^/class/powercap/[\w.:-]+/constraint_[01]_power_limit_uw$"), re.compile(r"^\d{4,10}$")),
    (re.compile(r"^/class/drm/card\d+/device/power_dpm_force_performance_level$"),
     re.compile(r"^(auto|low|high|manual|profile_standard|profile_min_sclk|profile_min_mclk|profile_peak)$")),
    (re.compile(r"^/class/drm/card\d+/device/hwmon/hwmon\d+/power1_cap$"), re.compile(r"^\d{4,10}$")),
    (re.compile(r"^/class/drm/card\d+/gt_(max|min|boost)_freq_mhz$"), re.compile(r"^\d{2,5}$")),
    (re.compile(r"^/class/drm/card\d+/device/pp_od_clk_voltage$"), re.compile(r"^[smc](\s\d)?(\s\d{2,5})?$|^r$")),
)


def allowed(path, value, root="/sys"):
    """Prüft, ob (Pfad, Wert) auf der Positivliste steht. path ist absolut (mit Wurzel)."""
    if not path.startswith(root):
        return False
    rel = path[len(root):]
    return any(p.match(rel) and v.match(str(value)) for p, v in _ALLOWED)


def _read(path, default=""):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return default


def _int(path, default=None):
    try:
        return int(_read(path))
    except ValueError:
        return default


def writable(path):
    return os.path.exists(path)


# ---------------------------------------------------------------- Lesen

def read_cpu(root="/sys"):
    base = f"{root}/devices/system/cpu"
    cpus = sorted(glob.glob(f"{base}/cpu[0-9]*/cpufreq"), key=lambda p: int(re.search(r"cpu(\d+)", p).group(1)))
    out = {"present": bool(cpus), "cpus": list(cpus)}
    if not cpus:
        return out
    c0 = cpus[0]
    out["governor"] = _read(f"{c0}/scaling_governor")
    out["governors"] = _read(f"{c0}/scaling_available_governors").split()
    out["epp"] = _read(f"{c0}/energy_performance_preference")
    out["epps"] = _read(f"{c0}/energy_performance_available_preferences").split()
    out["fmin"] = (_int(f"{c0}/cpuinfo_min_freq") or 0) // 1000            # MHz
    out["fmax"] = (_int(f"{c0}/cpuinfo_max_freq") or 0) // 1000
    out["fcur_max"] = (_int(f"{c0}/scaling_max_freq") or 0) // 1000
    out["driver"] = _read(f"{c0}/scaling_driver")
    ip, bo = f"{base}/intel_pstate/no_turbo", f"{base}/cpufreq/boost"
    if os.path.exists(ip):
        out["boost"] = {"path": ip, "on": _read(ip) == "0", "invert": True}
    elif os.path.exists(bo):
        out["boost"] = {"path": bo, "on": _read(bo) == "1", "invert": False}
    rapl = []
    for d in sorted(glob.glob(f"{root}/class/powercap/*-rapl:[0-9]")):
        lim, mx = f"{d}/constraint_0_power_limit_uw", f"{d}/constraint_0_max_power_uw"
        if os.path.exists(lim):
            rapl.append({"name": _read(f"{d}/name") or os.path.basename(d), "path": lim,
                         "watts": (_int(lim) or 0) / 1e6, "max_watts": (_int(mx) or 0) / 1e6})
    out["rapl"] = rapl
    return out


def read_amd_gpus(root="/sys"):
    gpus = []
    for dev in sorted(glob.glob(f"{root}/class/drm/card[0-9]/device")):
        if _read(f"{dev}/vendor") != "0x1002":
            continue
        g = {"vendor": "amd", "card": os.path.basename(os.path.dirname(dev)), "name": _read(f"{dev}/product_name") or "AMD GPU"}
        lvl = f"{dev}/power_dpm_force_performance_level"
        if os.path.exists(lvl):
            g["level"] = {"path": lvl, "value": _read(lvl), "options": ["auto", "low", "high", "manual", "profile_standard", "profile_peak"]}
        for cap in glob.glob(f"{dev}/hwmon/hwmon[0-9]*/power1_cap"):
            h = os.path.dirname(cap)
            g["cap"] = {"path": cap, "watts": (_int(cap) or 0) / 1e6, "max": (_int(f"{h}/power1_cap_max") or 0) / 1e6,
                        "min": (_int(f"{h}/power1_cap_min") or 0) / 1e6}
        for t in glob.glob(f"{dev}/hwmon/hwmon[0-9]*/temp1_input"):
            g["temp"] = (_int(t) or 0) / 1000
        od = f"{dev}/pp_od_clk_voltage"
        if os.path.exists(od):
            g["od"] = parse_od(_read(od), od)
        gpus.append(g)
    return gpus


def parse_od(text, path=""):
    """pp_od_clk_voltage -> {path, sclk: (min,max), mclk: (min,max), sclk_range, mclk_range} oder None, wenn nicht freigeschaltet."""
    if "OD_RANGE" not in text:
        return None
    out = {"path": path}
    sec = None
    for line in text.splitlines():
        s = line.strip()
        if s.endswith(":"):
            sec = s[:-1]
            continue
        m = re.match(r"^(\d+):\s*(\d+)Mhz", s, re.I)
        if m and sec == "OD_SCLK":
            out.setdefault("sclk_pts", {})[int(m.group(1))] = int(m.group(2))
        elif m and sec == "OD_MCLK":
            out.setdefault("mclk_pts", {})[int(m.group(1))] = int(m.group(2))
        m = re.match(r"^(SCLK|MCLK):\s*(\d+)Mhz\s+(\d+)Mhz", s, re.I)
        if m and sec == "OD_RANGE":
            out[m.group(1).lower() + "_range"] = (int(m.group(2)), int(m.group(3)))
    out["sclk_max"] = max(out.get("sclk_pts", {0: 0}).values())
    out["mclk_max"] = max(out.get("mclk_pts", {0: 0}).values())
    return out if "sclk_range" in out or "mclk_range" in out else None


def read_intel_gpus(root="/sys"):
    gpus = []
    for card in sorted(glob.glob(f"{root}/class/drm/card[0-9]")):
        if _read(f"{card}/device/vendor") != "0x8086" or not os.path.exists(f"{card}/gt_max_freq_mhz"):
            continue
        gpus.append({"vendor": "intel", "card": os.path.basename(card), "name": "Intel Graphics",
                     "max": {"path": f"{card}/gt_max_freq_mhz", "value": _int(f"{card}/gt_max_freq_mhz") or 0,
                             "lo": _int(f"{card}/gt_RPn_freq_mhz") or 0, "hi": _int(f"{card}/gt_RP0_freq_mhz") or 0},
                     "cur": _int(f"{card}/gt_cur_freq_mhz")})
    return gpus


def read_nvidia_gpus(run=subprocess.run, have=None):
    import shutil
    if not (have or shutil.which)("nvidia-smi"):
        return []
    try:
        p = run(["nvidia-smi", "--query-gpu=index,name,power.limit,power.min_limit,power.max_limit,temperature.gpu,"
                 "clocks.gr,clocks.max.gr,power.draw", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return []
    gpus = []
    for line in (p.stdout if p.returncode == 0 else "").splitlines():
        f = [x.strip() for x in line.split(",")]
        if len(f) < 9:
            continue
        try:
            gpus.append({"vendor": "nvidia", "index": int(f[0]), "name": f[1], "limit": float(f[2]), "min": float(f[3]),
                         "max": float(f[4]), "temp": float(f[5]), "clock": float(f[6]), "clock_max": float(f[7]),
                         "draw": float(f[8])})
        except ValueError:
            continue
    return gpus


def read_all(root="/sys", run=subprocess.run, have=None):
    return {"cpu": read_cpu(root), "gpus": read_amd_gpus(root) + read_intel_gpus(root) + read_nvidia_gpus(run, have)}


def cpu_temperature(root="/sys"):
    best = None
    for h in glob.glob(f"{root}/class/hwmon/hwmon[0-9]*"):
        if _read(f"{h}/name") in ("k10temp", "coretemp", "zenpower"):
            for t in glob.glob(f"{h}/temp*_input"):
                v = _int(t)
                if v:
                    best = max(best or 0, v / 1000)
    return best


# ---------------------------------------------------------------- Schreiben planen

def plan_cpu(cpu, want, root="/sys"):
    """Gewünschte CPU-Werte -> [(Pfad, Wert)] (nur was sich ändert). want: governor, epp, boost(bool), max_mhz, rapl_watts."""
    writes = []
    if not cpu.get("present"):
        return writes
    for key, fname in (("governor", "scaling_governor"), ("epp", "energy_performance_preference")):
        v = want.get(key)
        if v and v != cpu.get(key) and v in cpu.get(key + "s", []):
            writes += [(f"{c}/{fname}", v) for c in cpu["cpus"]]
    if "max_mhz" in want and want["max_mhz"] and int(want["max_mhz"]) != cpu.get("fcur_max"):
        mhz = max(cpu["fmin"], min(cpu["fmax"], int(want["max_mhz"])))
        writes += [(f"{c}/scaling_max_freq", str(mhz * 1000)) for c in cpu["cpus"]]
    b = cpu.get("boost")
    if b is not None and "boost" in want and bool(want["boost"]) != b["on"]:
        on = bool(want["boost"])
        writes.append((b["path"], ("0" if on else "1") if b["invert"] else ("1" if on else "0")))
    if want.get("rapl_watts") and cpu.get("rapl"):
        r = cpu["rapl"][0]
        w = max(5.0, min(r["max_watts"] or 200.0, float(want["rapl_watts"])))
        if abs(w - r["watts"]) >= 0.5:
            writes.append((r["path"], str(int(w * 1e6))))
    return [(p, v) for p, v in writes if allowed(p, v, root)]


def plan_gpu(gpu, want, root="/sys"):
    """Gewünschte GPU-Werte -> [("sysfs", Pfad, Wert) | ("cmd", [Argumente])]."""
    out = []
    v = gpu["vendor"]
    if v == "amd":
        if want.get("level") and gpu.get("level") and want["level"] != gpu["level"]["value"] \
                and want["level"] in gpu["level"]["options"]:
            out.append(("sysfs", gpu["level"]["path"], want["level"]))
        cap = gpu.get("cap")
        if cap and want.get("watts") and abs(float(want["watts"]) - cap["watts"]) >= 0.5:
            w = max(cap["min"] or 1.0, min(cap["max"] or float(want["watts"]), float(want["watts"])))
            out.append(("sysfs", cap["path"], str(int(w * 1e6))))
        od = gpu.get("od")
        if od:
            lines = []                                  # der Treiber will jeden Befehl in einem eigenen Schreibvorgang
            if want.get("sclk_max") and "sclk_range" in od and int(want["sclk_max"]) != od["sclk_max"]:
                lo, hi = od["sclk_range"]
                lines.append(f"s 1 {max(lo, min(hi, int(want['sclk_max'])))}")
            if want.get("mclk_max") and "mclk_range" in od and int(want["mclk_max"]) != od["mclk_max"]:
                lo, hi = od["mclk_range"]
                lines.append(f"m 1 {max(lo, min(hi, int(want['mclk_max'])))}")
            out += [("sysfs", od["path"], ln) for ln in lines + (["c"] if lines else [])]
    elif v == "intel" and want.get("max_mhz"):
        m = gpu["max"]
        mhz = max(m["lo"], min(m["hi"], int(want["max_mhz"])))
        if mhz != m["value"]:
            out.append(("sysfs", m["path"], str(mhz)))
    elif v == "nvidia" and want.get("watts") and abs(float(want["watts"]) - gpu["limit"]) >= 1:
        w = int(max(gpu["min"], min(gpu["max"], float(want["watts"]))))
        out.append(("cmd", ["nvidia-smi", "-i", str(gpu["index"]), "-pl", str(w)]))
    return [x for x in out if x[0] == "cmd" or allowed(x[1], x[2], root)]


def to_steps(writes, root="/sys"):
    """Geplante Schreibvorgänge -> [(Beschriftung, Argumentliste)] für `sudo` (Werte laufen als Argumente, nie durch die Shell)."""
    steps = []
    for item in writes:
        if item[0] == "cmd":
            if _cmd_ok(list(item[1])):
                steps.append((" ".join(item[1]), list(item[1])))
            continue
        path, val = (item[1], item[2]) if item[0] == "sysfs" else item
        if allowed(path, val, root):
            steps.append((f"{os.path.basename(path)} = {val}", ["sh", "-c", 'printf "%s\n" "$1" > "$2"', "sh", val, path]))
    return steps


# ---------------------------------------------------------------- Beim Start anwenden

def _cmd_ok(cmd):
    """Nur `nvidia-smi -i N -pl W` darf beim Start laufen."""
    return (isinstance(cmd, list) and len(cmd) == 5 and cmd[0] == "nvidia-smi" and cmd[1] == "-i" and cmd[3] == "-pl"
            and bool(re.fullmatch(r"\d{1,2}", str(cmd[2]))) and bool(re.fullmatch(r"\d{1,4}", str(cmd[4]))))


def save_config(writes, path=CONFIG_FILE, root="/sys"):
    """Schreibt die geprüften Vorgänge für den Start-Dienst (sysfs-Werte und nvidia-smi-Leistungsgrenzen)."""
    data = [{"path": p, "value": v} for p, v in _pairs(writes) if allowed(p, v, root)]
    cmds = [list(x[1]) for x in writes if x[0] == "cmd" and _cmd_ok(list(x[1]))]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "writes": data, "cmds": cmds}, f, indent=1)


def _pairs(writes):
    for item in writes:
        if len(item) == 2 and item[0] != "cmd":
            yield item
        elif item[0] == "sysfs":
            yield item[1], item[2]


def apply_config(path=CONFIG_FILE, root="/sys", run=subprocess.run):
    """Wird vom Dienst beim Start aufgerufen: schreibt jeden gespeicherten Wert, wenn er auf der Positivliste steht."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return 0
    n = 0
    data = data if isinstance(data, dict) else {}
    for w in data.get("writes", []):
        p, v = str(w.get("path", "")), str(w.get("value", ""))
        if allowed(p, v, root) and os.path.exists(p):
            try:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(v + "\n")
                n += 1
            except OSError:
                pass
    for cmd in data.get("cmds", []):
        if _cmd_ok(cmd):
            try:
                run([str(c) for c in cmd], capture_output=True, timeout=20)
                n += 1
            except (OSError, subprocess.SubprocessError):
                pass
    return n


def defaults_want(snap):
    """Aus einem früheren read_all()-Abbild die Werte, die „Zurücksetzen“ wiederherstellt: (cpu_want, {gpu-Schlüssel: want})."""
    cpu = snap.get("cpu", {})
    cw = {"governor": cpu.get("governor"), "epp": cpu.get("epp") or None, "max_mhz": cpu.get("fmax"),
          "boost": cpu.get("boost", {}).get("on") if cpu.get("boost") else None}
    if cpu.get("rapl"):
        cw["rapl_watts"] = cpu["rapl"][0]["watts"]
    cw = {k: v for k, v in cw.items() if v is not None}
    gw = {}
    for g in snap.get("gpus", []):
        if g["vendor"] == "amd":
            want = {"level": (g.get("level") or {}).get("value"), "watts": (g.get("cap") or {}).get("watts")}
            if g.get("od"):
                want.update({"sclk_max": g["od"].get("sclk_max"), "mclk_max": g["od"].get("mclk_max")})
            gw[g["card"]] = {k: v for k, v in want.items() if v}
        elif g["vendor"] == "intel":
            gw[g["card"]] = {"max_mhz": g["max"]["hi"]}
        elif g["vendor"] == "nvidia":
            gw[f"nvidia{g['index']}"] = {"watts": g["limit"]}
    return cw, gw


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["apply"]:
        print(f"{apply_config()} Werte gesetzt")
        return 0
    print(json.dumps(read_all(), indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
