"""Tests für tuxdex_autoupdate.py (Läufe mit gefälschten Befehlen) und die Anbindung in tuxdex.py."""
import importlib.util
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def au():
    spec = importlib.util.spec_from_file_location("tuxdex_autoupdate", os.path.join(ROOT, "tuxdex_autoupdate.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Fake:
    """Gefälschter Befehlsläufer: antwortet nach Befehlsanfang und merkt sich alle Aufrufe."""

    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def __call__(self, cmd, timeout=0):
        self.calls.append(cmd)
        for prefix, ans in self.answers.items():
            if " ".join(cmd).startswith(prefix):
                return ans
        return 0, ""


def cfg(au, **kw):
    return au.validate_config({"pacman": True, **kw})


def test_validate_config_and_calendar(au):
    assert au.validate_config(None) == au.DEFAULTS
    c = au.validate_config({"pacman": "ja", "hour": 99, "minute": True, "frequency": "x", "weekday": "Sun; rm",
                            "aur_helper": "evil", "only_ac": False, "hold_major": False, "extra": 1})
    assert c["pacman"] is False and c["hour"] == 4 and c["minute"] == 0 and c["frequency"] == "daily"
    assert c["weekday"] == "Sun" and c["aur_helper"] == "" and c["only_ac"] is False and "extra" not in c
    assert au.calendar_spec({"hour": 3, "minute": 5}) == "*-*-* 03:05:00"
    assert au.calendar_spec({"frequency": "weekly", "weekday": "Wed", "hour": 22, "minute": 30}) == "Wed *-*-* 22:30:00"
    assert au.timer_dropin({}).splitlines()[:2] == ["[Timer]", "OnCalendar="]


def test_classification_matches_tuxdex(au, tx):
    for n in ("CRITICAL_PKGS", "RAPID_RELEASE", "MINOR_IS_MAJOR"):
        assert getattr(au, n) == getattr(tx, n)
    assert au.KERNEL_RE.pattern == tx.KERNEL_RE.pattern
    samples = [("linux", "6.1-1", "6.2-1"), ("python", "3.12.1-1", "3.13.0-1"), ("firefox", "130-1", "131-1"),
               ("foo", "1:1.0-1", "2:1.0-1"), ("foo", "1.2-1", "2.0-1"), ("bar", "1.2-1", "1.3-1"),
               ("linux-cachyos", "6.1-1", "6.1-2"), ("linux-headers", "6.1-1", "6.1-2"), ("mesa", "1-1", "1-2")]
    for s in samples:
        assert au.classify_update(*s) == tx.classify_update(*s), s


def test_parse_update_list(au):
    assert au.parse_update_list("foo 1.0-1 -> 1.1-1\nbar 2:1-1 -> 2:2-1\nquatsch\n") == [
        ("foo", "1.0-1", "1.1-1"), ("bar", "2:1-1", "2:2-1")]


def test_system_run_updates_when_nothing_is_held(au, tmp_path):
    run = Fake({"checkupdates": (0, "foo 1.0-1 -> 1.0-2\nbar 2.1-1 -> 2.2-1\n")})
    res = au.run_system(cfg(au), run, ac=True, lock=str(tmp_path / "x"), have=lambda n: "/bin/" + n)
    assert res["pacman"]["state"] == "ok" and res["pacman"]["count"] == 2
    assert ["pacman", "-Syu", "--noconfirm"] in run.calls


def test_system_run_holds_everything_on_kernel_or_major(au, tmp_path):
    for out, who in (("linux 6.1-1 -> 6.1-2\nfoo 1-1 -> 1-2\n", "linux"), ("foo 1.0-1 -> 2.0-1\n", "foo")):
        run = Fake({"checkupdates": (0, out)})
        res = au.run_system(cfg(au), run, ac=True, lock=str(tmp_path / "x"), have=lambda n: "/bin/" + n)
        assert res["pacman"]["state"] == "held" and who in res["pacman"]["held"]
        assert ["pacman", "-Syu", "--noconfirm"] not in run.calls                    # kein Teil-Update
    run = Fake({"checkupdates": (0, "linux 6.1-1 -> 6.1-2\n")})                       # Kernel erlaubt → läuft
    res = au.run_system(cfg(au, hold_system=False), run, ac=True, lock=str(tmp_path / "x"), have=lambda n: "x")
    assert res["pacman"]["state"] == "ok"


def test_system_run_skips(au, tmp_path):
    lock = tmp_path / "db.lck"
    lock.write_text("")
    run = Fake({})
    res = au.run_system(cfg(au), run, ac=True, lock=str(lock), have=lambda n: "x")
    assert res["pacman"]["state"] == "skipped" and run.calls == []
    res = au.run_system(cfg(au), run, ac=False, lock=str(tmp_path / "none"), have=lambda n: "x")
    assert res["pacman"]["state"] == "skipped" and run.calls == []                    # Akku
    res = au.run_system(cfg(au, pacman=False), run, ac=True, have=lambda n: "x")
    assert res == {}                                                                  # nichts aktiviert
    run = Fake({"checkupdates": (2, "")})
    assert au.run_system(cfg(au), run, ac=True, lock=str(tmp_path / "none"), have=lambda n: "x")["pacman"]["state"] == "none"
    run = Fake({"checkupdates": (1, "Fehler beim Sync")})
    assert au.run_system(cfg(au), run, ac=True, lock=str(tmp_path / "none"), have=lambda n: "x")["pacman"]["state"] == "error"


def test_flatpak_and_aur(au):
    run = Fake({})
    res = au.run_system(au.validate_config({"flatpak": True}), run, ac=True, have=lambda n: "x")
    assert res["flatpak"]["state"] == "ok" and ["flatpak", "update", "--system", "-y", "--noninteractive"] in run.calls
    run = Fake({"paru -Qua": (0, "kgamma 1.0-1 -> 1.0-2\n")})
    res = au.run_user(au.validate_config({"aur": True, "aur_helper": "paru"}), run, ac=True, have=lambda n: "x")
    assert res["aur"]["state"] == "ok" and ["paru", "-Sua", "--noconfirm"] in run.calls
    run = Fake({"sudo -n": (1, "")})                                                  # sudo fragt nach Passwort
    res = au.run_user(au.validate_config({"aur": True, "aur_helper": "yay"}), run, ac=True, have=lambda n: "x")
    assert res["aur"]["state"] == "error" and "sudo" in res["aur"]["detail"] and ["yay", "-Sua", "--noconfirm"] not in run.calls
    run = Fake({"paru -Qua": (1, "")})                                                # paru: 1 = keine Updates
    res = au.run_user(au.validate_config({"aur": True, "aur_helper": "paru"}), run, ac=True, have=lambda n: "x")
    assert res["aur"]["state"] == "none"


def test_main_writes_status(au, tmp_path, monkeypatch):
    monkeypatch.setattr(au, "USER_CONFIG", str(tmp_path / "c.json"))
    monkeypatch.setattr(au, "USER_STATE", str(tmp_path / "s.json"))
    (tmp_path / "c.json").write_text('{"flatpak": true}')
    monkeypatch.setattr(au, "run_user", lambda cfg: {"flatpak": au._result("ok", "x")})
    assert au.main(["--user"]) == 0
    st = au.load_status(str(tmp_path / "s.json"))
    assert st["mode"] == "user" and st["results"]["flatpak"]["state"] == "ok"
    assert au.main(["--quatsch"]) == 2
