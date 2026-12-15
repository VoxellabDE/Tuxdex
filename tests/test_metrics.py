"""Tests für tuxdex_metrics.py (gefälschtes /proc und /sys) und die Plasma-Widget-Dateien."""
import importlib.util
import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def mt():
    spec = importlib.util.spec_from_file_location("tuxdex_metrics", os.path.join(ROOT, "tuxdex_metrics.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_cpu_memory_net(mt, tmp_path):
    w(tmp_path / "stat", "cpu  100 0 100 700 100 0 0 0 0 0\ncpu0 1 1 1 1 1 0 0 0\n")
    a = mt.cpu_times(str(tmp_path))
    assert a == (1000, 800)
    w(tmp_path / "stat", "cpu  200 0 200 750 150 0 0 0 0 0\n")
    b = mt.cpu_times(str(tmp_path))
    assert mt.cpu_percent(a, b) == 66.7 and mt.cpu_percent(a, a) is None
    w(tmp_path / "meminfo", "MemTotal:  16000000 kB\nMemAvailable:  4000000 kB\n")
    m = mt.memory(str(tmp_path))
    assert m["used_percent"] == 75.0 and m["total_gb"] == 15.3
    assert mt.memory(str(tmp_path / "leer"))["used_percent"] is None
    w(tmp_path / "net/dev", "Inter-|\n face |\n    lo: 500 1 0 0 0 0 0 0 500 1 0 0 0 0 0 0\n"
                           "  eth0: 1000 1 0 0 0 0 0 0 2000 1 0 0 0 0 0 0\n")
    assert mt.net_bytes(str(tmp_path)) == (1000, 2000)                  # lo zählt nicht


def test_temperatures_and_gpus(mt, tmp_path):
    s = tmp_path / "sys"
    w(s / "class/hwmon/hwmon0/name", "nvme")
    w(s / "class/hwmon/hwmon1/name", "k10temp")
    w(s / "class/hwmon/hwmon1/temp1_input", "41000")
    w(s / "class/hwmon/hwmon1/temp1_label", "Tctl")
    w(s / "class/hwmon/hwmon1/temp2_input", "99000")
    assert mt.cpu_temperature(str(s)) == 41.0
    assert mt.cpu_temperature(str(tmp_path / "nichts")) is None
    dev = s / "class/drm/card0/device"
    w(dev / "vendor", "0x1002")
    w(dev / "gpu_busy_percent", "37")
    w(dev / "mem_info_vram_used", str(2 * 1024 ** 3))
    w(dev / "mem_info_vram_total", str(8 * 1024 ** 3))
    w(dev / "hwmon/hwmon3/temp1_input", "55000")
    g = mt.amd_gpu(str(s))
    assert g["percent"] == 37 and g["temp"] == 55.0 and g["vram_used_gb"] == 2.0 and g["vram_total_gb"] == 8.0
    n = mt.parse_nvidia_smi("NVIDIA GeForce RTX 4060, 12, 48, 1024, 8188\n")
    assert n["percent"] == 12 and n["temp"] == 48 and n["vram_total_gb"] == 8.0
    assert mt.parse_nvidia_smi("kaputt") is None and mt.parse_nvidia_smi("") is None
    assert mt.nvidia_gpu(have=lambda n: None) is None


def test_collect_is_json_and_handles_missing_hardware(mt, tmp_path):
    w(tmp_path / "stat", "cpu  1 0 1 8 0 0 0 0\n")
    w(tmp_path / "meminfo", "MemTotal: 1000 kB\nMemAvailable: 500 kB\n")
    out = mt.collect(0.0, str(tmp_path), str(tmp_path / "sys"), sleep=lambda s: None, nvidia=lambda: None)
    assert out["gpu"] is None and out["cpu"]["temp"] is None and out["memory"]["used_percent"] == 50.0
    json.dumps(out)                                                     # muss serialisierbar sein


@pytest.mark.parametrize("prefix,plugin_id", [("widget", "de.voxellab.tuxdex.monitor"),
                                               ("updates", "de.voxellab.tuxdex.updates")])
def test_widget_files_are_valid_and_packaged(prefix, plugin_id):
    meta = json.load(open(os.path.join(ROOT, f"tuxdex-{prefix}-metadata.json")))
    assert meta["KPlugin"]["Id"] == plugin_id and meta["KPackageStructure"] == "Plasma/Applet"
    import xml.dom.minidom
    dom = xml.dom.minidom.parse(os.path.join(ROOT, f"tuxdex-{prefix}-main.xml"))
    entries = {e.getAttribute("name") for e in dom.getElementsByTagName("entry")}
    qml = open(os.path.join(ROOT, f"tuxdex-{prefix}-main.qml"), encoding="utf-8").read()
    cfg = open(os.path.join(ROOT, f"tuxdex-{prefix}-configGeneral.qml"), encoding="utf-8").read()
    for name in entries:                                                # jede Einstellung wird gelesen und angeboten
        assert name in qml or name == "interval", name
        assert f"cfg_{name}" in cfg, name
    pkgbuild = open(os.path.join(ROOT, "PKGBUILD"), encoding="utf-8").read()
    for f in (f"tuxdex-{prefix}-metadata.json", f"tuxdex-{prefix}-main.xml", f"tuxdex-{prefix}-config.qml",
              f"tuxdex-{prefix}-configGeneral.qml", f"tuxdex-{prefix}-main.qml"):
        assert f"        {f}\n" in pkgbuild and f in pkgbuild.split("package()")[1]
