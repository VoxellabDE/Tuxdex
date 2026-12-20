# SPDX-License-Identifier: GPL-3.0-or-later
"""Start-Test: Jedes Modul wird einmal ohne Bildschirm aufgebaut – in beiden Sprachen.
Fängt Abstürze beim Öffnen eines Tabs (Tippfehler, umbenannte Funktionen, falsche Datenformen)."""
import json
import os
import time

import pytest


def _pump(app, secs):
    end = time.time() + secs
    while time.time() < end:
        app.processEvents()
        time.sleep(0.02)


def _internal_errors(tx):
    """Fehler-Einträge aus dem Protokoll (dorthin schreibt Tuxdex Ausnahmen aus Rückmeldungen und Threads)."""
    try:
        with open(tx.LOG_FILE, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return ""
    return "\n".join(part for part in text.split("FEHLER in ")[1:])


@pytest.mark.parametrize("lang", ["de", "en"])
def test_all_modules_build(tx, qapp, errors, lang):
    tx.set_language(lang)
    before = _internal_errors(tx)
    win = tx.MainWindow()
    try:
        assert set(win.page_classes) == {m[0] for m in tx.MODULES}, "page_classes und MODULES passen nicht zusammen"
        for key, _label, _color in tx.MODULES:
            page = win.page(key)
            assert page is not None, key
            _pump(qapp, 0.4)           # Hintergrund-Abfragen des Tabs dürfen zurückmelden
        win.open_settings()
        _pump(qapp, 2.0)
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.2)
    assert not errors, "Ausnahmen beim Aufbau:\n" + "\n".join(errors)
    new = _internal_errors(tx)[len(before):]
    assert not new, "Interne Fehler (Protokoll):\n" + new


def test_every_module_is_described(tx):
    keys = {m[0] for m in tx.MODULES}
    assert keys == set(tx.MODULE_INFO), "MODULE_INFO fehlt für: " + ", ".join(sorted(keys ^ set(tx.MODULE_INFO)))
    assert tx.MODULES_CORE <= keys and tx.MODULES_OFF_BY_DEFAULT <= keys


def test_swallowed_programming_error_reaches_the_log(tx, qapp, tmp_path, monkeypatch):
    """Nachgestellt: der Fehler aus 1.6.1.5 (Liste statt Wörterbuch im Software-Tab). Der Tab fängt ihn ab und
    zeigt nur einen Hinweis – im Protokoll muss er trotzdem als FEHLER stehen, sonst sieht ihn der Start-Test nie."""
    stub = tmp_path / "bin"
    stub.mkdir()
    (stub / "pacman").write_text("#!/bin/sh\necho firefox\n")
    (stub / "pacman").chmod(0o755)
    monkeypatch.setenv("PATH", f"{stub}:{os.environ['PATH']}")
    monkeypatch.setattr(tx, "LOG_FILE", str(tmp_path / "tuxdex.log"))
    monkeypatch.setattr(tx, "_LOG_SEEN", set())
    monkeypatch.setattr(tx, "pacman_repos", lambda: [("core", "https://example.invalid")])

    class App:
        priv = None
    tab = tx.SoftwareTab(App())
    try:
        end = time.time() + 15
        while tab.loading and time.time() < end:
            _pump(qapp, 0.1)
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)
    assert "FEHLER in SoftwareTab.refresh_list.worker" in _internal_errors_raw(tx)


