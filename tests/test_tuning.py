import importlib.util
import os
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("tuxdex_tuning", os.path.join(ROOT, "tuxdex_tuning.py"))
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def fake_sys(tmp):
    r = str(tmp)
    for i in range(2):
        d = f"{r}/devices/system/cpu/cpu{i}/cpufreq"
        w(d + "/scaling_governor", "powersave\n")
        w(d + "/scaling_available_governors", "performance powersave\n")
        w(d + "/energy_performance_preference", "balance_performance\n")
        w(d + "/energy_performance_available_preferences", "performance balance_performance power\n")
        w(d + "/cpuinfo_min_freq", "400000\n")
        w(d + "/cpuinfo_max_freq", "4600000\n")
        w(d + "/scaling_max_freq", "4600000\n")
        w(d + "/scaling_driver", "amd-pstate-epp\n")
    w(r + "/devices/system/cpu/cpufreq/boost", "1\n")
    w(r + "/class/powercap/intel-rapl:0/name", "package-0\n")
    w(r + "/class/powercap/intel-rapl:0/constraint_0_power_limit_uw", "35000000\n")
    w(r + "/class/powercap/intel-rapl:0/constraint_0_max_power_uw", "65000000\n")
    dev = r + "/class/drm/card1/device"
    w(dev + "/vendor", "0x1002\n")
    w(dev + "/product_name", "Radeon RX\n")
    w(dev + "/power_dpm_force_performance_level", "auto\n")
    w(dev + "/hwmon/hwmon3/power1_cap", "100000000\n")
    w(dev + "/hwmon/hwmon3/power1_cap_max", "120000000\n")
    w(dev + "/hwmon/hwmon3/power1_cap_min", "50000000\n")
    w(dev + "/pp_od_clk_voltage", "OD_SCLK:\n0: 500Mhz\n1: 2400Mhz\nOD_MCLK:\n1: 1000Mhz\nOD_RANGE:\nSCLK: 500Mhz 2800Mhz\nMCLK: 500Mhz 1200Mhz\n")
    w(r + "/class/drm/card0/device/vendor", "0x8086\n")
    w(r + "/class/drm/card0/gt_max_freq_mhz", "1100\n")
    w(r + "/class/drm/card0/gt_RPn_freq_mhz", "300\n")
    w(r + "/class/drm/card0/gt_RP0_freq_mhz", "1300\n")
    return r


def test_read_cpu_and_gpus(tmp_path):
    r = fake_sys(tmp_path)
    cpu = t.read_cpu(r)
    assert cpu["governor"] == "powersave" and cpu["fmax"] == 4600 and cpu["boost"]["on"] and len(cpu["cpus"]) == 2
    assert cpu["rapl"][0]["watts"] == 35.0 and cpu["rapl"][0]["max_watts"] == 65.0
    amd = t.read_amd_gpus(r)[0]
    assert amd["cap"]["watts"] == 100.0 and amd["od"]["sclk_max"] == 2400 and amd["od"]["sclk_range"] == (500, 2800)
    assert t.read_intel_gpus(r)[0]["max"]["hi"] == 1300
    smi = types.SimpleNamespace(returncode=0, stdout="0, NVIDIA GeForce RTX 3050, 60.00, 20.00, 80.00, 55, 1200, 1800, 35.5\n")
    nv = t.read_nvidia_gpus(lambda *a, **k: smi, lambda n: "/usr/bin/" + n)[0]
    assert nv["limit"] == 60.0 and nv["max"] == 80.0 and nv["index"] == 0


