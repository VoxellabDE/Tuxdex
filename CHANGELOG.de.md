# Changelog

Englische Fassung (Standard): [CHANGELOG.md](CHANGELOG.md).

## 1.33.1

- Fix: Einstellungen → Module: bei **alphabetischer Sortierung** war die ganze Liste ausgegraut, **Hinzufügen / Entfernen** ging deshalb nicht. Jetzt ist nur das Ziehen gesperrt, die Knöpfe funktionieren immer.
- **Profil Experte = alles an**: Module, die in späteren Versionen dazukommen (Gaming, Tuning, ISO-Builder, Konsole …), sind für das Profil Experte automatisch eingeschaltet; eine ausdrückliche Wahl pro Modul gilt weiter.

## 1.33.0

- Neu: Modul **Tuning** (unter Hardware, standardmäßig aus; für Fortgeschrittene) für **AMD, Intel und NVIDIA**: CPU **Governor, Energie-Vorgabe (EPP), Boost/Turbo, Höchsttakt und dauerhafte Leistungsgrenze** (RAPL), AMD-Grafik **Leistungsstufe, Leistungsgrenze und – wo der Kernel es freigibt – maximaler GPU-/Speichertakt**, Intel-Grafik **Höchsttakt**, NVIDIA **Leistungsgrenze**. Live-Temperaturen, verpflichtende Risiko-Bestätigung, **Zurücksetzen** auf die Werte vom ersten Öffnen.
- **Sicherheit eingebaut**: Geschrieben wird nur über eine Positivliste von sysfs-Pfaden mit geprüften Werten (plus `nvidia-smi -pl`), begrenzt auf die Bereiche, die die Hardware meldet; alles gilt **bis zum Neustart**, außer du setzt „Beim Start anwenden“ (Dienst `tuxdex-tuning`, standardmäßig aus, wendet dieselbe Positivliste an).
- Neue Dateien `tuxdex_tuning.py` und `tuxdex-tuning.service`.

## 1.32.0

- **Dashboard-Widgets mit frei wählbarem Raster** (wie bei OBS): Knopf **⚙ Anpassen** neben der Suche. Du bestimmst die **Zahl der Spalten** (2–12), die **Höhe eines Feldes** und die **Größe der Modul-Kacheln** (klein / mittel / groß). Widgets: **Uhr und Datum, CPU und RAM, Speicherplatz, Updates** (Klick öffnet sie), **Notiz** (wird gespeichert) und **Schnellbefehl** (läuft nach Rückfrage in der angepinnten Konsole) – jeweils 1×1 bis 4×2 Felder, im Dialog hinzufügen, entfernen und ordnen. Die Widgets füllen das Raster von links oben und folgen der Fenstergröße.

## 1.31.0

- Neu: Modul **Gaming** (unter Werkzeuge, standardmäßig aus – in den Einstellungen unter Module aktivieren): **Bereitschafts-Check** mit Ein-Klick-Korrektur (Vulkan-Treiber 64/32 Bit für AMD/Intel/NVIDIA, multilib, Steam, GameMode + MangoHud, Wine + Winetricks, Controller-Regeln, `vm.max_map_count`), Installer für Lutris und ProtonUp-Qt, **Steam-Startoptionen-Baukasten** (GameMode, MangoHud, NVIDIA-/AMD-Offload für Hybrid-Laptops, DLSS/NVAPI, FSR, Wayland), Umschalter für das **Leistungsprofil** und Leeren von **Shader-, Browser- und Protokoll-Cache**.
- Neue Datei `tuxdex_gaming.py`.

## 1.30.1

- Angepinnte Konsole: Knopf **Maximieren / Wiederherstellen** (⤢ oder Strg+Umschalt+J), gut sichtbarer **Ziehgriff** am oberen Rand; die gewählte Höhe wird gemerkt.

## 1.30.0

- **Module in Bereichen**: Seitenleiste und Dashboard gliedern sich jetzt in **System · Software · Hardware & Speicher · Netzwerk & Sicherheit · Werkzeuge** (deine Modul-Reihenfolge und die alphabetische Sortierung gelten innerhalb eines Bereichs; Bereiche ohne aktive Module verschwinden).
- **Konsole unten angepinnt** in jedem Fenster: Knopf „▲ Konsole“ in der Statusleiste oder **Strg+J** öffnet eine in der Höhe ziehbare Konsole, ohne das aktuelle Modul zu verlassen (gleiche Themes und animierte Hintergründe wie im Konsolen-Modul; startet erst beim Öffnen). Das Konsolen-Modul bleibt für Sitzungen mit Tabs.

## 1.29.0

- **ISO-Builder erweitert**: neuer Schalter **Normal / Experte**. Normal zeigt das Wichtigste (Desktop, Programme, Benutzer, WLAN); Experte ergänzt Kernel, Shell, Kompression, nur UEFI, multilib, **Kernel-Parameter**, **Dienste beim Start**, **Pakete aus der Basis entfernen**, weitere Sprachen, weitere Benutzergruppen, ISO-Beschreibung/Herausgeber, Begrüßungstext, **eigene Dateien** (Ordner wird 1:1 ins Abbild kopiert) und ein **eigenes Startskript**. Im Normalmodus verborgene Werte werden ignoriert.
- **Programme suchen und hinzufügen**: Suche in den offiziellen Arch-Quellen, Doppelklick fügt das Programm hinzu – es ist dann fest in der ISO. Mit **Logo-Vorschau** (braucht `archlinux-appstream-data`, im Panel per Klick installierbar); sonst Buchstaben-Symbol.

## 1.28.1

- Konsolen-Tabs: das **× ist jetzt mittig** (gezeichnet statt Textzeichen), ein **+ steht direkt hinter dem letzten Tab**.
- **Rechtsklick auf einen Tab**: umbenennen, **zu einer Tabgruppe hinzufügen** (farbiger Punkt, Gruppen-Tabs rücken zusammen, neue Gruppen direkt anlegen), aus Gruppe entfernen, duplizieren, andere schließen, schließen. Namen und Gruppen werden mit den Sitzungen gespeichert und wiederhergestellt.

## 1.28.0

- Das Update-Widget **folgt der Quellen-Auswahl sofort**: Wer in Tuxdex Pacman / AUR / Flatpak an- oder abhakt (oder den AUR-Helper ändert), bei dem prüft das Widget innerhalb weniger Sekunden neu – kein Neuladen nötig.
- **Konsole überarbeitet**: abgerundete Ecken mit Innenabstand, **Tabs wie im Browser** (abgerundet, aktiver Tab in der Konsolenfarbe, kleines × pro Tab); das sinnlose „Bereit“-Symbol ist weg.
- **Animierte Hintergründe** hinter dem Konsolentext: Matrix-Regen, Sterne, Partikel-Netz, Glut und Synthwave-Gitter – jedes Theme hat seinen Standard (Matrix = Regen), wählbar unter Anpassen → Animierter Hintergrund. Neues Theme **Synthwave**. Der Text wird zwischengespeichert, die Animation bleibt also CPU-schonend; bei inaktivem Fenster pausiert sie.

## 1.27.14

- **Teil-Updates entfernt** (Kästchen, „Auswahl installieren“, Alle/Keine auswählen): Arch unterstützt keine Teil-Updates. „Update starten“ aktualisiert immer alles aus den angehakten Quellen.
- Update-Widget: Die Zeit steht jetzt als **„◷ jetzt“**, danach **„◷ zuletzt 5 min“** (statt „geprüft gerade eben“).

## 1.27.13

- Fix: die **gewählten Update-Quellen** (Pacman / Flatpak / AUR) sprangen nach einem Update wieder auf „alle“ – eine alte Kopie der Einstellungen (aus Einstellungen → Aktualisierung) hat sie überschrieben. Sie speichert jetzt nur noch, was sie selbst geändert hat; das schützt auch den AUR-Helper und andere Einstellungen.

## 1.27.12

- Das Update-Widget **übernimmt die in Tuxdex angehakten Quellen** (Updates → Quellen): abgewählte Quellen (z. B. AUR) werden nicht abgefragt, gezählt oder aufgelistet. Die Änderung gilt ab der nächsten Prüfung („Jetzt prüfen“ oder Intervall); der in Tuxdex gewählte AUR-Helper wird verwendet.

## 1.27.11

- Update-Widget-Popup: die **Knöpfe stehen jetzt oben** (direkt unter der Überschrift) und können unten nicht mehr abgeschnitten werden; die Liste zeigt 8 Zeilen und scrollt.

## 1.27.10

- Update-Widget-Popup: **breiter und höher**, Knöpfe brechen um statt abgeschnitten zu werden, Versionsangabe in eigener Zeile.
- „Plasma-Widgets neu laden“ nimmt zuerst den bewährten Weg (`kquitapp6` + `kstart`), systemd nur als Rückfall.

## 1.27.9

- Knopf **Plasma-Widgets neu laden** jetzt auch auf der **Update-Seite** (und in den Einstellungen), in jeder KDE-Plasma-Sitzung sichtbar.

## 1.27.8

- Das Update-Widget zählt jetzt **auch AUR- und Flatpak-Updates** (vorher nur pacman – „1 Update“, obwohl die App 20 zeigte); Chips zeigen Pacman / AUR / Flatpak, Listeneinträge tragen ihre Quelle.
- Neuer Knopf **Update now** (Jetzt updaten) auch im Hinweis-Popup (installiert direkt in Tuxdex).

## 1.27.7

- Das Update-Widget spricht jetzt **Deutsch**, wenn Tuxdex auf Deutsch steht (sonst Systemsprache).
- Neuer Knopf **Plasma-Widgets neu laden** (Einstellungen → Profil und Konfiguration): leert den Plasma-Cache und startet die Leiste neu. Nach einem Widget-Update einmal nötig – bis dahin zeigt Plasma das alte Widget (samt alter Knöpfe).

## 1.27.6

- Update-Widget: **„Check now“ funktioniert wieder** (die Engine führte einen unveränderten Befehl nicht erneut aus) und zeigt währenddessen „Checking …“.
- „Open updates“ / „Update now“ aus dem Widget landen auf der **Update-Seite**, auch wenn vorher Einrichtungsassistent oder Sprachwechsel laufen (vorher Dashboard).

## 1.27.5

- Beim Installieren der Vorschläge aus dem Einrichtungsassistenten zeigt die untere Leiste jetzt einen **Fortschrittsbalken** mit „Installiere: 3 von 12“ (pacman-Pakete samt Abhängigkeiten, danach Flatpaks einzeln).

## 1.27.4

- Der Einrichtungsassistent beginnt jetzt mit der **Sprachwahl** (English / Deutsch); Assistent und Hauptfenster wechseln sofort.

## 1.27.3

- Der Einrichtungsassistent (Profil, Module, Nutzung) erscheint jetzt **einmalig auch bei bestehenden Installationen**, die ihn noch nicht gesehen haben; Schließen lässt alles unverändert. Jederzeit unter Einstellungen → Profil und Konfiguration → Einrichtungsassistent.

## 1.27.2

- Update-Widget-Popup: **scrollbare Liste** aller anstehenden Updates, **nach Wichtigkeit sortiert** (major rot, Kernel/System gelb, dann der Rest), neue Buttons **Update now** (öffnet Tuxdex und startet das Update) und **Open updates** (öffnet direkt die Update-Seite). Dafür versteht Tuxdex `--page <Modul>` und `--update-now`.

## 1.27.1

- Fix: Nach einem App-Update fragt Tuxdex nur noch nach dem Plasma-Neustart, **wenn ein Widget wirklich neuen Code bekommen hat** (vorher bei jedem Update).

## 1.27.0