def _internal_errors_raw(tx):
    try:
        with open(tx.LOG_FILE, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def _run_and_wait(tx, qapp, cmd, log):
    done = []
    tx.run_streaming(cmd, log, clear_first=False, on_done=done.append)
    end = time.time() + 10
    while not done and time.time() < end:
        _pump(qapp, 0.05)
    assert done == [1]


def test_hidden_commands_never_reach_the_log_with_arguments(tx, qapp, tmp_path, monkeypatch):
    """Befehle ohne Ausgabefeld tragen Vertrauliches (z. B. die Mullvad-Kontonummer als Argument)."""
    monkeypatch.setattr(tx, "LOG_FILE", str(tmp_path / "tuxdex.log"))
    _run_and_wait(tx, qapp, ["false", "1234567890123456"], None)
    text = _internal_errors_raw(tx)
    assert "Exit-Code 1: false (Argumente nicht protokolliert)" in text
    assert "1234567890123456" not in text
    view = tx.LogView(80)
    try:
        _run_and_wait(tx, qapp, ["false", "sichtbar"], view)      # läuft sichtbar mit → darf ins Protokoll
    finally:
        view.deleteLater()
    assert "Exit-Code 1: false sichtbar" in _internal_errors_raw(tx)


def test_update_list_shrinks_while_updating(tx, qapp, tmp_path, monkeypatch):
    """Während des Updates verschwinden installierte Pakete aus der Tabelle, der Zähler sinkt, der Balken steigt."""
    tx.set_language("de")
    monkeypatch.setattr(tx, "UPDATE_CACHE", str(tmp_path / "cache.json"))
    monkeypatch.setattr(tx, "LOG_FILE", str(tmp_path / "tuxdex.log"))

    class Status:
        def text(self):
            return ""

    class App:
        status = Status()
        counts = []

        def show_sys_updates(self, n, important):
            self.counts.append(n)

        def set_status(self, text):
            pass
    app = App()
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    monkeypatch.setattr(tx, "which", lambda n: n == "flatpak")        # Flatpak „installiert“, damit die Zeile sichtbar ist
    tab = tx.UpdaterTab(app)
    try:
        _pump(qapp, 0.2)
        tab.checked_at = time.time()
        tab.updates = [{"source": "Pacman", "name": n, "old": "1-1", "new": "2-1", "kind": ""}
                       for n in ("alpha", "beta", "gamma")] + \
                      [{"source": "Flatpak", "name": "org.x.App", "old": "—", "new": "1", "kind": ""}]
        tab._render()
        assert tab.table.rowCount() == 4
        tab._run_names = {"alpha", "beta", "gamma"}
        tab._run_total, tab._run_done = 3, 0
        tab.run = object()                                   # „Update läuft“
        tab._on_update_line("(1/3) checking package integrity")
        assert tab.sig_state == "checking"
        tab._on_update_line("(2/3) upgrading beta                [####] 100%")
        assert tab.sig_state == "ok"                          # Paket wird installiert → Signaturen waren gültig
        tab._flush_render()
        assert [tab.table.item(r, 0).text() for r in range(tab.table.rowCount())] == ["alpha", "gamma", "org.x.App"]
        assert "1 von 3" in tab.badge.text() and app.counts[-1] == 3
        tab._on_update_line("(3/3) upgrading beta")           # dasselbe Paket nicht doppelt zählen
        assert tab._run_done == 1
        tab._on_update_line("error: alpha: signature from \"X\" is unknown trust")
        assert tab.sig_state == "failed" and "unknown trust" in tab.sig_detail
        assert not tab.btn_keyring.isHidden()                 # Behebung wird angeboten
    finally:
        tab.run = None
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_tab_order_follows_settings(tx, qapp, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "load_settings", lambda: {"module_order": ["backup", "software"]})
    win = tx.MainWindow()
    try:
        keys = [m[0] for m in tx.MODULES]
        layout = win._tab_layout
        shown = [keys[win.tabs.index(layout.itemAt(i).widget())] for i in range(layout.count())
                 if layout.itemAt(i).widget() in win.tabs]
        flat = [k for _g, _n, ks in tx.grouped_order() for k in ks]
        assert shown == flat and len(shown) == len(keys) and shown[0] == "backup"        # Bereiche, darin die eigene Reihenfolge
        assert win.first_tab_index() == keys.index("backup")
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_monitor_graphs_show_min_avg_max_and_server(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "UPDATE_CACHE", str(tmp_path / "cache.json"))

    class App:
        def show_sys_updates(self, n, important):
            pass

        def set_status(self, text):
            pass
    tab = tx.UpdaterTab(App())
    try:
        _pump(qapp, 0.2)
        tab.monitor_box.show()
        for net, disk, srv in ((0, 100, None), (2 * 1024 * 1024, 5 * 1024 * 1024, "geo.mirror.pkgbuild.com"),
                               (6 * 1024 * 1024, 1024 * 1024, None)):
            tab._on_monitor_sample(net, disk, srv)
        assert "Min 2.0 MiB/s" in tab.g_net.stats.text() and "Max 6.0 MiB/s" in tab.g_net.stats.text()
        assert tab.g_net.now.text() == "6.0 MiB/s"
        assert tab.last_server == "geo.mirror.pkgbuild.com"           # bleibt stehen, auch wenn ein Tick keinen Server fand
        assert "geo.mirror.pkgbuild.com" in tab.server_label.text()
        tab.resize(1200, 700)
        tab.grab()                                                    # Zeichnen darf nicht abstürzen
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_update_monitor_samples_and_stops(tx, qapp, monkeypatch):
    got = []
    mon = tx.UpdateMonitor(lambda a, b, c: got.append((a, b, c)))
    monkeypatch.setattr(tx, "internet_route_dev", lambda: None)
    counter = {"n": 0}

    def fake_net():
        counter["n"] += 1
        return {"lo": (0, 0), "eth0": (counter["n"] * 1000, 0)}
    monkeypatch.setattr(tx, "net_counters", fake_net)
    monkeypatch.setattr(tx, "disk_counters", lambda: (0, counter["n"] * 500))
    monkeypatch.setattr(tx, "_cmd_out", lambda *a, **k: "")
    monkeypatch.setattr(tx, "mirror_hosts", lambda limit=10: [])
    mon.start()
    try:
        _pump(qapp, 3.5)
    finally:
        mon.stop()
    n = len(got)
    assert n >= 2, got
    assert all(a > 0 and b > 0 and c is None for a, b, c in got)
    _pump(qapp, 1.5)
    assert len(got) <= n + 1                                          # nach stop() kommen keine Messwerte mehr


def test_module_list_drag_and_drop(tx, qapp):
    """Zeile per (nachgestelltem) Drag & Drop verschieben: Lücke aus der Mausposition, Linie, neue Reihenfolge."""
    from PySide6.QtCore import QMimeData, QPointF, Qt
    from PySide6.QtGui import QDragMoveEvent, QDropEvent
    from PySide6.QtWidgets import QLabel as PlainLabel
    got = []
    lst = tx.ModuleList(got.append)
    for k in ("a", "b", "c", "d"):
        w = PlainLabel(k)
        w.setFixedHeight(40)
        lst.add_row(k, w)
    lst.resize(300, 200)
    lst.show()
    _pump(qapp, 0.2)
    try:
        assert lst.order() == ["a", "b", "c", "d"]
        ys = {k: lst.rows[k].geometry().center().y() for k in lst.order()}
        assert lst.gap_at(ys["a"] - 20) == 0 and lst.gap_at(ys["b"] + 1) == 2 and lst.gap_at(ys["d"] + 30) == 4

        mime = QMimeData()
        mime.setData(tx.MODULE_MIME, b"a")

        def event(cls, y):
            return cls(QPointF(50, y), Qt.MoveAction, mime, Qt.LeftButton, Qt.NoModifier)
        lst.dragMoveEvent(event(QDragMoveEvent, ys["c"] + 5))          # direkt: Qt liefert Drag-Ereignisse ohne echte Maus nicht aus
        assert lst._gap == 3                                          # zwischen c und d → Linie dort
        lst.dropEvent(event(QDropEvent, ys["c"] + 5))
        assert got == [["b", "c", "a", "d"]] and lst._gap is None
        lst.place(got[-1])
        assert lst.order() == ["b", "c", "a", "d"]
        lst.move_by("a", -1)                                           # Tastatur: Alt + ↑
        assert got[-1] == ["b", "a", "c", "d"]
        lst.commit("b", 1)                                             # Loslassen auf der eigenen Stelle
        assert len(got) == 2                                           # → keine Änderung, kein Speichern
    finally:
        lst.close()
        lst.deleteLater()


def test_settings_module_order_is_saved_and_applied(tx, qapp, monkeypatch, tmp_path):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    win = tx.MainWindow()
    try:
        page = win.settings_page
        order = tx.module_order()
        page.mod_list.commit(order[-1], 0)                             # letztes Modul ganz nach vorn ziehen
        assert tx.module_order()[0] == order[-1]
        layout = win._tab_layout
        keys = [m[0] for m in tx.MODULES]
        shown = [keys[win.tabs.index(layout.itemAt(i).widget())] for i in range(layout.count())
                 if layout.itemAt(i).widget() in win.tabs]
        assert shown == [k for _g, _n, ks in tx.grouped_order() for k in ks]
        grp = next(ks for _g, _n, ks in tx.grouped_order() if order[-1] in ks)
        assert grp[0] == order[-1]                                     # Leiste folgt sofort (ganz vorn in seinem Bereich)
        assert page.mod_list.order()[0] == order[-1]                   # Liste in den Einstellungen auch
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_dashboard_is_start_menu_and_modules_get_a_sidebar(tx, qapp, monkeypatch, tmp_path):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    tx.save_settings({"module_order": ["backup", "software"]}, force=("module_order",))
    win = tx.MainWindow()
    try:
        win.resize(1240, 900)
        win.show()
        _pump(qapp, 0.3)
        keys = [m[0] for m in tx.MODULES]
        assert tx.nav_mode() == "dashboard"
        assert win.stack.currentWidget() is win.dash                      # Start im Dashboard
        assert win.sidebar.isHidden() and win.b_back.isHidden()           # dort gibt es keine Seitenleiste
        order = list(win.dash.tiles)
        assert order == [k for _g, _n, ks in tx.grouped_order() for k in ks if tx.module_enabled(k)]   # Bereiche + Reihenfolge
        assert set(order) == {k for k in keys if tx.module_enabled(k)}
        assert all(t.icon.pixmap() and not t.icon.pixmap().isNull() for t in win.dash.tiles.values())

        win.dash.tiles["software"]._on_click()                            # Klick → Modul öffnet sich
        assert win.stack.currentIndex() == keys.index("software")
        assert not win.sidebar.isHidden()                                 # Seitenleiste mit allen Modulen
        assert win.tabs[keys.index("software")].property("selected") == "true"
        assert all(t.icon.pixmap() and not t.icon.pixmap().isNull() for t in win.tabs)
        assert win.b_home.text.text() == "Dashboard"
        win.tabs[keys.index("backup")].on_click()                         # Wechsel per Seitenleiste
        assert win.stack.currentIndex() == keys.index("backup")
        win.b_home.on_click()                                             # Home-Knopf ganz oben
        assert win.stack.currentWidget() is win.dash and win.sidebar.isHidden()

        win.open_settings()                                               # Einstellungen: Seitenleiste da, zurück → Dashboard
        assert win.stack.currentWidget() is win.settings_page and not win.sidebar.isHidden()
        win.back_from_settings()
        assert win.stack.currentWidget() is win.dash
        assert not hasattr(win.settings_page, "nav_seg")                  # Auswahl „Tab-Leiste“ gibt es nicht mehr
        win.set_module("backup", False)
        assert "backup" not in win.dash.tiles                             # abgewähltes Modul hat keine Kachel
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_dashboard_search_finds_settings(tx, qapp, monkeypatch, tmp_path):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    hits = tx.search_settings("drucker hinzufügen")
    assert hits[0] == ("printer", "Drucker hinzufügen")                       # bester Treffer zuerst
    assert ("network", "Speedtest (Internet-Geschwindigkeit)") in tx.search_settings("speed")
    assert tx.search_settings("lüfter kurve")[0][0] == "fans" and tx.search_settings("   ") == []
    assert tx.search_settings("gibtesnicht123") == []
    assert any(k == "settings" for k, _t in tx.search_settings("sprache"))
    win = tx.MainWindow()
    try:
        win.resize(1240, 900)
        win.show()
        _pump(qapp, 0.3)
        d = win.dash
        d.search.setText("speedtest")
        assert d.results.isVisible() and not d.rows_widget.isVisible() and d.results_box.count() >= 1
        d.search.returnPressed.emit()                                         # Enter öffnet den ersten Treffer
        assert win.stack.currentWidget() is win.pages["network"] and d.search.text() == ""
        win.open_dashboard()
        d.search.setText("sprache")
        d.search.returnPressed.emit()
        assert win.stack.currentWidget() is win.settings_page
        win.open_dashboard()
        d.search.setText("zzzzzz")
        assert d.results_box.count() == 1 and d.hits == []                        # „Nichts gefunden“
        d.search.setText("")
        assert d.rows_widget.isVisible() and not d.results.isVisible()
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_every_module_has_an_icon(tx):
    assert set(tx.MODULE_ICONS) == {m[0] for m in tx.MODULES}
    for key, svg in tx.MODULE_ICONS.items():
        px = tx.icon_pixmap(svg.replace("{c}", "#ffffff"), 32)
        assert not px.isNull()
        img = px.toImage()
        assert any(img.pixelColor(x, y).alpha() > 0 for x in range(32) for y in range(32)), f"Symbol {key} ist leer"


def test_fans_tab_shows_fake_hardware_and_builds_valid_config(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "CACHE_DIR", str(tmp_path))

    class App:
        priv = None
    tab = tx.FansTab(App())
    try:
        tab.resize(1000, 900)
        tab.show()
        _pump(qapp, 0.4)
        assert [f["id"] for f in tab.fans] == ["nct6798:0:pwm1"] and tab.fans[0]["controllable"]
        assert tab.fan_cb.count() == 1 and tab.sensor_cb.currentData() == "k10temp:0:temp1_input"
        assert not tab.p_ctl.isHidden() and tab.p_none.isHidden()
        assert tab.fan_rows["nct6798:0:pwm1"][0].text() == "1200 U/min"
        assert "55 °C" in tab.temp_rows["k10temp:0:temp1_input"].text()

        tab.mode_seg.btns[2].click()                                   # Kurve
        assert not tab.curve_box.isHidden() and tab.manual_box.isHidden()
        entry = tab._build_entry()
        cfg = tab.fl.validate_config({"fans": [entry]})                # was die Oberfläche baut, muss der Dienst akzeptieren
        assert cfg["fans"][0]["mode"] == "curve" and cfg["fans"][0]["sensor"] == "k10temp:0:temp1_input"

        tab.mode_seg.btns[1].click()
        tab.slider.setValue(42)
        assert tab._build_entry() == {"fan": "nct6798:0:pwm1", "mode": "manual", "pct": 42}

        steps = tab._write_steps(cfg)                                  # Speichern und Dienst starten, beides als root
        assert steps[0]["cmd"][:2] == ["install", "-Dm644"] and steps[0]["cmd"][-1] == "/etc/tuxdex/fans.json"
        assert steps[1]["cmd"] == ["systemctl", "enable", "--now", "tuxdex-fans.service"]
        assert all(s["needs_sudo"] for s in steps)
        assert json.loads(open(steps[0]["cmd"][2]).read())["fans"][0]["fan"] == "nct6798:0:pwm1"
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_curve_editor_keeps_curve_rising(tx, qapp):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    ed = tx.CurveEditor()
    ed.resize(600, 300)
    ed.show()
    _pump(qapp, 0.1)
    ed.set_points([[30, 20], [50, 40], [70, 80]])

    def mouse(kind, temp, pct, button=Qt.LeftButton):
        x, y = ed._to_px(temp, pct)
        buttons = button if kind == QEvent.MouseMove else Qt.NoButton
        return QMouseEvent(kind, QPointF(x, y), QPointF(x, y), button, buttons, Qt.NoModifier)
    changes = []
    ed.changed.connect(lambda: changes.append(1))
    ed.mousePressEvent(mouse(QEvent.MouseButtonPress, 50, 40))
    ed.mouseMoveEvent(mouse(QEvent.MouseMove, 50, 10))                 # Punkt zu tief ziehen: bleibt auf der Höhe des Vorgängers
    assert ed.get_points()[1] == [50, 20]
    ed.mouseMoveEvent(mouse(QEvent.MouseMove, 90, 99))                 # zu weit nach rechts / oben: bleibt vor dem Nachfolger
    assert ed.get_points()[1][0] == 69 and ed.get_points()[1][1] <= 80
    ed.mouseReleaseEvent(mouse(QEvent.MouseButtonRelease, 69, 80))
    assert changes
    ed.mouseDoubleClickEvent(mouse(QEvent.MouseButtonDblClick, 40, 30))  # Doppelklick fügt einen Punkt auf der Kurve ein
    assert len(ed.points) == 4 and [p[0] for p in ed.points] == sorted(p[0] for p in ed.points)
    ed.mousePressEvent(mouse(QEvent.MouseButtonPress, 30, 20, Qt.RightButton))   # Rechtsklick entfernt
    assert len(ed.points) == 3
    ed.grab()                                                          # Zeichnen darf nicht abstürzen
    ed.deleteLater()


def test_fans_tab_profile_for_laptops(tx, qapp, tmp_path, monkeypatch):
    """Notebook ohne PWM, aber mit Energieprofil: Profil wählen und (optional) bei jedem Start wieder setzen."""
    tx.set_language("de")
    monkeypatch.setattr(tx, "CACHE_DIR", str(tmp_path))
    monkeypatch.setattr(tx.os.path, "exists", lambda p, _e=tx.os.path.exists: True if p == tx.FAN_UNIT_FILE else _e(p))
    monkeypatch.setattr(tx, "which", lambda name: True if name == "systemctl" else tx.shutil.which(name))

    class App:
        priv = None
    tab = tx.FansTab(App())
    ran = []
    tab._run = lambda steps, text: ran.append((steps, text))
    try:
        tab.resize(1000, 900)
        tab.show()
        _pump(qapp, 0.3)
        assert not tab.p_prof.isHidden()
        assert [tab.prof_cb.itemData(i) for i in range(tab.prof_cb.count())] == ["quiet", "balanced", "performance"]
        assert "Ausgewogen (balanced)" in tab.prof_now.text()
        assert "Energieprofil (platform_profile): balanced" in tab.diag_label.text()

        tab.prof_cb.setCurrentIndex(0)
        tab.cb_prof_persist.setChecked(False)
        tab.apply_profile()                                           # nur jetzt setzen: ein einziger root-Befehl
        steps, text = ran[-1]
        assert len(steps) == 1 and steps[0]["needs_sudo"] and steps[0]["cmd"][:2] == ["sh", "-c"]
        assert "quiet" in steps[0]["cmd"][2] and tab.fl.PROFILE_PATH in steps[0]["cmd"][2]

        tab.cb_prof_persist.setChecked(True)
        tab.apply_profile()                                           # dauerhaft: zusätzlich Konfiguration + Dienst
        steps, _t = ran[-1]
        assert [s["cmd"][0] for s in steps] == ["sh", "install", "systemctl"]
        saved = json.loads(open(steps[1]["cmd"][2]).read())
        assert saved["profile"] == "quiet" and saved["fans"] == [] and tab.fl.validate_config(saved)["profile"] == "quiet"
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_updater_sources_sorting_and_links(tx, qapp, tmp_path, monkeypatch):
    """Quellen-Häkchen und Sortierung werden gespeichert, abgewählte Quellen verschwinden aus der Liste, ein Klick auf
    „Von“ öffnet den Prüf-Link, und der AUR-Helper ist wählbar."""
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    monkeypatch.setattr(tx, "UPDATE_CACHE", str(tmp_path / "cache.json"))
    monkeypatch.setattr(tx, "which", lambda n: n in ("paru", "yay", "flatpak"))
    opened = []
    monkeypatch.setattr(tx.subprocess, "Popen", lambda cmd, **k: opened.append(cmd))

    class App:
        def show_sys_updates(self, n, important):
            self.n = n

        def set_status(self, text):
            pass
    d = lambda y, m, day: tx.datetime(y, m, day).timestamp()
    ups = [
        {"source": "Pacman", "name": "screen", "old": "5.0.3-1", "new": "5.0.3-2", "kind": "", "ts": d(2026, 12, 7),
         "who": "Antonio Rojas", "url": "https://archlinux.org/packages/extra/x86_64/screen/",
         "dl": 2 * 1024 ** 2, "size": 10 * 1024 ** 2},
        {"source": "AUR", "name": "kgamma", "old": "6.7.5-1", "new": "6.7.6-1", "kind": "", "ts": d(2026, 11, 1),
         "who": "verwaist", "url": "https://aur.archlinux.org/packages/kgamma"},
        {"source": "Flatpak", "name": "com.discordapp.Discord", "old": "—", "new": "1.0.172", "kind": "",
         "ts": d(2026, 12, 4), "who": "Discord Inc.", "url": "javascript:alert(1)"},
        {"source": "AUR", "name": "paru", "old": "2.1.0-2", "new": "2.2.1-1", "kind": ""},      # Angaben noch unterwegs
    ]
    app = App()
    tab = tx.UpdaterTab(app)

    def names():
        return [tab.table.item(r, 0).text() for r in range(tab.table.rowCount())]
    try:
        tab.checked_at = time.time()
        tab.updates = [dict(u) for u in ups]
        tab._render()
        assert sorted(names()) == ["com.discordapp.Discord", "kgamma", "paru", "screen"]
        assert tab.table.item(names().index("paru"), 4).text() == "…"                 # Datum wird noch geholt
        assert tab.table.item(names().index("screen"), 4).text() == "07.12.2026"
        assert "Download gesamt: 2.0 MiB" in tab.major_note.text() and "1 AUR" not in tab.major_note.text() \
            and "AUR-Pakete" in tab.major_note.text()                                   # Summe mit AUR-Hinweis, kein Absturz

        tab.cb_aur.setChecked(False)                                                   # AUR abgewählt → aus der Liste
        assert sorted(names()) == ["com.discordapp.Discord", "screen"] and app.n == 2
        assert tx.load_settings()["update_sources"] == {"pacman": True, "aur": False, "flatpak": True}
        tab.cb_aur.setChecked(True)

        tab._sort_by(4)                                                                # nach Erscheinungsdatum, aufsteigend
        assert names()[0] == "paru" or names()[0] == "kgamma"                          # ohne Datum / ältestes zuerst
        assert names().index("kgamma") < names().index("com.discordapp.Discord") < names().index("screen")
        tab._sort_by(4)                                                                # nochmal → absteigend
        assert names().index("screen") < names().index("com.discordapp.Discord") < names().index("kgamma")
        tab._sort_by(1)                                                                # nach Quelle
        assert [tab.table.item(r, 1).text() for r in range(4)] == ["AUR", "AUR", "Flatpak", "Pacman"]
        assert tx.load_settings()["update_sort"] == [1, True]

        row = names().index("screen")
        assert tab.table.item(row, 5).data(tx.Qt.UserRole).startswith("https://archlinux.org/")
        tab._cell_clicked(row, 5)
        assert opened[-1] == ["xdg-open", "https://archlinux.org/packages/extra/x86_64/screen/"]
        before = len(opened)
        tab._cell_clicked(names().index("com.discordapp.Discord"), 5)                  # kein https → nie geöffnet
        tab._cell_clicked(row, 4)                                                      # andere Spalte → nichts
        assert len(opened) == before

        assert [tab.aur_cb.itemData(i) for i in range(tab.aur_cb.count())] == ["paru", "yay"]
        tab.check_updates = lambda silent=False: None
        tab.aur_cb.setCurrentIndex(1)
        assert tx.load_settings()["aur_helper"] == "yay" and tx.aur_helper() == "yay"
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)

    tab2 = tx.UpdaterTab(app)                                                          # neu geöffnet: alles ist noch da
    try:
        assert tab2.cb_aur.isChecked() and tab2.aur_cb.currentData() == "yay"
        assert (tab2.sort_col, tab2.sort_asc) == (1, True)
        assert tab2.table.horizontalHeader().sortIndicatorSection() == 1
        tab2.cb_aur.setChecked(False)
    finally:
        tab2.deleteLater()
        _pump(qapp, 0.1)
    tab3 = tx.UpdaterTab(app)
    try:
        assert not tab3.cb_aur.isChecked()                                             # „AUR aus“ bleibt auch nach dem Neustart
    finally:
        tab3.deleteLater()
        _pump(qapp, 0.1)


