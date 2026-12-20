# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests der reinen Logik (ohne Oberfläche): Parser, Versionen, Einstellungen, Übersetzungen."""
import json
import os

import pytest


# ---- Versionen ----------------------------------------------------------------

def test_version_order(tx):
    v = tx.version_tuple
    assert v("1.6.0") > v("1.6.0-beta.2") > v("1.6.0-beta.1") > v("1.5.4")
    assert v("1.6.1.11") > v("1.6.1.9")              # vierte Stelle zählt als Zahl, nicht als Text
    assert v("v1.6.0") == v("1.6.0")
    assert v("") == (0,) and v(None) == (0,)


def test_changes_since_only_newer_sections(tx):
    log = "## 1.2.0\n\n- neu <b>\n\n## 1.1.0\n\n- alt\n"
    html = tx.changes_since(log, "1.1.0")
    assert "1.2.0" in html and "neu &lt;b>" in html
    assert "alt" not in html


@pytest.mark.parametrize("text,want", [
    ("https://github.com/VoxellabDE/Tuxdex", "VoxellabDE/Tuxdex"),
    ("https://github.com/VoxellabDE/Tuxdex.git", "VoxellabDE/Tuxdex"),
    ("git@github.com:VoxellabDE/Tuxdex.git", "VoxellabDE/Tuxdex"),
    ("VoxellabDE/Tuxdex", "VoxellabDE/Tuxdex"),
    ("kein repo", ""), ("", ""), (None, ""),
])
def test_normalize_repo(tx, text, want):
    assert tx.normalize_repo(text) == want


# ---- Anzeige ------------------------------------------------------------------

def test_fmt_bytes(tx):
    assert tx.fmt_bytes(0) == "0 B"
    assert tx.fmt_bytes(1536) == "1.5 KiB"
    assert tx.fmt_bytes(None) == "—"


def test_fmt_active_translated(tx):
    tx.set_language("de")
    assert tx.fmt_active(216 * 86400 + 2 * 3600) == "216 Tage 2 Std."
    assert tx.fmt_active(None) == "—"
    tx.set_language("en")
    assert tx.fmt_active(216 * 86400 + 2 * 3600) == "216 days 2 h"
    assert tx.fmt_active(5000) == "1 h 23 min"
    tx.set_language("de")


# ---- Parser -------------------------------------------------------------------

LSPCI = """\
01:00.0 VGA compatible controller [0300]: NVIDIA Corporation TU117M [GeForce GTX 1650] [10de:1f99] (rev a1)
\tSubsystem: ASUSTeK Computer Inc. Device [1043:1a52]
\tKernel driver in use: nvidia
\tKernel modules: nouveau, nvidia_drm, nvidia
03:00.0 Network controller [0280]: MEDIATEK Corp. MT7921 802.11ax [14c3:7961]
\tKernel driver in use: mt7921e
"""


def test_parse_lspci(tx):
    devs = tx.parse_lspci(LSPCI)
    assert len(devs) == 2
    gpu, wifi = devs
    assert (gpu["vendor"], gpu["device"], gpu["driver"]) == ("10de", "1f99", "nvidia")
    assert gpu["class_id"] == "0300" and "nouveau" in gpu["modules"]
    assert (wifi["vendor"], wifi["driver"]) == ("14c3", "mt7921e")


def test_gpu_advice_nvidia_active(tx):
    gpu = tx.parse_lspci(LSPCI)[0]
    tone, short, _detail, pkgs, _note = tx.gpu_advice(gpu, {"nvidia-open"}, "linux", False)
    assert tone == "ok" and pkgs is None


def test_gpu_advice_nvidia_missing_uses_dkms_for_other_kernels(tx):
    gpu = dict(tx.parse_lspci(LSPCI)[0], driver="nouveau")
    tone, _short, _detail, pkgs, _note = tx.gpu_advice(gpu, set(), "linux-cachyos", False)
    assert tone == "warn"
    assert "nvidia-open-dkms" in pkgs and "linux-cachyos-headers" in pkgs


def test_parse_shadow(tx):
    res = tx.parse_shadow("anna:$y$abc:19900:0:99999:7:::\ngast:!:19000::::::\nkaputt\n")
    assert res["anna"] == (19900, False)
    assert res["gast"] == (19000, True)
    assert "kaputt" not in res


def test_pacman_conf_repos(tx, monkeypatch):
    conf = {
        "/etc/pacman.conf": "[options]\nParallelDownloads = 5\n# [aus]\n[cachyos-v3]\nInclude = /a\n"
                            "[core]\nInclude = /b\n[tuxdex]\nSigLevel = Optional\nServer = https://x/$repo/$arch\n",
        "/a": "Server = https://m/$arch_v3/$repo\nServer = https://zweiter/$repo\n",
        "/b": "# Kommentar\nServer = https://n/$repo/os/$arch\n",
    }
    monkeypatch.setattr(tx, "_read", lambda p: conf.get(p, ""))
    assert tx.pacman_conf_repos() == [
        ("cachyos-v3", "https://m/x86_64_v3/cachyos-v3"),
        ("core", "https://n/core/os/x86_64"),
        ("tuxdex", "https://x/tuxdex/x86_64"),
    ]


def test_bootmenu_steps(tx, monkeypatch):
    monkeypatch.setattr(tx, "which", lambda name: name == "grub-mkconfig")
    steps = tx.bootmenu_steps("grub", "/boot/grub/grub.cfg")
    assert [s["cmd"][0] for s in steps] == ["cp", "grub-mkconfig"]       # erst Sicherung, dann neu erzeugen
    assert all(s["needs_sudo"] for s in steps)
    assert tx.bootmenu_steps("limine", "/boot/limine.conf") is None      # Werkzeug fehlt → nichts tun
    assert tx.bootmenu_steps("unbekannt", "") is None


def test_aur_helper_prefers_paru(tx, monkeypatch):
    monkeypatch.setattr(tx, "which", lambda name: name in ("paru", "yay"))
    assert tx.aur_helper() == "paru"
    monkeypatch.setattr(tx, "which", lambda name: name == "yay")
    assert tx.aur_helper() == "yay"
    monkeypatch.setattr(tx, "which", lambda name: False)
    assert tx.aur_helper() is None


# ---- Einstellungen ------------------------------------------------------------

@pytest.fixture
def settings_file(tx, tmp_path, monkeypatch):
    path = str(tmp_path / "settings.json")
    monkeypatch.setattr(tx, "SETTINGS_FILE", path)
    return path


def test_stale_copy_never_overwrites_modules(tx, settings_file):
    tx.save_settings({"modules": {"swap": True}}, force=("modules",))
    stale = tx.load_settings()                     # so hält der Update-Prüfer seine Kopie
    tx.save_settings({"modules": {"swap": True, "backup": False}}, force=("modules",))
    stale["channels"] = {"main": "1.0"}
    tx.save_settings(stale)                        # alte Kopie speichern darf die Module nicht zurückdrehen
    now = tx._load_json(settings_file, {})
    assert now["modules"] == {"swap": True, "backup": False}
    assert now["channels"] == {"main": "1.0"}


def test_save_is_atomic_and_leaves_no_temp_file(tx, settings_file):
    tx.save_settings({"lang": "en"})
    assert tx._load_json(settings_file, {})["lang"] == "en"
    assert os.listdir(os.path.dirname(settings_file)) == ["settings.json"]


def test_module_enabled_defaults(tx):
    assert tx.module_enabled("update", {"modules": {"update": False}})     # Kern-Modul lässt sich nicht abwählen
    assert not tx.module_enabled("swap", {})                              # für Fortgeschrittene: anfangs aus
    assert tx.module_enabled("software", {})
    assert not tx.module_enabled("software", {"modules": {"software": False}})


