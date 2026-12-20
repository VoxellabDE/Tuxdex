<p align="center">
  <img src="docs/logo/wordmark-dark.png" alt="Tuxdex" width="380">
</p>

<p align="center">
  <b>Grafische Systemverwaltung für Arch Linux – alles in einem Fenster, ohne Terminal.</b>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Deutsch</b>
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-1.33.1--beta-2fb3a3">
  <img alt="Lizenz" src="https://img.shields.io/badge/lizenz-GPL--3.0-2fb3a3">
  <img alt="Für Arch Linux" src="https://img.shields.io/badge/f%C3%BCr-Arch%20Linux-1793d1">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab">
  <img alt="Qt" src="https://img.shields.io/badge/GUI-PySide6%20%2F%20Qt%206-41cd52">
  <a href="https://github.com/VoxellabDE/Tuxdex/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/VoxellabDE/Tuxdex/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <img alt="AI made mit Claude" src="https://img.shields.io/badge/AI%20made-mit%20Claude-d97757">
</p>

<p align="center">
  <img src="docs/readme/banner.png" alt="Tuxdex – Dein Arch-System in einem Fenster" width="100%">
</p>

> [!WARNING]
> **Beta-Version.** Aktionen mit Administrator-Rechten (root) ändern dein System direkt. Tuxdex fragt vor der ersten solchen Aktion einmal nach deiner Zustimmung. Nutzung auf eigenes Risiko – vorher ein Backup anlegen.

---

## Was ist Tuxdex?

Tuxdex bündelt in einer übersichtlichen Oberfläche, wofür man sonst ein Dutzend Terminal-Befehle braucht: Updates, Programme, USB-Sticks, Speicherplatz, Backups, **System-Snapshots mit Zurücksetzen per Klick**, Prozesse, Firewall und VPN – dazu ein Bereich **„Einrichten“** für Umsteiger mit Schriften, Codecs, Standard-Apps, Spiele-Setup und Linux-Ersatz für Windows-Programme.

Jeder Befehl läuft **sichtbar** im Ausgabefeld mit, du siehst also immer, was passiert. Bei jedem Installieren-Knopf steht, woher das Programm kommt – **pacman, AUR oder Flatpak**. Rückfragen von `pacman` oder `paru` erscheinen als Fenster. Das sudo-Passwort wird **einmal pro Sitzung** abgefragt und nie gespeichert.

**Läuft auf:** Arch Linux und Arch-basierten Systemen wie **CachyOS** oder EndeavourOS. Die CachyOS-Kernel erkennt Tuxdex automatisch.

### Für wen ist Tuxdex?

- **Umsteiger von Windows**, die einen einfachen Einstieg in Arch Linux wollen – ohne erst Dutzende Befehle lernen zu müssen. Updates, Programme, USB-Sticks, Backups: alles per Klick, wie man es gewohnt ist.
- **Alle, die grafische Oberflächen lieben** und ihr System lieber in einem aufgeräumten Fenster verwalten als im Terminal.
- **Neugierige**: Jeder Befehl läuft sichtbar mit – so lernt man nebenbei, was unter der Haube passiert.

Für Profis, die alles im Terminal machen, ist Tuxdex nicht gedacht – aber als schneller Überblick trotzdem praktisch.

**Sprache:** Deutsch und Englisch. Tuxdex startet auf Englisch; auf Deutsch umstellen unter **Einstellungen (Zahnrad unten links) → Sprache**.

<p align="center">
  <img src="docs/readme/modules.png" alt="Die Module von Tuxdex" width="100%">
</p>

## Module

Tuxdex ist ein **Baukasten**: Unter **Einstellungen → Module** wählst du selbst, welche Werkzeuge in der Seitenleiste stehen – nicht jeder braucht jedes Tool. Abgewählte Module werden gar nicht erst geladen. Per Drag & Drop legst du die **Reihenfolge** fest, und unter **Einstellungen → Navigation** kannst du statt der Tab-Leiste ein **Dashboard** mit großen Kacheln und Symbolen wählen – was du oft brauchst, steht vorn. Updates ist immer dabei; **Swap, Antivirus und Benutzer** sind anfangs ausgeblendet, weil sie eher für Fortgeschrittene sind. Das **Dashboard** ist das Startmenü (mit Suche nach Einstellungen); in einem Modul steht links immer eine **Seitenleiste** mit allen Modulen und einem Home-Knopf.