def test_updater_columns_order_and_visibility_are_saved(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    monkeypatch.setattr(tx, "UPDATE_CACHE", str(tmp_path / "cache.json"))

    class App:
        def show_sys_updates(self, n, important):
            pass

        def set_status(self, text):
            pass
    tab = tx.UpdaterTab(App())
    try:
        hh = tab.table.horizontalHeader()
        assert not any(tab.table.isColumnHidden(c) for c in range(len(tab.COLS)))
        tab._set_column(5, False)                                    # „Von“ ausblenden
        tab._set_column(0, True)
        assert tab.table.isColumnHidden(5)
        hh.moveSection(hh.visualIndex(4), 1)                         # „Veröffentlicht“ direkt hinter „Paket“
        saved = tx.load_settings()["update_columns"]
        assert saved["hidden"] == [5] and saved["order"][:2] == [0, 4]
        for c in range(1, len(tab.COLS)):                            # nie alles verstecken
            tab._set_column(c, False)
        assert sum(not tab.table.isColumnHidden(c) for c in range(len(tab.COLS))) >= 1
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)
    tx.save_settings({"update_columns": {"order": [0, 4, 1, 2, 3, 5, 6], "hidden": [5]}})
    tab2 = tx.UpdaterTab(App())
    try:
        hh2 = tab2.table.horizontalHeader()
        assert [hh2.logicalIndex(v) for v in range(hh2.count())] == [0, 4, 1, 2, 3, 5, 6, 7]
        assert tab2.table.isColumnHidden(5) and not tab2.table.isColumnHidden(4)
        tab2._sort_by(4)                                             # Sortieren und Link-Spalte arbeiten mit festen Spaltennummern
        tab2._reset_columns()
        assert [hh2.logicalIndex(v) for v in range(hh2.count())] == tab2.DEFAULT_ORDER and not tab2.table.isColumnHidden(5)
        assert tx.load_settings()["update_columns"] == {"order": tab2.DEFAULT_ORDER, "hidden": []}
    finally:
        tab2.deleteLater()
        _pump(qapp, 0.1)