- Neu: **ISO-Builder** (eigenes Modul, standardmäßig aus – unter Einstellungen → Module aktivieren): Stelle dir per Klick deine eigene Arch-Linux-Live-ISO (archiso) zusammen – Kernel (linux/lts/zen/hardened), Desktop (Plasma, GNOME, Xfce, Cinnamon, LXQt, i3, Hyprland oder nur Konsole), Software-Gruppen (Browser, Office, Entwicklung, Medien, Rettungswerkzeuge, Netzwerk-Werkzeuge, Schriften, Firmware …), eigene Pakete, Shell, Kompression, nur UEFI.
- **Vorkonfigurierte Zugänge**: Rechnername, Sprache, Tastatur, Zeitzone, Benutzer mit Passwort und sudo, Root-Passwort, Auto-Anmeldung, SSH (mit öffentlichem Schlüssel) und **WLAN-Netze** (iwd- und NetworkManager-Profile, auch versteckte). Passwörter landen nur als SHA-512-Hash in der ISO und werden von Tuxdex nie gespeichert; WLAN-Schlüssel müssen im Klartext ins Abbild (Modus 600) – die Hinweise warnen davor, so eine ISO weiterzugeben.
- Laufende **Hinweise** bei der Auswahl (geschätzte Größe und freier Platz, schwache Passwörter, riskante Optionen, fehlendes archiso) und ein Experten-Export des Profilordners. Gebaut wird mit `mkarchiso` direkt in der App; das temporäre Profil mit den Geheimnissen wird danach gelöscht.
- Neue Datei `tuxdex_iso.py`; optionale Abhängigkeit `archiso`.

## 1.26.0

- Neu: **Konsole** (eigenes Modul, im Profil „Experte“ / auf Wunsch): ein eingebautes Terminal für den Linux-Alltag – echte Shell in einem Pseudo-Terminal mit Farben (256 + True Color), fett/kursiv/unterstrichen, Verlauf, Auswahl und Kopieren (Strg+Umschalt+C / V, Mittelklick), Mausrad, Größenanpassung und Cursortasten-Modi.
- **Anpassen** der Konsole: 8 Themes (Tuxdex Dark, Dracula, Nord, Solarized dunkel/hell, Gruvbox, Monokai, Matrix) oder eigene Farben (Hintergrund, Text, Cursor, Auswahl und alle 16 ANSI-Farben), Schrift, Größe und Zeilenabstand, **Hintergrundbild** mit einstellbarer Abdunkelung, Cursor-Form, Länge des Verlaufs und Shell.
- **Mehrere Tabs** (verschiebbar, zeigen den aktuellen Ordner) und **gespeicherte Sitzungen**: offene Tabs samt Ordnern unter einem Namen speichern, später laden oder löschen; auf Wunsch wird beim Öffnen die letzte Sitzung wiederhergestellt.
- Neue Abhängigkeit: `python-pyte` (Terminal-Emulation, in den Arch-Paketquellen); das Modul bietet die Installation an, falls es fehlt.

## 1.25.0

- Neu: **Ersteinrichtung** in Seiten zum Weiterklicken: Willkommen (Tuxdex wird durch dein Feedback und die Ideen der Community vorangetrieben, mit Link), **Profil** – Minimal, Normal, Experte oder Personalisiert (jedes Modul selbst wählen) –, **Woher kommst du** (Windows / neu bei Linux / erfahren; Windows-Umsteiger werden gleich gefragt, ob sie ihre Daten importieren wollen, und landen danach in „Windows-Daten“), **Wofür nutzt du den PC** (Gamer, Entwickler, Büro, Medien, Admin) und danach **Vorschläge** passender Programme, die in einem Rutsch installiert werden (pacman + Flatpak, nicht vorhandene Pakete werden übersprungen, nichts ohne Bestätigung).
- Neu: **Einstellungen → Profil und Konfiguration**: jederzeit zwischen Minimal, Normal, Experte und Personalisiert wechseln (wer ein Modul von Hand ändert, ist „Personalisiert“) und den Einrichtungsassistenten erneut öffnen.
- Neu: **Die ganze Tuxdex-Konfiguration exportieren / importieren** mit einer Kästchen-Liste, was dabei sein soll (Module und Reihenfolge, Sprache, Updater, automatische Updates, Backup, Stromverbrauch). Importe werden geprüft; die Update-Quelle und die Beta-Zustimmung werden nie exportiert oder importiert.

## 1.24.3

- Geändert (Plasma-Widget „Tuxdex Updates“): Hover-Karte und Toast nutzen jetzt wirklich das besprochene Design – eine dunkle, abgerundete Karte in der Tuxdex-Palette mit farbigem Kopf-Abzeichen, großer Überschrift, Chips, Verteilungsbalken, Monospace-Paketliste mit Trennlinien und Knöpfen im Tuxdex-Stil (vorher wurden nur schlichte Plasma-Bedienelemente gezeichnet). Die Farben sind die der App: normal türkis, Kernel/System gelb, Major rot.
- Behoben: Eine ungültige Schriftgröße im Widget-QML (ein gebrochener `pixelSize`), die Plasma abgelehnt hätte.
- Geändert: Der Ring in der Leiste hat jetzt **eine Farbe für den ganzen Zustand** statt Bögen – grün (Tuxdex) bei normalen Updates, gelb, wenn Kernel-/System-Pakete dabei sind, rot bei einem Hauptversions-Sprung; ein Häkchen, wenn alles aktuell ist.
- Neu: Nach einem App-Update, das die Plasma-Widgets installiert hat, bietet Tuxdex an, **Plasma neu zu starten** (leert den QML-Cache und startet `plasmashell` neu, bevorzugt über die systemd-Benutzereinheit), damit die neuen Widgets sofort geladen werden – kein manuelles `kquitapp6 plasmashell; kstart plasmashell` mehr.

## 1.24.2

- Behoben (Plasma-Widget „Tuxdex Updates“): Bevor die erste Prüfung fertig ist, steht in der Karte jetzt „Checking for updates …“ statt „System is up to date“, und eine fehlgeschlagene Prüfung zeigt den Grund („Check failed: …“), statt stumm zu bleiben. Das Widget-Symbol ist jetzt `system-software-update` (der alte Name fehlt in vielen Icon-Themes und zeigte eine leere Seite).

## 1.24.1

- Geändert (Plasma-Widget „Tuxdex Updates“): Die Ring-Spur folgt jetzt der Textfarbe der Leiste (auf hellen und dunklen Leisten sichtbar). Die Hover-Karte zeigt die geladene Widget-Version („widget 1.24.1“) – Plasma behält altes QML im Speicher, bis `plasmashell` neu gestartet wird; so sieht man sofort, ob das neue Design wirklich aktiv ist. `tools/release.py bump` zieht die Widget-Versionen jetzt mit der App-Version nach.

## 1.24.0

- Geändert (Plasma-Widget „Tuxdex Updates“): neuer **Ring** in der Leiste – ein dicker Ring mit dunkler Mitte und der Zahl darin, in Bögen wie in der App geteilt: **Kernel/System gelb, Hauptversions-Sprünge rot, alles andere türkis** (wichtige Bögen haben eine Mindestlänge, damit ein einzelner Kernel unter vielen Updates sichtbar bleibt).
- Neu: **Hover-Karte** – Hovern über dem Ring öffnet statt des Standard-Tooltips eine Karte im Tuxdex-Stil: Überschrift, Chips (Kernel/System, Major, normal, Neustart nötig, Quelle), Verteilungsbalken, Paketliste, Zeit der letzten Prüfung und die Knöpfe „Open Tuxdex“ / „Check now“.
- Neu: **Toast bei neuen Updates** – statt der Standard-Systemmeldung öffnet das Widget einen Toast im Tuxdex-Stil am Symbol: Ring, Überschrift („Kernel update included“ …), die ersten Pakete und die Knöpfe „Open selection“, „Arch news“, „Later“. Er schließt nach 9 s, wichtige Updates bleiben stehen, bis du sie wegklickst. Die Standard-Benachrichtigung ist jetzt optional (Widget-Einstellungen).

## 1.23.1

- Neu: **Sortierung der Module** (Einstellungen → Module): „Eigene Reihenfolge“ (Ziehen wie bisher) oder „Alphabetisch“. Gilt für die Seitenleiste und die Dashboard-Kacheln; deine eigene Reihenfolge bleibt gespeichert und kommt beim Zurückschalten wieder.

## 1.23.0

- Geändert (Navigation): Das **Dashboard ist immer das Startmenü**. In einem Modul steht links eine **Seitenleiste** mit allen Modulen samt Symbol und Name und ganz oben einem **Home-/Dashboard-Knopf** (statt der Tab-Leiste; die Einstellung „Navigation“ und der „Zurück“-Knopf unten sind entfallen). Die Seitenleiste scrollt, wenn mehr Module da sind, als hineinpassen.
- Neu: **Suche im Dashboard** – eine Suchleiste findet Einstellungen und Werkzeuge über alle Module hinweg (z. B. „Drucker“, „Speedtest“, „Lüfterkurve“, „Spiegel“), auf Deutsch und Englisch; Enter öffnet den besten Treffer.

## 1.22.2

- Behoben: Die nicht mehr genutzte Einstellung „Zähler auf der Glocke anzeigen“ des Updates-Widgets ist entfernt (die Zahl steht jetzt immer im Ring); ein Test prüft wieder, dass jede Widget-Einstellung benutzt wird.

## 1.22.1

- Geändert (Plasma-Widget „Tuxdex Updates“): Das Symbol in der Leiste ist jetzt ein **Ring mit der Anzahl** der wartenden Updates darin (normal blau/türkis, rot bei Kernel/System/Hauptversion, gedimmt bei 0, `!` bei Fehler) statt einer Glocke.
- Neu: **Benachrichtigung im Design B** bei neuen Updates – kurzer Titel („N Updates verfügbar“, bei Wichtigem in Rot „Kernel update included - reboot needed“ / „Major update included“), Paketliste mit alt → neu, Hinweis auf die Arch-News und die Knöpfe „Open selection“, „Arch news“, „Later“. Braucht ein aktuelles `libnotify`; sonst erscheint eine einfache Meldung.

## 1.22.0

- Neu: **Drucker-Modul** (eigene Kachel). Hierher verschoben aus Treiber: Drucksystem, Drucker verwalten (hinzufügen, umbenennen, Standard, pausieren, Testseite, Aufträge, Papierformat, entfernen), Reparatur (Fehlersuche, Testseite, treiberlose Warteschlange, Rollback) und die Tuxdex-Seiten. Treiber behält Grafik, WLAN, Bluetooth und die Prüfung des Drucksystems.
- Neu: **Standard-Einstellungen** pro Drucker – alle Optionen, die CUPS meldet (Papierformat, Duplex, Farbe/Graustufen, Auflösung, Qualität, Schacht …) als Auswahlfelder, gespeichert als Voreinstellung des Druckers für alle Programme.
- Neu: Der markierte Drucker zeigt seine **Adresse und IP mit Link** zur Einstellungsseite im Browser (Netzwerkdrucker; Bonjour-Namen werden zur Adresse aufgelöst).

## 1.21.1

- Neu (Drucker verwalten): **Umbenennen** – ändert den Anzeigenamen (den Browser und Druckdialoge zeigen) oder wahlweise den Systemnamen (die Warteschlange wird mit gleicher Adresse und gleichem Treiber neu angelegt, der Standard bleibt, die alte wird entfernt).
- Neu: Die Druckerliste markiert Warteschlangen, die **keine Aufträge annehmen** (⚠) – solche Drucker fehlen im Druckdialog des Browsers. „Pausieren / Fortsetzen“ aktiviert den Drucker jetzt auch wieder für Aufträge.

## 1.21.0

- Neu: **Tuxdex-Seiten zum Drucken** (Treiber → Drucker verwalten → „Seite drucken“): eine gestaltete **Tuxdex-Testseite** (Farbbalken CMYK/RGB, Verläufe, 21 Graustufen, Linien- und Rastertest, Schriftgrößen-Leiter, Sonderzeichen, Eckmarken, dazu Drucker- und Systeminfos), ein **Netzwerkbericht** (Schnittstellen, IPs, Gateway, DNS, Routen, offene Ports) und ein **Systembericht** (Hardware, Laufwerke, Pakete). Drucken oder als PDF-Vorschau öffnen. Die Testseite läuft durch den PDF-Filter (ghostscript) und hilft so auch bei der Ursachensuche für weiße Seiten – neuer Knopf „2b · Tuxdex-Testseite“ bei „Drucker reparieren“.

## 1.20.2

- Behoben (Drucker reparieren): Die Protokoll-Auswertung versteht jetzt deutsche Meldungen und erkennt „Drucker beschäftigt / nicht erreichbar“ als Verbindungsproblem (mit Rat: hängende Aufträge abbrechen, Drucker aus- und einschalten, Verbindung prüfen) – und ignoriert harmloses Rauschen (colord, Abos, „Treiber veraltet“), statt es zu markieren.

## 1.20.1

