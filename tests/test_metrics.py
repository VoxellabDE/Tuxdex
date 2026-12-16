"""Tests für tuxdex_metrics.py (gefälschtes /proc und /sys) und die Plasma-Widget-Dateien."""
import importlib.util
import json
import os
import re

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
                                               ("updates", "de.voxellab.tuxdex.updates"),
                                               ("ping", "de.voxellab.tuxdex.ping"),
                                               ("fps", "de.voxellab.tuxdex.fps")])
def test_widget_files_are_valid_and_packaged(prefix, plugin_id):
    meta = json.load(open(os.path.join(ROOT, f"tuxdex-{prefix}-metadata.json")))
    assert meta["KPlugin"]["Id"] == plugin_id and meta["KPackageStructure"] == "Plasma/Applet"
    app_ver = re.search(r'^APP_VERSION = "([\d.]+)"', open(os.path.join(ROOT, "tuxdex.py"), encoding="utf-8").read(), re.M).group(1)
    assert meta["KPlugin"]["Version"] == app_ver                         # das Widget zeigt diese Version an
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


def test_ping_parse_and_validation(mt):
    out = ("3 packets transmitted, 3 received, 0% packet loss, time 402ms\n"
           "rtt min/avg/max/mdev = 11.1/12.2/14.0/1.1 ms\n")
    assert mt.parse_ping(out) == {"avg": 12.2, "min": 11.1, "max": 14.0, "jitter": 1.1, "loss": 0.0}

    class P:
        def __init__(self, text):
            self.stdout = text
    assert mt.ping_host("example.org", lambda *a, **k: P(out), have=lambda n: "x")["avg"] == 12.2
    lost = mt.ping_host("example.org", lambda *a, **k: P("3 packets transmitted, 0 received, 100% packet loss\n"),
                        have=lambda n: "x")
    assert lost["avg"] is None and lost["loss"] == 100.0 and lost["error"] == "Keine Antwort"
    for bad in ("a;rm -rf /", "$(id)", "", "-c1", "a b"):                    # nie an die Shell/ping weitergeben
        called = []
        assert mt.ping_host(bad, lambda *a, **k: called.append(a), have=lambda n: "x")["error"] == "Ungültiger Host"
        assert not called
    assert "iputils" in mt.ping_host("1.1.1.1", have=lambda n: None)["error"]


def test_fps_from_mangohud_log(mt, tmp_path):
    csv = ("os,cpu,gpu,ram,kernel,driver,cpuscheduler\nArch,AMD,AMD,16000000,7.3,mesa,performance\n"
           "fps,frametime,cpu_load,gpu_load,cpu_temp,gpu_temp,gpu_core_clock,gpu_mem_clock,gpu_vram_used,gpu_power,ram,swap,process_rss,elapsed\n"
           "59.9,16.7,20,70,50,60,1500,900,2.1,80,8.1,0,2.0,1000\n"
           "143.2,6.98,21,71,50,60,1500,900,2.1,80,8.1,0,2.0,2000\n")
    assert mt.parse_mangohud_csv(csv) == {"fps": 143, "frametime": 6.98}
    assert mt.parse_mangohud_csv("quatsch") is None
    d = tmp_path / "mh"
    d.mkdir()
    assert "Kein MangoHud-Log" in mt.read_fps((str(d),))["error"]
    f = d / "game_2026.csv"
    f.write_text(csv)
    (d / "game_2026_summary.csv").write_text("x")
    now = os.path.getmtime(f)
    assert mt.read_fps((str(d),), now=lambda: now + 1)["fps"] == 143
    assert mt.read_fps((str(d),), now=lambda: now + 60)["error"] == "Kein Spiel aktiv"