# ---- Übersetzungen ------------------------------------------------------------

def test_catalog_placeholders_match(tx):
    """Jede Vorlage muss in beiden Sprachen gleich viele {} haben – sonst gehen Werte verloren."""
    import re
    # „alte{}“ ist eine deutsche Endung (alter/alte), die im Englischen wegfällt – die zählt nicht mit
    values = lambda de: len(re.findall(r"(?<![A-Za-zÄÖÜäöüß])\{\}", de))
    bad = [de for de, en in tx.EN.items() if not values(de) <= en.count("{}") <= de.count("{}")]
    assert not bad, "Platzhalter-Anzahl weicht ab:\n" + "\n".join(bad[:20])


def test_catalog_has_no_empty_translation(tx):
    bad = [de for de, en in tx.EN.items() if de.strip() and not en.strip()]
    assert not bad, "leere Übersetzung:\n" + "\n".join(bad[:20])


SAME = ("Updates", "Software", "Flatpak", "Kernel", "Backup", "Swap", "Antivirus", "Gaming", "Tuning")     # in beiden Sprachen gleich


def test_module_names_are_translated(tx):
    tx.set_language("en")
    try:
        missing = [label for _k, label, _c in tx.MODULES if tx.tr(label) == label and label not in SAME]
    finally:
        tx.set_language("de")
    assert not missing, "Modulnamen ohne englische Übersetzung: " + ", ".join(missing)


# ---- Protokoll ----------------------------------------------------------------

def test_log_scrubs_home_and_rotates(tx, tmp_path, monkeypatch):
    log = tmp_path / "tuxdex.log"
    monkeypatch.setattr(tx, "LOG_FILE", str(log))
    monkeypatch.setattr(tx, "LOG_MAX_BYTES", 200)
    home = os.path.expanduser("~")
    tx.log_event(f"Datei {home}/geheim.txt")
    assert home not in log.read_text() and "~/geheim.txt" in log.read_text()
    tx.log_event("x" * 300)
    tx.log_event("nach der Grenze")
    assert (tmp_path / "tuxdex.log.1").exists()            # alte Datei wurde aufgehoben
    assert "nach der Grenze" in log.read_text() and "geheim" not in log.read_text()


def test_log_error_records_traceback(tx, tmp_path, monkeypatch):
    log = tmp_path / "tuxdex.log"
    monkeypatch.setattr(tx, "LOG_FILE", str(log))
    try:
        raise ValueError("kaputt")
    except ValueError as e:
        tx.log_error("Testfall", e)
    text = log.read_text()
    assert "FEHLER in Testfall" in text and "ValueError: kaputt" in text


def test_report_summary_has_version_and_no_home(tx):
    text = tx.report_summary()
    assert f"Tuxdex: {tx.APP_VERSION}" in text and "Kernel:" in text
    assert os.path.expanduser("~") not in text


def test_log_caught_separates_bugs_from_expected_failures(tx, tmp_path, monkeypatch):
    log = tmp_path / "tuxdex.log"
    monkeypatch.setattr(tx, "LOG_FILE", str(log))
    monkeypatch.setattr(tx, "_LOG_SEEN", set())
    for _ in range(3):                       # derselbe Fehler dreimal → nur ein Eintrag
        try:
            [].get("x")                      # genau der Fehler aus 1.6.1.5 (Liste statt Wörterbuch)
        except Exception:
            tx.log_caught("SoftwareTab.refresh_list.worker")
    try:
        open("/gibt/es/nicht")
    except Exception:
        tx.log_caught("irgendwo")
    text = log.read_text()
    assert text.count("FEHLER in SoftwareTab.refresh_list.worker") == 1 and "AttributeError" in text
    assert "Störung in irgendwo: FileNotFoundError" in text and "FEHLER in irgendwo" not in text


def test_corrupt_settings_file_is_reported(tx, tmp_path, monkeypatch):
    log = tmp_path / "tuxdex.log"
    monkeypatch.setattr(tx, "LOG_FILE", str(log))
    monkeypatch.setattr(tx, "_LOG_SEEN", set())
    bad = tmp_path / "settings.json"
    bad.write_text("{kaputt")
    assert tx._load_json(str(bad), {"x": 1}) == {"x": 1}
    assert tx._load_json(str(tmp_path / "fehlt.json"), 5) == 5          # fehlende Datei ist normal
    text = log.read_text()
    assert "_load_json(settings.json)" in text and "fehlt.json" not in text


# ---- Aufteilung in mehrere Dateien --------------------------------------------

def test_catalog_file_is_loaded_and_packaged(tx):
    assert len(tx.EN) > 2000, "tuxdex_i18n.py wurde nicht geladen"
    root = os.path.dirname(os.path.abspath(tx.__file__))
    pkgbuild = open(os.path.join(root, "PKGBUILD"), encoding="utf-8").read()
    for name in tx.SCRIPT_SIBLINGS:
        assert os.path.isfile(os.path.join(root, name))
        # steht die Datei nicht im PKGBUILD, fehlt sie nach der Installation und nach jedem Update
        assert f"        {name}\n" in pkgbuild, f"{name} fehlt in source=()"
        assert f'install -Dm644 {name} "$pkgdir/usr/lib/$pkgname/{name}"' in pkgbuild, f"{name} wird nicht installiert"


def test_log_caught_drops_command_arguments(tx, tmp_path, monkeypatch):
    import subprocess
    log = tmp_path / "tuxdex.log"
    monkeypatch.setattr(tx, "LOG_FILE", str(log))
    monkeypatch.setattr(tx, "_LOG_SEEN", set())
    try:
        raise subprocess.TimeoutExpired(["mullvad", "account", "login", "1234567890123456"], 5)
    except Exception:
        tx.log_caught("SecurityTab.login")
    text = log.read_text()
    assert "Störung in SecurityTab.login: TimeoutExpired: mullvad" in text and "1234567890123456" not in text


# ---- Update-Fortschritt und Signaturprüfung ----------------------------------------

@pytest.mark.parametrize("line,want", [
    ("(12/132) upgrading kwin                      [######################] 100%", "kwin"),
    ("(3/9) aktualisiere linux                     [#####] 20%", "linux"),     # deutsche pacman-Ausgabe
    ("(5/9) installing python\r[##]", "python"),
    ("(1/5) Reloading system manager configuration...", None),                  # Hook, kein Paket
    ("(2/5) Arming ConditionNeedsUpdate...", None),
    ("loading packages...", None),
    ("(7/9) upgrading unbekannt-paket   [###] 10%", None),                      # nicht in der Update-Liste
])
def test_transaction_package(tx, line, want):
    assert tx.transaction_package(line, {"kwin", "linux", "python", "systemd"}) == want


@pytest.mark.parametrize("line,want", [
    ("(132/132) checking keys in keyring              [####] 100%", "checking"),
    ("(132/132) checking package integrity", "checking"),
    ("(1/9) Paketintegrität wird geprüft", "checking"),
    ('error: linux: signature from "X <x@y>" is unknown trust', "failed"),
    ("Fehler: linux: Signatur von „X“ ist unbekanntes Vertrauen", "failed"),
    ("error: failed to commit transaction (invalid or corrupted package (PGP signature))", "failed"),
    ("Fehler: Ungültiges oder beschädigtes Paket (PGP-Signatur)", "failed"),
    ("error: failed retrieving file 'x' from mirror : timeout", None),           # Netzfehler ist keine Signatur
    (":: Starting full system upgrade...", None),
    ("warning: tuxdex: local (1:1.6-1) is newer than tuxdex (1:1.5-1)", None),
    ("", None),
])
def test_signature_event(tx, line, want):
    ev = tx.signature_event(line)
    assert (ev[0] if ev else None) == want