def test_mirror_dialog_lists_and_measures(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    ml = tmp_path / "mirrorlist"
    ml.write_text("Server = https://a.example/$repo/os/$arch\n#Server = https://b.example/$repo/os/$arch\n")
    monkeypatch.setattr(tx, "MIRRORLIST", str(ml))
    monkeypatch.setattr(tx, "test_mirror", lambda u: {"latency": 0.02, "rate": 5e6} if "a." in u else {"error": "x"})

    class Log:
        pass
    dlg = tx.MirrorDialog(None, Log())
    try:
        assert dlg.table.rowCount() == 2 and "deaktiviert" in dlg.table.item(1, 0).text()
        dlg.measure()
        _pump(qapp, 0.6)
        assert dlg.table.item(0, 1).text() == "20 ms" and dlg.table.item(1, 1).text() == "Fehler"
        assert dlg.table.currentRow() == 0 and dlg.btn_test.isEnabled()
    finally:
        dlg.deleteLater()
        _pump(qapp, 0.1)


def test_autoupdate_dialog_steps_and_status(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    au = tx.autoupdate_lib()
    assert au is not None
    for n, v in (("USER_CONFIG", "u/autoupdate.json"), ("USER_STATE", "u/state.json"), ("SYSTEM_STATE", "s/state.json")):
        monkeypatch.setattr(au, n, str(tmp_path / v))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    unit = tmp_path / "unit.service"
    unit.write_text("")
    monkeypatch.setattr(au, "SYSTEM_UNIT_FILE", str(unit))
    monkeypatch.setattr(tx, "which", lambda n: "/usr/bin/" + n)
    au.write_json(au.SYSTEM_STATE, {"time": 1796000000, "mode": "system", "results": {
        "pacman": {"state": "held", "detail": "Angehalten", "held": ["linux"]}}})

    class Log:
        pass
    dlg = tx.AutoUpdateDialog(None, Log())
    try:
        assert dlg.available and "linux" in dlg.status.text() and "angehalten" in dlg.status.text()
        dlg.cb_pacman.setChecked(True)
        dlg.cb_flatpak.setChecked(False)
        dlg.cb_aur.setChecked(False)
        dlg.freq.setCurrentIndex(dlg.freq.findData("weekly"))
        dlg.day.setCurrentIndex(dlg.day.findData("Wed"))
        cfg = dlg.collect()
        assert cfg["pacman"] and cfg["frequency"] == "weekly" and cfg["weekday"] == "Wed" and cfg["only_ac"]
        steps = dlg.steps_for(cfg, str(tmp_path))
        text = [" ".join(s["cmd"]) for s in steps]
        assert any("enable --now tuxdex-autoupdate.timer" in t for t in text)
        assert any("disable --now tuxdex-autoupdate-user.timer" in t for t in text)             # AUR+Flatpak aus → Benutzer-Timer aus
        assert [s.get("needs_sudo", False) for s in steps] == [True, True, True, True, False, False]
        assert "Wed *-*-* 04:00:00" in (tmp_path / "home/.config/systemd/user/tuxdex-autoupdate-user.timer.d/schedule.conf").read_text()
        assert au.load_config(au.USER_CONFIG)["pacman"] is True
    finally:
        dlg.deleteLater()
        _pump(qapp, 0.1)


def test_autoupdate_dialog_without_package_install(tx, qapp, tmp_path, monkeypatch):
    au = tx.autoupdate_lib()
    monkeypatch.setattr(au, "SYSTEM_UNIT_FILE", str(tmp_path / "gibt-es-nicht"))
    dlg = tx.AutoUpdateDialog(None, object())
    try:
        assert not dlg.available
    finally:
        dlg.deleteLater()
        _pump(qapp, 0.1)


def test_setup_hybrid_graphics_panel(tx, qapp, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "switcheroo_state", lambda: {"installed": False, "active": False, "devices": [], "gpus": 1})

    class App:
        def set_status(self, t):
            self.status = t

        def show_sys_updates(self, n, i):
            pass
    app = App()
    tab = tx.SetupTab(app)
    try:
        _pump(qapp, 0.3)
        tab._apply_hybrid({"installed": False, "active": False, "devices": [], "gpus": 1})
        assert tab.hy_panel.isHidden()                                   # eine Karte, kein Tool → nichts zu sehen
        tab._apply_hybrid({"installed": False, "active": False, "devices": [], "gpus": 2})
        assert not tab.hy_panel.isHidden() and not tab.hy_install.isHidden() and tab.hy_row.isHidden()
        devs = tx.parse_switcheroo_list(SWITCHEROO_SMOKE)
        tab._apply_hybrid({"installed": True, "active": True, "devices": devs, "gpus": 2})
        assert tab.hy_install.isHidden() and not tab.hy_row.isHidden()
        assert tab.hy_gpu.count() == 2 and tab.hy_gpu.currentData() == 1   # starke Karte vorausgewählt
        apps = [{"id": "blender.desktop", "name": "Blender", "icon": "", "kind": "mixed", "source": "/x"},
                {"id": "gimp.desktop", "name": "GIMP", "icon": "", "kind": "apu", "source": "/y"}]
        tab._apply_hybrid({"installed": True, "active": True, "devices": devs, "gpus": 2, "apps": apps})
        assert tab.hy_cols["mixed"].count() == 1 and tab.hy_cols["apu"].count() == 1 and not tab.hy_assign.isHidden()
        calls = []
        monkeypatch.setattr(tx, "assign_gpu_app", lambda a, k, apu, gpu: calls.append((a["id"], k, apu, gpu)))
        it = tab.hy_cols["mixed"].takeItem(0)                                   # Ziehen von „Gemischt“ nach „GPU“
        tab.hy_cols["gpu"].addItem(it)
        tab._hybrid_dropped()
        assert calls == [("blender.desktop", "gpu", 0, 1)] and tab.hy_apps["blender.desktop"]["kind"] == "gpu"
        tab._hybrid_dropped()
        assert len(calls) == 1                                                  # nichts Neues → nichts doppelt
        tab.hy_filter.setText("gimp")
        assert tab.hy_cols["gpu"].item(0).isHidden() and not tab.hy_cols["apu"].item(0).isHidden()
        launched = []
        monkeypatch.setattr(tx.subprocess, "Popen", lambda cmd, **k: launched.append(cmd))
        tab.hy_cmd.setText("blender --background")
        tab.hybrid_launch()
        assert launched == [["switcherooctl", "launch", "-g", "1", "blender", "--background"]]
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


SWITCHEROO_SMOKE = "Device: 0\n  Name: Intel\n  Default: yes\nDevice: 1\n  Name: NVIDIA\n  Default: no\n"


def test_updater_has_no_partial_updates(tx, qapp, tmp_path, monkeypatch):
    """Arch unterstützt Teil-Updates nicht: keine Kästchen, keine „Auswahl installieren“ – Update starten macht alles."""
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    monkeypatch.setattr(tx, "UPDATE_CACHE", str(tmp_path / "cache.json"))
    monkeypatch.setattr(tx, "which", lambda n: n in ("paru", "flatpak"))
    monkeypatch.setattr(tx, "snapshot_before_update_step", lambda: None)
    runs = []
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: runs.append(steps) or object())
    monkeypatch.setattr(tx, "ask_confirm", lambda *a, **k: True)

    class Priv:
        def ensure(self, w):
            return True

    class App:
        priv = Priv()

        def show_sys_updates(self, n, important):
            pass

        def set_status(self, text):
            pass
    ups = [{"source": "Pacman", "name": "screen", "old": "1-1", "new": "1-2", "kind": "", "ts": 1, "who": "x", "dl": 1048576},
           {"source": "Pacman", "name": "linux", "old": "6.1-1", "new": "6.1-2", "kind": "system", "ts": 1, "who": "x", "dl": 2097152},
           {"source": "AUR", "name": "paru", "old": "1-1", "new": "1-2", "kind": "", "ts": 1, "who": "x"},
           {"source": "Flatpak", "name": "org.x.App", "old": "—", "new": "2", "kind": "", "ts": 1, "who": "x"}]
    tab = tx.UpdaterTab(App())
    try:
        tab.checked_at = time.time()
        tab.updates = [dict(u) for u in ups]
        tab._render()
        assert tab.btn_update.text() == "Update starten"
        assert not hasattr(tab, "sel_bar") and not (tab.table.item(0, 0).flags() & tx.Qt.ItemIsUserCheckable)
        assert "3.0 MiB" in tab.major_note.text()                                     # Download gesamt, ohne Auswahl
        tab.start_update()
        cmds = [s["cmd"] for s in runs[-1]]
        assert ["paru", "-Syu"] in cmds and ["flatpak", "update", "-y"] in cmds       # immer das komplette Update
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_network_module_splits_from_security(tx, qapp, monkeypatch):
    tx.set_language("de")
    assert "network" in [m[0] for m in tx.MODULES] and "network" in tx.MODULE_INFO and "network" in tx.MODULE_ICONS
    for fn in ("svc_active", "svc_enabled"):
        monkeypatch.setattr(tx, fn, lambda *a, **k: False)

    class App:
        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass

        def open_module(self, key):
            self.opened = key
    app = App()
    net, sec = tx.NetworkTab(app), tx.SecurityTab(app)
    try:
        _pump(qapp, 0.3)
        for w in ("speed_btn", "ports_panel", "mv_panel", "ip_local"):
            assert hasattr(net, w)
        assert net.ports_panel.parent() is not None and net.mv_panel.parent() is not None      # im Netzwerk-Modul
        assert sec.ports_panel.parent() is None and sec.mv_panel.parent() is None              # nicht mehr in Sicherheit
        assert not hasattr(sec, "speed_btn")
        sec._manage_ports()
        assert app.opened == "network"
    finally:
        net.deleteLater()
        sec.deleteLater()
        _pump(qapp, 0.1)


def test_printer_fix_panel(tx, qapp, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "hardware_facts", lambda: {"pci": [], "usb": [], "pac": set(), "kernel": "linux",
                                                       "rfkill": {}, "bt_if": []})
    outs = {"lpstat -e": "HP_Laser\n", "lpstat -v": "device for HP_Laser: ipp://10.0.0.2/ipp/print\n",
            "pacman -Q": "ghostscript 10.05.0-1\ncups 2.4.12-1\n"}
    monkeypatch.setattr(tx, "_lp_out", lambda cmd: next((v for k, v in outs.items() if " ".join(cmd).startswith(k)), ""))
    monkeypatch.setattr(tx, "cached_pkg_versions", lambda: [{"pkg": "ghostscript", "version": "10.04.0-2", "file": "/x/g.zst"}])

    class App:
        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass
    tab = tx.PrinterTab(App())
    try:
        _pump(qapp, 0.6)
        assert tab.pf_printer.count() == 1 and tab.pf_printer.currentText() == "HP_Laser"
        assert "ghostscript 10.05.0-1" in tab.pf_versions_lbl.text()
        assert tab.pf_cache.count() == 1 and tab.pf_cache.currentData()["version"] == "10.04.0-2"
        assert tab.pf_uris["HP_Laser"].startswith("ipp://")
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_task_power_panel(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))

    class App:
        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass
    tab = tx.TaskTab(App())
    try:
        tab.timer.stop()
        tab._show_power(tx.estimate_power(12.0, 30.0, None, "", False), True, False)
        assert tab.pw_total.text() == "77.0 W" and "Schätzung" in tab.pw_src.text()
        assert "CPU 12.0 W" in tab.pw_parts.text() and "Grundlast 35 W" in tab.pw_parts.text()
        tab._show_power(tx.estimate_power(None, None, 25.0, "Discharging", True), True, True)
        assert tab.pw_total.text() == "25.0 W" and "gemessen" in tab.pw_src.text()
        tab._show_power(tx.estimate_power(None, None, None, "", False), False, False)
        assert tab.pw_total.text() == "—"
        tab.pw_price.setText("0,40")
        tab.pw_base.setText("20")
        tab._power_settings()
        st = tx.load_settings()
        assert st["power_price"] == 0.4 and st["power_base"] == 20.0
        tab.meter.days["2026-12-14"] = 1000.0
        tab.meter.add(None)
        tab._refresh_counters()
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_printer_manager_panel_and_dialog(tx, qapp, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "hardware_facts", lambda: {"pci": [], "usb": [], "pac": set(), "kernel": "linux",
                                                       "rfkill": {}, "bt_if": []})
    outs = {"lpstat -p -d": "printer HP is idle.  enabled since x\nsystem default destination: HP\n",
            "lpstat -e": "HP\n"}
    monkeypatch.setattr(tx, "_lp_out", lambda cmd: next((v for k, v in outs.items() if " ".join(cmd).startswith(k)), ""))
    ran = []
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: ran.append(steps[0]["cmd"]) or object())
    monkeypatch.setattr(tx, "ask_confirm", lambda *a, **k: True)

    class Priv:
        def ensure(self, w):
            return True

    class App:
        priv = Priv()

        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass
    tab = tx.PrinterTab(App())
    try:
        _pump(qapp, 0.6)
        assert tab.pm_list.count() == 1 and "★" in tab.pm_list.item(0).text() and tab.pm_selected() == "HP"
        tab.pm_default()
        tab.busy = False
        tab.pm_toggle()
        tab.busy = False
        tab.pm_remove()
        tab.busy = False
        tab.pm_paper.setCurrentIndex(0)
        tab.pm_set_paper()
        assert ran == [["lpadmin", "-d", "HP"], ["cupsdisable", "HP"], ["lpadmin", "-x", "HP"],
                       ["lpadmin", "-p", "HP", "-o", "PageSize=A4"]]
        dlg = tx.PrinterAddDialog(tab, ["HP"])
        dlg.cb.setEditText("ipp://10.0.0.9/ipp/print")
        dlg.name.setText("HP")
        dlg.accept_add()
        assert dlg.result_cmd is None and "gibt es schon" in dlg.note.text()
        dlg.name.setText("Neu")
        dlg.accept_add()
        assert dlg.result_cmd[:5] == ["lpadmin", "-p", "Neu", "-E", "-v"] and dlg.result_cmd[-1] == "everywhere"
        dlg.deleteLater()
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_printer_fix_buttons_show_results(tx, qapp, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "hardware_facts", lambda: {"pci": [], "usb": [], "pac": set(), "kernel": "linux",
                                                       "rfkill": {}, "bt_if": []})
    monkeypatch.setattr(tx, "_lp_out", lambda cmd: "HP\\n" if cmd[:2] == ["lpstat", "-e"] else "")
    calls = []
    answers = {"journalctl": (0, "E [Job 5] Filter failed\\nE [Job 5] gs: error\\n", ""),
               "lp": (0, "request id is HP-7 (1 file(s))", "")}

    def fake(args, cb, needs_sudo=False, timeout=60):
        calls.append(args[0])
        cb(*answers.get(args[0], (1, "", "x")))
    monkeypatch.setattr(tx, "run_capture_async", fake)
    real_exists = tx.os.path.exists
    monkeypatch.setattr(tx.os.path, "exists", lambda p: True if p == "/usr/share/cups/data/testprint" else real_exists(p))

    class Priv:
        def ensure(self, w):
            return True

    class App:
        priv = Priv()

        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass
    tab = tx.PrinterTab(App())
    try:
        _pump(qapp, 0.6)
        tab.pf_find_errors()
        assert "Ghostscript" in tab.pf_advice.text() and "Filter failed" in tab.pf_advice.text()
        assert "journalctl" in tab.log.toPlainText()                      # Ausgabe steht auch im Protokollfeld
        answers["journalctl"] = (1, "", "kein Zugriff")                     # Journal leer → Datei als Rückfall
        answers["tail"] = (0, "I [Job 1] ok\\n", "")
        tab.pf_find_errors()
        assert "nichts Auffälliges" in tab.pf_advice.text() and "tail" in calls
        tab.pf_test_page()
        assert "Testseite gesendet" in tab.pf_advice.text() and "HP-7" in tab.pf_advice.text()
        answers["lp"] = (1, "", "lp: Error - printer not found")
        tab.pf_test_page()
        assert "fehlgeschlagen" in tab.pf_advice.text() and "not found" in tab.pf_advice.text()
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_report_pdfs_render_and_print(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    net = ([{"name": "wlan0", "kind": "WLAN", "state": "UP", "ipv4": ["192.168.1.5/24"], "ipv6": ["fe80::1/64"],
             "mac": "aa:bb:cc:dd:ee:ff"}], "192.168.1.1", ["1.1.1.1"], ["default via 192.168.1.1"],
           [("tcp", "0.0.0.0", 631, "cupsd")])
    sysinfo = [("Host", "testhost"), ("System", "Arch Linux")] * 12            # lang genug für eine zweite Seite
    for kind in ("test", "network", "system"):
        out = tx.render_report_pdf(str(tmp_path / f"{kind}.pdf"), kind, printer="HP", sysinfo=sysinfo,
                                   netinfo=net if kind == "network" else None)
        data = open(out, "rb").read()
        assert data.startswith(b"%PDF") and len(data) > 5000
    for paper in ("A5", "Letter"):
        tx.render_report_pdf(str(tmp_path / f"{paper}.pdf"), "test", paper=paper, sysinfo=sysinfo[:3])
    # Drucken über die Oberfläche
    monkeypatch.setattr(tx, "hardware_facts", lambda: {"pci": [], "usb": [], "pac": set(), "kernel": "linux",
                                                       "rfkill": {}, "bt_if": []})
    monkeypatch.setattr(tx, "_lp_out", lambda cmd: "HP\n" if cmd[:2] == ["lpstat", "-e"] else "")
    monkeypatch.setattr(tx.os.path, "expanduser", lambda p: str(tmp_path / "home") if p == "~/.cache/tuxdex" else p)
    sent = []
    monkeypatch.setattr(tx, "run_capture_async", lambda args, cb, needs_sudo=False, timeout=60: (sent.append(args), cb(0, "request id is HP-1", "")))
    opened = []
    monkeypatch.setattr(tx.subprocess, "Popen", lambda cmd, **k: opened.append(cmd))

    class App:
        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass
    tab = tx.PrinterTab(App())
    try:
        _pump(qapp, 0.6)
        tab.pm_report(False, "test")
        assert sent and sent[-1][:3] == ["lp", "-d", "HP"] and sent[-1][-1].endswith(".pdf") and "HP-1" in tab.pf_advice.text()
        assert os.path.getsize(sent[-1][-1]) > 5000
        tab.pm_report_cb.setCurrentIndex(1)
        tab.pm_report(True)
        assert opened and opened[-1][0] == "xdg-open" and "network" in opened[-1][1]
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_printer_rename_and_accepting(tx, qapp, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "hardware_facts", lambda: {"pci": [], "usb": [], "pac": set(), "kernel": "linux",
                                                       "rfkill": {}, "bt_if": []})
    outs = {"lpstat -p -d": "printer XP-342 is idle.  enabled since x\nsystem default destination: XP-342\n",
            "lpstat -a": "XP-342 not accepting requests since x\n", "lpstat -e": "XP-342\n",
            "lpstat -v": "device for XP-342: ipp://10.0.0.7/ipp/print\n"}
    monkeypatch.setattr(tx, "_lp_out", lambda cmd: next((v for k, v in outs.items() if " ".join(cmd).startswith(k)), ""))
    seqs = []
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: seqs.append([s["cmd"] for s in steps]) or object())
    monkeypatch.setattr(tx, "run_capture_async", lambda args, cb, needs_sudo=False, timeout=60: cb(0, "", ""))

    class Priv:
        def ensure(self, w):
            return True

    class App:
        priv = Priv()

        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass
    tab = tx.PrinterTab(App())
    try:
        _pump(qapp, 0.6)
        assert "nimmt keine Aufträge an" in tab.pm_list.item(0).text()
        tab.pm_toggle()                                                 # Fortsetzen = aktivieren + Aufträge annehmen
        assert seqs[-1] == [["cupsenable", "XP-342"], ["cupsaccept", "XP-342"]]
        tab.busy = False
        tab._pm_rename_queue("XP-342", "Buero")                          # echte Umbenennung: neu anlegen, Standard, alt weg
        assert seqs[-1] == [["lpadmin", "-p", "Buero", "-E", "-v", "ipp://10.0.0.7/ipp/print", "-P", "/etc/cups/ppd/XP-342.ppd"],
                            ["lpadmin", "-d", "Buero"], ["lpadmin", "-x", "XP-342"]]
        tab.busy = False
        dlg = tx.PrinterRenameDialog(tab, "XP-342")
        dlg.edit.setText("Mein Drucker")
        dlg.go()
        assert dlg.new_name == "Mein Drucker" and not dlg.system_name
        dlg.cb.setChecked(True)
        dlg.go()
        assert "Systemname" in dlg.note.text() and dlg.system_name is False        # Leerzeichen im Systemnamen abgelehnt
        dlg.deleteLater()
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_printer_module_defaults_and_ip_link(tx, qapp, monkeypatch):
    tx.set_language("de")
    assert "printer" in [m[0] for m in tx.MODULES] and "printer" in tx.MODULE_INFO and "printer" in tx.MODULE_ICONS
    monkeypatch.setattr(tx, "hardware_facts", lambda: {"pci": [], "usb": [], "pac": set(), "kernel": "linux",
                                                       "rfkill": {}, "bt_if": []})
    outs = {"lpstat -p -d": "printer XP-342 is idle.  enabled since x\nsystem default destination: XP-342\n",
            "lpstat -e": "XP-342\n", "lpstat -v": "device for XP-342: ipp://192.168.1.50:631/ipp/print\n",
            "lpoptions -p XP-342 -l": "PageSize/Media Size: Letter *A4\nDuplex/2-Sided: *None DuplexNoTumble\n"}
    monkeypatch.setattr(tx, "_lp_out", lambda cmd: next((v for k, v in outs.items() if " ".join(cmd).startswith(k)), ""))
    seqs, opened = [], []
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: seqs.append([s["cmd"] for s in steps]) or object())
    monkeypatch.setattr(tx.subprocess, "Popen", lambda cmd, **k: opened.append(cmd))

    class Priv:
        def ensure(self, w):
            return True

    class App:
        priv = Priv()

        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass
    drivers, tab = tx.DriversTab(App()), tx.PrinterTab(App())
    try:
        _pump(qapp, 0.9)
        assert not hasattr(drivers, "pm_list") and "gpu" in drivers.panels             # Treiber ohne Drucker-Verwaltung
        assert list(tab.panels) == ["print"] and hasattr(tab, "pd_grid")
        assert "192.168.1.50" in tab.pm_info.text() and 'href="http://192.168.1.50/"' in tab.pm_info.text()
        tab._pm_open_link("http://192.168.1.50/")
        tab._pm_open_link("javascript:alert(1)")
        tab._pm_open_link("http://evil/;rm")
        assert [o for o in opened if o[0] == "xdg-open"] == [["xdg-open", "http://192.168.1.50/"]]                       # nur saubere http-Links werden geöffnet
        assert set(tab.pd_boxes) == {"PageSize", "Duplex"} and tab.pd_boxes["PageSize"][0].currentData() == "A4"
        tab.pd_boxes["Duplex"][0].setCurrentIndex(tab.pd_boxes["Duplex"][0].findData("DuplexNoTumble"))
        tab.pd_save()
        assert seqs[-1] == [["lpadmin", "-p", "XP-342", "-o", "Duplex=DuplexNoTumble"]]
    finally:
        drivers.deleteLater()
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_module_sort_alphabetical_or_custom(tx, qapp, monkeypatch, tmp_path):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    tx.save_settings({"module_order": ["backup", "software"]}, force=("module_order",))
    assert tx.module_order()[:2] == ["backup", "software"]
    tx.save_settings({"module_sort": "alpha"}, force=("module_sort",))
    names = [next(m[1] for m in tx.MODULES if m[0] == k) for k in tx.module_order()]
    assert names == sorted(names, key=str.casefold) and set(tx.module_order()) == {m[0] for m in tx.MODULES}
    tx.save_settings({"module_sort": "custom"}, force=("module_sort",))
    assert tx.module_order()[:2] == ["backup", "software"]                     # eigene Reihenfolge blieb gespeichert
    win = tx.MainWindow()
    try:
        win.show()
        _pump(qapp, 0.3)
        sp = win.settings_page
        grips = sp.mod_list.findChildren(tx.ModuleGrip)
        assert grips and all(g.isEnabled() for g in grips)
        sp.sort_seg.btns[1].click()                                              # Alphabetisch
        _pump(qapp, 0.1)
        assert tx.load_settings()["module_sort"] == "alpha" and not any(g.isEnabled() for g in grips)
        assert all(b.isEnabled() for b in sp.mod_buttons.values())                  # Hinzufügen/Entfernen geht auch alphabetisch
        keys = [m[0] for m in tx.MODULES]
        shown = [keys[win.tabs.index(win._tab_layout.itemAt(i).widget())] for i in range(win._tab_layout.count())
                 if win._tab_layout.itemAt(i).widget() in win.tabs]
        flat = [k for _g, _n, ks in tx.grouped_order() for k in ks]
        assert shown == flat and list(win.dash.tiles) == [k for k in flat if tx.module_enabled(k)]
        sp.sort_seg.btns[0].click()                                              # zurück zu „Eigene Reihenfolge“
        _pump(qapp, 0.1)
        assert tx.module_order()[:2] == ["backup", "software"] and all(g.isEnabled() for g in grips)
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_profiles_wizard_and_settings_switch(tx, qapp, monkeypatch, tmp_path):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    mini, normal, expert = (tx.profile_modules(p) for p in ("minimal", "normal", "expert"))
    assert mini["update"] and mini["software"] and not mini["network"] and not mini["kernel"]
    assert normal["network"] and normal["flatpak"] and not normal["kernel"] and not normal["users"]
    assert all(expert.values())                                           # Experte: wirklich alles
    assert sum(mini.values()) < sum(normal.values()) < sum(expert.values())
    # Willkommensdialog: Seiten zum Weiterklicken
    dlg = tx.SetupWizard(None)
    assert dlg.page == dlg.WELCOME and dlg.b_back.isHidden() and "Schritt 1 von 5" in dlg.steps.text()
    assert dlg.radios["normal"].isChecked()
    dlg._next()                                                          # → Profil
    assert dlg.page == dlg.PROFILE and not dlg.b_back.isHidden()
    dlg.radios["expert"].setChecked(True)
    assert dlg.current_choice() == ("expert", expert)
    dlg._next()                                                          # Experte überspringt die Modulseite → Herkunft
    assert dlg.page == dlg.ORIGIN and dlg.import_box.isHidden()
    dlg.origin_radios["windows"].setChecked(True)
    assert not dlg.import_box.isHidden()                                 # „Daten importieren?“ nur bei Windows-Umsteigern
    dlg._back()
    assert dlg.page == dlg.PROFILE
    dlg.radios["custom"].setChecked(True)
    assert dlg.mod_checks["kernel"].isChecked() is True                  # übernimmt die letzte Wahl
    dlg._next()                                                          # → Module (nur bei Personalisiert)
    assert dlg.page == dlg.MODULES and "Schritt 3 von 6" in dlg.steps.text()
    dlg.mod_checks["kernel"].setChecked(False)
    dlg.mod_checks["update"].setChecked(False)                           # Updates lässt sich nicht abwählen (deaktiviert)
    dlg._next()
    assert dlg.page == dlg.ORIGIN
    dlg._next()                                                          # → Nutzung
    assert dlg.page == dlg.USES
    dlg.use_checks["gamer"].setChecked(True)
    dlg.use_checks["dev"].setChecked(True)
    dlg._next()                                                          # → Vorschläge (nur mit gewählter Nutzung)
    assert dlg.page == dlg.SUGGEST and dlg.sug_checks
    names = {(k, n) for k, n, _cb in dlg.sug_checks}
    assert ("flatpak", "com.valvesoftware.Steam") in names and ("pacman", "git") in names
    assert not any(n == "libreoffice-fresh" for _k, n in names)         # Büro wurde nicht gewählt
    for k, n, cb in dlg.sug_checks:
        if n == "com.discordapp.Discord":
            cb.setChecked(False)
    dlg._next()
    assert dlg.page == dlg.DONE and "Programme werden gleich" in dlg.summary2.text() and "Windows-Daten" in dlg.summary2.text()
    dlg._next()                                                          # „Fertig“
    assert dlg.profile == "custom" and not dlg.modules["kernel"] and dlg.modules["update"] and dlg.modules["swap"]
    assert dlg.uses == ["gamer", "dev"] and dlg.origin == "windows" and dlg.import_windows is True
    assert "com.valvesoftware.Steam" in dlg.install["flatpak"] and "com.discordapp.Discord" not in dlg.install["flatpak"]
    assert "git" in dlg.install["pacman"]
    skip = tx.SetupWizard(None)
    skip._skip()
    assert skip.profile == "normal" and skip.modules == normal and skip.install == {"pacman": [], "flatpak": []}
    dlg.deleteLater()
    skip.deleteLater()
    win = tx.MainWindow()
    try:
        win.show()
        _pump(qapp, 0.3)
        sp = win.settings_page
        keys = [m[0] for m in tx.MODULES]
        sp.profile_seg.btns[0].click()                                    # Minimal
        _pump(qapp, 0.1)
        assert tx.load_settings()["profile"] == "minimal" and not tx.module_enabled("network")
        assert "network" not in win.dash.tiles and not win.tabs[keys.index("network")].isVisibleTo(win)
        sp.profile_seg.btns[2].click()                                    # Experte
        _pump(qapp, 0.1)
        assert all(tx.module_enabled(k) for k in keys) and "kernel" in win.dash.tiles and tx.current_profile() == "expert"
        sp._toggle_module("kernel")                                       # von Hand geändert → Personalisiert
        _pump(qapp, 0.1)
        assert tx.current_profile() == "custom" and sp.profile_seg.btns[3].isChecked()
        sp.profile_seg.btns[1].click()                                    # Normal
        _pump(qapp, 0.1)
        assert tx.current_profile() == "normal" and not tx.module_enabled("kernel") and sp.profile_seg.btns[1].isChecked()
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_install_selection_filters_unknown_packages(tx, qapp, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "_cmd_out", lambda cmd, timeout=4: "Name: x" if cmd[-1] in ("git", "gamemode") else "")
    monkeypatch.setattr(tx, "which", lambda n: "/usr/bin/" + n)
    asked, ran = [], []
    monkeypatch.setattr(tx, "ask_confirm", lambda *a, **k: asked.append(a[2]) or True)
    infos = []
    monkeypatch.setattr(tx, "show_info", lambda *a, **k: infos.append(a[2]))
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: ran.append([s["cmd"] for s in steps]) or object())

    class Priv:
        def ensure(self, w):
            return True

    class App:
        priv = Priv()

        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass

        def show_job(self, d, t, what=""):
            pass

        def hide_job(self):
            pass
    tab = tx.SetupTab(App())
    try:
        tab._install_selection_go(["git", "gamemode"], ["com.valvesoftware.Steam", "net.lutris.Lutris"], ["gibtsnicht"])
        assert "gibtsnicht" in asked[-1] and "com.valvesoftware.Steam" in asked[-1]
        assert ran[-1][0] == ["pacman", "-S", "--needed", "--", "git", "gamemode"]
        assert ["flatpak", "install", "-y", "--noninteractive", "flathub", "net.lutris.Lutris"] in ran[-1]
        n = len(ran)
        tab._install_selection_go([], [], ["x"])                          # nichts da → Hinweis, kein Lauf
        assert len(ran) == n and infos
    finally:
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_terminal_runs_a_real_shell_and_saves_sessions(tx, qapp, tmp_path, monkeypatch):
    pytest.importorskip("pyte")
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))

    class App:
        def set_status(self, t):
            self.status = t

        def show_sys_updates(self, n, i):
            pass

        class priv:
            @staticmethod
            def ensure(w):
                return True
    app = App()
    tab = tx.TerminalTab(app)
    try:
        assert tab.tabs.count() == 1
        v = tab.new_tab(cwd=str(tmp_path), argv=["/bin/sh", "-c", "printf '\\033[31mHALLO\\033[0m Welt\\n'; pwd; sleep 5"])
        for _ in range(40):
            _pump(qapp, 0.05)
            if "Welt" in v.text() and str(tmp_path) in v.text():
                break
        assert "HALLO Welt" in v.text() and str(tmp_path) in v.text()                  # Ausgabe der Shell kommt an
        assert v.vt.buffer[0][0].fg == "red"                                         # Farbe wurde verstanden
        v.grab()                                                                         # Zeichnen läuft ohne Fehler
        # Eingabe geht an die Shell
        w = tab.new_tab(argv=["/bin/sh"])
        _pump(qapp, 0.3)
        w.session.write(b"echo $((6*7))\r")
        for _ in range(40):
            _pump(qapp, 0.05)
            if "\n42" in "\n" + w.text():
                break
        assert "42" in w.text()
        # Sitzung speichern / laden
        tab.save_session("Test")
        assert [len(t) for t in tx.term_sessions().values()] == [3]
        assert tx.term_sessions()["Test"][1]["cwd"] == str(tmp_path)
        tab.load_session("Test")
        assert tab.tabs.count() == 3
        tab.delete_session("Test")
        assert "Test" not in tx.term_sessions()
        # Aussehen: Theme wechseln, Hintergrundbild ohne Fehler
        tx.term_save({"theme": "Dracula", "bg_image": "/gibt/es/nicht.png"})
        tab.apply_all()
        assert tab.views()[0].colors["bg"] == "#282a36" and tab.views()[0]._pix is None
        dlg = tx.TermSettingsDialog(tab, tx.term_config(), lambda cfg: None)
        dlg.theme.setCurrentText("Nord")
        dlg.size.setValue(13)
        cfg = dlg.collect()
        assert cfg["theme"] == "Nord" and cfg["size"] == 13
        dlg.deleteLater()
        for i in range(tab.tabs.count() - 1, -1, -1):
            tab.close_tab(i)
        assert tab.tabs.count() == 1                                                      # nie ohne Tab
    finally:
        for v in tab.views():
            v.close_session()
        tab.deleteLater()
        _pump(qapp, 0.1)