- Behoben (Drucker reparieren): „Fehler suchen“ las `/var/log/cups/error_log`, die es unter Arch nicht gibt (CUPS loggt ins Journal) – jetzt wird zuerst das Journal gelesen (die Datei als Rückfall) und die auffälligen Zeilen stehen direkt im Feld. „Testseite drucken“ meldet jetzt Erfolg oder den genauen Fehler im Feld, statt nur ins Ausgabefeld ganz unten zu schreiben.

## 1.20.0

- Neu: **Drucker verwalten** (Treiber → Drucker): Drucker auflisten, **Drucker hinzufügen** (im Netzwerk/per USB suchen über `ippfind`/`lpinfo` oder Adresse eintippen; treiberlos mit IPP Everywhere oder generischer Treiber), Standarddrucker festlegen, pausieren/fortsetzen, Testseite drucken, Aufträge abbrechen, Standard-Papierformat setzen und Drucker entfernen – ohne `system-config-printer`. „Drucker reparieren“ steht direkt darunter.

## 1.19.1

- Behoben: Der Speedtest zeigte eine viel zu hohe Antwortzeit (z. B. 2160 ms), weil jede Messung eine neue Verbindung aufbaute (DNS, TLS, evtl. hängender IPv6-Weg). Jetzt wird über eine offene IPv4-Verbindung gemessen und der Verbindungsaufbau nicht mitgezählt – der Wert ist mit einem Ping vergleichbar.

## 1.19.0

- Neu: **Gesamtverbrauch** (Taskmanager → Leistung, Feld „Stromverbrauch“). Am Akku wird die echte Leistungsaufnahme des ganzen Geräts angezeigt; am Netzteil schätzt Tuxdex sie aus Prozessor (RAPL) + Grafikkarte (AMD/NVIDIA) + einer einstellbaren Grundlast (Standard 12 W Laptop / 35 W Desktop). Mit Aufschlüsselung, einem **kWh-Zähler** für heute / 7 / 30 Tage samt Kosten nach deinem Strompreis (zählt, solange Tuxdex geöffnet ist) und einem Knopf, der die CPU-Zähler lesbar macht (RAPL ist standardmäßig nur für root lesbar).
- Neu im Widget **Tuxdex Monitor**: Stromverbrauch (gesamt, `~` = geschätzt).

## 1.18.0

- Neu: **Drucker reparieren** (Treiber → Drucker) für weiße Seiten und Filterfehler, mit den Schritten, die meist die Ursache finden: 1) Fehler im CUPS-Protokoll suchen (Kurzdiagnose für ghostscript-/cups-filters-Probleme), 2) Testseite drucken (trennt PDF-Filter von Treiber), 3) Warteschlange treiberlos neu anlegen (IPP Everywhere, umgeht alte PPD-Treiber), 4) `ghostscript` / `cups-filters` / `cups` auf eine ältere Version aus dem pacman-Cache zurücksetzen. Zeigt außerdem die installierten Versionen zum Vergleich mit einem anderen PC.

## 1.17.0

- Neu: **Updates – auswählen, was installiert wird.** Jedes Update hat ein Kästchen (standardmäßig alle angehakt), dazu „Alle auswählen / Keine auswählen“. Bei einer Auswahl heißt der Knopf „Auswahl installieren (n)“; es werden nur angehakte Pakete installiert (`pacman -S --needed …`, AUR-Helper, `flatpak update <IDs>`), mit deutlichem Hinweis, dass Arch Teil-Updates nicht unterstützt. Der Gesamt-Download zeigt die Auswahl.
- Neu: **Netzwerk-Modul** (eigene Kachel). Enthält einen **Speedtest** (Antwortzeit, Download, Upload gegen Cloudflare) und alles Netzwerkbezogene, das vorher unter Sicherheit lag: offene Ports, lokale/öffentliche IP, Leak-Test, Mullvad VPN und Firewall. Sicherheit behält den Check, die Übersicht und die Checkliste und verweist auf das neue Modul.

## 1.16.1

- Geändert (Hybrid-Grafik): Der Installieren-Knopf ist nicht mehr über die volle Breite und zeigt den Download-Fortschritt während der Installation.
- Neu: **Programme pro Grafikkarte festlegen** – alle installierten Programme aus dem Menü stehen in drei Spalten (Gemischt / APU / GPU); per Drag & Drop in eine Spalte ziehen, damit das Programm dauerhaft auf dieser Karte startet (es wird ein Benutzer-Starter mit `switcherooctl launch -g N` geschrieben; „Gemischt“ entfernt ihn wieder, eigene Starter werden gesichert). Mit Suchfeld. Flatpaks sind nicht abgedeckt.

## 1.16.0

- Neu: **Hybrid-Grafik (switcherooctl)** unter „Einrichten“. Für Laptops mit zwei Grafikkarten: zeigt die Karten, startet ein beliebiges Programm auf der gewählten Karte (`switcherooctl launch -g N …`) und bietet an, `switcheroo-control` zu installieren und zu aktivieren, falls es fehlt. Das Feld erscheint nur, wenn zwei Karten oder das Werkzeug vorhanden sind.

## 1.15.1

- Geändert: Das Widget **Tuxdex Updates** ist jetzt eine echte Glocke (eigenes Symbol, so groß wie die Leiste es zulässt, farbig bei wartenden Updates, rot bei Kernel/System/Hauptversionen).
- Geändert: Das Widget **Tuxdex FPS** zeigt auf dem Desktop immer einen großen Wert (solange kein Spiel läuft „– FPS“ mit Grund) und hat den Knopf **„MangoHud für alle Spiele einrichten“**, der die MangoHud-Einstellungen (Log-Ordner, Autostart) für dich schreibt – danach Spiele einfach mit `mangohud` starten.

## 1.15.0

- Neu: Plasma-Widget **„Tuxdex Ping“** – Latenz zu einem Server deiner Wahl (Standard 1.1.1.1) als farbiger Punkt mit Text: grün, gelb oder rot nach Schwellwerten, die du einstellst; im Popup zusätzlich Paketverlust, Min/Max und Jitter. Es werden nur einfache Hostnamen/IPs akzeptiert.
- Neu: Plasma-Widget **„Tuxdex FPS“** – Bildrate des laufenden Spiels, grün/gelb/rot nach Schwellwerten. Die FPS kommen aus MangoHud-Logs (eine systemweite FPS-Quelle gibt es nicht); das Widget zeigt die einzurichtende Steam-Startoption (`MANGOHUD_CONFIG=output_folder=…,autostart_log=1,log_interval=500 mangohud %command%`). Bei uns noch nicht mit echtem MangoHud getestet – bitte melden, falls keine Werte erscheinen.

## 1.14.0

- Neu: zweites Plasma-Widget **„Tuxdex Updates“** – eine Update-Glocke für die Taskleiste mit der Zahl wartender Pacman-Updates als Zähler, Popup-Liste (Kernel/System und Hauptversionen in Rot), Benachrichtigung bei neuen Updates und den Knöpfen „Tuxdex öffnen“ und „Jetzt prüfen“. Einstellungen: Prüfintervall, Benachrichtigung, Zähler, Listenlänge. Nutzt `checkupdates` (Paket `pacman-contrib`) und ändert nichts am System.
- Neu im Widget **Tuxdex Monitor**: Akku und Lüfterdrehzahl, Namen an/aus, Balken an/aus, rote Hervorhebung ab einem Schwellwert, Textgröße.

## 1.13.1

- Behoben: Das Plasma-Widget in der Taskleiste hatte keine feste Größe (und die Klickfläche zählte als zusätzliche Layout-Zelle), deshalb konnte es in der Leiste und im Bearbeitungsmodus unsichtbar sein. Jetzt hat es eine richtige Größe und einen Platzhalter, wenn nichts angezeigt wird.

## 1.13.0

- Neu: **Plasma-Widget „Tuxdex Monitor“** für KDE Plasma 6 (Wayland und X11). Zeigt CPU-Auslastung, CPU-Temperatur, RAM, GPU-Auslastung/-Temperatur/VRAM (AMD und NVIDIA) und Netzwerk-Tempo – als Mini-Widget in der Taskleiste (kompakte Beschriftung) oder als Desktop-/Popup-Widget mit Balken. Werte und Aktualisierungsintervall stellst du in den Widget-Einstellungen ein. Kommt mit dem Paket; hinzufügen per Rechtsklick auf Leiste oder Desktop → „Miniprogramme hinzufügen“ (einmal ab-/anmelden oder `plasmashell` neu starten). FPS ist nicht enthalten: Es gibt keine zuverlässige systemweite FPS-Quelle (dafür wären MangoHud/gamescope nötig).

## 1.12.1

- Behoben: Tuxdex stürzte beim Start ab („string indices must be integers“), sobald ein Update eine Downloadgröße hatte – die neue Gesamt-Download-Zeile im Updater benutzte eine übrig gebliebene Variable. Ein Test deckt den Fall jetzt ab.

## 1.12.0

- Neu: **Automatische Updates** (Knopf „Automatische Updates …“ im Updater). Pro Quelle wählbar, ob Pacman, AUR oder Flatpak sich selbst aktualisieren dürfen, dazu Zeitplan (täglich/wöchentlich, Uhrzeit) über systemd-Timer (verpasste Läufe werden nachgeholt). Sicherheit: Kernel/Basis-System und Hauptversions-Sprünge lassen sich zurückhalten – dann wird die ganze Quelle ausgelassen (nie ein Teil-Update) und der Status zeigt, was angehalten wurde. Standardmäßig nur am Netzteil und nie bei gesperrtem pacman. AUR braucht sudo ohne Passwort und ist deutlich als Risiko markiert. Letzte Läufe zeigt der Dialog an. Braucht die Paketinstallation.

## 1.11.0

- Neu: **Spiegelserver** – Knopf „Spiegelserver …“ im Updater. Misst Antwortzeit und Tempo aller Server aus `/etc/pacman.d/mirrorlist`, setzt den gewählten an die erste Stelle (die alte Liste wird als `mirrorlist.tuxdex.bak` gesichert) oder sortiert die Liste automatisch (`cachyos-rate-mirrors` oder `reflector`, optional pro Land; bietet die Installation von `reflector` an).

## 1.10.2

- Neu: **Downloadgröße pro Update** in einer neuen Spalte „Größe“ (sortierbar, ausblendbar). Pacman und Flatpak zeigen die Downloadgröße, der Tooltip auch die installierte Größe; AUR-Pakete werden gebaut und zeigen „—“. Über der Tabelle: Gesamt-Download der angezeigten Quellen.

## 1.10.1

- Neu: **`tools/setup-signing.sh`** richtet die Paket-Signatur in einem Schritt ein (Schlüssel erzeugen, Fingerabdruck ins Repository, GitHub-Secret setzen). Anleitung in `docs/SIGNING.md`, dort auch, was bestehende Installationen beim ersten signierten Release tun müssen.
- Behoben (greift erst mit aktiver Signatur): Das signierte Update in Tuxdex prüft die Signatur selbst gegen den fest eingebauten Fingerabdruck und lässt pacman danach nur noch das Paket installieren – vorher hätte pacman die Signatur noch einmal gegen den eigenen Schlüsselbund prüfen wollen und wäre am unbekannten Schlüssel gescheitert.
- Prüfungen auf GitHub robuster: Läufe nur noch für `main` und `beta` (nicht mehr doppelt für `develop`), Zeitlimit, drei Versuche bei kurzen Spiegelserver-Ausfällen, die Tests starten keine Hintergrund-Prüfungen mehr. Das soll Fehlalarm-Mails vermeiden.

## 1.10.0

**Updater: mehr Angaben zu jedem Update**
- Neu: Spalte **Veröffentlicht** (Erscheinungsdatum) und Spalte **Von** mit dem Herausgeber – bei pacman der Paketbetreuer („Packager“), beim AUR der Betreuer, bei Flatpak der Entwickler (Flathub). Der Name ist ein **Link zum Überprüfen**: Klick öffnet die Paketseite auf archlinux.org, die AUR-Seite bzw. die Flathub-Seite im Browser. AUR-Pakete **ohne Betreuer** sind als „verwaist“ markiert – das kann jeder übernehmen, deshalb besonders genau prüfen. Die Angaben werden nach der Prüfung im Hintergrund geholt („…“ solange sie fehlen) und gemerkt.
- Neu: **Sortieren** per Klick auf eine Überschrift (Paket, Quelle, Installiert, Neu, Veröffentlicht, Von, Hinweis) – nochmal klicken kehrt um. Die Sortierung wird gemerkt.
- Neu: **Spalten umsortieren und ausblenden**: Überschriften ziehen, „Spalten …“ oder Rechtsklick auf die Überschrift zum Ein-/Ausblenden, „Standard wiederherstellen“. „Paket“ bleibt immer sichtbar. Alles wird gemerkt.
- Neu: Deine **Quellen-Auswahl** (Pacman / Flatpak / AUR) wird gespeichert, und **abgewählte Quellen verschwinden aus der Liste** und aus der Zahl der Updates.
- Neu: **AUR-Helper wählbar** (paru, yay oder pikaur – es stehen nur installierte zur Auswahl). Die Wahl gilt auch für Software → Installieren aus dem AUR.
- Flatpak: Bei Einträgen ohne Version steht jetzt der Zweig (z. B. bei doppelten Runtimes), und Quelle, Zweig und Architektur werden für die Abfrage genutzt.