# ---- Reihenfolge der Module ---------------------------------------------------

def test_module_order_default_and_new_modules(tx):
    default = [m[0] for m in tx.MODULES]
    assert tx.module_order({}) == default
    # gespeicherte Reihenfolge gewinnt; unbekannte und doppelte Einträge fliegen raus; neue Module kommen ans Ende
    got = tx.module_order({"module_order": ["backup", "quatsch", "backup", "update"]})
    assert got[:2] == ["backup", "update"] and sorted(got) == sorted(default) and len(got) == len(default)
    assert tx.module_order({"module_order": "kaputt"}) == default


def test_moved(tx):
    o = ["a", "b", "c"]
    assert tx.moved(o, "c", -1) == ["a", "c", "b"]
    assert tx.moved(o, "a", -1) == o and tx.moved(o, "c", +1) == o          # Ränder
    assert o == ["a", "b", "c"]                                             # Original bleibt unverändert


def test_module_order_survives_stale_settings_copy(tx, settings_file):
    tx.save_settings({"module_order": ["backup", "update"]}, force=("module_order",))
    stale = tx.load_settings()
    tx.save_settings({"module_order": ["update", "backup"]}, force=("module_order",))
    stale["channels"] = {}
    tx.save_settings(stale)                                                  # alte Kopie darf die Reihenfolge nicht zurückdrehen
    assert tx._load_json(settings_file, {})["module_order"] == ["update", "backup"]


# ---- Live-Messung beim Update --------------------------------------------------

def test_rate_stats_min_counts_only_active_samples(tx):
    lo, avg, hi, cur = tx.rate_stats([0, 0, 2048, 4096, 0, 8192])
    assert lo == 2048                       # Pausen (0) zählen nicht als „Minimum“
    assert hi == 8192 and cur == 8192 and avg == pytest.approx(14336 / 6)
    assert tx.rate_stats([0, 0]) == (0.0, 0.0, 0.0, 0.0)
    assert tx.rate_stats([]) == (0.0, 0.0, 0.0, 0.0)


def test_downsample(tx):
    assert tx.downsample([1, 2, 3], 10) == [1, 2, 3]
    out = tx.downsample(list(range(1000)), 100)
    assert len(out) == 100 and out == sorted(out)               # bleibt ein sinnvoller Verlauf
    assert tx.downsample([4.0] * 500, 50) == [4.0] * 50


SS = """\
ESTAB 0 0 192.168.1.5:41234 151.101.2.132:443
\t cubic wscale:7,7 rto:204 rtt:12/6 bytes_sent:1234 bytes_acked:1235 bytes_received:9000000 segs_out:10
ESTAB 0 0 192.168.1.5:41240 142.250.1.1:443
\t cubic wscale:7,7 bytes_sent:99 bytes_received:50000000 segs_out:10
ESTAB 0 0 [2a02:1:2::5]:50000 [2a00:1450::1]:443
\t cubic bytes_received:123
ESTAB 0 0 192.168.1.5:22 192.168.1.9:51000
\t cubic bytes_received:7
"""


def test_parse_ss_connections(tx):
    c = tx.parse_ss_connections(SS)
    assert [(x["ip"], x["port"], x["rx"]) for x in c] == [
        ("151.101.2.132", 443, 9000000), ("142.250.1.1", 443, 50000000), ("2a00:1450::1", 443, 123),
        ("192.168.1.9", 51000, 7)]
    assert tx.parse_ss_connections("") == []


def test_pick_download_server_only_known_mirrors(tx):
    conns = tx.parse_ss_connections(SS)
    # 142.250.1.1 lädt am meisten, ist aber kein Spiegel (z. B. ein Browser) → darf nie angezeigt werden
    assert tx.pick_download_server(conns, {"151.101.2.132": "geo.mirror.pkgbuild.com"}) == "geo.mirror.pkgbuild.com"
    assert tx.pick_download_server(conns, {"10.9.9.9": "irgendwo"}) is None
    assert tx.pick_download_server([], {"151.101.2.132": "x"}) is None


def test_mirror_hosts(tx, monkeypatch):
    conf = {"/etc/pacman.d/mirrorlist": "# x\nServer = https://geo.mirror.pkgbuild.com/$repo/os/$arch\n"
                                        "Server = http://b.example.org:8080/arch/$repo\n",
            "/etc/pacman.conf": "[tuxdex]\nServer = https://github.com/VoxellabDE/Tuxdex/releases/latest/download\n"
                                "[extra]\nServer = https://geo.mirror.pkgbuild.com/$repo/os/$arch\n"}
    monkeypatch.setattr(tx, "_read", lambda p: conf.get(p, ""))
    assert tx.mirror_hosts() == ["geo.mirror.pkgbuild.com", "b.example.org", "github.com"]
    assert tx.mirror_hosts(2) == ["geo.mirror.pkgbuild.com", "b.example.org"]


@pytest.mark.parametrize("gap,want", [
    (0, ["c", "a", "b"]), (1, ["a", "c", "b"]),         # nach vorn
    (2, ["a", "b", "c"]), (3, ["a", "b", "c"]),         # direkt vor sich selbst / ganz hinten: bleibt, wo es ist
    (-5, ["c", "a", "b"]), (99, ["a", "b", "c"]),       # außerhalb wird auf den Rand begrenzt
])
def test_reordered_moves_c(tx, gap, want):
    assert tx.reordered(["a", "b", "c"], "c", gap) == want


def test_reordered_edges(tx):
    o = ["a", "b", "c", "d"]
    assert tx.reordered(o, "a", 3) == ["b", "c", "a", "d"]     # zwischen c und d
    assert tx.reordered(o, "a", 4) == ["b", "c", "d", "a"]     # ganz hinten
    assert tx.reordered(o, "d", 0) == ["d", "a", "b", "c"]     # ganz vorn
    for gap in (1, 2):                                          # direkt vor/hinter sich selbst: nichts ändert sich
        assert tx.reordered(o, "b", gap) == o
    assert o == ["a", "b", "c", "d"]


# ---- Update-Angaben: Datum, Herausgeber, Link --------------------------------------

PACMAN_SI = """\
Repository      : extra
Name            : screen
Version         : 5.0.3-2
Description     : Full-screen window manager
Architecture    : x86_64
URL             : https://www.gnu.org/software/screen
Build Date      : Mon 07 Dec 2026 10:20:15 AM CET
Download Size   : 2.00 MiB
Installed Size  : 10.50 MiB
Packager        : Antonio Rojas <arojas@archlinux.org>

Repository      : cachyos-v3
Name            : cachy-thing
Version         : 1-1
Architecture    : x86_64_v3
URL             : https://example.org/cachy
Build Date      : Tue Dec  8 13:00:00 2026
Packager        : CachyOS Builder <b@cachyos.org>

Repository      : core
Name            : weird
Architecture    : any
URL             : javascript:alert(1)
Build Date      : kaputt
Packager        :
"""


