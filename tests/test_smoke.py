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
        shown = [keys[win.tabs.index(layout.itemAt(i).widget())] for i in range(layout.count()) if layout.itemAt(i).widget()]
        assert shown[:2] == ["backup", "software"] and len(shown) == len(keys)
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
        first = keys[win.tabs.index(layout.itemAt(0).widget())]
        assert first == order[-1]                                      # Leiste folgt sofort
        assert page.mod_list.order()[0] == order[-1]                   # Liste in den Einstellungen auch
    finally:
        win.close()
        win.deleteLater()
        _pump(qapp, 0.1)


def test_dashboard_mode_shows_tiles_and_switches_modules(tx, qapp, monkeypatch, tmp_path):
    tx.set_language("de")
    monkeypatch.setattr(tx, "SETTINGS_FILE", str(tmp_path / "s.json"))
    tx.save_settings({"nav_mode": "dashboard", "module_order": ["backup", "software"]},
                     force=("nav_mode", "module_order"))
    win = tx.MainWindow()
    try:
        win.resize(1240, 900)
        win.show()
        _pump(qapp, 0.3)
        keys = [m[0] for m in tx.MODULES]
        assert win.stack.currentWidget() is win.dash                      # Start im Dashboard
        assert win.tabbar.isHidden() and win.b_back.isHidden()            # Leiste weg, „Zurück“ erst in einem Modul
        order = list(win.dash.tiles)
        assert order[:2] == ["backup", "software"]                        # Reihenfolge gilt auch für die Kacheln
        assert set(order) == {k for k in keys if tx.module_enabled(k)}
        assert all(t.icon.pixmap() and not t.icon.pixmap().isNull() for t in win.dash.tiles.values())

        win.dash.tiles["software"]._on_click()                            # Klick → Modul öffnet sich
        assert win.stack.currentIndex() == keys.index("software")
        assert not win.b_back.isHidden()
        win.b_back.click()
        assert win.stack.currentWidget() is win.dash and win.b_back.isHidden()

        win.open_settings()                                               # Einstellungen und zurück → wieder Dashboard
        assert win.stack.currentWidget() is win.settings_page and not win.b_back.isHidden()
        win.back_from_settings()
        assert win.stack.currentWidget() is win.dash

        win.settings_page.nav_seg.btns[0].click()                         # zurück zur Tab-Leiste, ohne die Einstellungen zu verlassen
        _pump(qapp, 0.1)
        assert tx.nav_mode() == "bar" and not win.tabbar.isHidden()
        win.set_module("backup", False)
        assert "backup" not in win.dash.tiles                             # abgewähltes Modul hat keine Kachel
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