def test_iso_builder_tab_builds_profile_without_saving_secrets(tx, qapp, tmp_path, monkeypatch):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))

    class App:
        class priv:
            @staticmethod
            def ensure(w):
                return True
    tab = tx.IsoBuilderTab(App())
    tab.e_user.setText("max")
    tab.e_pw.setText("Geheimes-Passwort-1")
    tab.add_wifi("Heim", "wlanschluessel1")
    cfg = tab.collect()
    assert cfg["wifi"][0]["psk"] == "wlanschluessel1" and cfg["username"] == "max"
    tab.refresh_hints()
    assert "Klartext" in tab.hint_lab.text()
    tab.save_config(tab.lib.normalize(cfg)[0])
    saved = open(str(tmp_path / "s.json")).read()
    assert "Geheimes" not in saved and "wlanschluessel1" not in saved and "Heim" in saved
    tab.c_desk.setCurrentIndex(tab.c_desk.findData("xfce"))
    assert tab.collect()["desktop"] == "xfce"
    tab._remove_wifi(tab.wifi_rows[0])
    assert tab.collect()["wifi"] == []


def test_first_setup_asks_language_first(tx, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    asked = []
    monkeypatch.setattr(tx, "ask_language", lambda parent: asked.append(1) or "de")

    class Dlg:
        profile = None

        def __init__(self, parent):
            asked.append(tx.LANG)

        def exec(self):
            pass
    monkeypatch.setattr(tx, "SetupWizard", Dlg)
    win = tx.MainWindow.__new__(tx.MainWindow)
    win._win_lang = "de"
    tx.MainWindow.run_first_setup(win)
    assert asked == [1, "de"]                                  # erst Sprache, Assistent danach in dieser Sprache
    assert tx.load_settings().get("lang") == "de"


def test_setup_install_selection_reports_progress(tx, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    monkeypatch.setattr(tx, "ask_confirm", lambda *a, **k: True)
    jobs, captured = [], {}

    class App:
        def set_status(self, t):
            pass

        def show_sys_updates(self, n, i):
            pass

        def show_job(self, d, t, what=""):
            jobs.append((d, t))

        def hide_job(self):
            jobs.append("hide")

        class priv:
            @staticmethod
            def ensure(w):
                return True
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: captured.update(
        steps=steps, done=on_all_done))
    tab = tx.SetupTab(App())
    tab._install_selection_go(["vlc", "git"], ["org.a.B", "org.c.D"], [])
    steps = captured["steps"]
    assert jobs[-1] == (0, 4)
    steps[0]["on_line"]("(2/5) installing vlc")
    assert jobs[-1] == (2, 7)                      # pacman nennt 5 Pakete (mit Abhängigkeiten) + 2 Flatpaks
    steps[0]["on_done"](0)
    steps[1]["on_done"](0)
    assert jobs[-1] == (6, 7)
    captured["done"]()
    assert jobs[-1] == "hide"


def test_first_setup_then_opens_requested_page(tx, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    monkeypatch.setattr(tx, "ask_language", lambda parent: "en")

    class Dlg:
        profile = None

        def __init__(self, parent):
            pass

        def exec(self):
            pass
    monkeypatch.setattr(tx, "SetupWizard", Dlg)
    opened = []
    win = tx.MainWindow.__new__(tx.MainWindow)
    win._win_lang, win._start_page = "en", "update"
    win.open_module = opened.append
    tx.MainWindow.run_first_setup(win)
    assert opened == ["update"]              # Widget-Wunsch geht nach dem Assistenten nicht verloren


def test_terminal_animations_and_rounded_view(tx, qapp, tmp_path, monkeypatch):
    pytest.importorskip("pyte")
    from PySide6.QtGui import QImage, QPainter
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    assert tx.term_anim_kind({"theme": "Matrix", "anim": "auto"}) == "rain"
    assert tx.term_anim_kind({"theme": "Eigenes", "anim": "auto"}) == "off"
    assert tx.term_anim_kind({"theme": "Matrix", "anim": "off"}) == "off"
    tx.term_save({"anim": "bogus", "theme": "Synthwave"})
    assert tx.term_config()["anim"] == "auto"                                   # Unsinn wird verworfen
    for kind in ("rain", "stars", "net", "embers", "grid"):
        bd = tx.TermBackdrop(kind, "#00ff41", "#ff2a6d")
        img = QImage(300, 200, QImage.Format_ARGB32)
        img.fill(0)
        p = QPainter(img)
        bd.paint(p, 300, 200)
        for _ in range(5):
            bd.step(0.05)
            bd.paint(p, 300, 200)
        p.end()
        assert not img.isNull()
    cfg = tx.term_config()
    cfg["anim"] = "rain"
    v = tx.TerminalView(cfg, argv=["/bin/sh", "-c", "sleep 3"])
    try:
        v.resize(500, 300)
        assert v.backdrop is not None and v.backdrop.kind == "rain"
        v.grab()                                                                    # Zeichnen mit Animation und Zwischenbild
        assert v._cell_at(tx.QPointF(v.PAD + 1, v.PAD + 1)) == (len(v.vt.history.top), 0)   # Innenabstand wird abgezogen
        v.apply_config({**cfg, "anim": "off"})
        assert v.backdrop is None
    finally:
        v.close_session()


def test_terminal_tab_rename_groups_and_sessions(tx, qapp, tmp_path, monkeypatch):
    pytest.importorskip("pyte")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))

    class App:
        def set_status(self, t):
            pass
    tab = tx.TerminalTab(App())
    try:
        a = tab.tabs.widget(0)
        b = tab.new_tab(argv=["/bin/sh", "-c", "sleep 3"])
        c = tab.new_tab(argv=["/bin/sh", "-c", "sleep 3"])
        tab.set_group(a, "Arbeit")
        tab.set_group(c, "Arbeit")                                          # Gruppen-Tabs rücken zusammen
        order = [tab.tabs.widget(i) for i in range(3)]
        assert order.index(a) + 1 == order.index(c) and order[2] is b
        assert not tab.tabs.tabIcon(order.index(a)).isNull() and tab.tabs.tabIcon(2).isNull()
        a.custom_title = "Server"
        tab._refresh_tab(a)
        tab._update_titles()
        assert tab.tabs.tabText(tab.tabs.indexOf(a)) == "Server"            # eigener Name bleibt bei Ordnerwechsel
        sess = tab.current_session()
        assert {"title": "Server", "group": "Arbeit"}.items() <= next(x for x in sess if x.get("title")).items()
        tx.save_settings({"terminal_sessions": {"x": sess}})
        assert any(t.get("group") == "Arbeit" for t in tx.term_sessions()["x"])
        tab.set_group(c, None)
        assert c.group is None
        tab.plus.click()
        assert tab.tabs.count() == 4
        tab.close_others(a)
        assert tab.tabs.count() == 1
    finally:
        for v in tab.views():
            v.close_session()