def test_parse_pacman_si_and_links(tx):
    si = tx.parse_pacman_si(PACMAN_SI)
    assert si["screen"]["who"] == "Antonio Rojas" and si["screen"]["repo"] == "extra"
    assert tx.datetime.fromtimestamp(si["screen"]["ts"]).strftime("%Y-%m-%d") == "2026-12-07"
    assert si["screen"]["dl"] == 2 * 1024 ** 2 and si["screen"]["size"] == int(10.5 * 1024 ** 2)
    assert si["weird"]["dl"] == 0
    assert si["weird"]["ts"] == 0 and si["weird"]["who"] == ""
    assert tx.datetime.fromtimestamp(si["cachy-thing"]["ts"]).strftime("%Y-%m-%d %H") == "2026-12-08 13"   # C-Locale
    pm = tx.parse_build_date("Mon 07 Dec 2026 01:20:15 PM CET")
    assert tx.datetime.fromtimestamp(pm).strftime("%Y-%m-%d %H") == "2026-12-07 13"                        # en_US, PM
    assert tx.datetime.fromtimestamp(tx.parse_build_date("Mon 07 Dec 2026 12:05:00 AM CET")).hour == 0
    f = tx.pacman_package_url
    assert f("screen", "extra", "x86_64") == "https://archlinux.org/packages/extra/x86_64/screen/"
    assert f("cachy-thing", "cachyos-v3", "x86_64_v3", "https://example.org/cachy") == "https://example.org/cachy"
    assert f("weird", "unbekanntes-repo", "any", "javascript:alert(1)") == ""          # nur http(s) wird zum Link
    assert f("a/../b", "extra", "x86_64") == ""                                         # keine Pfad-Tricks im Namen


def test_parse_aur_info(tx):
    got = tx.parse_aur_info(json.dumps({"results": [
        {"Name": "paru", "Maintainer": "Morganamilo", "LastModified": 1796600000},
        {"Name": "kgamma", "Maintainer": None, "LastModified": 1796000000},
        {"Name": "../böse", "Maintainer": "x"}]}))
    assert got["paru"] == {"who": "Morganamilo", "ts": 1796600000, "url": "https://aur.archlinux.org/packages/paru"}
    assert got["kgamma"]["who"] == "verwaist"                                  # ohne Betreuer ausdrücklich so genannt
    assert "../böse" not in got
    assert tx.parse_aur_info("kein json") == {} and tx.parse_aur_info('{"results": 5}') == {}


def test_parse_flatpak_date(tx):
    assert tx.datetime.fromtimestamp(tx.parse_flatpak_date("ID: x\nDate: 2026-12-04 10:00:12 +0000\n")).year == 2026
    assert tx.parse_flatpak_date("nichts") == 0


def test_fetch_update_meta_all_sources(tx):
    ups = [{"source": "Pacman", "name": "screen"}, {"source": "Pacman", "name": "unbekannt"},
           {"source": "AUR", "name": "paru"},
           {"source": "Flatpak", "name": "com.discordapp.Discord", "remote": "flathub", "branch": "stable",
            "arch": "x86_64"},
           {"source": "Flatpak", "name": "org.fremd.App", "remote": "eigenes", "branch": "stable"}]
    calls = []

    def run(cmd, t=30):
        calls.append(cmd)
        if cmd[0] == "pacman":
            return PACMAN_SI
        return "Date: 2026-12-04 10:00:12 +0000\n"

    def http(url, t=10):
        calls.append(url)
        if "aur.archlinux.org" in url:
            return json.dumps({"results": [{"Name": "paru", "Maintainer": "Morganamilo",
                                            "LastModified": 1796600000}]}).encode()
        return json.dumps({"developer_name": "Discord Inc."}).encode()
    meta = tx.fetch_update_meta(ups, run, http)
    assert meta[("Pacman", "screen")]["who"] == "Antonio Rojas" and ("Pacman", "unbekannt") not in meta
    assert meta[("AUR", "paru")]["url"].endswith("/packages/paru")
    d = meta[("Flatpak", "com.discordapp.Discord")]
    assert d["who"] == "Discord Inc." and d["url"] == "https://flathub.org/apps/com.discordapp.Discord" and d["ts"] > 0
    o = meta[("Flatpak", "org.fremd.App")]
    assert o["who"] == "eigenes" and o["url"] == ""                    # fremde Quelle: nur deren Name, kein erfundener Link
    assert any(c[:3] == ["flatpak", "remote-info", "flathub"] and c[3] == "com.discordapp.Discord/x86_64/stable"
               for c in calls if isinstance(c, list))
    assert tx.fetch_update_meta([], run, http) == {}


def test_fetch_update_meta_survives_errors(tx):
    def http(url, t=10):
        raise OSError("kein Netz")
    ups = [{"source": "AUR", "name": "paru"}, {"source": "Flatpak", "name": "a.b.C", "remote": "flathub"}]
    meta = tx.fetch_update_meta(ups, lambda cmd, t=30: "", http)
    assert meta[("Flatpak", "a.b.C")]["ts"] == 0 and ("AUR", "paru") not in meta


def test_aur_helper_choice(tx, monkeypatch):
    monkeypatch.setattr(tx, "which", lambda n: n in ("paru", "yay"))
    assert tx.installed_aur_helpers() == ["paru", "yay"]
    assert tx.aur_helper({}) == "paru"
    assert tx.aur_helper({"aur_helper": "yay"}) == "yay"
    assert tx.aur_helper({"aur_helper": "pikaur"}) == "paru"            # nicht installiert → Standard
    monkeypatch.setattr(tx, "which", lambda n: False)
    assert tx.aur_helper({"aur_helper": "yay"}) is None and tx.installed_aur_helpers() == []


def test_fmt_date_follows_language(tx):
    ts = tx.datetime(2026, 12, 4, 12, 0).timestamp()
    tx.set_language("de")
    assert tx.fmt_date(ts) == "04.12.2026" and tx.fmt_date(0) == "—"
    tx.set_language("en")
    assert tx.fmt_date(ts) == "2026-12-04"
    tx.set_language("de")


def test_clean_columns_appends_new_and_custom_default(tx):
    assert tx.clean_columns({"order": [0, 2, 1], "hidden": []}, 4)[0] == [0, 2, 1, 3]              # neue Spalte hinten
    assert tx.clean_columns(None, 3, default=[0, 2, 1]) == ([0, 2, 1], set())


def test_clean_columns(tx):
    assert tx.clean_columns(None, 4) == ([0, 1, 2, 3], set())
    assert tx.clean_columns({"order": [2, 0, 1, 3], "hidden": [3]}, 4) == ([2, 0, 1, 3], {3})
    assert tx.clean_columns({"order": [0, 1, 2], "hidden": []}, 4)[0] == [0, 1, 2, 3]            # unvollständig → Standard
    assert tx.clean_columns({"order": [0, 0, 1, 2], "hidden": []}, 4)[0] == [0, 1, 2, 3]         # doppelt → Standard
    assert tx.clean_columns({"order": "x", "hidden": "y"}, 4) == ([0, 1, 2, 3], set())
    assert tx.clean_columns({"order": [0, 1, 2, 3], "hidden": [0, 2, 9, "a", -1]}, 4)[1] == {2}  # „Paket“ nie, Unsinn raus


# ---- Spiegelserver ---------------------------------------------------------------------

MIRRORS = """\
## Germany
#Server = https://a.example/$repo/os/$arch
Server = https://b.example/archlinux/$repo/os/$arch
Server = https://c.example/$repo/os/$arch
Server = ftp://x/$repo
Server = https://ohne-repo.example/
"""