| Modul | Was es kann |
|---|---|
| **Updates** | Prüft beim Start automatisch auf Updates (pacman, AUR über paru, yay oder pikaur – wählbar, Flatpak – abschaltbar) und zeigt die Anzahl am Tab und unten rechts · Tabelle mit **Erscheinungsdatum** und **Herausgeber/Betreuer** (als Link zum Überprüfen), per Klick auf die Überschrift sortierbar, Spalten umsortier- und ausblendbar · deine Quellen-Auswahl wird gemerkt · einspielen per Klick · **Major-Updates** und Kernel/System-Pakete werden markiert · Neustart-Hinweis · Prüfergebnis bleibt nach dem Schließen erhalten · **Downloadgröße pro Update** samt Summe · **Spiegelserver**: messen und wählen oder automatisch sortieren · **automatische Updates** pro Quelle (Pacman, AUR, Flatpak) mit Zeitplan – Kernel/System und Hauptversions-Sprünge lassen sich zurückhalten (kein Teil-Update) · **Plasma-Widget** (KDE Plasma 6): CPU, RAM, GPU, VRAM, Temperaturen und Netzwerk als Mini-Widget in der Taskleiste oder auf dem Desktop |
| **Einrichten** | Basics mit einem Klick: Schriften für Office-Dokumente, Audio-/Video-Codecs, Energieprofile · **Standard-Apps** festlegen · **Spiele-Setup** (Steam, GameMode, MangoHud, Lutris, Heroic, Bottles, Wine, 32-Bit-Unterstützung) · **Ersatz für Windows-Programme**: „Photoshop“, „Office“ & Co. eingeben, Linux-Alternative direkt installieren · **Hybrid-Grafik**: Programme auf der integrierten oder dedizierten GPU starten (switcherooctl) |
| **Software** | **Beliebte Programme** nach Kategorie zum direkten Installieren (Discord, Signal, Thunderbird, OBS, Obsidian, KeePassXC, VS Code …) mit Fortschritt und „Starten“ · Alle Pakete mit Icon, Version, Größe, Quelle/Ort und Installationsdatum · per Kästchen auswählen und gemeinsam deinstallieren · installieren aus pacman, AUR (paru oder yay) oder Flathub |
| **Flatpak** | Rechte jeder Flatpak-App per Schalter – Netzwerk, Dateien & Ordner, Geräte, Ton, Bildschirm, Umgebungsvariablen, Portal-Freigaben · Regeln für alle Apps · riskante Rechte sind markiert, Änderungen hervorgehoben · Flathub einrichten, Apps starten, aktualisieren, deinstallieren |
| **Datenträger** | Laufwerke und Partitionen als Baum · Einhängen, Aushängen, **dauerhaft einhängen** (fstab per UUID, mit Sicherung), Umbenennen, Prüfen, **Formatieren** (ext4, btrfs, xfs, exFAT, FAT32, NTFS), sicher entfernen · erkennt neue USB-Sticks automatisch · System-Partitionen sind geschützt |
| **Flash-Stick** | Bootfähige Sticks „flashen“: **Arch Linux** und **Home Assistant OS** (PC, Raspberry Pi, Green) mit Download und Prüfsumme – oder **eigene Abbild-Datei** (.iso, .img, .img.xz). Es werden nur Wechseldatenträger angeboten, nie die Systemplatte; danach Prüfung des Sticks |
| **Treiber** | Erkennt **Grafikkarte** (NVIDIA, AMD, Intel), **WLAN**, **Bluetooth** und **Drucker** und richtet die passenden Treiber mit einem Klick ein (pacman) – mit Hinweisen für Hybrid-Laptops, Realtek, Broadcom und HP |
| **Drucker** | Drucker hinzufügen (Netzwerksuche oder Adresse, treiberlos mit IPP Everywhere), umbenennen, Standard setzen, pausieren, Testseite, Aufträge, Papierformat, **Standard-Einstellungen** (Duplex, Farbe, Auflösung …), Link zur Webseite des Druckers, **Reparatur** (weiße Seiten: Fehlersuche, treiberlose Warteschlange, Rollback) und **Tuxdex-Testseite / Netzwerk- / Systembericht** zum Drucken |
| **Diagnose** | **Fehlersuche in Klartext**: „Internet geht nicht“, „Kein Ton“, Bluetooth, Grafik, langsamer Start, Speicher voll, Updates schlagen fehl, Drucker – mit verständlicher Erklärung und Knopf zur Behebung · **Gerätemanager** mit Treiber je Gerät |
| **Windows-Daten** | Findet NTFS-/Windows-Laufwerke, hängt sie **nur lesend** ein und übernimmt **Dokumente, Bilder, Videos, Musik, Downloads und Desktop** (vorhandene Dateien werden nie überschrieben) · erkennt Dual-Boot |
| **Kernel** | Zeigt den laufenden Kernel, den **Scheduler** (z. B. BORE) und den **CPU-Governor** (umschaltbar) · **Kernel installieren**, auch die von **CachyOS** (inkl. Headers und passendem NVIDIA-Modul) · pflegt das **Bootmenü** (GRUB, systemd-boot, Limine) und prüft, dass der Kernel dort steht und beim Start geladen wird · **noch nicht offiziell getestet – bitte zuerst in einer VM ausprobieren, Feedback willkommen** |
| **Speicher** | Belegung je Festplatte · **Tortendiagramm**: Betriebssystem, Anwendungen, Systemdaten, Fotos & Videos, eigene Dateien · „Was belegt den Platz?“ mit Drill-down in Ordner · Aufräumen: Paket-Cache, verwaiste Pakete, Journal, Papierkorb, Flatpak |
| **Backup** | Snapshots (versioniert, platzsparend), Spiegel oder komprimierte Archive (zstd/xz/gzip, optional mit Passwort) · **mehrere Ziele gleichzeitig** · Prüfung nach dem Schreiben · eigene Namen mit Datum ([so geht’s](#backups-benennen)) · alte Versionen automatisch aufräumen · wiederherstellen · Zeitplan täglich/wöchentlich |
| **Wiederherstellung** | System-Snapshots mit snapper (btrfs) oder Timeshift · **Snapshot vor jedem Update** · Liste, erstellen, löschen · **auf einen Stand zurücksetzen** per Klick |
| **Swap** *(anfangs ausgeblendet)* | Swapfile anlegen und entfernen, Swappiness einstellen |
| **Taskmanager** | Prozesse mit Programm-Icons, CPU, RAM, Datenträger-I/O, Energie-Schätzung · Leistung: CPU (Takt, Temperatur), RAM, GPU, Netzwerk, Datenträger, Akku · System: CPU-/GPU-Name, Mainboard, IP-Adressen, DNS · **Autostart & Bootzeit** · **Versionsstand** von Grafiktreiber, Microcode, BIOS, Kernel, Firmware · **Gesamtverbrauch** (am Akku gemessen, am Netzteil geschätzt) mit kWh-Zähler und Kosten |
| **Lüfter** | Drehzahlen (U/min) und Temperaturen live · Lüfter auf eine **feste Geschwindigkeit** setzen oder eine eigene **Lüfterkurve** zeichnen (Punkte ziehen, Vorlagen Leise/Ausgewogen/Kräftig) · ein kleiner Hintergrunddienst setzt sie um, schaltet bei der Notfalltemperatur (90 °C) oder einem ausgefallenen Fühler auf 100 % und gibt die Lüfter beim Beenden an die Firmware zurück · für Notebooks ohne Lüfterzugriff ein **Energieprofil** (leise / ausgewogen / Leistung), das das Lüfterverhalten ändert · direkte Regelung nur für Lüfter, die Linux regeln kann (viele Notebooks können das nicht – das Modul sagt dann, warum) · *noch nicht offiziell getestet* |
| **Antivirus** *(anfangs ausgeblendet)* | ClamAV ist vor allem für Server gedacht und auf Linux-Desktops wenig nützlich – ein eigenes Werkzeug für Desktop-Nutzer steht auf der [Roadmap](#roadmap). Bedienung für ein bereits installiertes ClamAV (optional): Signaturen aktualisieren, Ordner oder ganzes System scannen – mit **Live-Fortschritt** (Dateien, Datenmenge, Tempo, Restzeit) und Status, ob der Scan läuft oder hängt · Quarantäne mit Wiederherstellen |
| **Tuning** | CPU/GPU für **AMD, Intel, NVIDIA**: Governor, EPP, Boost, Höchsttakt, Leistungsgrenzen, AMD-GPU-Takt (wo freigegeben), Intel-GPU-Höchsttakt, NVIDIA-Leistungsgrenze · nur Positivliste, bis zum Neustart (optional Start-Dienst), Zurücksetzen |
| **Gaming** | Bereitschafts-Check (Vulkan 64/32 Bit, multilib, Steam, GameMode, MangoHud, Wine, Controller-Regeln, `vm.max_map_count`) mit Ein-Klick-Korrektur · **Steam-Startoptionen-Baukasten** (auch Hybrid-Grafik/PRIME) · Leistungsprofil · Shader- und Browser-Cache leeren |
| **ISO-Builder** | Eigene Arch-Live-ISO (archiso) zusammenklicken: Desktop, Programme (**Suche mit Logos**), vorkonfigurierter Benutzer, SSH und **WLAN**, laufende Hinweise · Modus **Normal / Experte** (Kernel-Parameter, Dienste, eigene Dateien, Startskript …) |
| **Dashboard** | Modul-Kacheln in Bereichen plus **Widgets mit frei wählbarem Raster** (Spalten, Feldhöhe, Kachelgröße): Uhr, CPU/RAM, Speicherplatz, Updates, Notiz, Schnellbefehl |
| **Konsole** | Eingebautes Terminal: echte Shell, Tabs, **8 Themes oder eigene Farben**, Schrift, **Hintergrundbild**, speicherbare **Sitzungen** (Tabs und Ordner) |
| **Netzwerk** | **Speedtest** (Antwortzeit, Download, Upload) · offene Ports (per Knopf sperren/freigeben) · lokale/öffentliche IP · **DNS-Leak-Test & VPN/Proxy-Erkennung** · Bedienung für Mullvad VPN · Firewall (ufw) |
| **Sicherheit** | Sicherheits-Check (VPN, DNS, Proxy, Firewall, LUKS, Secure Boot, CPU-Microcode, Swap-Verschlüsselung, Kernel-Schutz, Updates, Antivirus, offene Ports, SSH, bekannte Sicherheitslücken) · **Checkliste für Wartung, Datenschutz & Performance** (Paketsignaturen, Mirrors, sudo, Protokoll-Größe, Core Dumps, Shell-Verlauf, TRIM, I/O-Scheduler, NTP, alte Kernel-Module, Paketliste …) · **DNS-Leak-Test & VPN/Proxy-Erkennung** · **offene Ports per Knopf sperren/freigeben** · Bedienung für ein bereits installiertes **Mullvad VPN** (optional: Konto, Standort, Kill-Switch, DNS-Filter) · ufw-Firewall mit Regeln |
| **Benutzer** *(anfangs ausgeblendet)* | Benutzer **anlegen**, **Passwörter ändern** (inkl. Datum der letzten Änderung), **Speicherplatz** und **Arbeitsspeicher** je Benutzer, **aktive Zeit** (Summe der Anmeldungen), letzte Anmeldung und eine **Beschreibung**, wofür der Nutzer da ist, **Gruppen zuweisen** |

## Roadmap

Ziele und Planung – was schon da ist und was als Nächstes kommt.

**Geplant**
- [ ] **Interaktive Lernsoftware** für Arch Linux, verbunden mit Tuxdex: Befehle Schritt für Schritt lernen – zu jeder Aktion in Tuxdex den passenden Befehl sehen, verstehen und selbst ausprobieren.
- [ ] **Fertige, geprüfte ISOs**: Arch Linux mit KDE Plasma und Tuxdex, schon eingerichtet – mit einem Installer, der viel einfacher ist als die heutige Arch-Installation.
- [ ] **Eigenes Sicherheits-Werkzeug für Desktop-Nutzer** als Ersatz für ClamAV.
- [ ] **Modul-Markt**: weitere Module, die man sich nach Bedarf dazuholt.

**Erledigt**
- [x] **Treiber-Assistent**: Grafik, WLAN, Bluetooth und Drucker erkennen und per Klick einrichten (1.6.0)
- [x] **Fehlerdiagnose in Klartext** mit Gerätemanager (1.6.0)
- [x] **Windows-Daten**: Laufwerk lesend einhängen, Dateien übernehmen, Dual-Boot erkennen (1.6.0)
- [x] **Spiele-Setup**: Steam, GameMode, MangoHud, Lutris, Heroic, Bottles, Wine – mit Anti-Cheat-Hinweis (1.3.0)
- [x] **Standard-Apps festlegen** (Browser, E-Mail, PDF, Bilder, Videos, Musik, Text) (1.3.0)
- [x] **CachyOS-Unterstützung**: CachyOS-Kernel werden erkannt (1.3.0)
- [x] **Systemwiederherstellung**: Snapshot vor jedem Update (snapper oder Timeshift), Zurücksetzen per Klick (1.3.0)
- [x] **„Ersatz finden“** für Windows-Programme mit Installieren-Knopf (1.3.0)
- [x] **Basics mit einem Klick**: Schriften, Codecs, Energieprofile (1.3.0)
- [x] Module als Baukasten – ab- und zuwählbar (1.2.0)
- [x] Englische Oberfläche und README (1.1.0)
- [x] Eigenes pacman-Repository, ohne AUR (1.1.0)
- [x] Sicherheits-Review aller root-Aktionen (1.1.0)

Ideen und Wünsche gern in den [Diskussionen](../../discussions) oder als [Issue](../../issues).

## Screenshots

<p align="center">
  <img src="docs/readme/showcase.png" alt="Backup, Flatpak-Rechte und Datenträger" width="100%">
</p>

| Updates | Backup |
|---|---|
| ![Updates](docs/screenshots/update.png) | ![Backup](docs/screenshots/backup.png) |
| **Software** | **Flatpak** |
| ![Software](docs/screenshots/software.png) | ![Flatpak](docs/screenshots/flatpak.png) |
| **Datenträger** | **Speicher** |
| ![Datenträger](docs/screenshots/disks.png) | ![Speicher](docs/screenshots/storage.png) |
| **Sicherheit** | **Taskmanager** |
| ![Sicherheit](docs/screenshots/security.png) | ![Taskmanager](docs/screenshots/tasks.png) |
| **Checkliste** | **Module (Einstellungen)** |
| ![Checkliste](docs/screenshots/checklist.png) | ![Module](docs/screenshots/modules.png) |
| **Wiederherstellung** | **Einrichten** |
| ![Wiederherstellung](docs/screenshots/restore.png) | ![Einrichten](docs/screenshots/setup.png) |
| **Standard-Apps & Spiele** | |
| ![Standard-Apps und Spiele](docs/screenshots/setup_games.png) | |

<sub>Die Screenshots zeigen Beispieldaten.</sub>

## Installation

### Ein Befehl für alles (am einfachsten)

Terminal öffnen, diese Zeile einfügen, Enter drücken:

```bash
curl -fsSL https://raw.githubusercontent.com/VoxellabDE/Tuxdex/main/install.sh | bash
```

Der Installer erklärt, was er tut, und fragt einmal nach. Er trägt das Repository ein, lädt das Paket aus dem neuesten Release und installiert es – ohne vorher ein System-Update zu erzwingen. Funktioniert IPv6 bei dir nicht, weicht er automatisch auf IPv4 aus. Danach findest du **Tuxdex** im Anwendungsmenü. Vorher ansehen kannst du das Skript [hier](install.sh); `--dry-run` zeigt nur an, was passieren würde, ohne etwas zu ändern.

Lieber Schritt für Schritt? Dann die folgenden Abschnitte.

### Über pacman

Tuxdex hat ein eigenes pacman-Repository – ohne AUR, Updates kommen mit `pacman -Syu`. Einmal in `/etc/pacman.conf` ganz unten eintragen:

```ini
[tuxdex]
SigLevel = Optional TrustAll
Server = https://github.com/VoxellabDE/Tuxdex/releases/latest/download
```

Dann installieren (mit `-Syu`, also zusammen mit einem System-Update – unter Arch nie nur `-Sy`):

```bash
sudo pacman -Syu tuxdex
```

Danach kommen neue Tuxdex-Versionen ganz normal mit `sudo pacman -Syu`.

> [!NOTE]
> **Umgezogen:** Das Repository liegt jetzt unter **VoxellabDE/Tuxdex**. Steht bei dir in `/etc/pacman.conf` noch `github.com/PyloGER/Tuxdex`, die `Server`-Zeile wie oben ändern (die alte Adresse leitet nur vorübergehend weiter).

`SigLevel = Optional TrustAll` heißt: Die Pakete sind noch nicht mit einem eigenen Schlüssel signiert, pacman vertraut der HTTPS-Verbindung zu GitHub. Die Technik für signierte Pakete ist vorbereitet (Installer, pacman-Repository und Aktualisierung prüfen dann die Signatur) – was sich ändert und wie man den Schlüssel importiert, steht in [docs/SIGNING.md](docs/SIGNING.md).

### Selbst bauen

Voraussetzung: `base-devel` und `git`.

```bash
git clone https://github.com/VoxellabDE/Tuxdex.git tuxdex
cd tuxdex
makepkg -si
```

`makepkg` installiert fehlende Abhängigkeiten, baut das Paket und installiert es über pacman. Danach findest du **Tuxdex** im Anwendungsmenü, im Terminal startet es mit `tuxdex`.

### Aktualisieren

Es gibt zwei Kanäle: **Stabil** (Branch `main`) und **Beta** (Branch `beta`, neue Funktionen früher). Umschalten unter **Zahnrad unten links → Aktualisierung → Version**.

Tuxdex prüft beim Start automatisch, ob es eine neue Version gibt, und bietet sie in einem Fenster an (abschaltbar unter **Zahnrad unten links → Aktualisierung**). Dort lässt sich auch jederzeit von Hand prüfen: Tuxdex prüft das GitHub-Repository, zeigt die Neuerungen und installiert die neue Version per Klick (baut mit makepkg, installiert mit pacman, startet neu). Alternativ „Aus Datei …“ (tuxdex-X.Y.Z.tar.gz) oder „Aus Ordner …“ (z. B. dein Git-Klon – vorher wird automatisch `git pull` ausgeführt).

Oder im Terminal – je nachdem, wie du installiert hast:

```bash
sudo pacman -Syu          # über das pacman-Repository
```

```bash
cd tuxdex && git pull && makepkg -si     # selbst gebaut
```

### Entfernen

```bash
sudo pacman -R tuxdex
```

Gespeicherte Update-Prüfung und Quarantäne liegen in `~/.cache/tuxdex` und `~/.local/share/tuxdex` und bleiben beim Entfernen erhalten.

### Ohne Installation ausprobieren

```bash
sudo pacman -S --needed git python pyside6
git clone https://github.com/VoxellabDE/Tuxdex.git tuxdex
cd tuxdex
python3 tuxdex.py
```

## Backups benennen

Unter **Backup → Name der Sicherung** legst du fest, wie Snapshot-Ordner und Archiv-Dateien heißen. So siehst du schon am Namen, von wann eine Sicherung ist.

Du schreibst beliebigen Text und setzt das Datum mit Platzhaltern ein:

| Platzhalter | wird zu | Beispiel |
|---|---|---|
| `yyyy` | Jahr | 2026 |
| `mm` | Monat | 09 |
| `dd` | Tag | 27 |
| `HH` | Stunde | 10 |
| `MM` | Minute | 15 |
| `SS` | Sekunde | 00 |

Beispiele (Sicherung am 27.09.2026 um 10:15 Uhr):

| Eingabe | Name der Sicherung |
|---|---|
| *(leer)* | `2026-09-27_101500` (Standard) |
| `yyyy-mm-dd` | `2026-09-27` |
| `Laptop_yyyy-mm-dd` | `Laptop_2026-09-27` |
| `yyyy-mm-dd vor Update` | `2026-09-27 vor Update` |
| `Fotos yyyymmdd_HHMM` | `Fotos 20260927_1015` |

- Ein Platzhalter wird nur ersetzt, wenn er nicht direkt an Buchstaben grenzt. `Sommer` bleibt also `Sommer`. Trenne Text und Platzhalter mit `_`, `-`, Punkt oder Leerzeichen.
- Kleines `mm` ist der Monat, großes `MM` die Minute.
- Gibt es den Namen auf einem Ziel schon (z. B. zwei Sicherungen am selben Tag mit `yyyy-mm-dd`), hängt Tuxdex `_2`, `_3` … an. Nimm `HH` und `MM` dazu, wenn du öfter am Tag sicherst.
- Archive bekommen die Endung automatisch dazu (`.tar.zst`, `.tar.xz` …, verschlüsselt zusätzlich `.gpg`).
- Unter dem Eingabefeld zeigt Tuxdex, wie die Sicherung heute heißen würde.
- Beim Spiegel gibt es keinen Namen, er ist immer nur eine Kopie.
- Sortieren und Aufräumen alter Versionen richten sich nach dem echten Sicherungszeitpunkt, nicht nach dem Namen. Tuxdex merkt ihn sich in `Tuxdex-Backup/<Rechnername>/.tuxdex-names.json` auf dem Ziel. Ältere Sicherungen mit dem Standardnamen bleiben unverändert.

## Abhängigkeiten

**Pflicht** (installiert `makepkg -si` automatisch): `python`, `pyside6`, `qt6-svg`, `sudo`, `util-linux`, `iproute2`, `pciutils`, `hwdata`, `pacman-contrib`, `ttf-ibm-plex`, `rsync`, `python-pyte`

**Optional**, je nach genutzten Funktionen. Tuxdex läuft auch ohne diese Pakete – fehlt eines, ist nur der passende Bereich inaktiv. ClamAV und Mullvad installiert Tuxdex nicht selbst; wer sie nutzen möchte, installiert sie eigenständig.

| Paket | Wofür |
|---|---|
| `paru` oder `yay` (AUR) | AUR-Pakete aktualisieren und installieren |
| `flatpak` | Flatpak-Apps |
| `udisks2` | USB-Sticks ohne Passwort einhängen und sicher entfernen |
| `dosfstools`, `exfatprogs`, `ntfs-3g`, `btrfs-progs`, `xfsprogs` | Formatieren in FAT32, exFAT, NTFS, btrfs, xfs |
| `clamav` | Virenscanner |
| `ufw` | Firewall |
| `mullvad-vpn-daemon` | Mullvad VPN |
| `sbctl` | Secure Boot einrichten |
| `snapper` + `snap-pac` (btrfs) oder `timeshift` | Systemwiederherstellung – richtet Tuxdex im Tab „Wiederherstellung“ auf Wunsch selbst ein |
| `power-profiles-daemon` | Energieprofile umschalten (Tab „Einrichten“) |
| `xdg-utils` | Standard-Apps festlegen |

Programme aus „Einrichten“ (Steam, Lutris, Schriften, Codecs …) installiert Tuxdex nur, wenn du auf den Knopf klickst – vorher steht immer dabei, ob aus pacman, AUR oder Flatpak.

## Datenschutz & Sicherheit

<p align="center">
  <img src="docs/readme/principles.png" alt="Alles sichtbar · Passwort bleibt geheim · Keine Telemetrie · Offen & frei" width="100%">
</p>

- **Keine Telemetrie.** Tuxdex sammelt keine Nutzungsdaten. Ins Internet geht es nur für die Update-Prüfung (GitHub, abschaltbar) und für Prüfungen, die du selbst anklickst: **„Öffentliche IP prüfen“** (am.i.mullvad.net) und den **Leak-Test** (bash.ws, ipapi.is, am.i.mullvad.net).
- **Passwort:** Das sudo-Passwort geht direkt an `sudo -v` und wird weder gespeichert noch protokolliert. Weitere Befehle nutzen die bestehende sudo-Sitzung (`sudo -n`).
- **Mullvad-Kontonummer:** geht direkt an `mullvad account login` und wird weder angezeigt noch protokolliert.
- **Schutz vor Fehlbedienung:** System-Partitionen (`/`, `/boot`, `/home`, Swap) lassen sich nicht aushängen oder formatieren. Formatieren verlangt das Eintippen des Gerätenamens, direkt davor prüft Tuxdex noch einmal, ob die Partition wirklich ausgehängt ist. Destruktive Aktionen fragen immer nach.
- **Zurücksetzen mit Netz:** Vor dem Zurücksetzen auf einen Snapshot legt Tuxdex einen Snapshot des jetzigen Stands an. Mit snapper ist Zurücksetzen gesperrt, wenn `/home` kein eigenes Subvolume ist – sonst würden eigene Dateien mit zurückgesetzt. Änderungen an `/etc/pacman.conf` (multilib) und `/etc/fstab` werden vorher gesichert.

## Projektstruktur

```
tuxdex.py              Die Anwendung
tuxdex_i18n.py         Englischer Sprachkatalog (nur Daten)
tuxdex_fans.py         Lüftersteuerung: Erkennung, Kurven und Hintergrunddienst
tuxdex_iso.py          ISO-Builder: Erzeugung des archiso-Profils
tuxdex_gaming.py       Gaming: Bereitschafts-Check, Steam-Startoptionen, Cache-Aufräumen
tuxdex_tuning.py       Tuning: CPU-/GPU-Einstellungen mit Positivliste für sysfs-Schreibzugriffe
tuxdex_autoupdate.py   Automatische Updates: Zeitplan, Haltegründe und der Timer-Lauf
tuxdex_metrics.py       Messwerte für das Plasma-Widget (nur Standardbibliothek)
tuxdex-fans.service    systemd-Dienst für die Lüftersteuerung
tuxdex                 Startskript für /usr/bin
tuxdex.desktop         Eintrag im Anwendungsmenü
install.sh             Ein-Befehl-Installer (Repository eintragen und installieren)
tuxdex.svg, *.png      App-Icon in allen Größen
PKGBUILD               Bauanleitung für makepkg / pacman
CHANGELOG.md           Änderungen je Version (englisch, der Standard)
CHANGELOG.de.md        Änderungen je Version (deutsch, für den Updater bei Deutsch)
tests/                 Automatische Tests (Start-Test aller Module, Logik, Signaturen)
tools/                 Hilfsskripte (Release, fehlende Übersetzungen, Screenshots)
docs/                  Aufbau, Release-Ablauf, Signaturen, Screenshots und Grafiken
.github/workflows/     CI bei jedem Push; Release und pacman-Repo für jede neue Version auf main
```

## Mitmachen

Fehler gefunden oder eine Idee? Fehler bitte als [Issue](../../issues) melden, **Fragen, Ideen und Beta-Feedback** gern in den [Diskussionen](../../discussions) – dort kann jeder mitschreiben. Pull Requests sind willkommen.

**Bei Fehlern** hilft das Protokoll: **Einstellungen → Fehlersuche → Protokoll öffnen** (`~/.cache/tuxdex/tuxdex.log`, ohne Passwörter, Benutzername durch `~` ersetzt). „Systeminfos kopieren“ legt Version, Distribution, Kernel und Desktop in die Zwischenablage.

**Für Entwickler:** [CONTRIBUTING.md](CONTRIBUTING.md) beschreibt Umgebung und Prüfungen, [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) den Aufbau, [docs/RELEASE.md](docs/RELEASE.md) den Release-Ablauf mit Checkliste. Kurz:

```bash
ruff check . && python -m pytest     # Linter und Tests – laufen auch in der CI
tools/release.py check               # Version, Badges, Changelogs und Prüfsummen passen zusammen
```

**Branches:** Entwickelt wird in `develop`. Was getestet werden soll, kommt nach `beta` (Beta-Kanal im Updater), fertige Versionen nach `main` – daraus entstehen automatisch das GitHub-Release und das pacman-Paket. Pull Requests bitte gegen `develop`.

## Entstehung

Tuxdex ist ein **KI-gestütztes Projekt (AI made)**: Idee, Anforderungen und Tests kommen von PyloGER (Voxellab), der Code, das Design und die Dokumentation sind in Zusammenarbeit mit **Claude** von Anthropic entstanden.

## Lizenz

[GPL-3.0-or-later](LICENSE) © 2026 PyloGER · Voxellab

Tuxdex ist freie Software: Du darfst es nutzen, verändern und weitergeben – veränderte Versionen müssen unter derselben Lizenz (GPL) mit Quellcode weitergegeben werden.

---

<sub>Tuxdex ist ein unabhängiges Community-Projekt und steht in keiner Verbindung zu Arch Linux, Mullvad VPN oder ClamAV und wird von ihnen weder unterstützt noch empfohlen. „Arch Linux“ und alle weiteren Marken gehören ihren jeweiligen Inhabern und werden hier nur beschreibend verwendet.</sub>