def test_iso_builder_modes_search_and_packages(tx, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))

    class App:
        class priv:
            @staticmethod
            def ensure(w):
                return True
    out = "extra/vlc 3.0.21-1\n    Media player\nextra/vlc-plugins-all 3.0-1\n    Plugins\n"
    monkeypatch.setattr(tx, "run_capture_async", lambda args, cb, needs_sudo=False, timeout=60: cb(0, out, ""))
    tab = tx.IsoBuilderTab(App())
    tab.e_search.setText("vlc")
    tab.search_packages()
    assert tab.res_list.count() == 2 and "Media player" in tab.res_list.item(0).text()
    tab.add_package(tab.res_list.item(0).data(tx.Qt.UserRole))
    tab.add_package("vlc")                                              # doppelt ignoriert
    tab.add_package("evil;rm")                                          # ungültig ignoriert
    assert tab.picked == ["vlc"] and tab.picked_list.count() == 1
    tab.e_args.setText("nomodeset")
    tab.cb_multilib.setChecked(True)
    assert not tab.expert and tab.collect()["kernel_args"] == "" and tab.collect()["multilib"] is False   # Normal: Expertenwerte ruhen
    assert tab.collect()["packages"] == ["vlc"]
    tab._mode_changed(1)
    assert tab.expert and tab.collect()["kernel_args"] == "nomodeset" and tab.collect()["multilib"] is True
    tab.save_config(tab.lib.normalize(tab.collect())[0])
    st = tx.load_settings()["isobuilder"]
    assert st["mode"] == "expert" and st["packages"] == ["vlc"]
    tab.remove_package() if tab.picked_list.setCurrentRow(0) is None else None
    assert tab.picked == []