def test_parse_mirrorlist_and_first(tx):
    got = tx.parse_mirrorlist(MIRRORS)
    assert [(m["url"], m["active"]) for m in got] == [
        ("https://a.example/$repo/os/$arch", False), ("https://b.example/archlinux/$repo/os/$arch", True),
        ("https://c.example/$repo/os/$arch", True)]                       # ftp und Adressen ohne $repo werden ignoriert
    txt = MIRRORS
    new = tx.mirrorlist_with_first(txt, "https://c.example/$repo/os/$arch")
    servers = [l for l in new.splitlines() if l.startswith("Server")]
    assert servers[0] == "Server = https://c.example/$repo/os/$arch" and servers.count(servers[0]) == 1
    new = tx.mirrorlist_with_first(txt, "https://a.example/$repo/os/$arch")      # auskommentierter wird aktiv + zuerst
    assert [l for l in new.splitlines() if l.startswith("Server")][0] == "Server = https://a.example/$repo/os/$arch"
    assert "#Server = https://a.example" not in new
    with pytest.raises(ValueError):
        tx.mirrorlist_with_first(txt, "https://evil.example/\nServer = x")
    assert tx.mirror_test_url("https://b.example/archlinux/$repo/os/$arch") == "https://b.example/archlinux/core/os/x86_64/core.db"
    assert tx.mirrorlist_with_first("", "https://a.example/$repo/os/$arch") == "Server = https://a.example/$repo/os/$arch\n"


def test_mirror_auto_command(tx, monkeypatch):
    monkeypatch.setattr(tx.shutil, "which", lambda n: "/usr/bin/" + n if n == "reflector" else None)
    cmd = tx.mirror_auto_command("Germany")
    assert cmd[:3] == ["reflector", "--country", "Germany"] and cmd[-1] == tx.MIRRORLIST
    assert "--country" not in tx.mirror_auto_command("; rm -rf /")                 # Unsinn im Länderfeld wird verworfen
    monkeypatch.setattr(tx.shutil, "which", lambda n: None)
    assert tx.mirror_auto_command() is None


# ---- switcherooctl ----------------------------------------------------------------------

SWITCHEROO = """\
Device: 0
  Name:        Intel Corporation Raptor Lake-P [Iris Xe Graphics]
  Default:     yes
  Environment: DRI_PRIME=0

Device: 1
  Name:        NVIDIA Corporation AD107M [GeForce RTX 4060 Max-Q]
  Default:     no
  Environment: DRI_PRIME=pci-0000_01_00_0 __GLX_VENDOR_LIBRARY_NAME=nvidia
"""


def test_switcheroo_parse_and_launch(tx):
    d = tx.parse_switcheroo_list(SWITCHEROO)
    assert [(x["index"], x["default"]) for x in d] == [(0, True), (1, False)]
    assert "RTX 4060" in d[1]["name"] and "DRI_PRIME=pci" in d[1]["env"]
    assert tx.parse_switcheroo_list("") == [] and tx.parse_switcheroo_list("Quatsch") == []
    assert tx.switcheroo_launch_cmd(1, "steam -silent") == ["switcherooctl", "launch", "-g", "1", "steam", "-silent"]
    assert tx.switcheroo_launch_cmd(1, "  ") is None and tx.switcheroo_launch_cmd(1, "echo 'offen") is None
    assert tx.switcheroo_launch_cmd(None, "steam") is None and tx.switcheroo_launch_cmd(-1, "steam") is None


DESKTOP = """\
[Desktop Entry]
Type=Application
Name=Blender
Name[de]=Blender DE
Exec=blender %f
Icon=blender
DBusActivatable=true

[Desktop Action new]
Name=New
Exec=blender --new
"""


def test_gpu_override_scan_and_assign(tx, tmp_path):
    assert tx.parse_desktop_entry(DESKTOP)["Name"] == "Blender"
    assert tx.parse_desktop_entry("[Desktop Entry]\nType=Application\nName=X\nExec=x\nNoDisplay=true\n") == {}
    assert tx.parse_desktop_entry("[Desktop Entry]\nType=Link\nName=X\nExec=x\n") == {}
    out = tx.make_gpu_override(DESKTOP, "gpu", 1)
    assert out.count("Exec=switcherooctl launch -g 1 ") == 2 and "DBusActivatable=false" in out
    assert out.splitlines()[1] == "X-Tuxdex-GPU=gpu" and "Exec=switcherooctl launch -g 1 blender %f" in out
    assert tx.make_gpu_override(out, "apu", 0).count("X-Tuxdex-GPU") == 1                # Marker wird ersetzt, nicht verdoppelt
    sysd, usrd = tmp_path / "sys", tmp_path / "usr"
    sysd.mkdir()
    (sysd / "blender.desktop").write_text(DESKTOP)
    (sysd / "hidden.desktop").write_text("[Desktop Entry]\nType=Application\nName=H\nExec=h\nNoDisplay=true\n")
    (sysd / "own.desktop").write_text("[Desktop Entry]\nType=Application\nName=Own\nExec=own\n")
    usrd.mkdir()
    (usrd / "own.desktop").write_text("[Desktop Entry]\nType=Application\nName=Own\nExec=own --mine\n")
    apps = {a["id"]: a for a in tx.scan_gpu_apps(str(usrd), (str(sysd),))}
    assert set(apps) == {"blender.desktop", "own.desktop"} and apps["blender.desktop"]["kind"] == "mixed"
    tx.assign_gpu_app(apps["blender.desktop"], "gpu", 0, 1, str(usrd))
    assert "switcherooctl launch -g 1 blender" in (usrd / "blender.desktop").read_text()
    tx.assign_gpu_app(apps["own.desktop"], "apu", 0, 1, str(usrd))                        # eigene Fassung wird gesichert
    assert (usrd / "own.desktop.tuxdex.bak").read_text().endswith("Exec=own --mine\n")
    assert "-g 0 own --mine" in (usrd / "own.desktop").read_text()
    again = {a["id"]: a for a in tx.scan_gpu_apps(str(usrd), (str(sysd),))}
    assert again["blender.desktop"]["kind"] == "gpu" and again["own.desktop"]["kind"] == "apu"
    tx.assign_gpu_app(again["own.desktop"], "gpu", 0, 1, str(usrd))                       # Original kommt aus der Sicherung
    assert "-g 1 own --mine" in (usrd / "own.desktop").read_text()
    tx.assign_gpu_app(again["own.desktop"], "mixed", 0, 1, str(usrd))
    assert (usrd / "own.desktop").read_text().endswith("Exec=own --mine\n") and not (usrd / "own.desktop.tuxdex.bak").exists()
    tx.assign_gpu_app(again["blender.desktop"], "mixed", 0, 1, str(usrd))
    assert not (usrd / "blender.desktop").exists()


def test_run_speedtest_with_fake_server(tx):
    import io
    import threading as th

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class Endless:
        def __init__(self):
            self.n = 0

        def read(self, size=-1):
            return b"x" * (size if size and size > 0 else 1)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def opener(url, data=None, timeout=10):
        return Endless() if "bytes=50000000" in url else Resp(b"ok")
    seen = []
    res = tx.run_speedtest(lambda p, v: seen.append(p), th.Event(), opener, down_secs=0.6, up_secs=0.6, streams=2)
    assert res["ping"] >= 0 and res["down"] > 0 and res["up"] > 0 and not res["stopped"]
    assert {"ping", "down", "up"} <= set(seen)
    ev = th.Event()
    ev.set()
    stopped = tx.run_speedtest(lambda p, v: None, ev, opener, down_secs=0.3, up_secs=0.3)
    assert stopped.get("stopped") is True

    def broken(url, data=None, timeout=10):
        raise OSError("kein Netz")
    assert "kein Netz" in tx.run_speedtest(lambda p, v: None, th.Event(), broken)["error"]
    assert tx.fmt_mbit(12_500_000) == "100.0 Mbit/s"


# ---- Drucker reparieren ------------------------------------------------------------------