## 1.9.1

- Neu im Modul **Lüfter**: **Energie- und Lüfterprofil** für Notebooks, deren Lüfter Linux nicht direkt regeln kann (z. B. viele ASUS-Geräte – dort ist nur die Drehzahl lesbar). Tuxdex zeigt das Profil der Firmware (`platform_profile`: leise / ausgewogen / Leistung, je nach Gerät) und setzt es per Klick; die Firmware stimmt dann Lüfter und Leistung darauf ab. Optional wird es bei jedem Start wieder gesetzt (über den Lüfter-Dienst).
- Das Modul zeigt jetzt unter „Keine regelbaren Lüfter gefunden“, **was das Gerät anbietet** (Energieprofil, Lüfter-Chips, Firmware-Lüfterkurve) – zum Kopieren in Fehlerberichte, damit weitere Geräte unterstützt werden können.
- Layout: Zusatzhöhe geht an das Ausgabefeld statt die Karten auseinanderzuziehen.

## 1.9.0

- Neu: Modul **Lüfter** (Dashboard-Kachel und Tab). Zeigt Drehzahlen (U/min) und Temperaturen live, lässt jeden regelbaren Lüfter auf **Automatik**, eine **feste Geschwindigkeit** oder eine eigene **Lüfterkurve** stellen. Die Kurve zeichnest du mit der Maus: Punkte ziehen, Doppelklick fügt einen hinzu, Rechtsklick entfernt ihn; eine gelbe Linie zeigt die aktuelle Temperatur, Vorlagen „Leise“, „Ausgewogen“ und „Kräftig“ sind dabei. Ein Punkt kann nie unter den vorherigen rutschen – ein heißerer Prozessor bekommt nie weniger Luft.
- Umgesetzt wird das von einem kleinen Dienst (`tuxdex-fans.service`, kommt mit dem Paket): Bei der **Notfalltemperatur (90 °C)** oder einem ausgefallenen Temperaturfühler läuft der Lüfter mit 100 %; beim Abkühlen wird er höchstens um 4 Punkte pro Durchlauf langsamer (ruhiger Lauf); beim Beenden bekommt jeder Lüfter seinen ursprünglichen Modus von der Firmware zurück. „Alle Lüfter zurück auf Automatik“ stoppt den Dienst und löscht die Einstellung. Die Konfiguration nennt Lüfter nur als „Chip:Nummer:Datei“ – nie als Pfad.
- Gilt nur für Lüfter, die Linux regeln darf (z. B. viele Desktop-Mainboards, einige Notebooks). Wo das nicht geht, sagt das Modul warum und nennt Auswege. NVIDIA-Karten mit dem proprietären Treiber tauchen nicht auf. **Noch nicht offiziell getestet – bitte zuerst mit moderaten Werten ausprobieren.**
- Das Dashboard ist jetzt **mittig zentriert** (Überschrift, Kacheln, auch die letzte Reihe).
- Der „Zurück“-Knopf im Dashboard-Modus sitzt jetzt **unten links** statt oben.

## 1.8.0

- Neu: **Dashboard statt Tab-Leiste** (Einstellungen → Navigation). Jedes Modul bekommt eine quadratische Kachel mit eigenem Symbol; ein Klick öffnet es. Oben erscheint dann „⌂ Dashboard“, um zurückzukommen, die Tab-Leiste ist ausgeblendet, und Tuxdex startet im Dashboard. Die Kachel „Updates“ zeigt die Zahl offener Updates. Die gewählte Reihenfolge der Module und abgewählte Module gelten auch hier; Kacheln lassen sich mit Tab und Enter bedienen. Standard bleibt die Tab-Leiste, die Umschaltung wirkt sofort.

## 1.7.4

- Neu: Die Module lassen sich in **Einstellungen → Module per Drag & Drop** umsortieren. Zieh eine Zeile am Griff ⠿ an die gewünschte Stelle; eine Linie zeigt, wo sie landet, und die Leiste oben folgt sofort. Die Pfeil-Knöpfe sind dafür weggefallen; per Tastatur geht es mit Alt + ↑ / ↓ am fokussierten Griff.

## 1.7.3

- Behoben: In den Verläufen beim Update lief die Kurve in die Zahl des Höchstwerts hinein. Der Höchstwert steht jetzt in einem eigenen Streifen über dem Verlauf, mit einer gestrichelten Linie in seiner Höhe.

## 1.7.2

**Updater: Live-Anzeige oben im Bereich „Update-Informationen“**
- Neu: Während des Updates zeigen zwei Verläufe **Netzwerk-Download** und **Festplatte** (Lesen + Schreiben) – je mit aktuellem Wert sowie **Min, Ø und Max**. Der Mindestwert zählt nur Zeiten mit Aktivität, sonst wäre er wegen der Pausen zwischen den Downloads immer 0. Nach dem Update bleiben Verlauf und Werte als „Letztes Update“ stehen.
- Neu: Darunter steht, **von welchem Server** die Pakete kommen („Pakete kommen von geo.mirror.pkgbuild.com“). Erkannt wird das an den offenen Verbindungen zu den Spiegelservern aus deiner Spiegelliste und pacman.conf (`ss`, aus `iproute2`); gezählt wird nur, was zu einem dieser Server gehört – nie z. B. der Browser.
- Der **Fortschrittsbalken** („48 / 132“) sitzt jetzt direkt darunter statt über der Tabelle.
- Schneller: Beim laufenden Update wird die Anzeige nicht mehr bei jeder Zeile komplett neu aufgebaut (pacman.log wurde dabei jedes Mal neu eingelesen).

## 1.7.1

- **Englisch ist jetzt überall der Standard:** Auf GitHub ist `README.md` englisch (Deutsch: `README.de.md`), ebenso `CHANGELOG.md` (Deutsch: `CHANGELOG.de.md`); Issue- und Diskussionsvorlagen, `SECURITY.md` und `CONTRIBUTING.md` nennen Englisch zuerst. GitHub-Releases zeigen den englischen Text zuerst.
- Paketbeschreibung (`pacman -Si tuxdex`) und optionale Abhängigkeiten sind englisch; der Menü-Eintrag ist englisch und bringt die deutschen Texte für deutsche Systeme mit.
- Die App selbst und der Installer (`install.sh`) starten weiterhin auf Englisch; Deutsch gibt es in den Einstellungen bzw. mit `--de`.
- Der Updater zeigt die Änderungsliste auf Deutsch nur, wenn Deutsch eingestellt ist, sonst auf Englisch.
- `yay` steht jetzt wie `paru` unter den optionalen Abhängigkeiten.

## 1.7.0

**Updater**
- Neu: Während des Updates **verschwinden installierte Pakete aus der Liste**. Die Zahl am Tab „Updates [n]“ und unten rechts sinkt live mit, darüber zeigt ein Balken „12 / 132“ den Fortschritt, und das Abzeichen oben meldet „Update läuft · 12 von 132 installiert“. Nach dem Update wird zur Sicherheit noch einmal geprüft. (Flatpak-Apps und AUR-Pakete, die erst gebaut werden, tauchen erst nach dem Lauf als erledigt auf.)
- Neu: **Signaturprüfung sichtbar.** In „Update-Informationen“ steht, ob die Paket-Signaturen geprüft werden („Wird geprüft …“), gültig waren („✓ Alle Signaturen gültig“) oder nicht („✕ Signaturprüfung fehlgeschlagen“ mit der Meldung von pacman). Davor siehst du das Datum des Schlüsselbunds und ob ein `archlinux-keyring`-Update wartet. Schlägt die Prüfung fehl, bietet „Schlüsselbund erneuern“ den üblichen Weg an: zuerst nur `archlinux-keyring` aktualisieren, dann das Update erneut starten.
- Einstellungen → Aktualisierung zeigt jetzt ehrlich, ob die **Tuxdex-Pakete selbst** signaturgeprüft werden („Signaturprüfung aktiv“ oder „noch nicht aktiv“).

**Module**
- Neu: **Reihenfolge der Module** selbst festlegen (Einstellungen → Module, Pfeile ↑ ↓, „Reihenfolge zurücksetzen“). Die Leiste folgt sofort, Tuxdex startet mit dem ersten Tab der Leiste, und neue Module kommen künftig automatisch ans Ende.

**Unter der Haube**
- Neue Tests für Fortschritts- und Signatur-Erkennung (deutsche und englische pacman-Ausgabe) und für die Reihenfolge; die Reihenfolge wird wie die Modul-Auswahl vor alten Einstellungs-Kopien geschützt.

## 1.6.2

**Sicherheitsnetz**
- Behoben: Auf einem frischen Arch stürzte Tuxdex beim Start ab, weil `qt6-svg` nicht als Abhängigkeit eingetragen war. Gefunden hat das die neue automatische Prüfung beim ersten Lauf.
- Neu: Jeder Stand wird automatisch in einem frischen Arch-Container geprüft – Linter, über 40 Tests (jedes Modul wird einmal in beiden Sprachen aufgebaut) und der Paketbau. Ohne grüne Prüfungen entsteht kein Release mehr.

**Fehlersuche**
- Neu: **Einstellungen → Fehlersuche** mit „Protokoll öffnen“ und „Systeminfos kopieren“. Das Protokoll (`~/.cache/tuxdex/tuxdex.log`) hält unbehandelte Fehler und fehlgeschlagene Befehle fest – ohne Passwörter, der Benutzername wird durch `~` ersetzt. Die frühere Datei `~/tuxdex_error.log` im Home-Ordner entfällt.
- „Feedback“ legt die Systeminfos (Version, Distribution, Kernel, Desktop) gleich in die Zwischenablage.
- Fehler, die bisher still verschluckt wurden, landen jetzt im Protokoll – etwa wenn Einstellungen nicht gespeichert werden können oder die Einstellungsdatei beschädigt ist.

**Signaturen (vorbereitet)**
- Installer, pacman-Repository und Aktualisierung können Paket-Signaturen prüfen. Aktiv wird das, sobald der Signaturschlüssel veröffentlicht ist; bis dahin ändert sich nichts. Der stabile Kanal installiert dann nur noch Pakete mit gültiger Signatur.
- Aktualisierung aus einem **fremden** GitHub-Repository fragt jetzt jedes Mal ausdrücklich nach, weil dessen Code mit root-Rechten installiert wird.

**Unter der Haube**
- Der englische Sprachkatalog liegt in einer eigenen Datei (`tuxdex_i18n.py`); `tuxdex.py` ist dadurch rund 17 % kleiner.
- Aufgeräumt: unbenutzte Variablen und doppelte Katalog-Einträge entfernt.

## 1.6.1.11

- Behoben: Software → „AUR / Fremd-Pakete“ (und „Programme“) zeigte den Fehler „'list' object has no attribute 'get'“. Ursache war ein doppelter Funktionsname seit 1.6.1.5.
- Speicher: Alle Prozentwerte im Diagramm beziehen sich jetzt auf die ganze Platte (vorher Kategorien auf den belegten Platz, „Frei“ auf die Platte – das passte nicht zusammen).

## 1.6.1.10

- Akku-Kachel: Die Leistung zeigt jetzt ein Vorzeichen – **+** beim Laden (Energie fließt in den Akku), **−** beim Entladen.

## 1.6.1.9