def test_console_dock_toggles_and_runs_a_shell(tx, qapp, tmp_path, monkeypatch):
    pytest.importorskip("pyte")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    win = tx.MainWindow()
    try:
        assert win.console_dock.isHidden() and win.console_dock.view is None            # kostet beim Start nichts
        win.toggle_console()
        assert not win.console_dock.isHidden() and win.b_console.isChecked()
        v = win.console_dock.view
        v.session.write(b"echo dockhallo\n")
        for _ in range(40):
            _pump(qapp, 0.05)
            if "dockhallo" in v.text().replace("echo dockhallo", ""):
                break
        assert "dockhallo" in v.text()
        win.resize(1000, 800)
        win.show()
        _pump(qapp, 0.3)
        win.maximize_console()                                                  # Maximieren und zurück
        assert win._dock_max and win.split.sizes()[1] > win.split.sizes()[0]
        win.maximize_console()
        assert not win._dock_max and win.split.sizes()[1] < win.split.sizes()[0]
        win.console_dock.restart()
        assert win.console_dock.view is not v
        win.toggle_console()
        assert win.console_dock.isHidden() and not win.b_console.isChecked()
        assert [g for g, _n, _k in tx.grouped_order()][0] == "system" and set(win.group_heads) >= {"system", "tools"}
    finally:
        win.console_dock.shutdown()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_gaming_tab_checks_and_builds_launch_options(tx, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    monkeypatch.setattr(tx, "HOME_DIR", str(tmp_path), raising=False)

    def fake_out(cmd, timeout=4):
        if cmd[0] == "pacman":
            return "steam\nvulkan-radeon\n"
        if cmd[0] == "lspci":
            return "00:02.0 VGA compatible controller: Advanced Micro Devices, Inc. [AMD/ATI] Cezanne\n"
        return ""
    monkeypatch.setattr(tx, "_cmd_out", fake_out)
    monkeypatch.setattr(tx, "which", lambda n: None)
    ran = []
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: ran.append(steps) or object())
    monkeypatch.setattr(tx, "ask_confirm", lambda *a, **k: True)

    class App:
        def set_status(self, t):
            pass

        class priv:
            @staticmethod
            def ensure(w):
                return True
    tab = tx.GamingTab(App())
    for _ in range(40):
        _pump(qapp, 0.05)
        if tab.rows["steam"].badge.text():
            break
    assert "OK" in tab.rows["steam"].badge.text() or "Fehlt" not in tab.rows["steam"].badge.text()
    tab.opt_boxes["gamemode"].setChecked(True)
    tab.opt_boxes["mangohud"].setChecked(True)
    assert tab.opt_out.text() == "gamemoderun mangohud %command%"
    tab.apply_fix(("pacman", ["lib32-mangohud"]))                       # ohne multilib: erst aktivieren, dann installieren
    assert len(ran[-1]) == 2 and ran[-1][0]["needs_sudo"] and ran[-1][1]["cmd"][-1] == "lib32-mangohud"