def test_printer_fix_helpers(tx, tmp_path):
    v = tx.parse_lpstat_v("device for HP_LaserJet: ipp://192.168.1.5/ipp/print\ndevice for PDF: cups-pdf:/\n")
    assert v == {"HP_LaserJet": "ipp://192.168.1.5/ipp/print"} or v["HP_LaserJet"].startswith("ipp://")
    assert tx.parse_lpstat_v("") == {}
    bad, advice = tx.cups_error_advice(["I [x] ok", "E [Job 5] Filter failed", "E [Job 5] gs: error"])
    assert bad and "Ghostscript" in advice
    assert "cups-filters" in tx.cups_error_advice(["E [Job 1] cfFilterPDFToPDF failed"])[1]
    assert tx.cups_error_advice(["I [Job 1] Started"]) == ([], "")
    noise = ["W [x] CreateProfile failed: org.freedesktop.DBus.Error.ServiceUnknown:The name is not activatable",
             "E [x] [Client 3] Returning IPP client-error-bad-request for Create-Printer-Subscriptions (ipp://localhost/)",
             "W [x] Printer drivers are deprecated and will stop working in a future version of CUPS."]
    assert tx.cups_error_advice(noise) == ([], "")                                     # Rauschen wird nicht markiert
    bad, advice = tx.cups_error_advice(noise + ["W [x] [Job 138] Der Drucker ist beschäftigt.",
                                                "W [x] [Job 126] Der Drucker ist derzeit nicht erreichbar."])
    assert len(bad) == 2 and "Verbindungsproblem" in advice and "Ghostscript" not in advice
    for name in ("ghostscript-10.05.0-1-x86_64.pkg.tar.zst", "ghostscript-10.04.0-2-x86_64.pkg.tar.zst",
                 "cups-filters-2.0.1-1-x86_64.pkg.tar.zst", "firefox-130-1-x86_64.pkg.tar.zst", "ghostscript-x.pkg.tar.zst"):
        (tmp_path / name).write_text("x")
    os.utime(tmp_path / "ghostscript-10.04.0-2-x86_64.pkg.tar.zst", (1, 1))
    got = tx.cached_pkg_versions(cache=str(tmp_path))
    assert [(d["pkg"], d["version"]) for d in got] == [("cups-filters", "2.0.1-1"), ("ghostscript", "10.05.0-1"),
                                                       ("ghostscript", "10.04.0-2")]       # neuere zuerst, firefox ignoriert
    ok = tx.printer_queue_cmd("HP", "ipp://10.0.0.2/ipp/print", "HP-ipp")
    assert ok == ["lpadmin", "-p", "HP-ipp", "-E", "-v", "ipp://10.0.0.2/ipp/print", "-m", "everywhere"]
    assert tx.printer_queue_cmd("HP", "cups-pdf:/", "x") is None and tx.printer_queue_cmd("HP", "ipp://a/b", "a;b") is None
    assert tx.printer_queue_cmd("HP", "ipp://a/b c", "ok") is None


# ---- Stromverbrauch -------------------------------------------------------------------------

def test_estimate_power_and_meter(tx):
    e = tx.estimate_power(10.0, 30.0, 45.0, "Discharging", True)
    assert e["source"] == "measured" and e["total"] == 45.0                      # Akku-Messung gewinnt
    e = tx.estimate_power(10.0, 30.0, 20.0, "Charging", True)
    assert e["source"] == "estimate" and e["total"] == 52.0 and e["charging"] == 20.0     # 10 + 30 + 12 Grundlast
    assert tx.estimate_power(10.0, None, None, "", False)["total"] == 45.0       # Desktop: Grundlast 35 W
    assert tx.estimate_power(10.0, None, None, "", False, base_w=20)["total"] == 30.0
    assert tx.estimate_power(None, None, None, "", False)["total"] is None
    m = tx.PowerMeter({"2026-12-10": 500, "kaputt": 1, "2026-12-11": "x", "2026-12-12": -3})
    assert m.days == {"2026-12-10": 500.0}                                        # Unsinn wird verworfen
    base = tx.datetime(2026, 12, 14, 12, 0, 0).timestamp()
    m.add(100, base)
    m.add(100, base + 3600 - 1)                                                   # Lücke > 30 s: zählt nicht
    assert m.days.get("2026-12-14") is None
    m.add(100, base + 3600 - 1 + 10)
    assert abs(m.days["2026-12-14"] - 100 * 10 / 3600) < 1e-6
    m.add(None, base + 5000)
    m.add(60, base + 5010)
    assert abs(m.days["2026-12-14"] - 100 * 10 / 3600) < 1e-6                     # nach None neu anfangen
    m.days["2026-12-14"] = 2000.0
    assert abs(m.kwh(1, now=base) - 2.0) < 1e-9 and abs(m.kwh(7, now=base + 86400) - 2.5) < 1e-9
    assert m.kwh(1, now=base + 86400 * 3) == 0
    assert len(tx.PowerMeter({f"2026-01-{d:02d}": 1 for d in range(1, 29)}).trimmed(keep=5)) == 5


def test_measure_latency_discards_connection_setup(tx):
    import threading as th
    calls = []

    class Resp:
        def read(self):
            return b""

    class Conn:
        def __init__(self):
            self.n = 0

        def request(self, *a, **k):
            self.n += 1
            if self.n == 1:
                tx.time.sleep(0.2)                               # Verbindungsaufbau: langsam
            calls.append(self.n)

        def getresponse(self):
            return Resp()

        def close(self):
            calls.append("closed")
    seen = []
    pings = tx.measure_latency(lambda p, v: seen.append(v), th.Event(), count=4, conn_factory=lambda host: Conn())
    assert len(pings) == 4 and max(pings) < 100 and calls[-1] == "closed"        # die 200 ms des ersten Aufrufs zählen nicht
    assert len(seen) == 4


# ---- Drucker verwalten ------------------------------------------------------------------

def test_printer_manager_parsers(tx):
    pr, d = tx.parse_lpstat_printers(
        "printer HP_Laser is idle.  enabled since Mon 14 Dec 2026 10:00:00 AM CET\n"
        "printer Buero now printing Buero-12.  enabled since Mon\n"
        "printer Alt disabled since Mon 14 Dec 2026 - Paused\nsystem default destination: HP_Laser\n")
    assert [(p["name"], p["enabled"], p["state"]) for p in pr] == [("HP_Laser", True, "bereit"), ("Buero", True, "druckt"),
                                                                    ("Alt", False, "pausiert")] and d == "HP_Laser"
    assert tx.parse_lpstat_printers("") == ([], "")
    dev = tx.parse_lpinfo_devices("network http\nnetwork ipp\ndirect hp\ndirect usb://HP/LaserJet%20P1102?serial=ABC\n"
                                  "network socket://10.0.0.5:9100\nnetwork ipp://dup/ipp/print\n",
                                  "ipp://dup/ipp/print\nipps://neu.local:631/ipp/print\n")
    uris = [d["uri"] for d in dev]
    assert uris == ["usb://HP/LaserJet%20P1102?serial=ABC", "socket://10.0.0.5:9100", "ipp://dup/ipp/print",
                    "ipps://neu.local:631/ipp/print"]                              # keine Platzhalter, keine Doppelten
    assert dev[0]["kind"] == "USB" and "LaserJet P1102" in dev[0]["label"]
    assert tx.printer_add_cmd("HP", "ipp://a/b", "everywhere") == ["lpadmin", "-p", "HP", "-E", "-v", "ipp://a/b", "-m", "everywhere"]
    assert tx.printer_add_cmd("HP", "ipp://a/b", "drv:///sample.drv/generic.ppd")[-1].startswith("drv:///")
    for bad in (("a b", "ipp://a/b", "everywhere"), ("HP", "file:///etc/passwd", "everywhere"),
                ("HP", "ipp://a/b", "-o evil"), ("HP", "ipp://a/b", "drv:///x;rm")):
        assert tx.printer_add_cmd(*bad) is None