- Behoben: Die Modul-Auswahl (Einstellungen → Module) ging manchmal verloren, weil die Update-Prüfung mit einer alten Kopie der Einstellungen darüber schrieb. Modul-Auswahl und Beta-Zustimmung werden jetzt nur noch beim Ändern selbst gespeichert; die Datei wird zudem sicher (atomar) geschrieben.
- Energieverbrauch: Beim Laden zeigt die Kachel nicht mehr die Ladeleistung (die steht beim Akku), sondern den Prozessor-Verbrauch oder „nicht messbar“.

## 1.6.1.8

- Taskmanager → Leistung: Die Netzwerk-Kachel zeigt die aktuelle Download-Geschwindigkeit und **über welche Verbindung** (z. B. wlan0, WLAN) der Internetverkehr läuft, auch bei VPN.
- Neu: Kachel **Energieverbrauch** mit der aktuellen Leistung in Watt – vom Akku (ganzes Gerät) oder, ohne Akku, vom Prozessor (RAPL, falls lesbar).

## 1.6.1.7

- Neu: Unterstützung für **yay** neben paru (AUR-Updates, AUR-Installation, Build-Cache). Ist beides installiert, wird paru verwendet.

## 1.6.1.6

- Tuxdex startet jetzt standardmäßig auf Englisch (Deutsch weiterhin in den Einstellungen wählbar).
- Der Konsolen-Installer `install.sh` ist englisch; Deutsch mit `--de` oder `TUXDEX_LANG=de`.
- Im englischen Modus laufen pacman & Co. ebenfalls englisch (Log-Ausgaben nicht mehr deutsch).
- Behoben: Die Zeit in der Benutzerliste („216 Tage 2 Std.“) wird im englischen Modus übersetzt.
- Behoben: Treiber zeigte „Pakete fehlen“, obwohl alles installiert war (ersetzte Pakete wie `libva-mesa-driver` werden jetzt über „provides“ erkannt).
- Behoben: Abschlussmeldung nach der Treiber-Installation war im englischen Modus halb deutsch.

## 1.6.1.5

- Diagnose „Updates schlagen fehl“ prüft jetzt jedes Repo aus der pacman.conf (auch CachyOS) und zeigt, welche Spiegel ausgefallen sind – mit Behebung per `cachyos-rate-mirrors` bzw. `reflector`.
- Neu: Warnung bei veralteten Paketlisten (404-Fehler beim Installieren) mit Aktualisierung per Klick.
- Neu: Erkennt defektes IPv6 („bad address“ beim Laden von `tuxdex.db`) und nennt die Lösung (IPv4 erzwingen).
- Kernel-Installation weist auf die Diagnose hin, falls die Datenbanken nicht synchronisiert werden können.

## 1.6.1.4
Kernel-Modul (Beta).

- Englische Anzeige: Der Satz unter dem CPU-Governor war halb deutsch und „Aktuell“ wurde falsch als „Up to date“ übersetzt – behoben.

## 1.6.1.3
Kernel-Modul (Beta).

- **Bootloader wird auch ohne Leserechte erkannt**: Ist `/boot` (EFI-Partition) für normale Benutzer nicht lesbar, erkennt Tuxdex GRUB, systemd-boot, Limine und rEFInd jetzt zusätzlich über die Boot-Einträge der Firmware (`efibootmgr`) und die installierten Pakete. Vorher stand dort „Unbekannt“. Eine nicht lesbare `grub.cfg` wird nicht mehr fälschlich als „Kernel fehlt im Bootmenü“ gemeldet.
- „Paket“ in der Kernel-Anzeige ist jetzt übersetzt.

## 1.6.1.2
Feedback-Knopf (Beta).

- Der Feedback-Knopf oben ist jetzt **grün** wie der im Kernel-Modul und hat kein Emoji mehr.

## 1.6.1.1
Feedback (Beta).

- **Feedback-Knopf oben in der Leiste** (neben dem BETA-Kennzeichen), in jedem Modul sichtbar: öffnet die Rückmeldeseite auf GitHub für Fehler, Fragen, Ideen und Beta-Feedback. Der Knopf im Kernel-Modul bleibt.

## 1.6.1
Kernel-Verwaltung (Beta).

- **Neues Modul „Kernel“**: zeigt den laufenden Kernel, den **Scheduler** (BORE, EEVDF …) und den **CPU-Governor** (bis zum Neustart umschaltbar). **Kernel installieren** aus den Paketquellen – auch die von **CachyOS** (`linux-cachyos`, `-lts`, `-rc` …) – jeweils mit Headers und, wenn ein NVIDIA-Treiber installiert ist, dem passenden Modulpaket.
- **Bootmenü**: Nach dem Installieren oder Entfernen erzeugt Tuxdex das Bootmenü neu (GRUB mit Sicherung der `grub.cfg`, systemd-boot über `sdboot-manage`, Limine über `limine-update`) und prüft, ob der Kernel wirklich eingetragen ist. Fehlt er, weist die Liste darauf hin. Damit läuft der Kernel nach dem Neustart wirklich und wird von `uname -r` und fastfetch richtig angezeigt.
- Der laufende Kernel lässt sich nicht entfernen.
- **Wichtig:** Das Modul ist noch **nicht offiziell getestet**. Änderungen an Kernel und Bootmenü können dazu führen, dass der Rechner nicht mehr startet – bitte zuerst in einer **virtuellen Maschine (VM)** ausprobieren und vorher ein Backup anlegen. Dazu steht ein Hinweis im Modul – mit einem Knopf **„Feedback geben“**. Rückmeldungen, was geklappt hat und was nicht, sind ausdrücklich erwünscht.

## 1.6.0.3
Tab „Updates“ (Beta).

- Die Zahl offener Updates am Tab steht jetzt in **eckigen Klammern und farbig**: „Updates [20]“ – gelb, bei wichtigen Updates rot.

## 1.6.0.2
Lizenz (Beta).

- **Lizenz**: Tuxdex steht ab dieser Version unter der **GPL-3.0-or-later**. `LICENSE`, `PKGBUILD`, README, SECURITY-Hinweise, der „Über“-Dialog und die Quelltext-Kopfzeilen (SPDX) sind angepasst. Wer Tuxdex verändert und weitergibt, muss den Quellcode unter derselben Lizenz mitgeben.

## 1.6.0.1
Auswahllisten (Beta).

- **Dropdowns**: Alle Auswahllisten in Tuxdex zeigen jetzt bis zu **5 Einträge vollständig** und scrollen erst bei mehr. Am unteren Bildschirmrand klappt die Liste nach oben auf, statt auf ein bis zwei halbe Zeilen zusammengedrückt zu werden. Bedienung wie gewohnt: Maus, Pfeiltasten, Enter, Esc.

## 1.6.0
Treiber, Diagnose und Windows-Daten (Beta).

Drei neue Module aus der Roadmap:

- **Treiber**: Erkennt Grafikkarte, WLAN, Bluetooth und Drucker und richtet fehlende Treiber mit einem Klick ein (pacman). NVIDIA mit Hinweis je nach Kartengeneration (open-Treiber ab Turing, Legacy-Hinweis für ältere), Kernel-passende Pakete (auch DKMS und CachyOS), Hybrid-Laptops (`prime-run`); AMD und Intel mit Vulkan und Videobeschleunigung; WLAN mit Hinweisen zu Broadcom, Realtek und Intel-Firmware und Entsperren des Flugmodus; Bluetooth (bluez, Dienst, Sperre); Drucker (CUPS, Avahi, HP).
- **Diagnose**: Fehlersuche in Klartext für „Internet / WLAN geht nicht“, „Kein Ton“, „Bluetooth geht nicht“, „Bildschirm / Grafik“, „System startet langsam“, „Speicher ist voll“, „Updates schlagen fehl“ und „Drucker druckt nicht“. Jeder Befund erklärt verständlich, was los ist, und bietet wo möglich einen Knopf zur Behebung. Dazu ein **Gerätemanager** mit Treiber je Gerät (gelb: kein Treiber geladen).
- **Windows-Daten**: Findet NTFS-/Windows-Laufwerke, hängt sie nur lesend ein (mit klaren Hinweisen bei Schnellstart/Ruhezustand und BitLocker) und übernimmt Dokumente, Bilder, Videos, Musik, Downloads und Desktop – in einen eigenen Ordner oder direkt in deine Ordner. Vorhandene Dateien werden nie überschrieben. Erkennt Dual-Boot und weist auf os-prober hin.
- Die Tab-Leiste und Listen räumen alte Zeilen jetzt sofort ab (kein Überlappen beim schnellen Neuzeichnen).

## 1.5.17.2
Anmelde-Dialog (Beta).

- **Pop-ups**: Passen sich nach dem Aufbau der Beschriftungen in der Größe an. Beim Anmelde-Fenster konnten sich Eingabefeld und Knöpfe sonst zusammenschieben, wenn das Fenster zu klein blieb.

## 1.5.17.1
Tab-Leiste (Beta).

- **Pfeile ‹ ›** springen genau **einen Tab** weiter, mit kurzer Animation. Die Schrittweite richtet sich nach der tatsächlichen Breite der Tabs (Sprache, Schriftgröße), statt einer festen Pixelzahl.

## 1.5.17
Standard-Apps (Beta).

- **Einrichten → Standard-Apps**: Die Auswahl wurde bei vielen Systemen nicht wirksam, vor allem unter KDE. Dort hat die Datei `kde-mimeapps.list` Vorrang vor `mimeapps.list`, und `xdg-mime` schreibt nur in die zweite. Tuxdex trägt die Standard-App jetzt in alle relevanten Dateien ein (auch die der laufenden Oberfläche), nimmt sie aus den „Removed Associations“ und prüft danach, was wirklich gilt. Das Ergebnis steht direkt unter der Auswahl – auch eine Warnung, falls die Oberfläche es überschreibt.

## 1.5.16
Umbenennung (Beta).

- Das Modul „USB-Stick“ heißt jetzt **„Flash-Stick“** (Seitenüberschrift „Stick flashen“) – „flashen“ ist der übliche Begriff dafür, ein Abbild auf einen Stick zu schreiben.

## 1.5.15
Tab-Leiste (Beta).

- **Kleine Fenster**: Passen nicht alle Module in die Leiste, werden die Namen nicht mehr abgeschnitten. Die Tabs behalten ihre volle Breite, die Leiste lässt sich scrollen (Mausrad oder die Pfeile ‹ ›), und der gewählte Tab scrollt automatisch ins Bild. Pfeile erscheinen nur, wenn sie gebraucht werden.

## 1.5.14
Sprachwechsel ohne Neustart (Beta).

- **DE | EN**: Die Sprache wechselt sofort – Tuxdex baut das Fenster in der neuen Sprache neu auf und bleibt an derselben Stelle (gleicher Tab, gleiche Fenstergröße und -position). Läuft gerade ein Vorgang (Update, Backup, Scan …), wird nicht gewechselt, damit dessen Anzeige nicht verloren geht; die Sprache gilt dann ab dem nächsten Start oder nach erneutem Umschalten.

## 1.5.13
Beta-Kennzeichnung.

- **Reifegrad**: Das Kennzeichen oben in der Leiste heißt jetzt **BETA** statt ALPHA – ebenso der Hinweis vor der ersten root-Aktion, README, SECURITY.md und der Installer. Die bereits gegebene Zustimmung bleibt gültig.

## 1.5.12
Versionsnamen (Beta).

- **Namensschema**: Die stabile Version heißt einfach „1.5.2“, der Beta-Zweig „1.5.12-beta“. Das frühere „-alpha“ hinter jeder Nummer entfällt. Welcher Kanal die installierte Version ist, ermittelt Tuxdex durch Vergleich mit den Versionen auf GitHub (neuer als die stabile = Beta) und merkt sich die Werte auch ohne Netz. Gilt für Statusleiste, Einstellungen, Update-Fenster und GitHub-Releases (Releases aus `main` tragen keinen Zusatz).

## 1.5.11
Fehlerbehebung (Beta).

- **Einstellungen → Aktualisierung**: Hinter der installierten Version stand immer „(Stabil)“, auch bei der Beta. Jetzt zeigt Tuxdex den richtigen Kanal – „Stabil“, „Beta“ oder „Entwicklungsstand“ (neuer als die Beta) –, ermittelt durch Vergleich mit den Versionen auf GitHub.

## 1.5.10
Sprache (Beta).

- **Einstellungen → Sprache**: statt der Auswahlliste gibt es jetzt einen Umschalter **DE | EN**.

## 1.5.9
Installations-Anzeige (Beta).

