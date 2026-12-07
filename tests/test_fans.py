# SPDX-License-Identifier: GPL-3.0-or-later
"""Lüftersteuerung: Erkennung, Kurven, Konfigurationsprüfung und der Dienst – an einem nachgebauten hwmon-Ordner,
nie an echter Hardware."""
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def fans():
    spec = importlib.util.spec_from_file_location("tuxdex_fans", os.path.join(ROOT, "tuxdex_fans.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(str(text))


@pytest.fixture
def hw(tmp_path):
    """Zwei Chips: ein regelbarer Lüfter-Chip „nct6798“ (hwmon7) und ein Prozessor-Fühler „k10temp“ (hwmon2),
    dazu ein Chip „thinkpad“ nur mit Drehzahl."""
    r = tmp_path / "hwmon"
    put(r / "hwmon7/name", "nct6798")
    put(r / "hwmon7/fan1_input", 1200)
    put(r / "hwmon7/fan1_label", "CPU Fan")
    put(r / "hwmon7/pwm1", 100)
    put(r / "hwmon7/pwm1_enable", 5)            # 5 = „Smart Fan“ der Firmware, soll am Ende wieder dastehen
    put(r / "hwmon7/fan2_input", 800)
    put(r / "hwmon7/pwm2", 80)
    put(r / "hwmon7/pwm2_enable", 2)
    put(r / "hwmon2/name", "k10temp")
    put(r / "hwmon2/temp1_input", 55000)
    put(r / "hwmon2/temp1_label", "Tctl")
    put(r / "hwmon10/name", "thinkpad")
    put(r / "hwmon10/fan1_input", 3000)
    return r


def test_chips_are_numbered_by_name(fans, tmp_path):
    r = tmp_path / "h"
    for d in ("hwmon0", "hwmon1", "hwmon9", "hwmon10"):
        put(r / d / "name", "nvme" if d != "hwmon9" else "amdgpu")
    got = [(os.path.basename(p), n, i) for p, n, i in fans.chips(str(r))]
    assert got == [("hwmon0", "nvme", 0), ("hwmon1", "nvme", 1), ("hwmon9", "amdgpu", 0), ("hwmon10", "nvme", 2)]


def test_discover_fans_and_temps(fans, hw):
    found = {f["id"]: f for f in fans.discover_fans(str(hw))}
    assert set(found) == {"nct6798:0:pwm1", "nct6798:0:pwm2", "thinkpad:0:pwm1"}
    f = found["nct6798:0:pwm1"]
    assert (f["rpm"], f["pct"], f["enable"], f["label"], f["controllable"]) == (1200, 39, 5, "CPU Fan", True)
    t = found["thinkpad:0:pwm1"]
    assert t["rpm"] == 3000 and not t["controllable"] and "nur die Drehzahl" in t["reason"]
    temps = fans.discover_temps(str(hw))
    assert temps == [{"id": "k10temp:0:temp1_input", "chip": "k10temp", "label": "Tctl", "celsius": 55.0}]
    assert fans.temp_title(temps[0]) == "k10temp · Tctl"


def test_resolve_is_strict(fans, hw):
    ok = fans.resolve("nct6798:0:pwm1", "pwm", str(hw))
    assert ok and ok.endswith("hwmon7/pwm1")
    for bad in ("nct6798:0:../../etc/passwd", "nct6798:0:pwm1_enable", "nct6798:x:pwm1", "../x:0:pwm1",
                "nct6798:0:pwm9", "nct6798:3:pwm1", "a:b", ""):
        assert fans.resolve(bad, "pwm", str(hw)) is None, bad
    assert fans.resolve("k10temp:0:temp1_input", "temp", str(hw))
    assert fans.resolve("k10temp:0:temp1_input", "pwm", str(hw)) is None       # Fühler ist kein Lüfter


@pytest.mark.parametrize("temp,want", [(10, 20), (30, 20), (40, 35), (50, 50), (65, 75), (80, 100), (120, 100)])
def test_curve_pct(fans, temp, want):
    assert fans.curve_pct([[30, 20], [50, 50], [80, 100]], temp) == pytest.approx(want)
    assert fans.curve_pct([[80, 100], [30, 20], [50, 50]], temp) == pytest.approx(want)       # Reihenfolge egal
    assert fans.curve_pct([], 50) == 100                                                       # keine Kurve → sicher


def good_entry(**kw):
    e = {"fan": "nct6798:0:pwm1", "mode": "curve", "sensor": "k10temp:0:temp1_input",
         "curve": [[30, 20], [60, 60], [80, 100]]}
    e.update(kw)
    return e


def test_validate_config(fans):
    out = fans.validate_config({"interval": 99, "emergency_c": 200, "fans": [good_entry(min_pct=250)]})
    assert out["interval"] == 30.0 and out["emergency_c"] == 110 and out["fans"][0]["min_pct"] == 100
    assert fans.validate_config({}) == {"version": 1, "interval": 2.0, "emergency_c": 90, "fans": []}
    bad = [
        {"fans": [good_entry(fan="/etc/passwd")]},
        {"fans": [good_entry(fan="nct6798:0:pwm1_enable")]},
        {"fans": [good_entry(sensor="../../x:0:temp1_input")]},
        {"fans": [good_entry(), good_entry()]},                                  # derselbe Lüfter zweimal
        {"fans": [good_entry(mode="turbo")]},
        {"fans": [good_entry(curve=[[30, 20]])]},                                # zu wenige Punkte
        {"fans": [good_entry(curve=[[30, 20], [60, 150]])]},                     # über 100 %
        {"fans": [good_entry(curve=[[30, 20], [999, 50]])]},                     # unmögliche Temperatur
        {"fans": ["kaputt"]}, [], "text",
    ]
    for cfg in bad:
        with pytest.raises(ValueError):
            fans.validate_config(cfg)
    m = fans.validate_config({"fans": [{"fan": "nct6798:0:pwm1", "mode": "manual", "pct": 55}]})
    assert m["fans"][0]["pct"] == 55 and "sensor" not in m["fans"][0]


def test_target_pct_safety(fans):
    e = fans.validate_config({"fans": [good_entry()]})["fans"][0]
    t = lambda temp, prev=None, em=90: fans.target_pct(e, {"k10temp:0:temp1_input": temp}, em, prev)
    assert t(30) == 20 and t(60) == 60
    assert t(None) == 100                       # Fühler ausgefallen → volle Kraft
    assert t(91) == 100 and t(95, 20) == 100    # Notfalltemperatur gilt sofort, auch ohne Anlauf
    assert t(80, 40) == 100                     # hochfahren: sofort
    assert t(30, 60) == 56                      # herunterfahren: höchstens 4 Punkte pro Durchlauf
    man = fans.validate_config({"fans": [{"fan": "nct6798:0:pwm1", "mode": "manual", "pct": 30, "min_pct": 40}]})["fans"][0]
    assert fans.target_pct(man, {}, 90) == 40   # Mindestdrehzahl gilt auch für „fest“


def make_daemon(fans, hw, tmp_path, cfg):
    path = tmp_path / "fans.json"
    path.write_text(json.dumps(cfg))
    logs = []
    return fans.FanDaemon(str(hw), str(path), logs.append), path, logs


def test_daemon_takes_over_and_restores(fans, hw, tmp_path):
    d, cfg_path, logs = make_daemon(fans, hw, tmp_path, {"fans": [good_entry()]})
    d.tick()
    assert (hw / "hwmon7/pwm1_enable").read_text() == "1"                    # manuell übernommen
    assert int((hw / "hwmon7/pwm1").read_text()) == round(55 * 0 + (20 + (60 - 20) * (55 - 30) / (60 - 30)) * 255 / 100)
    assert (hw / "hwmon7/pwm2_enable").read_text() == "2"                    # nicht konfigurierter Lüfter bleibt unberührt
    (hw / "hwmon2/temp1_input").write_text("85000")
    d.tick()
    assert int((hw / "hwmon7/pwm1").read_text()) == round(100 * 255 / 100)   # heiß → 100 %
    d._release()
    assert (hw / "hwmon7/pwm1_enable").read_text() == "5"                    # ursprünglicher Firmware-Modus zurück


def test_daemon_config_changes_and_removal(fans, hw, tmp_path):
    d, cfg_path, logs = make_daemon(fans, hw, tmp_path, {"fans": [
        {"fan": "nct6798:0:pwm1", "mode": "manual", "pct": 50}, {"fan": "nct6798:0:pwm2", "mode": "manual", "pct": 70}]})
    d.tick()
    assert (hw / "hwmon7/pwm2_enable").read_text() == "1"
    cfg_path.write_text(json.dumps({"fans": [{"fan": "nct6798:0:pwm1", "mode": "manual", "pct": 50}]}))
    os.utime(cfg_path, (time.time() + 5, time.time() + 5))                   # Änderung sicher bemerkbar machen
    d.tick()
    assert (hw / "hwmon7/pwm2_enable").read_text() == "2"                    # aus der Konfiguration → zurück an die Firmware
    assert (hw / "hwmon7/pwm1_enable").read_text() == "1"
    cfg_path.write_text(json.dumps({"fans": [{"fan": "nct6798:0:pwm1", "mode": "auto"}]}))
    os.utime(cfg_path, (time.time() + 10, time.time() + 10))
    d.tick()
    assert (hw / "hwmon7/pwm1_enable").read_text() == "5"                    # „automatisch“ gibt den Lüfter zurück


def test_daemon_ignores_broken_config(fans, hw, tmp_path):
    d, cfg_path, logs = make_daemon(fans, hw, tmp_path, {"fans": [good_entry(fan="/etc/passwd")]})
    d.tick()
    assert (hw / "hwmon7/pwm1_enable").read_text() == "5"                    # nichts angefasst
    assert any("fehlerhaft" in m for m in logs)


def test_daemon_ramps_down_slowly(fans, hw, tmp_path):
    d, _p, _l = make_daemon(fans, hw, tmp_path, {"fans": [good_entry()]})
    (hw / "hwmon2/temp1_input").write_text("80000")
    d.tick()
    first = int((hw / "hwmon7/pwm1").read_text())
    (hw / "hwmon2/temp1_input").write_text("30000")
    d.tick()
    second = int((hw / "hwmon7/pwm1").read_text())
    assert first == 255 and second == round(96 * 255 / 100)                  # 100 % → 96 %, nicht sofort 20 %


def test_daemon_process_restores_on_sigterm(fans, hw, tmp_path):
    cfg = tmp_path / "fans.json"
    cfg.write_text(json.dumps({"interval": 0.5, "fans": [{"fan": "nct6798:0:pwm1", "mode": "manual", "pct": 100}]}))
    env = dict(os.environ, TUXDEX_HWMON_ROOT=str(hw), TUXDEX_FAN_CONFIG=str(cfg))
    proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "tuxdex_fans.py"), "daemon"], env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        end = time.time() + 10
        while time.time() < end and (hw / "hwmon7/pwm1_enable").read_text() != "1":
            time.sleep(0.1)
        assert (hw / "hwmon7/pwm1_enable").read_text() == "1" and (hw / "hwmon7/pwm1").read_text() == "255"
    finally:
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=10)
    assert proc.returncode == 0
    assert (hw / "hwmon7/pwm1_enable").read_text() == "5", out                # Firmware-Modus ist zurück
    assert "zurück an die Firmware" in out