def test_printer_accepting_and_description(tx):
    assert tx.parse_lpstat_accepting("XP-342 accepting requests since Mon\nAlt not accepting requests since Tue - Paused\n") == {
        "XP-342": True, "Alt": False}
    assert tx.printer_description_cmd("XP-342", "Büro Drucker") == ["lpadmin", "-p", "XP-342", "-D", "Büro Drucker"]
    for bad in (("a b", "x"), ("XP", ""), ("XP", "x" * 81), ("XP", "a\nb")):
        assert tx.printer_description_cmd(*bad) is None


def test_printer_host_url_and_lpoptions(tx):
    assert tx.printer_host("ipp://192.168.1.50:631/ipp/print") == "192.168.1.50"
    assert tx.printer_host("ipps://drucker.local/ipp/print") == "drucker.local"
    assert tx.printer_host("socket://10.0.0.5:9100") == "10.0.0.5"
    assert tx.printer_host("http://user:pw@host.lan:80/x") == "host.lan"
    assert tx.printer_host("ipp://[fe80::1]:631/ipp") == "[fe80::1]"
    assert tx.printer_host("usb://HP/LaserJet") == "" and tx.printer_host("dnssd://X._ipp._tcp.local/") == ""
    assert tx.printer_web_url("192.168.1.50") == "http://192.168.1.50/" and tx.printer_web_url("a b") is None
    assert tx.printer_web_url("x/../y") is None and tx.printer_web_url("") is None
    opts = tx.parse_lpoptions("PageSize/Media Size: Letter *A4 Custom.WxH\nDuplex/2-Sided: *None DuplexNoTumble\n"
                              "Single/Nur eins: *Only\nColorModel/Color: *Gray RGB\nquatsch\n")
    assert [o["key"] for o in opts] == ["PageSize", "Duplex", "ColorModel"]              # Reihenfolge nach Wichtigkeit
    assert opts[0]["choices"] == ["Letter", "A4"] and opts[0]["default"] == "A4" and opts[0]["label"] == "Media Size"
    assert tx.printer_option_cmd("HP", "PageSize", "A4") == ["lpadmin", "-p", "HP", "-o", "PageSize=A4"]
    assert tx.printer_option_cmd("HP", "a=b", "x") is None and tx.printer_option_cmd("HP", "k", "x y") is None


def test_restart_plasmashell_clears_cache_and_prefers_kquitapp(tx, tmp_path, monkeypatch):
    monkeypatch.setattr(tx.time, "sleep", lambda s: None)
    cache = tmp_path / "qmlcache"
    cache.mkdir()
    (cache / "x.qmlc").write_text("alt")

    class R:
        def __init__(self, rc):
            self.returncode = rc
    calls, spawned = [], []

    def run_ok(cmd, **k):
        calls.append(cmd)
        return R(0)
    assert tx.restart_plasmashell(run_ok, lambda n: "/usr/bin/" + n, str(cache), lambda *a, **k: spawned.append(a[0])) is True
    assert not cache.exists() and calls == [["kquitapp6", "plasmashell"]] and spawned == [["kstart", "plasmashell"]]
    calls.clear()
    cache.mkdir()
    only_systemd = lambda n: "/usr/bin/" + n if n == "systemctl" else None      # noqa: E731
    assert tx.restart_plasmashell(run_ok, only_systemd, str(cache), lambda *a, **k: None) is True
    assert calls == [["systemctl", "--user", "restart", "plasma-plasmashell.service"]]          # Rückfall
    assert tx.restart_plasmashell(run_ok, lambda n: None, str(cache), lambda *a, **k: None) is False  # nichts verfügbar


def test_plasma_restart_possible_needs_kde_and_widgets(tx, monkeypatch):
    monkeypatch.setattr(tx.glob, "glob", lambda p: ["/usr/share/plasma/plasmoids/de.voxellab.tuxdex.updates"])
    monkeypatch.setattr(tx, "which", lambda n: "/usr/bin/" + n)
    monkeypatch.setenv("XDG_CURRENT_DESKTOP", "KDE")
    assert tx.plasma_restart_possible() is True
    monkeypatch.setenv("XDG_CURRENT_DESKTOP", "GNOME")
    assert tx.plasma_restart_possible() is False
    monkeypatch.setenv("XDG_CURRENT_DESKTOP", "KDE")
    monkeypatch.setattr(tx.glob, "glob", lambda p: [])
    assert tx.plasma_restart_possible() is False


# ---- Konfiguration exportieren / importieren ------------------------------------------------

def test_config_export_import_roundtrip_and_validation(tx, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    monkeypatch.setattr(tx, "BACKUP_FILE", str(tmp_path / "backup.json"))
    au = tx.autoupdate_lib()
    monkeypatch.setattr(au, "USER_CONFIG", str(tmp_path / "au.json"))
    tx.save_settings({"modules": {"kernel": True, "network": False}, "module_order": ["backup", "software"],
                      "module_sort": "alpha", "profile": "custom", "lang": "en", "aur_helper": "yay",
                      "update_sources": {"pacman": True, "aur": False, "flatpak": True}, "power_price": 0.42,
                      "repo": "böse/repo", "branch": "evil", "alpha_accepted": "2026"},
                     force=("modules", "module_order", "module_sort"))
    tx.backup_save({**tx.backup_load(), "keep": 3, "history": [{"x": 1}], "targets": ["/mnt/usb"]})
    data = tx.export_config(["modules", "updater", "backup", "power", "language"])
    assert set(data["sections"]) == {"modules", "updater", "backup", "power", "language"}
    assert data["sections"]["modules"]["module_sort"] == "alpha" and "history" not in data["sections"]["backup"]
    text = json.dumps(data)
    assert "böse" not in text and "evil" not in text and "alpha_accepted" not in text          # nie exportiert
    f = tmp_path / "cfg.json"
    f.write_text(text)
    # auf „frischem“ Rechner importieren
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "neu.json"))
    sections, err = tx.read_config_file(str(f))
    assert err == "" and set(sections) == {"modules", "updater", "backup", "power", "language"}
    done = tx.apply_config(sections, ["updater", "power"])                                     # nur gewählte Abschnitte
    assert set(done) == {"Updater", "Stromverbrauch"}
    st = tx.load_settings()
    assert st["aur_helper"] == "yay" and st["power_price"] == 0.42 and "module_sort" not in st and "lang" not in st
    tx.apply_config(sections, ["modules"])
    assert tx.load_settings()["module_sort"] == "alpha" and tx.load_settings()["modules"]["kernel"] is True
    assert tx.backup_load()["keep"] == 3


def test_config_import_rejects_garbage_and_sanitizes(tx, tmp_path):
    for content in ("kein json", "[]", '{"format": "andere"}', json.dumps({"format": "tuxdex-config", "sections": {}})):
        f = tmp_path / "x.json"
        f.write_text(content)
        sections, err = tx.read_config_file(str(f))
        assert sections == {} and err
    evil = {"format": "tuxdex-config", "version": 1, "sections": {
        "updater": {"aur_helper": "rm -rf /", "poll_secs": 1, "auto_check": "ja", "repo": "x/y", "update_sort": [99, True],
                    "update_sources": {"pacman": "yes", "aur": True}},
        "modules": {"modules": {"kernel": "ja", "gibtsnicht": True, "swap": True}, "module_order": ["kernel", "x", "kernel"],
                    "module_sort": "zufall", "profile": "root"},
        "backup": {"keep": "viele", "targets": ["/ok", 5], "mode": "snapshot", "history": [1]},
        "unbekannt": {"a": 1}, "autoupdate": {"pacman": "ja", "hour": 99}}}
    f = tmp_path / "e.json"
    f.write_text(json.dumps(evil))
    sections, err = tx.read_config_file(str(f))
    assert err == ""
    assert sections["updater"] == {"update_sources": {"aur": True}}                            # alles Ungültige fällt weg
    assert sections["modules"]["modules"] == {"swap": True, "update": True} and sections["modules"]["module_order"] == ["kernel"]
    assert "module_sort" not in sections["modules"] and "profile" not in sections["modules"]
    assert sections["backup"] == {"mode": "snapshot"} and "unbekannt" not in sections
    assert sections["autoupdate"]["pacman"] is False and sections["autoupdate"]["hour"] == 4