- **„Version … verfügbar“** (unten rechts): Ein Klick öffnet die Einstellungen und springt direkt zum Update-Feld – ohne Scrollen. Ein zweiter Klick schließt die Einstellungen wieder.
- **Fortschritt in %**: Die Anzeige springt nicht mehr nach wenigen Sekunden auf 99 %. Tuxdex rechnet jetzt einen echten Gesamtfortschritt aus der Ausgabe von pacman (Download, Prüfungen, Installation Paket für Paket) und Flatpak (Paket i von n). Die Zahl springt nie zurück; 100 % gibt es erst, wenn der Vorgang fertig ist.
- **Eigene Leiste je Zeile**: Läuft eine Installation, wird die Zeile des Programms umrahmt und zeigt unter der Beschreibung eine Fortschrittsleiste – so ist sofort klar, welches Programm gerade installiert. Gilt für „Beliebte Programme“ und „Ersatz für Windows-Programme“.

## 1.5.8
Fehlerbehebung (Beta).

- **Beliebte Programme**: Per Flatpak installierte Programme werden jetzt auch dann als installiert erkannt (mit „Starten“-Knopf), wenn der Katalog sie aus den Arch-Paketquellen anbietet – und umgekehrt. Zusätzlich wird über den Namen der Flatpak-App verglichen, falls die Kennung abweicht (z. B. fre:ac).

## 1.5.7
Programme und USB-Sticks (Beta).

- **Software → „Beliebte Programme“**: 23 Programme nach Kategorie zum direkten Installieren – Discord, Signal, Thunderbird, Obsidian, Super Productivity, KeePassXC, Bitwarden, VeraCrypt, Cryptomator, Brave, qBittorrent, FileZilla, LocalSend, OBS Studio, Spotify, fre:ac, Visual Studio Code, Wireshark, FreeCAD, KiCad, GNU Octave, Prism Launcher, PeaZip. Mit Kategorie-Auswahl, Suche, Quelle am Knopf (pacman/Flatpak), Fortschritt in % und danach „Starten“.
- **Neues Modul „USB-Stick“**: bootfähige Sticks erstellen. Zur Auswahl **Arch Linux** (aktuelle ISO) und **Home Assistant OS** (PC, Raspberry Pi 5/4/3, Green) – oder eine **eigene Datei** (.iso, .img, .img.xz, .img.gz). Downloads werden mit der Prüfsumme geprüft, danach wird der Stick zurückgelesen und verglichen. Es werden nur Wechseldatenträger angeboten, nie die Platte mit dem System; vor dem Überschreiben gibt es eine deutliche Rückfrage.

## 1.5.6
Einstellungen (Beta).

- **Einstellungen**: Das Feld „Aktualisierung“ (Tuxdex-Updates) steht jetzt direkt unter „System-Updates“.

## 1.5.5
Updates während der Nutzung (Beta).

- **Update-Fenster bei geöffnetem Tuxdex**: Tuxdex prüft alle 30 Sekunden im Hintergrund, ob es eine neue Version gibt, und zeigt das Update-Fenster, sobald eine erscheint – ohne Neustart. Die Abfrage ist leicht (nur die Commit-ID über das Git-Protokoll, kein Abfragelimit); jede Version wird nur einmal angeboten.
- **Einstellungen → Aktualisierung**: die regelmäßige Prüfung lässt sich ausschalten und das Intervall einstellen (15 bis 86400 Sekunden).

## 1.5.4
Benutzer-Gruppen (Beta).

- **Gruppen zuweisen**: Die Häkchen in der Gruppenliste waren nicht sichtbar (gesetzt sah aus wie nicht gesetzt) – behoben.
- **Übersicht**: neue Spalte „Gruppen“ als Aufklappliste – oben die Anzahl, darunter alle Gruppen des Benutzers (Hauptgruppe zuerst).

## 1.5.3
Gruppenverwaltung (Beta).

- **Benutzer → „Gruppen zuweisen …“**: Gruppen eines Benutzers per Häkchen hinzufügen oder entziehen. Bekannte Gruppen (wheel, video, audio, docker, libvirt …) sind erklärt, mit Suche und der Option „Alle Systemgruppen zeigen“. Die Hauptgruppe bleibt geschützt; bei Gruppen mit Administrator-Rechten (wheel, sudo, docker) fragt Tuxdex nach. Die Änderung gilt ab der nächsten Anmeldung.

## 1.5.2
Fehlerbehebung.

- **Pop-ups**: Auch Häkchen-Felder in Dialogen liegen nicht mehr auf einem schwarzen Kasten.

## 1.5.1
Fehlerbehebung.

- **Antivirus**: Die automatischen Signatur-Updates lassen sich wieder **ausschalten** – der Knopf wechselt zwischen „aktivieren“ und „deaktivieren“.

## 1.5.0
Benutzerverwaltung.

- **Benutzer hinzufügen**: Name, vollständiger Name, Passwort, optional Administrator (Gruppe „wheel“) und „Passwort beim ersten Anmelden ändern“. Der Benutzername wird geprüft, das Passwort erscheint nie im Ausgabefeld.
- **Passwort ändern** für jeden Benutzer, auf Wunsch mit Zwang zur Änderung beim nächsten Anmelden. Die Liste zeigt, **wann das Passwort zuletzt geändert wurde** (und ob das Konto gesperrt ist).
- **Speicher je Benutzer**: Größe des Home-Ordners und Arbeitsspeicher aller laufenden Prozesse des Benutzers.
- **Aktive Zeit**: Summe aller Anmeldungen aus dem Systemprotokoll (wtmp), laufende Sitzungen zählen mit.
- **Beschreibung**: Wofür der Nutzer da ist (z. B. „Büro-PC“, „Kinderkonto“) – beim Anlegen oder später. Tuxdex speichert sie nur für sich unter `~/.config/tuxdex`, am System ändert sich nichts.

## 1.4.2
Kleine Verbesserungen und Fehlerbehebungen.

- **Firewall (ufw)**: Regeln bekommen einen Namen/eine Bezeichnung (als ufw-Kommentar, steht in der Regelliste).
- **Energieprofil**: Es werden nur noch Profile angeboten, die der Rechner wirklich kennt – „Leistung“ fehlt auf vielen Geräten und führte zu einer Fehlermeldung.
- **Rückfragen und Textfenster**: auch hier ein „Kopieren“-Knopf für die ganze Ausgabe.
- **Pop-ups**: Beschriftungen und Symbole liegen nicht mehr auf einem schwarzen Kasten (auch unter KDE).
- **Antivirus**: ClamAV lässt sich direkt im Tab installieren (pacman), mit Fortschritt in %.

## 1.4.1
Fehlerbehebungen und kleine Verbesserungen.

- **Firewall-Regeln mit IP-Adresse**: Regeln lassen sich jetzt auf eine IP-Adresse oder ein Netz beschränken (z. B. SSH nur von 192.168.1.20 erlauben). Port und IP sind beide optional, mindestens eins ist nötig.
- **Installieren-Knöpfe**: zeigen beim Installieren den Fortschritt in % („Wird installiert … 42 %“) und werden danach zu einem blauen **„Starten“**-Knopf – so sieht man sofort, was schon installiert ist (bei Programmen mit Fenster; Konsolen-Tools bleiben „Installiert“).
- **Backup**: Bei langen Läufen mit root-Rechten läuft das sudo-Ticket nicht mehr ab (Snapshots wurden sonst nicht abgeschlossen). Systemordner wie /etc: Tuxdex fragt nach root-Rechten, unvollständige Backups werden als „Unvollständig“ gekennzeichnet.
- **Ausgabe-Felder**: „Kopieren“-Knopf kopiert die gesamte Ausgabe.
- **Updater**: fehlende Bauwerkzeuge (`base-devel`) werden zur Installation angeboten; die Update-Prüfung beim Start wiederholt sich, wenn das Netzwerk noch fehlt.
- **Leak-Test**: ungültige Antwort von ipapi.is führt nicht mehr zum Absturz.

## 1.4.0
Laufwerke dauerhaft einhängen.

- **Datenträger → „Dauerhaft einhängen …“**: Eine Platte wird bei jedem Start automatisch eingehängt – ohne die `/etc/fstab` von Hand zu bearbeiten. Tuxdex trägt den Eintrag **per UUID** ein, wählt passende Optionen je Dateisystem (ext4, btrfs, xfs, f2fs, NTFS, exFAT, FAT32) und setzt `nofail`, damit der Start nicht hängt, wenn die Platte mal fehlt. Vorher gibt es eine Sicherung (`/etc/fstab.tuxdex.bak`); klappt das Einhängen nicht, wird die `fstab` automatisch zurückgesetzt. Bei Linux-Dateisystemen kann der Ordner dir zugewiesen werden, damit du darin schreiben darfst.
- **„Dauerhaft entfernen“** löscht den Eintrag wieder. System-Einträge (/, /boot, /home, Swap) bleiben geschützt; Einhängepunkte in Systemordnern (/etc, /usr, /var …) werden abgelehnt.

## 1.3.0
Systemwiederherstellung und Einrichten für Umsteiger.

- **Ein-Befehl-Installer**: `install.sh` trägt das pacman-Repository ein und installiert Tuxdex – eine Zeile zum Einfügen genügt (siehe README → Installation). Er fragt vorher nach, sichert die `pacman.conf`, repariert die alte Repository-Adresse und bietet `--dry-run`.
- **Repository umgezogen** nach **github.com/VoxellabDE/Tuxdex**: Updater, PKGBUILD und README zeigen auf die neue Adresse, alte Einstellungen werden automatisch umgestellt. Wer das pacman-Repo nutzt: in `/etc/pacman.conf` die `Server`-Zeile anpassen (siehe README). Installationsanleitung korrigiert (`pacman -Syu` statt `-Sy`).
- **Neues Modul „Wiederherstellung“**: Snapshots des Systems mit snapper (btrfs) oder Timeshift. Einrichten per Klick (auf btrfs mit snap-pac, dann entsteht vor und nach jeder Paketänderung ein Snapshot), Liste aller Snapshots, Snapshot jetzt erstellen, löschen und **auf einen Stand zurücksetzen**. Vor dem Zurücksetzen legt Tuxdex einen Sicherheits-Snapshot des jetzigen Stands an. Zurücksetzen mit snapper ist gesperrt, wenn /home nicht in einem eigenen Subvolume liegt – sonst würden eigene Dateien mit zurückgesetzt.
- **Snapshot vor jedem Update**: Ist die Wiederherstellung eingerichtet, legt Tuxdex direkt vor „Update starten“ einen Snapshot an (abschaltbar; entfällt, wenn snap-pac oder timeshift-autosnap das schon tun).
- **Neues Modul „Einrichten“**: Basics mit einem Klick – Schriften für Office-Dokumente, Audio- und Video-Codecs, Energieprofile mit Umschalter (Energiesparen, Ausgewogen, Leistung). Dazu **„Ersatz für Windows-Programme“**: „Photoshop“, „Office“, „Outlook“ & Co. eingeben und die passende Linux-Alternative direkt installieren (Arch-Paketquellen oder Flathub).
- **Standard-Apps**: Browser, E-Mail, PDF, Bilder, Videos, Musik und Textdateien per Auswahl festlegen (gilt sofort, ohne root).
- **Spiele-Setup**: Steam, GameMode, MangoHud, Lutris, Heroic, Bottles und Wine einzeln oder als Empfehlung installieren. Fehlt die 32-Bit-Unterstützung (multilib), schaltet Tuxdex sie auf Wunsch ein (mit Sicherung der pacman.conf und anschließendem vollem Update) – sonst kommt Steam von Flathub. Dazu ein Hinweis, dass Spiele mit Kernel-Anti-Cheat (Valorant, League of Legends, Fortnite) nicht laufen.
- **Speicher: Tortendiagramm** – woraus der belegte Platz besteht: Betriebssystem, Anwendungen, Systemdaten, Fotos & Videos (inkl. GIFs), weitere eigene Dateien und Sonstiges, dazu der freie Platz. Ungefähre Werte, mit Anmeldung genauer.
- **Quelle immer sichtbar**: Jeder Installieren-Knopf zeigt, woher das Programm kommt – „Installieren (pacman)“, „(Flatpak)“ oder „(AUR)“, auch im Software-Tab und bei den Sicherheits-Werkzeugen.
- **CachyOS**: CachyOS-Kernel (linux-cachyos, -bore, -lts, -hardened …) werden als Kernel erkannt – für Update-Markierung, Neustart-Hinweis, Versionsstand und Checkliste.