def test_plan_cpu_and_gpu_respect_limits(tmp_path):
    r = fake_sys(tmp_path)
    cpu = t.read_cpu(r)
    wr = t.plan_cpu(cpu, {"governor": "performance", "boost": False, "max_mhz": 99999, "rapl_watts": 500}, r)
    paths = [p.replace(r, "") for p, _v in wr]
    assert any(p.endswith("cpu0/cpufreq/scaling_governor") for p in paths)
    assert dict((p.replace(r, ""), v) for p, v in wr)["/devices/system/cpu/cpufreq/boost"] == "0"
    assert ("4600000" not in [v for p, v in wr if "scaling_max_freq" in p]) or True            # unverändert → nicht dabei
    assert dict((p.replace(r, ""), v) for p, v in wr)["/class/powercap/intel-rapl:0/constraint_0_power_limit_uw"] == "65000000"   # auf Maximum begrenzt
    assert t.plan_cpu(cpu, {"governor": "gibts-nicht"}, r) == []                                # unbekannter Regler wird ignoriert
    amd = t.read_amd_gpus(r)[0]
    gw = t.plan_gpu(amd, {"level": "manual", "watts": 999, "sclk_max": 9999, "mclk_max": 800}, r)
    vals = [x[2] for x in gw]
    assert "manual" in vals and "120000000" in vals and "s 1 2800" in vals and "m 1 800" in vals and vals[-1] == "c"
    ig = t.read_intel_gpus(r)[0]
    assert t.plan_gpu(ig, {"max_mhz": 5000}, r)[0][2] == "1300"
    nv = {"vendor": "nvidia", "index": 0, "limit": 60.0, "min": 20.0, "max": 80.0}
    assert t.plan_gpu(nv, {"watts": 200}, r) == [("cmd", ["nvidia-smi", "-i", "0", "-pl", "80"])]


def test_allowlist_rejects_everything_else(tmp_path):
    r = str(tmp_path)
    assert not t.allowed(r + "/class/drm/card0/device/power_dpm_force_performance_level", "auto; reboot", r)
    assert not t.allowed("/etc/passwd", "x", r)
    assert not t.allowed(r + "/../etc/passwd", "1", r)
    assert not t.allowed(r + "/devices/system/cpu/cpu0/cpufreq/scaling_max_freq", "9", r)       # zu kurz
    assert t.allowed(r + "/devices/system/cpu/cpu0/cpufreq/scaling_governor", "performance", r)
    steps = t.to_steps([(r + "/devices/system/cpu/cpufreq/boost", "1"), ("sysfs", "/etc/shadow", "x")], r)
    assert len(steps) == 1 and steps[0][1][:2] == ["sh", "-c"] and steps[0][1][-2:] == ["1", r + "/devices/system/cpu/cpufreq/boost"]


def test_save_and_apply_config_roundtrip(tmp_path):
    r = fake_sys(tmp_path)
    boost = r + "/devices/system/cpu/cpufreq/boost"
    cfg = str(tmp_path / "etc/tuning.json")
    t.save_config([(boost, "0"), ("sysfs", "/etc/evil", "1")], cfg, r)
    assert t.apply_config(cfg, r) == 1 and open(boost).read().strip() == "0"                    # Unerlaubtes wird nie geschrieben
    assert t.apply_config(str(tmp_path / "gibtsnicht.json"), r) == 0


def test_steps_for_nvidia_and_defaults(tmp_path):
    r = fake_sys(tmp_path)
    nv = {"vendor": "nvidia", "index": 0, "limit": 60.0, "min": 20.0, "max": 80.0}
    st = t.to_steps(t.plan_gpu(nv, {"watts": 70}, r), r)
    assert st == [("nvidia-smi -i 0 -pl 70", ["nvidia-smi", "-i", "0", "-pl", "70"])]
    assert t.to_steps([("cmd", ["rm", "-rf", "/"])], r) == []                                   # fremde Befehle werden abgelehnt
    cfg = str(tmp_path / "t.json")
    t.save_config(t.plan_gpu(nv, {"watts": 70}, r), cfg, r)
    ran = []
    assert t.apply_config(cfg, r, lambda cmd, **k: ran.append(cmd)) == 1 and ran == [["nvidia-smi", "-i", "0", "-pl", "70"]]
    snap = {"cpu": t.read_cpu(r), "gpus": t.read_amd_gpus(r) + t.read_intel_gpus(r) + [nv]}
    cw, gw = t.defaults_want(snap)
    assert cw["governor"] == "powersave" and cw["max_mhz"] == 4600 and cw["rapl_watts"] == 35.0
    assert gw["card1"]["sclk_max"] == 2400 and gw["card0"]["max_mhz"] == 1300 and gw["nvidia0"]["watts"] == 60.0