def test_setup_mangohud_is_idempotent_and_keeps_other_settings(mt, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    conf = tmp_path / ".config/MangoHud/MangoHud.conf"
    assert mt.setup_mangohud()["ok"]
    text = conf.read_text()
    assert "autostart_log=1" in text and f"output_folder={tmp_path}/.cache/tuxdex/mangohud" in text
    assert (tmp_path / ".cache/tuxdex/mangohud").is_dir()
    conf.write_text("fps\ngpu_stats\nautostart_log=5\n# output_folder=/alt\n")
    assert mt.setup_mangohud()["ok"] and mt.setup_mangohud()["ok"]
    lines = conf.read_text().splitlines()
    assert lines.count("autostart_log=1") == 1 and "fps" in lines and "gpu_stats" in lines
    assert "# output_folder=/alt" in lines and sum(l.startswith("output_folder=") for l in lines) == 1
    assert (tmp_path / ".config/MangoHud/MangoHud.conf.tuxdex.bak").read_text().startswith("fps")


def test_power_in_metrics(mt, tmp_path):
    s = tmp_path / "sys"
    w(s / "class/powercap/intel-rapl:0/energy_uj", "1000000")
    w(s / "class/powercap/intel-rapl:0/max_energy_range_uj", "262143328850")
    w(s / "class/powercap/intel-rapl:0:0/energy_uj", "5")               # Unterzone zählt nicht
    assert mt.rapl_uj(str(s)) == (1000000, 262143328850)
    assert mt.rapl_uj(str(tmp_path / "nichts")) is None
    w(s / "class/power_supply/BAT0/power_now", "-15000000")
    w(s / "class/power_supply/BAT0/status", "Discharging")
    assert mt.battery_watts(str(s)) == (15.0, "Discharging")
    assert mt.estimate_power(10, 30, 15, "Discharging", True)["total"] == 15
    assert mt.estimate_power(10, 30, None, "", False) == {"total": 75.0, "source": "estimate"}
    assert mt.parse_nvidia_smi("NVIDIA X, 5, 40, 100, 8000, 23.5\n")["power"] == 23.5
    dev = s / "class/drm/card0/device"
    w(dev / "vendor", "0x1002")
    w(dev / "gpu_busy_percent", "10")
    w(dev / "hwmon/hwmon1/power1_average", "42000000")
    assert mt.amd_gpu(str(s))["power"] == 42.0


def test_metrics_power_matches_tuxdex(mt, tx):
    for args in ((10.0, 30.0, 45.0, "Discharging", True), (10.0, 30.0, 20.0, "Charging", True),
                 (10.0, None, None, "", False), (None, None, None, "", False)):
        want = tx.estimate_power(*args)["total"]
        assert mt.estimate_power(*args)["total"] == (None if want is None else round(want, 1))


def test_check_updates_sorted_by_importance(mt):
    import types
    out = "zzz 1.0-1 -> 1.1-1\nlinux 6.1-1 -> 6.2-1\nfoo 1.2-1 -> 2.0-1\naaa 1-1 -> 1-2\n"
    run = lambda *a, **k: types.SimpleNamespace(returncode=2, stdout=out, stderr="")      # noqa: E731
    r = mt.check_updates(run=run, have=lambda n: "/usr/bin/" + n)
    kinds = [i["kind"] for i in r["items"]]
    assert kinds == sorted(kinds, key=lambda k: {"major": 0, "system": 1}.get(k, 2))
    assert r["items"][0]["name"] == "foo" and r["items"][1]["name"] == "linux"


def test_tuxdex_language_from_settings(mt, tmp_path):
    f = tmp_path / "settings.json"
    assert mt.tuxdex_language(str(f)) == ""                      # keine Datei
    f.write_text('{"lang": "de"}')
    assert mt.tuxdex_language(str(f)) == "de"
    f.write_text('{"lang": "xx"}')
    assert mt.tuxdex_language(str(f)) == ""
    f.write_text("kaputt")
    assert mt.tuxdex_language(str(f)) == ""


def test_check_updates_counts_aur_and_flatpak(mt):
    import types

    def run(cmd, **kw):
        if cmd[0] == "checkupdates":
            return types.SimpleNamespace(returncode=2, stdout="linux 6.1-1 -> 6.2-1\n", stderr="")
        if cmd[0] == "paru":
            return types.SimpleNamespace(returncode=0, stdout="yay 13.0-1 -> 13.1-1\nparu 2.1-2 -> 2.2-1\n", stderr="")
        return types.SimpleNamespace(returncode=0, stdout="com.brave.Browser\t1.101\norg.x.Y\t\n", stderr="")
    r = mt.check_updates(run=run, have=lambda n: "/usr/bin/" + n if n != "yay" else None)
    assert (r["count"], r["pacman"], r["aur"], r["flatpak"]) == (5, 1, 2, 2)
    assert {i["source"] for i in r["items"]} == {"pacman", "aur", "flatpak"}
    assert r["items"][0]["name"] == "linux"                      # wichtigste zuerst
    # ohne Helfer/flatpak bleibt es beim Pacman-Wert
    r = mt.check_updates(run=run, have=lambda n: "/usr/bin/checkupdates" if n == "checkupdates" else None)
    assert r["count"] == 1 and r["aur"] == 0 and r["flatpak"] == 0


def test_check_updates_respects_selected_sources(mt):
    import types
    calls = []

    def run(cmd, **kw):
        calls.append(cmd[0])
        if cmd[0] == "checkupdates":
            return types.SimpleNamespace(returncode=2, stdout="linux 6.1-1 -> 6.2-1\n", stderr="")
        if cmd[0] in ("paru", "yay"):
            return types.SimpleNamespace(returncode=0, stdout="yay 13.0-1 -> 13.1-1\n", stderr="")
        return types.SimpleNamespace(returncode=0, stdout="org.x.Y\t1\n", stderr="")
    have = lambda n: "/usr/bin/" + n                              # noqa: E731
    st = {"update_sources": {"pacman": True, "aur": False, "flatpak": True}}
    r = mt.check_updates(run=run, have=have, settings=st)
    assert (r["pacman"], r["aur"], r["flatpak"], r["count"]) == (1, 0, 1, 2)
    assert "paru" not in calls and "yay" not in calls              # abgewählte Quelle wird gar nicht abgefragt
    calls.clear()
    r = mt.check_updates(run=run, have=have, settings={"update_sources": {"pacman": False, "aur": False, "flatpak": True}})
    assert r["count"] == 1 and "checkupdates" not in calls
    assert mt.update_sources({}) == {"pacman": True, "aur": True, "flatpak": True}


def test_sources_stamp_cli(mt, monkeypatch, capsys):
    monkeypatch.setattr(mt, "tuxdex_settings",
                        lambda path="": {"update_sources": {"pacman": True, "aur": False, "flatpak": True}, "aur_helper": "yay"})
    assert mt.main(["sources"]) == 0
    assert capsys.readouterr().out.strip() == "101:yay"          # ändert sich, sobald in Tuxdex eine Quelle umgestellt wird