## 1.2.0
Module als Baukasten, klarere Zielgruppe, Roadmap.

- **Einstellungen → Module**: Tuxdex lässt sich jetzt selbst zusammenstellen. Jedes Modul außer Updates kann entfernt und wieder hinzugefügt werden; abgewählte Module verschwinden aus der Leiste und werden nicht geladen.
- **Swap, Antivirus und Benutzer sind anfangs ausgeblendet** – sie sind eher für Fortgeschrittene, und ClamAV bringt auf Linux-Desktops wenig. Wer sie nutzt: unter Einstellungen → Module wieder hinzufügen. Links aus anderen Modulen (z. B. aus dem Sicherheits-Check) öffnen sie weiterhin.
- **README**: neuer Abschnitt „Für wen ist Tuxdex?“ (Umsteiger von Windows, GUI-Fans) und eine **Roadmap** mit Zielen – Lernsoftware für Arch-Befehle, fertige ISOs mit einfachem Installer, eigenes Sicherheits-Werkzeug statt ClamAV, Modul-Markt.

## 1.1.3
Reifegrad sichtbar.

- Tuxdex zeigt seinen Reifegrad jetzt an der Version: **1.1.3-alpha** (Statusleiste, Updater, Einstellungen, GitHub-Release, README). Die Versionsnummer selbst bleibt ohne Zusatz, damit Updates und pacman richtig vergleichen.
- Update-Kanal „Vollversion“ heißt jetzt **„Stabil“** – passt besser zu einer Alpha. Beta bleibt Beta.

## 1.1.2
Englischer Changelog.

- **Updater**: Ist Englisch eingestellt, erscheint die Liste der Änderungen jetzt auf Englisch (`CHANGELOG.en.md`) statt als halb übersetzte Mischung.
- GitHub-Releases enthalten die Notizen auf Deutsch und Englisch.
- „Installiert: … (Vollversion)“ im Updater wird ebenfalls übersetzt.

## 1.1.1
Fehlerbehebungen.

- **Checkliste lud nicht mehr**, nachdem „Auf 500 MB / 1 Monat“ beim System-Protokoll benutzt wurde: Bei restriktiver umask legte Tuxdex den Ordner `/etc/systemd/journald.conf.d` ohne Leserecht an, und die Checkliste brach mit „Keine Berechtigung“ ab. Nicht lesbare Konfig-Ordner werden jetzt übersprungen, und Tuxdex legt Ordner und Dateien immer lesbar an (755/644), auch bei Speicherabbildern und I/O-Scheduler. Wer den Fehler schon hat: den Knopf einfach noch einmal drücken, dann werden die Rechte repariert.
- **Sprachwechsel**: Die Rückfrage nach dem Neustart ist nicht mehr halb Deutsch, halb Englisch.

## 1.1.0
Sicherheit, Englisch und ein eigenes pacman-Repository.

**Sicherheit**
- **Alpha-Hinweis**: Vor der ersten Aktion mit root-Rechten erscheint einmal ein Hinweis („Alpha-Phase, Nutzung auf eigenes Risiko“). Erst nach Haken und „Akzeptieren“ führt Tuxdex root-Befehle aus – ohne Zustimmung wird jede root-Aktion abgebrochen, auch intern. Dazu ein „ALPHA“-Abzeichen in der Kopfleiste und ein Hinweis im Passwort-Fenster.
- **Sicherheits-Review aller root-Aktionen:**
  - Swapfile anlegen überschreibt keine vorhandenen Dateien mehr (vorher hätte ein Tippfehler im Pfad eine beliebige Datei als root mit Nullen überschrieben). Gesperrt sind Systemordner (/etc, /usr, /boot …), Verknüpfungen und Pfade mit „..“; eine vorhandene Datei muss nachweislich ein Swapfile sein. Auf btrfs wird das Swapfile korrekt mit `btrfs filesystem mkswapfile` angelegt.
  - Swap entfernen löscht nur noch die fstab-Zeile, deren erstes Feld genau der Pfad ist (vorher jede Zeile, die den Text enthielt), und legt vorher `/etc/fstab.tuxdex.bak` an.
  - Formatieren: Die letzte Prüfung vor `mkfs` erkennt jetzt auch eingehängte Partitionen, geöffnete LUKS-Container, LVM und aktiven Swap unterhalb des gewählten Geräts.
  - Quarantäne: Wiederhergestellte Systemdateien bekommen ihren ursprünglichen Besitzer und ihre Rechte zurück (nie mit setuid-Bits); das Ziel darf nicht existieren.
  - Hilfsdateien liegen nicht mehr in einem vorhersagbaren Ordner in /tmp, sondern in /run/user/<uid> bzw. ~/.cache.
  - Datenträger-Bezeichnungen dürfen nicht mit „-“ beginnen (wäre sonst als Befehlsoption gelesen worden).
- Sicherheitslücken bitte per Mail melden – siehe `SECURITY.md`.

**Englisch**
- Tuxdex gibt es jetzt auch auf Englisch. Standard ist die Systemsprache; umstellen unter Einstellungen → Sprache · Language (wirkt nach einem Neustart). Befehlsausgaben bleiben, wie sie sind.
- Englisches README (`README.en.md`) mit Umschalter oben in beiden READMEs.

**Installation & Projekt**
- **Eigenes pacman-Repository**: Jedes Release enthält das fertige Paket und eine Repo-Datenbank. Mit `[tuxdex]` in `/etc/pacman.conf` installiert und aktualisiert sich Tuxdex über `pacman -Syu` – ohne AUR (Anleitung im README).
- Issue-Vorlagen für Fehlerberichte und Ideen (deutsch/englisch).
- Neue Screenshots (deutsch und englisch), erzeugt mit Beispieldaten über `tools/screenshots.py`.
- Der Updater zeigt beim Aktualisieren nur echte neue Versionen, keine Vorabversionen aus dem Changelog.

## 1.0.0
Erstes offizielles Release. Die Versionszählung beginnt neu – die Einträge darunter sind die Vorabversionen bis 1.6.0-beta.12.

- **11 Module** in einem Fenster: Updates, Software, Flatpak (Rechte per Schalter), Datenträger, Speicher, Backup, Swap, Taskmanager, Antivirus (ClamAV), Sicherheit, Benutzer.
- **Backup**: Snapshots, Spiegel oder Archive auf mehrere Ziele gleichzeitig, eigene Namen mit Datum, Zeitplan, Wiederherstellen, Paketliste im Backup.
- **Taskmanager**: Prozesse nach Programm gruppiert, Leistungs-Kacheln mit Details per Klick (CPU, RAM, Datenträger, Grafik, Netzwerk, Akku, Lüfter), Autostart und Bootzeit.
- **Sicherheit**: Sicherheits-Check, Checkliste für Wartung, Datenschutz & Performance, DNS-Leak-Test, offene Ports, Mullvad VPN, Firewall.
- Durchgehend im Tuxdex-Design, auch in allen Pop-ups; eigene Farbpalette unabhängig vom Desktop-Theme.
- Hinweis für Installationen vor 1.0.0: Weil die Zählung neu beginnt, bietet der eingebaute Updater 1.0.0 nicht von selbst an. Einmal neu installieren (siehe README → Installation); danach funktionieren Updates wieder normal. Das PKGBUILD setzt `epoch=1`, damit pacman 1.0.0 nicht als Downgrade ansieht.

## Vorabversionen (vor 1.0.0)

Entwicklungsstände mit der alten Zählung, zusammengefasst in 1.0.0.

### Vorabversion 1.6.0-beta.12
- Speicher → Typische Platzfresser & Aufräumen: **(i) neben jedem Eintrag** – beim Drüberfahren oder per Klick steht, was dort liegt, welcher Befehl beim Knopf läuft (z. B. `paccache -rk2`, `pacman -Rns`, `journalctl --vacuum-size=200M`) und was erhalten bleibt. Bei „nur Anzeige“ steht, wie man selbst aufräumt.

### Vorabversion 1.6.0-beta.11
- Dialoge unter KDE: Texte stehen nicht mehr auf dunkleren Kästen. Tuxdex setzt jetzt eine eigene Farbpalette, statt die Fensterfarben des Desktop-Themes (Breeze) zu übernehmen – gilt auch für Menüs, Tooltips und Auswahlfarben.

### Vorabversion 1.6.0-beta.10
- Sicherheit: neue **Checkliste für Wartung, Datenschutz & Performance** – prüft automatisch und bietet, wo sinnvoll, einen Knopf zum Beheben:
  - **Pakete & Updates**: Paketsignaturen (SigLevel), Alter der Mirrorliste (reflector), Fehler/Warnungen beim letzten Update in pacman.log, Neustart nach Kernel-Update.
  - **Zugriff**: sudo-Regeln mit NOPASSWD, riskante Gruppen (docker, disk …), Bildschirmsperre (KDE/GNOME), AppArmor, usbguard.
  - **Datenschutz**: Größe des System-Protokolls (auf 500 MB / 1 Monat begrenzen), Core Dumps abschalten, Passwörter/Tokens im Shell-Verlauf (nur gezählt), Telemetrie in VS Code.
  - **Kernel**: ASLR; der Kernel-Schutz setzt jetzt auch `dmesg_restrict` und `kptr_restrict`.
  - **Backup**: Alter des letzten Backups, ob /etc und Home gesichert werden, Paketliste, Btrfs-Snapshots.
  - **Performance**: TRIM-Timer, I/O-Scheduler je Laufwerkstyp, Swap/Swappiness, CPU-Regler, /tmp als tmpfs.
  - **Laufende Wartung**: Fehler im System-Protokoll seit dem Start, fehlgeschlagene Dienste, NTP, Reste alter Kernel-Module, verwaiste Pakete und Paket-Cache.
- Backup: speichert vor jedem Lauf die **Paketliste** (`~/.config/tuxdex/pakete.txt`, AUR getrennt) – Neuinstallation mit `pacman -S --needed - < pakete.txt`.

### Vorabversion 1.6.0-beta.9
- Backup: **Eigener Name für Sicherungen** mit Datum – z. B. `Laptop_yyyy-mm-dd` → `Laptop_2026-09-27`. Platzhalter `yyyy mm dd HH MM SS`, Text davor oder danach frei wählbar; Vorschau direkt unter dem Feld. Gilt für Snapshots und Archive, auch für geplante Backups. Doppelte Namen bekommen `_2`, `_3` …
- Sortieren und Aufräumen alter Versionen nach dem echten Sicherungszeitpunkt, auch bei frei gewählten Namen.
- Anleitung in der README unter „Backups benennen“.

### Vorabversion 1.6.0-beta.8
- Mullvad: Kontonummer ist jetzt **komplett verdeckt**; das Auge daneben blendet sie ein und wieder aus.
- Backup → Fortschritt: Statusfeld je Ziel passt sich dem Text an (war fest 120 px breit); Tempo lesbar als „16.45 MB/s“.

### Vorabversion 1.6.0-beta.7
- Taskmanager → Leistung: **Kacheln anklicken für Details** (live, alle 2 s; erneut klicken oder „Schließen“ blendet aus):
  - **Prozessor**: Geschwindigkeit, Temperatur, Betriebszeit, Prozesse/Threads/Handles, Last; Modell, Basis- und Maximaltakt, Sockel, Kerne, virtuelle Prozessoren, Virtualisierung (KVM / AMD-V / VT-x), virtuelle Maschine, L1/L2/L3-Cache, CPUfreq-Treiber und -Regler, Energiemodus, Boost.
  - **Arbeitsspeicher**: in Verwendung, verfügbar, zugesichert, im Cache, Swap, zram komprimiert/Ersparnis; Takt (MT/s), belegte Steckplätze, Formfaktor, Typ (z. B. LPDDR5).
  - **Datenträger** (Auswahl je Laufwerk): Lese-/Schreibtempo, aktive Zeit, Antwortzeit, Summen seit Start, Temperatur; Modell, Kapazität, formatiert, Systemdatenträger, Typ, WWN, Seriennummer, Partitionen mit Belegung.
  - **Grafik** (Auswahl je Karte): Auslastung, Takt, Leistungsaufnahme, VRAM, Speichertakt, Video kodieren/dekodieren (NVIDIA), Temperatur, Lüfter; Treiber, OpenGL-/Vulkan-Version, PCIe-Geschwindigkeit, PCI-Adresse.
  - **Netzwerk** (je Schnittstelle), **Akku** (Zyklen, Zustand, Spannung, Ladegrenze), **Swap** (Geräte, Priorität, Swappiness) und **System & Lüfter** (Drehzahlen aller Lüfter, Temperaturen, Kernel, Startzeit).