def test_dashboard_widgets_follow_the_grid(tx, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    tx.save_settings({"dash": {"cols": 4, "cell": 80, "tile": "small",
                               "widgets": [{"type": "clock", "w": 2, "h": 1}, {"type": "system", "w": 2, "h": 1},
                                           {"type": "disk", "w": 4, "h": 1}, {"type": "updates", "w": 1, "h": 1},
                                           {"type": "note", "w": 2, "h": 2}, {"type": "command", "w": 1, "h": 1,
                                                                             "label": "Test", "command": "echo hi"}]}})
    win = tx.MainWindow()
    try:
        win.resize(1100, 800)
        win.show()
        win.open_dashboard()
        _pump(qapp, 0.4)
        d = win.dash
        assert len(d.widget_items) == 6 and tx.DashTile.SIZE == (140, 104)                  # Kachelgröße aus den Einstellungen
        g = [(w.x(), w.y(), w.width(), w.height()) for w in d.widget_items]
        assert g[0][0] == 0 and g[0][1] == 0 and g[1][0] == g[0][2] + 14                    # zweites Widget rechts daneben
        assert g[2][1] > g[0][1] and g[2][2] > g[0][2] * 1.9                                # 4 Spalten breit darunter
        d._tick_widgets()
        assert d.widget_items[0].big.text().count(":") == 1                                 # Uhr zeigt HH:MM
        d.widget_items[4].edit.setPlainText("Merkzettel")
        _pump(qapp, 1.2)
        assert tx.load_settings()["dash_note"] == "Merkzettel"                              # Notiz wird gespeichert
        dlg = tx.DashEditDialog(win, tx.dash_config(), lambda c: tx.save_settings({"dash": c}))
        dlg.cols.setValue(6)
        dlg._remove()
        dlg._ok()
        st = tx.dash_config()
        assert st["cols"] == 6 and len(st["widgets"]) == 5
    finally:
        tx.DashTile.SIZE = (176, 132)
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_tuning_tab_plans_only_allowed_changes(tx, qapp, tmp_path, monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("tt", os.path.join(os.path.dirname(os.path.abspath(tx.__file__)), "tests", "test_tuning.py"))
    tt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tt)
    root = tt.fake_sys(tmp_path / "sys")
    lib = tx.tuning_lib()
    monkeypatch.setattr(tx, "TUNING_DEFAULTS_FILE", str(tmp_path / "defaults.json"))
    monkeypatch.setattr(lib, "read_all", lambda *a, **k: {"cpu": lib.read_cpu(root), "gpus": lib.read_amd_gpus(root) + lib.read_intel_gpus(root)})
    for fn in ("read_nvidia_gpus", "cpu_temperature"):
        monkeypatch.setattr(lib, fn, lambda *a, **k: [] if fn == "read_nvidia_gpus" else None)
    real_plan_cpu, real_plan_gpu = lib.plan_cpu, lib.plan_gpu
    monkeypatch.setattr(lib, "plan_cpu", lambda cpu, want, r=root: real_plan_cpu(cpu, want, r))
    monkeypatch.setattr(lib, "plan_gpu", lambda g, want, r=root: real_plan_gpu(g, want, r))
    monkeypatch.setattr(lib, "to_steps", lambda writes, r=root, f=lib.to_steps: f(writes, r))
    seen, asked = [], []
    monkeypatch.setattr(tx, "ask_confirm", lambda *a, **k: asked.append(a[2]) or True)
    monkeypatch.setattr(tx, "run_sequence", lambda steps, log, on_all_done=None: seen.append(steps) or object())

    class App:
        def set_status(self, t):
            pass

        class priv:
            @staticmethod
            def ensure(w):
                return True
    tab = tx.TuningTab(App())
    assert not tab.b_apply.isEnabled()                                    # erst nach der Risiko-Bestätigung
    tab.ack.setChecked(True)
    assert tab.b_apply.isEnabled() and os.path.exists(str(tmp_path / "defaults.json"))
    tab.ctl["cpu.governor"].setCurrentText("performance")
    tab.ctl["cpu.boost"].setChecked(False)
    tab.ctl["card1.watts"].setValue(110)
    tab.apply()
    cmds = [s["cmd"] for s in seen[-1]]
    assert all(c[:2] == ["sh", "-c"] for c in cmds) and any(c[-2] == "performance" for c in cmds)
    assert any(c[-2] == "110000000" for c in cmds) and any(c[-1].endswith("cpufreq/boost") and c[-2] == "0" for c in cmds)
    assert all(s["needs_sudo"] for s in seen[-1])
    tab.timer.stop()