# ---- Energie-/Lüfterprofil (Notebooks ohne PWM-Zugriff) ---------------------------------

@pytest.fixture
def profile(tmp_path):
    f = tmp_path / "platform_profile"
    f.write_text("balanced\n")
    (tmp_path / "platform_profile_choices").write_text("quiet balanced performance\n")
    return f


def test_discover_profile_and_diagnose(fans, hw, profile, monkeypatch):
    assert fans.discover_profile(str(profile)) == {"current": "balanced", "choices": ["quiet", "balanced", "performance"]}
    assert fans.discover_profile(str(profile) + "_gibtsnicht") is None
    monkeypatch.setattr(fans, "PROFILE_PATH", str(profile))
    rows = dict(fans.diagnose(str(hw)))
    assert "balanced (Auswahl: quiet, balanced, performance)" == rows["Energieprofil (platform_profile)"]
    assert rows["Firmware-Lüfterkurve (asus_custom_fan_curve)"] == "nicht vorhanden"
    assert "nct6798" in rows["Lüfter-Chips"] and "thinkpad" in rows["Lüfter-Chips"]


def test_validate_config_profile(fans):
    assert fans.validate_config({"profile": "quiet"})["profile"] == "quiet"
    assert "profile" not in fans.validate_config({})
    for bad in ("../x", "Quiet", "", "a b", 5, "quiet; rm -rf /"):
        with pytest.raises(ValueError):
            fans.validate_config({"profile": bad})


def test_daemon_sets_profile_only_when_offered(fans, hw, tmp_path, profile):
    cfg = tmp_path / "fans.json"
    logs = []
    d = fans.FanDaemon(str(hw), str(cfg), logs.append, str(profile))
    cfg.write_text(json.dumps({"profile": "quiet"}))
    d.tick()
    assert profile.read_text() == "quiet"
    profile.write_text("balanced")                                   # jemand ändert es von Hand: Dienst kämpft nicht dagegen
    d.tick()
    assert profile.read_text() == "balanced"
    cfg.write_text(json.dumps({"profile": "performance"}))
    os.utime(cfg, (time.time() + 5, time.time() + 5))
    d.tick()
    assert profile.read_text() == "performance"                      # neue Konfiguration → neu gesetzt
    cfg.write_text(json.dumps({"profile": "turbo"}))                 # vom Gerät nicht angeboten → nichts schreiben
    os.utime(cfg, (time.time() + 10, time.time() + 10))
    d.tick()
    assert profile.read_text() == "performance" and any("nicht angeboten" in m for m in logs)