- Alles ohne root; Werte, die das System nicht meldet, stehen als „—“.

### Vorabversion 1.6.0-beta.6
- **Pop-ups überarbeitet**: kein schwarz hinterlegter Text mehr in Hinweis-, Warn- und Rückfrage-Fenstern (trat unter KDE auf).
- Flache Symbole in den Tuxdex-Farben statt der Symbole des System-Themes; Buttons in allen Pop-ups im Tuxdex-Stil (Hauptaktion farbig, Abbrechen links, Aktion rechts), mehr Innenabstand.
- Verschlüsseltes Backup wiederherstellen: Passwort-Abfrage im Tuxdex-Stil und auf Deutsch statt des englischen Standardfensters.

### Vorabversion 1.6.0-beta.5
- Taskmanager → **Autostart**:
  - Autostart-Programme per Schalter an/aus, eigene Einträge entfernen, installierte Programme hinzufügen. System-Einträge bleiben unangetastet – Tuxdex legt nur eine eigene Einstellung in `~/.config/autostart` an.
  - Hintergrunddienste des Benutzers (`systemd --user`) an/aus.
  - **Bootzeit**: Dauer des letzten Starts, aufgeteilt in Firmware, Bootloader, Kernel, Initramfs und Dienste, dazu die langsamsten Dienste. Bekannte Bremsen wie `NetworkManager-wait-online` lassen sich per Knopf deaktivieren.

### Vorabversion 1.6.0-beta.4
- Taskmanager: **Prozesse nach Programm gruppiert** – jedes Programm ist ein aufklappbarer Ordner mit Summe für CPU, Arbeitsspeicher und Datenträger (z. B. „Spotify (3)“). „Alle beenden“ / „Alle erzwingen“ beendet alle Prozesse eines Ordners auf einmal, auch Priorität gilt für alle. Aufgeklappte Ordner bleiben beim Aktualisieren offen; abschaltbar über „Nach Programm gruppieren“.

### Vorabversion 1.6.0-beta.3
- **Weniger RAM**: Tabs werden erst beim ersten Öffnen gebaut und nach 5 Minuten ohne Nutzung wieder abgebaut (nie während ein Scan, Backup oder Befehl läuft). Freigegebener Speicher geht ans System zurück. Start: ~83 statt ~118 MB.
- **Keine verwaisten Scans mehr**: Beim Schließen oder Neustart beendet Tuxdex alle gestarteten Hintergrundprozesse (vorher Rückfrage, wenn noch etwas läuft). Läuft beim Start noch ein Virenscan oder Backup aus einer früheren Sitzung, bietet Tuxdex an, ihn zu beenden.
- Taskmanager: root-Prozesse, die Tuxdex gestartet hat, heißen jetzt z. B. „clamscan · gestartet von Tuxdex“ – ihr Speicher wird nicht mehr Tuxdex selbst zugerechnet.
- Software-Liste: Tooltips nur noch in der Beschreibungsspalte (weniger Speicher bei vielen Paketen).

### Vorabversion 1.6.0-beta.2
- Vollversion/Beta als Umschalter mit Versionsanzeige (aus 1.5.6).

### Vorabversion 1.6.0-beta.1
- **Neues Modul „Backup“**:
  - Mehrere Ziele gleichzeitig (USB-Platten, interne Laufwerke, Ordner) – jedes mit eigenem Fortschritt, Tempo und Restzeit.
  - **Snapshots**: jede Sicherung eine eigene Version, unveränderte Dateien kosten keinen Platz (Hardlinks, wie Time Machine).
  - **Spiegel**: 1:1-Kopie, überträgt nur Änderungen.
  - **Archiv**: komprimiert mit zstd, xz oder gzip (3 Stärken), optional mit Passwort (AES-256). Wird einmal gepackt und parallel auf alle Ziele geschrieben, mit Prüfsumme und Prüfung nach dem Schreiben. Auf FAT32 automatisch in 4-GB-Teile geteilt.
  - Ausnahmen (z. B. `~/.cache`), Versionen behalten (3–50), root-Modus für Systemordner.
  - Vorhandene Backups je Ziel anzeigen, öffnen, löschen und wiederherstellen – in einen Ordner oder an den Originalort.
  - Zeitplan täglich/wöchentlich per systemd-Timer (`tuxdex --backup`), läuft auch ohne Fenster und holt verpasste Termine nach.
- Taskmanager → System: **Versionsstand** von Grafiktreiber (NVIDIA/Mesa/Vulkan), CPU-Microcode, Mainboard/BIOS (mit Alter), Kernel und Firmware (fwupd) – inkl. „Update da“ und „Neustart nötig“.
- Sicherheit: **Leak-Test & VPN-Erkennung** – DNS-Leak-Test, welche DNS-Server Webseiten sehen, ob die IP als VPN (mit Anbieter), Proxy, Tor oder Rechenzentrum erkannt wird, und ob sie auf Sperrlisten steht.
- Sicherheits-Check zeigt einen eingestellten **Proxy** (Umgebungsvariablen, GNOME, KDE).
- Sicherheits-Check zeigt den aktuellen **DNS-Server**: Anbieter (z. B. Router, Cloudflare, Mullvad), Verbindung und ob die Anfragen verschlüsselt (DNS-over-TLS) oder durch den VPN-Tunnel laufen.
- Sicherheits-Check: **Bekannte Sicherheitslücken** über `arch-audit` (optional) – zeigt, welche Pakete ein Update mit Fix haben.
- Mullvad verbunden, aber Kill-Switch aus: Hinweis mit Knopf „Kill-Switch an“.
- Virenscan: Hochrechnung ohne die Ladezeit der Signaturen, dazu voraussichtliches Ende (Uhrzeit) und Gesamtdauer.
- Speicher → „Größen ermitteln“: misst parallel, zeigt jeden Wert sofort und einen Status wie beim Virenscan (läuft/fertig, was gerade gemessen wird, Fortschritt). Ordner, die länger als 2 Minuten brauchen, werden als „zu viele Dateien“ markiert statt alles zu blockieren.

### Vorabversion 1.5.6
- Einstellungen → Aktualisierung: Vollversion/Beta als Umschalter statt Aufklappmenü. Daneben steht, welche Version es jeweils gibt und welche installiert ist.

### Vorabversion 1.5.5
- Einstellungen → Aktualisierung: Auswahl **Vollversion** oder **Beta** – Beta-Versionen bekommen neue Funktionen früher. Zurück zur Vollversion geht jederzeit.

### Vorabversion 1.5.4
- Sicherheits-Check prüft zusätzlich:
  - **CPU-Microcode** (`intel-ucode`/`amd-ucode`) – fehlt er, per Klick installieren.
  - **Swap-Verschlüsselung** – warnt, wenn Swap unverschlüsselt auf der Platte liegt (zram und Swap auf LUKS gelten als sicher).
  - **Kernel-Schutz** – sperrt per Klick kexec und SysRq (`/etc/sysctl.d/90-tuxdex-hardening.conf`), ohne Nachteile im Alltag.

### Vorabversion 1.5.3
- Aktualisierung startet erst nach der Admin-Anmeldung (sudo-Passwort). Ohne Anmeldung wird nichts heruntergeladen oder verändert – gilt für GitHub, Datei und Ordner.
- Neuer Fortschrittsbalken mit Schritt-Anzeige: Dateien laden (x/n), Paket bauen, prüfen, installieren, fertig. Bei Fehlern zeigt er, an welcher Stelle es hakt.

### Vorabversion 1.5.2
- VPN-Erkennung korrigiert: Eine pausierte oder gestoppte Verbindung (z. B. `tailscale down`) gilt nicht mehr als „verbunden“, auch wenn die Schnittstelle noch existiert.
- Tailscale wird über seinen Status erkannt: ohne Exit-Node als „Tailscale an“ (Internet läuft direkt), mit Exit-Node als aktives VPN.
- Andere VPNs (WireGuard, OpenVPN …) zählen nur mit Adresse; Split-Tunnel wird erkannt und angezeigt.
- Der VPN-Status im Tab „Sicherheit“ aktualisiert sich alle 10 Sekunden.

### Vorabversion 1.5.1
- Beim Start sucht Tuxdex automatisch nach **System-Updates** (pacman, AUR, Flatpak). Die Anzahl erscheint am Tab „Updates“ und unten rechts – rot, wenn wichtige Updates dabei sind; ein Klick öffnet den Tab.
- Einstellungen → System-Updates: automatische Prüfung beim Start an/aus. Installiert wird weiterhin nur auf Klick.

### Vorabversion 1.5.0
- Beim Start sucht Tuxdex automatisch nach Updates und bietet eine neue Version in einem Fenster an – mit den Neuerungen und „Jetzt aktualisieren“ / „Später“.
- Einstellungen → Aktualisierung: automatische Prüfung beim Start an/aus, Update-Fenster an/aus (sonst nur Hinweis unten rechts).
- ClamAV und Mullvad VPN sind rein optional: Tuxdex bietet keine Installation und keine Links mehr an. Fehlen sie, zeigt der Bereich nur einen neutralen Hinweis.

### Vorabversion 1.4.2
- Updater erkennt neue Versionen sofort: Tuxdex fragt den neuesten Commit direkt ab, statt die bis zu 5 Minuten zwischengespeicherten Dateien von raw.githubusercontent.com zu lesen.
- Update über GitHub lädt die Paketdateien gezielt vom neuesten Commit (robuster als das Archiv).
- Neuerungen im Updater zeigen `Code` und Sonderzeichen korrekt an.

### Vorabversion 1.4.1
- Update-Quelle ist fest auf github.com/PyloGER/Tuxdex eingestellt – der Updater findet neue Versionen jetzt ohne Einrichtung.
- Einstellungen: Autor PyloGER, Unternehmen Voxellab, Kontakt contact@voxellab.de, Link zur Projektseite, Hinweis „AI made – mit Claude“.
- Pfade im Home-Ordner werden als `~/…` angezeigt – ohne Benutzernamen.

### Vorabversion 1.4.0
- **Updater** in den Einstellungen: nach Updates auf GitHub suchen (auch automatisch beim Start), Neuerungen anzeigen, per Klick aktualisieren und neu starten.
- Lokal aktualisieren aus einem Archiv (tuxdex-X.Y.Z.tar.gz) oder einem Ordner mit PKGBUILD – Git-Klone werden vorher mit `git pull` aktualisiert.
- Hinweis „Version X verfügbar“ unten rechts in der Statusleiste.

### Vorabversion 1.3.0
- Neuer Tab **Flatpak**: Rechte jeder App per Schalter einstellen (wie Flatseal) – Netzwerk, Dateien, Geräte, Ton/Bildschirm, Umgebungsvariablen, Portal-Freigaben, globale Regeln; riskante Rechte markiert.
- **Software**: Auswahl per Kästchen (kein Strg mehr), Icons, Version, Größe, Quelle/Ort, Installationsdatum, Details mit Abhängigkeiten.
- **ClamAV**: Live-Fortschritt mit Dateien, Datenmenge, Tempo und Restzeit; Status „läuft / arbeitet / hängt?“.
- **Updates**: AUR steht in den Quellen jetzt unten.

### Vorabversion 1.2.0
- Neuer Name: **Tuxdex** (vorher „Arch Linux Manager“ / `arch-manager`). Das Paket ersetzt die alte Version automatisch, gespeicherte Daten und die Quarantäne werden übernommen.
- Offene Ports lassen sich im Tab *Sicherheit* per Knopf sperren oder freigeben (ufw, firewalld).
- Einstellungen (Zahnrad unten links) mit Infos zu Projekt, Autor und Technik.
- ClamAV: sichtbarer Fortschritt beim Laden der Signaturen, Fehler des Download-Servers werden sofort gemeldet.

### Vorabversion 1.0.1
- ClamAV-Signaturen werden bei deutscher Systemsprache korrekt erkannt.

### Vorabversion 1.0.0
- Erste Version als installierbares Paket: Updates, Software, Datenträger, Speicher, Swap, Taskmanager, Antivirus, Sicherheit (Mullvad VPN, Firewall), Benutzer.