# ---- Konsole ---------------------------------------------------------------------------------

def test_terminal_config_themes_and_keys(tx):
    cfg = tx.term_config({})
    assert cfg["theme"] == "Tuxdex Dark" and cfg["size"] == 11 and cfg["cursor"] == "block"
    for name in tx.TERM_THEMES:                                                       # jedes Theme ist vollständig
        t = tx.term_theme(name)
        assert len(t["palette"]) == 16 and all(tx._HEX.match(c) for c in t["palette"] + [t["bg"], t["fg"], t["cursor"], t["selection"]])
    bad = tx.term_config({"terminal": {"theme": "gibtsnicht", "size": 999, "cursor": "x", "scrollback": 5, "bg_image": 5,
                                       "custom": {"bg": "rot", "fg": "#112233", "palette": ["#fff"] * 3}}})
    assert bad["theme"] == "Tuxdex Dark" and bad["size"] == 40 and bad["cursor"] == "block" and bad["scrollback"] == 100
    assert bad["bg_image"] == "" and bad["custom"] == {"fg": "#112233"}
    mine = tx.term_config({"terminal": {"theme": "Eigenes", "custom": {"bg": "#101010", "palette": ["#000000"] * 16}}})
    col = tx.term_colors(mine)
    assert col["bg"] == "#101010" and col["fg"] == tx.term_theme("Tuxdex Dark")["fg"] and col["palette"][3] == "#000000"
    K = tx.Qt
    assert tx.term_key_bytes(K.Key_Up, "") == b"\x1b[A" and tx.term_key_bytes(K.Key_Up, "", app_cursor=True) == b"\x1bOA"
    assert tx.term_key_bytes(K.Key_Left, "", ctrl=True) == b"\x1b[1;5D" and tx.term_key_bytes(K.Key_Delete, "") == b"\x1b[3~"
    assert tx.term_key_bytes(K.Key_Return, "\r") == b"\r" and tx.term_key_bytes(K.Key_Backspace, "\x7f") == b"\x7f"
    assert tx.term_key_bytes(K.Key_C, "\x03", ctrl=True) == b"\x03"                   # Strg+C = Abbruch
    assert tx.term_key_bytes(K.Key_A, "a", alt=True) == b"\x1ba" and tx.term_key_bytes(K.Key_Adiaeresis, "ä") == "ä".encode()
    assert tx.term_key_bytes(K.Key_F5, "") == b"\x1b[15~" and tx.term_key_bytes(K.Key_F1, "") == b"\x1bOP"
    assert tx.term_key_bytes(K.Key_Shift, "") == b""                                  # reine Umschalttaste sendet nichts


def test_terminal_sessions_are_validated(tx, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    tx.save_settings({"terminal_sessions": {"Arbeit": [{"cwd": "/tmp"}, {"cwd": 5}, "x"], "leer": [],
                                            "kaputt": "x"}})
    assert tx.term_sessions() == {"Arbeit": [{"cwd": "/tmp"}]}


def test_plasmoid_fingerprint_changes_only_with_widget_files(tx, tmp_path, monkeypatch):
    root = tmp_path / "de.voxellab.tuxdex.updates"
    (root / "contents/ui").mkdir(parents=True)
    (root / "contents/ui/main.qml").write_text("A")
    monkeypatch.setattr(tx, "PLASMOID_GLOB", str(tmp_path / "de.voxellab.tuxdex.*"))
    a = tx.plasmoid_fingerprint()
    assert a == tx.plasmoid_fingerprint()
    (root / "contents/ui/main.qml").write_text("B")
    assert a != tx.plasmoid_fingerprint()


def test_start_request_from_widget(tx):
    assert tx.start_request(["--page", "update"]) == ("update", False)
    assert tx.start_request(["--update-now"]) == ("update", True)
    assert tx.start_request(["--page", "boese"]) == (None, False)
    assert tx.start_request([]) == (None, False)


def test_update_panel_save_keeps_changes_from_other_pages(tx, tmp_path, monkeypatch):
    import copy
    import types
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    tx.save_settings({"update_sources": {"pacman": True, "aur": True, "flatpak": True}, "repo": "a/b"})
    panel = types.SimpleNamespace(settings=tx.load_settings())
    panel._snapshot = copy.deepcopy(panel.settings)                  # Kopie beim Start (alle Quellen an)
    tx.save_settings({"update_sources": {"pacman": True, "aur": False, "flatpak": True}})   # Nutzer wählt AUR ab
    panel.settings["repo"] = "x/y"                                   # das Panel ändert nur das Repository
    tx.UpdatePanel._save(panel)
    st = tx.load_settings()
    assert st["repo"] == "x/y" and st["update_sources"]["aur"] is False   # Auswahl bleibt erhalten


def test_module_groups_cover_every_module_once(tx):
    keys = [m[0] for m in tx.MODULES]
    grouped = [k for _g, _n, ks in tx.MODULE_GROUPS for k in ks]
    assert sorted(grouped) == sorted(keys) and len(grouped) == len(set(grouped))       # jedes Modul genau einmal
    got = tx.grouped_order(["backup", "update", "network"])
    assert [g for g, _n, _k in got] == ["system", "net"] and got[0][2] == ["backup", "update"]   # Reihenfolge bleibt im Bereich
    assert tx.grouped_order(["update", "neues_modul"])[-1] == ("other", "Weitere", ["neues_modul"])


def test_dash_pack_and_config(tx):
    assert tx.dash_pack([(2, 1), (2, 1), (2, 2), (1, 1)], 4) == [(0, 0), (2, 0), (0, 1), (2, 1)]      # füllt Lücken der Reihe nach
    assert tx.dash_pack([(9, 1)], 3) == [(0, 0)]                                                      # zu breit → auf Spalten begrenzt
    assert tx.dash_pack([], 4) == []
    cfg = tx.dash_config({"dash": {"cols": 99, "cell": 5, "tile": "riesig", "widgets": [
        {"type": "clock", "w": 40, "h": 2}, {"type": "nope"}, {"type": "command", "label": "x" * 50, "command": "ls\nrm -rf x"},
        "kaputt"]}})
    assert cfg["cols"] == 12 and cfg["cell"] == 60 and cfg["tile"] == "medium"                      # Unsinn wird begrenzt
    assert [w["type"] for w in cfg["widgets"]] == ["clock", "command"] and cfg["widgets"][0]["w"] == 12
    assert len(cfg["widgets"][1]["label"]) == 24 and "\n" not in cfg["widgets"][1]["command"]
    assert tx.dash_config({})["widgets"] == [] and tx.dash_config({"dash": "x"})["cols"] == 6


def test_expert_profile_enables_modules_added_later(tx):
    assert tx.module_enabled("gaming", {"profile": "expert"}) and tx.module_enabled("tuning", {"profile": "expert", "modules": {}})
    assert not tx.module_enabled("gaming", {"profile": "expert", "modules": {"gaming": False}})      # ausdrückliche Wahl bleibt
    assert not tx.module_enabled("gaming", {"profile": "normal"}) and not tx.module_enabled("gaming", {})
