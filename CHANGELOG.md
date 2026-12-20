# Changelog

Deutsche Fassung / German version: [CHANGELOG.de.md](CHANGELOG.de.md). Entries before 1.0.0 are only available in German.

## 1.33.1

- Fix: Settings → Modules: with **alphabetical sorting** the whole list was greyed out, so **Add / Remove** did nothing. Now only dragging is locked; the buttons always work.
- **Expert profile = everything on**: modules added in later versions (Gaming, Tuning, ISO builder, Console …) are switched on automatically for the Expert profile; an explicit choice per module still wins.

## 1.33.0

- New: **Tuning** module (under Hardware, off by default; for advanced users) for **AMD, Intel and NVIDIA**: CPU **governor, energy preference (EPP), boost/turbo, maximum clock and sustained power limit** (RAPL), AMD GPU **performance level, power cap and – where the kernel enables it – maximum GPU/memory clock**, Intel GPU **maximum clock**, NVIDIA **power limit**. Live temperatures, a mandatory risk confirmation, **Reset** to the values from the first opening.
- **Safety by design**: only an allow-list of sysfs paths with validated values (plus `nvidia-smi -pl`) is ever written, limited to the ranges the hardware reports; everything lasts **until reboot** unless you tick “Apply at boot” (service `tuxdex-tuning`, off by default, applies the same allow-list).
- New files `tuxdex_tuning.py` and `tuxdex-tuning.service`.

## 1.32.0

- **Dashboard widgets with a freely chosen grid** (like in OBS): button **⚙ Adjust** next to the search. You decide the **number of columns** (2–12), the **height of one cell** and the **size of the module tiles** (small / medium / large). Widgets: **clock and date, CPU and RAM, disk space, updates (click opens them), note** (saved) and **quick command** (runs in the pinned console after confirmation) – each 1×1 up to 4×2 cells, add / remove / reorder in a dialog. Widgets fill the grid first-fit from the top left and follow the window size.

## 1.31.0

- New: **Gaming** module (under Tools, off by default – enable in Settings → Modules): **readiness check** with one-click fixes (Vulkan drivers 64/32-bit for AMD/Intel/NVIDIA, multilib, Steam, GameMode + MangoHud, Wine + Winetricks, controller rules, `vm.max_map_count`), Lutris and ProtonUp-Qt installers, a **Steam launch-option builder** (GameMode, MangoHud, NVIDIA/AMD offload for hybrid laptops, DLSS/NVAPI, FSR, Wayland), **power profile** switch and cleaning of **shader, browser and log caches**.
- New file `tuxdex_gaming.py`.

## 1.30.1

- Pinned console: **maximise / restore** button (⤢, or Ctrl+Shift+J), a clearly visible **drag handle** at the top edge, and the chosen height is remembered.

## 1.30.0

- **Modules in groups**: sidebar and dashboard are now divided into **System · Software · Hardware & storage · Network & security · Tools** (your module order and alphabetical sorting still apply inside a group; groups without active modules disappear).
- **Console pinned at the bottom** in every window: button “▲ Console” in the status bar or **Ctrl+J** opens a drag-resizable console without leaving the current module (same themes and animated backgrounds as the Console module; starts only when opened). The Console module stays for sessions with tabs.

## 1.29.0

- **ISO builder extended**: new **Normal / Expert** switch. Normal shows the essentials (desktop, programs, user, Wi-Fi); Expert adds kernel, shell, compression, UEFI-only, multilib, **kernel parameters**, **services to enable**, **packages to remove from the base**, extra languages, extra user groups, ISO description/publisher, welcome message, **own files** (a folder copied 1:1 into the image) and an **own startup script**. Values hidden in Normal mode are ignored.
- **Search and add programs**: search the official Arch repositories, add programs with a double-click – they are built into the ISO. With **logo preview** (needs `archlinux-appstream-data`, one-click install in the panel); letter icon otherwise.

## 1.28.1

- Console tabs: the **× is now centred** (drawn instead of a text character), a **+ sits right after the last tab**.
- **Right-click a tab**: rename, **add to a tab group** (coloured dot, grouped tabs move together, new groups on the fly), remove from group, duplicate, close others, close. Names and groups are saved with sessions and restored.

## 1.28.0

- Update widget **follows the source selection live**: when you tick or untick Pacman / AUR / Flatpak (or change the AUR helper) in Tuxdex, the widget re-checks within a few seconds – no reload needed.
- **Console redesign**: rounded corners with inner padding, **browser-style tabs** (rounded, active tab in the console colour, small × per tab), the pointless “Ready” badge is gone.
- **Animated backgrounds** behind the console text: Matrix rain, stars, particle network, embers and a synthwave grid – each theme has its default (Matrix = rain), selectable under Customize → Animated background. New theme **Synthwave**. The text is cached, so the animation stays light on the CPU; it pauses when the window is inactive.

## 1.27.14

- Removed the **selective update** (tick boxes, “Install selection”, select all/none): Arch does not support partial updates. “Start update” always updates everything from the ticked sources.
- Update widget: the time now reads **“◷ now”**, then **“◷ last 5 min”** (instead of “checked just now”).

## 1.27.13

- Fix: the **selected update sources** (Pacman / Flatpak / AUR) were reset after an update – an old copy of the settings (kept by Settings → Updating) overwrote them. It now saves only what it changed itself, which also protects the AUR helper and other settings.

## 1.27.12

- The update widget **mirrors the sources ticked in Tuxdex** (Updates → Sources): deselected sources (e.g. AUR) are not queried, counted or listed. It picks the change up on the next check (“Check now” or the interval); the AUR helper chosen in Tuxdex is used.

## 1.27.11

- Update widget pop-up: the **buttons now sit at the top** (right under the headline) so they can never be cut off at the bottom; the list shows 8 rows and scrolls.

## 1.27.10

- Update widget pop-up: **wider and taller**, buttons wrap instead of being cut off, version label on its own line.
- “Reload Plasma widgets” now uses the proven way first (`kquitapp6` + `kstart`), systemd only as fallback.

## 1.27.9

- **Reload Plasma widgets** button now also on the **Updates** page (and in Settings), shown in every KDE Plasma session.

## 1.27.8

- Update widget counts **AUR and Flatpak updates too** (previously only pacman – “1 update” although the app showed 20); chips show Pacman / AUR / Flatpak, list entries are tagged with their source.
- New **Update now** button in the pop-up toast as well (installs directly in Tuxdex).

## 1.27.7

- Update widget now speaks **German** when Tuxdex is set to German (otherwise it follows the system language).
- New button **Reload Plasma widgets** (Settings → Profile and configuration): clears the Plasma cache and restarts the panel. Needed once after a widget update – Plasma keeps showing the old widget (and its old buttons) until then.

## 1.27.6

- Update widget: **“Check now” works again** (the engine did not re-run an unchanged command) and shows “Checking …” while it runs.
- “Open updates” / “Update now” from the widget land on the **Updates page** even when the setup assistant or a language switch happens first (previously the dashboard).

## 1.27.5

- Installing the suggestions from the setup assistant now shows a **progress bar in the bottom bar** with “Installing: 3 of 12” (pacman packages incl. dependencies, then Flatpaks one by one).

## 1.27.4

- The setup assistant now starts with **choosing the language** (English / Deutsch); the assistant and the main window switch right away.

## 1.27.3

- The setup assistant (profile, modules, uses) now also appears **once for existing installs** that have not seen it yet; closing it keeps everything as is. Always available under Settings → Profile and configuration → Setup assistant.

## 1.27.2

- Update widget popup: **scrollable list** of all pending updates, **sorted by importance** (major red, kernel/system yellow, then the rest), new buttons **Update now** (opens Tuxdex and starts the update) and **Open updates** (opens the Updates page directly). Tuxdex accepts `--page <module>` and `--update-now` for this.

## 1.27.1

- Fix: After an app update Tuxdex now asks to restart Plasma **only if a widget actually got new code** (previously on every update).

## 1.27.0

- New: **ISO builder** (own module, off by default – enable under Settings → Modules): click together your own Arch Linux live ISO (archiso) – kernel (linux/lts/zen/hardened), desktop (Plasma, GNOME, Xfce, Cinnamon, LXQt, i3, Hyprland or console only), software groups (browser, office, development, media, rescue tools, network tools, fonts, firmware …), own packages, shell, compression, UEFI-only.
- **Preconfigured logins**: hostname, language, keyboard, time zone, user with password and sudo, root password, auto-login, SSH (with public key) and **Wi-Fi networks** (iwd and NetworkManager profiles, also hidden ones). Passwords go into the image only as SHA-512 hashes and are never stored by Tuxdex; Wi-Fi keys must be plain text in the image (mode 600), so the hints warn against sharing such an ISO.
- Live **hints** while you choose (estimated size and free space, weak passwords, risky options, missing archiso) and an expert export of the profile folder. Build runs with `mkarchiso` inside the app; the temporary profile with secrets is deleted afterwards.
- New file `tuxdex_iso.py`; optional dependency `archiso`.

## 1.26.0

- New: **Console** (own module, in the Expert profile / on request): a built-in terminal for everyday Linux use – real shell in a pseudo-terminal with colours (256 + true colour), bold/italic/underline, scrollback, selection and copy (Ctrl+Shift+C / V, middle-click), mouse wheel, resizing and cursor-key modes.
- Console **customisation**: 8 themes (Tuxdex Dark, Dracula, Nord, Solarized dark/light, Gruvbox, Monokai, Matrix) or your own colours (background, text, cursor, selection and all 16 ANSI colours), font, size and line spacing, **background image** with adjustable dimming, cursor style, scrollback length and shell.
- **Multiple tabs** (movable, shows the current folder) and **saved sessions**: save the open tabs with their folders under a name, load or delete them later; optionally restore the last session on opening.
- New dependency: `python-pyte` (terminal emulation, in the Arch repositories); the module offers to install it if missing.

## 1.25.0

- New: **first-run setup** in pages you click through: welcome (Tuxdex is driven by your feedback and the community's ideas, with a link), **profile** – Minimal, Normal, Expert or Custom (pick every module yourself) –, **where you come from** (Windows / new to Linux / experienced; Windows users are asked right away whether to import their data and land in “Windows data” afterwards), **what you use the PC for** (gamer, developer, office, media, admin) and then **suggestions** of matching programs that are installed in one go (pacman + Flatpak, packages that do not exist are skipped, nothing without confirmation).
- New: **Settings → Profile and configuration**: switch between Minimal, Normal, Expert and Custom at any time (changing a module by hand makes you “Custom”) and re-run the setup assistant.
- New: **export / import the whole Tuxdex configuration** with a checkbox list of what to include (modules and order, language, updater, automatic updates, backup, power). Imports are validated; the update source and the beta consent are never exported or imported.

## 1.24.3

- Changed (Plasma widget “Tuxdex Updates”): the hover card and the toast now really use the agreed design – a dark rounded card in the Tuxdex palette with a coloured header badge, big headline, chips, a distribution bar, a monospace package list with separators and Tuxdex-style buttons (before, only plain Plasma controls were drawn). Colours are the app's: normal teal, kernel/system yellow, major red.
- Fixed: an invalid font size in the widget QML (a fractional `pixelSize`) that Plasma would have rejected.
- Changed: the panel ring is now **one colour for the whole state** instead of arcs – green (Tuxdex) for normal updates, yellow when kernel/system packages are among them, red when a major jump is; a check mark when everything is up to date.
- New: after an app update that installed the Plasma widgets, Tuxdex offers to **restart Plasma** (clears the QML cache and restarts `plasmashell`, preferably via the systemd user unit) so the new widgets load right away – no more manual `kquitapp6 plasmashell; kstart plasmashell`.

## 1.24.2

- Fixed (Plasma widget “Tuxdex Updates”): before the first check has finished the card now says “Checking for updates …” instead of “System is up to date”, and a failed check shows the reason (“Check failed: …”) instead of staying silent. The widget icon is now `system-software-update` (the old name is missing in many icon themes and showed a blank page).

## 1.24.1

- Changed (Plasma widget “Tuxdex Updates”): the ring track now follows the panel's text colour (visible on light and dark panels). The hover card shows the loaded widget version (“widget 1.24.1”) – Plasma keeps the old QML in memory until `plasmashell` is restarted, so this shows at a glance whether the new design is really active. `tools/release.py bump` now keeps the widget versions in sync with the app version.

## 1.24.0

- Changed (Plasma widget “Tuxdex Updates”): new **ring** in the panel – a thick ring with a dark centre and the number inside, split into arcs like in the app: **kernel/system yellow, major jumps red, everything else teal** (important arcs get a minimum length so a single kernel among many updates stays visible).
- New: **hover card** – hovering the ring opens a Tuxdex-style card instead of the standard tooltip: headline, chips (kernel/system, major, normal, reboot needed, source), a distribution bar, the package list, last check time and the buttons “Open Tuxdex” / “Check now”.
- New: **toast for new updates** – instead of the standard system notification the widget pops up a Tuxdex-style toast from the icon: ring, headline (“Kernel update included” …), the first packages and buttons “Open selection”, “Arch news”, “Later”. It closes after 9 s, important updates stay until you dismiss them. The standard notification is now optional (widget settings).

## 1.23.1

- New: **module sorting** (Settings → Modules): choose “Custom order” (drag & drop as before) or “Alphabetical”. It applies to the sidebar and the dashboard tiles; your custom order stays saved and returns when you switch back.

## 1.23.0

- Changed (navigation): the **dashboard is always the start menu**. Inside a module a **sidebar** on the left lists all modules with icon and name, with a **Home / Dashboard** button at the very top (instead of the tab bar; the “Navigation” setting and the bottom “Back” button are gone). The sidebar scrolls if there are more modules than fit.
- New: **search in the dashboard** – a search bar finds settings and tools across all modules (e.g. “printer”, “speed test”, “fan curve”, “mirror”) in German and English; Enter opens the best hit.

## 1.22.2

- Fixed: removed the unused “Show the number on the bell” setting of the Updates widget (the number is now always inside the ring); a test again checks that every widget setting is used.

## 1.22.1

- Changed (Plasma widget “Tuxdex Updates”): the panel icon is now a **ring with the number** of waiting updates inside (blue/teal normally, red when kernel/system/major updates are among them, dimmed at 0, `!` on error) instead of a bell.
- New: **notification design B** for new updates – a short title (“N updates available”, or in red “Kernel update included - reboot needed” / “Major update included” for important ones), the package list with old → new versions, a hint to read the Arch news, and action buttons “Open selection”, “Arch news”, “Later”. Needs a recent `libnotify`; otherwise a plain message is shown.

## 1.22.0

- New: **Printer module** (own tile). Moved here from Drivers: print system, manage printers (add, rename, default, pause, test page, jobs, paper size, remove), repair (error search, test page, driverless queue, rollback) and the Tuxdex pages. Drivers keeps graphics, Wi-Fi, Bluetooth and the print-system check.
- New: **Default settings** per printer – all options CUPS reports (paper size, duplex, colour/gray, resolution, quality, tray …) as drop-downs, saved as the printer's defaults for all programs.
- New: the selected printer shows its **address and IP with a link** to its settings page in the browser (network printers; Bonjour names are resolved to the address).

## 1.21.1

- New (Manage printers): **Rename** – changes the display name (what browsers and print dialogs show) or, optionally, the system name (the queue is re-created with the same address and driver, the default is kept, the old one removed).
- New: the printer list marks queues that are **not accepting jobs** (⚠) – such printers are missing in the browser's print dialog. “Pause / resume” now enables the printer *and* accepts jobs again.

## 1.21.0

- New: **Tuxdex pages to print** (Drivers → Manage printers → “Print page”): a designed **Tuxdex test page** (colour bars CMYK/RGB, gradients, 21 gray steps, line and grid test, text-size ladder, special characters, corner marks, plus printer and system info), a **network report** (interfaces, IPs, gateway, DNS, routes, open ports) and a **system report** (hardware, drives, packages). Print or open as PDF preview. The test page goes through the PDF filter (ghostscript), so it also helps to find the cause of blank pages – new button “2b · Tuxdex test page” in “Repair printer”.

## 1.20.2

- Fixed (Repair printer): the log analysis now understands German messages and recognises “printer busy / not reachable” as a connection problem (with advice: cancel stuck jobs, power-cycle the printer, check the connection) – and ignores harmless noise (colord, subscriptions, “drivers are deprecated”) instead of flagging it.

## 1.20.1

- Fixed (Repair printer): “Find errors” read `/var/log/cups/error_log`, which does not exist on Arch (CUPS logs to the journal) – it now reads the journal first (file as fallback) and shows the suspicious lines right in the panel. “Print test page” now reports success or the exact error in the panel instead of only writing to the output field at the bottom.

## 1.20.0

- New: **Manage printers** (Drivers → Printer): list your printers, **add a printer** (search on the network/USB via `ippfind`/`lpinfo`, or type the address; driverless IPP Everywhere or a generic driver), set the default printer, pause/resume, print a test page, cancel jobs, set the default paper size and remove printers – no `system-config-printer` needed. “Repair printer” sits right below it.

## 1.19.1

- Fixed: the speed test showed a far too high response time (e.g. 2160 ms) because every measurement opened a new connection (DNS, TLS, possibly a hanging IPv6 route). Now it measures over one open IPv4 connection and ignores the connection setup, so the value is comparable to a ping.

## 1.19.0

- New: **Total power consumption** (Task manager → Performance, panel “Power consumption”). On battery the real draw of the whole device is shown; on AC power Tuxdex estimates it from CPU (RAPL) + graphics card (AMD/NVIDIA) + a base load you can set (default 12 W laptop / 35 W desktop). Shows the breakdown, a **kWh counter** for today / 7 / 30 days with cost at your electricity price (counts while Tuxdex is open), and a button to make the CPU counters readable (RAPL is root-only by default).
- New in the **Tuxdex Monitor** widget: power consumption (total, `~` = estimated).

## 1.18.0

- New: **Repair printer** (Drivers → Printer) for blank pages and filter errors, with the steps that usually find the cause: 1) find errors in the CUPS log (short diagnosis for ghostscript / cups-filters problems), 2) print a test page (tells PDF filter from driver), 3) re-create the queue driverless (IPP Everywhere, bypasses old PPD drivers), 4) roll back `ghostscript` / `cups-filters` / `cups` to an older version from the pacman cache. Also shows the installed versions for comparing with another PC.

## 1.17.0

- New: **Updates – choose which to install.** Every update has a checkbox (all ticked by default), plus “Select all / Select none”. With a selection the button becomes “Install selection (n)”; only ticked packages are installed (`pacman -S --needed …`, AUR helper, `flatpak update <ids>`), with a clear warning that partial updates are not supported by Arch. The total download shows the selection.
- New: **Network module** (own tile). Contains a **speed test** (response time, download, upload against Cloudflare) and everything network-related that lived under Security: open ports, local/public IP, leak test, Mullvad VPN and firewall. Security keeps the check, the overview and the checklist and links to the new module.

## 1.16.1

- Changed (hybrid graphics): the install button is no longer full width and shows the download progress while installing.
- New: **assign programs per graphics card** – all installed programs from the menu are listed in three columns (Mixed / APU / GPU); drag a program into a column to make it start permanently on that card (a user launcher with `switcherooctl launch -g N` is written; “Mixed” removes it again, your own launchers are backed up). With search field. Flatpaks are not covered.

## 1.16.0

- New: **hybrid graphics (switcherooctl)** in “Setup”. For laptops with two graphics cards: shows the cards, starts any program on the card you pick (`switcherooctl launch -g N …`) and offers to install and enable `switcheroo-control` if it is missing. The panel only appears when two cards or the tool are present.

## 1.15.1

- Changed: the **Tuxdex Updates** widget is now a real bell (own icon, as large as the panel allows, coloured when updates are waiting, red when kernel/system/major updates are among them).
- Changed: the **Tuxdex FPS** widget always shows a big value on the desktop (“– FPS” plus the reason while no game runs) and has a button **“Set up MangoHud for all games”** that writes the MangoHud settings (log folder, auto-start) for you – afterwards just start games with `mangohud`.

## 1.15.0

- New: Plasma widget **“Tuxdex Ping”** – latency to a server of your choice (default 1.1.1.1) as a coloured dot and text: green, yellow or red by thresholds you set; also shows packet loss, min/max and jitter in the popup. Only plain host names/IPs are accepted.
- New: Plasma widget **“Tuxdex FPS”** – frame rate of the running game, green/yellow/red by thresholds. FPS are read from MangoHud logs (there is no system-wide FPS source); the widget shows the Steam launch option to set up (`MANGOHUD_CONFIG=output_folder=…,autostart_log=1,log_interval=500 mangohud %command%`). Not yet tested against a real MangoHud on our side – please report if it does not show values.

## 1.14.0

- New: second Plasma widget **“Tuxdex Updates”** – an update bell for the panel with the number of waiting Pacman updates as a badge, a popup list (kernel/system and major updates in red), a notification when new updates arrive, and buttons “Open Tuxdex” and “Check now”. Settings: check interval, notifications, badge, list length. Uses `checkupdates` (package `pacman-contrib`), changes nothing on the system.
- New in the **Tuxdex Monitor** widget: battery and fan speed, names on/off, bars on/off, red highlight above a threshold, text size.

## 1.13.1

- Fixed: the Plasma widget in the panel had no fixed size (and the click area counted as an extra layout cell), so it could be invisible in the panel and in edit mode. It now has a proper size and a placeholder when nothing is shown.

## 1.13.0

- New: **Plasma widget “Tuxdex Monitor”** for KDE Plasma 6 (Wayland and X11). Shows CPU usage, CPU temperature, RAM, GPU usage/temperature/VRAM (AMD and NVIDIA) and network speed – as a mini widget in the panel (compact labels) or as a desktop/popup widget with bars. Choose the values and the update interval in the widget settings. Installed with the package; add it via right-click on panel or desktop → “Add Widgets” (log out/in or restart `plasmashell` once). FPS is not included: there is no reliable system-wide FPS source (MangoHud/gamescope would be needed).

## 1.12.1

- Fixed: Tuxdex crashed at startup (“string indices must be integers”) as soon as an update had a download size – the new total-download line in the updater used a leftover variable. A test now covers this case.

## 1.12.0

- New: **automatic updates** (button “Automatic updates …” in the updater). Choose per source whether Pacman, AUR or Flatpak may update itself, plus schedule (daily/weekly, time) via systemd timers (also catches up missed runs). Safety: kernel/base system and major version jumps can be held back – then the whole source is skipped (never a partial update) and the status shows what is held. Only on AC power by default, never while pacman is locked. AUR needs passwordless sudo and is clearly marked as a risk. Last runs are shown in the dialog. Needs the package installation.

## 1.11.0

- New: **mirror servers** – button “Mirror servers …” in the updater. Measures response time and speed of all servers in `/etc/pacman.d/mirrorlist`, puts the chosen one first (the old list is backed up as `mirrorlist.tuxdex.bak`) or sorts the list automatically (`cachyos-rate-mirrors` or `reflector`, optionally per country; offers to install `reflector`).

## 1.10.2

- New: **download size per update** in a new “Size” column (sortable, hideable). Pacman and Flatpak show the download size, the tooltip also the installed size; AUR packages are built locally and show “—”. Above the table: total download of the shown sources.

## 1.10.1

- New: **`tools/setup-signing.sh`** sets up package signing in one step (create the key, put the fingerprint into the repository, set the GitHub secret). Instructions in `docs/SIGNING.md`, including what existing installations have to do at the first signed release.
- Fixed (only matters once signing is active): the signed update in Tuxdex verifies the signature itself against the built-in fingerprint and then lets pacman install just the package – before, pacman would have checked the signature again against its own keyring and failed on the unknown key.
- More robust checks on GitHub: runs only for `main` and `beta` (no longer twice for `develop`), a time limit, three attempts on short mirror outages, and the tests no longer start background checks. This should avoid false-alarm emails.

## 1.10.0

**Updater: more details for every update**
- New: **Released** column (release date) and **By** column with the publisher – for pacman the package maintainer ("packager"), for the AUR the maintainer, for Flatpak the developer (Flathub). The name is a **link to verify it**: a click opens the package page on archlinux.org, the AUR page or the Flathub page in the browser. AUR packages **without a maintainer** are marked "orphaned" – anyone can take them over, so check them extra carefully. The details are fetched in the background after the check ("…" while missing) and remembered.
- New: **sorting** by clicking a heading (Package, Source, Installed, New, Released, By, Note) – click again to reverse. The sorting is remembered.
- New: **reorder and hide columns**: drag headings, "Columns …" or a right-click on the heading to show/hide, "Restore defaults". "Package" always stays visible. Everything is remembered.
- New: your **source selection** (Pacman / Flatpak / AUR) is saved, and **deselected sources disappear from the list** and from the update count.
- New: **choose the AUR helper** (paru, yay or pikaur – only installed ones are offered). The choice also applies to Software → install from the AUR.
- Flatpak: entries without a version now show the branch (e.g. for duplicate runtimes), and source, branch and architecture are used for the lookup.

## 1.9.1

- New in the **Fans** module: **power and fan profile** for laptops whose fan Linux can't control directly (e.g. many ASUS devices – only the speed is readable there). Tuxdex shows the firmware's profile (`platform_profile`: quiet / balanced / performance, depending on the device) and sets it with a click; the firmware then adjusts fan and performance to it. Optionally it is set again at every start (via the fan service).
- Under "No controllable fans found" the module now shows **what the device offers** (power profile, fan chips, firmware fan curve) – to copy into bug reports so more devices can be supported.
- Layout: extra height goes to the output box instead of stretching the cards apart.

## 1.9.0

- New: **Fans** module (dashboard tile and tab). Shows fan speeds (rpm) and temperatures live and lets you set every controllable fan to **automatic**, a **fixed speed** or your own **fan curve**. You draw the curve with the mouse: drag points, double-click adds one, right-click removes it; a yellow line shows the current temperature, and the presets "Quiet", "Balanced" and "Strong" are included. A point can never drop below the previous one – a hotter processor never gets less air.
- A small service (`tuxdex-fans.service`, shipped with the package) applies it: at the **emergency temperature (90 °C)** or when a temperature sensor fails the fan runs at 100 %; when cooling down it slows by at most 4 points per cycle (calmer running); when it stops, every fan gets its original mode back from the firmware. "Back to automatic for all fans" stops the service and deletes the setting. The configuration names fans only as "chip:number:file" – never as a path.
- Only applies to fans Linux is allowed to control (e.g. many desktop mainboards, some laptops). Where that isn't possible, the module says why and names ways out. NVIDIA cards with the proprietary driver don't show up. **Not officially tested yet – please try moderate values first.**
- The dashboard is now **centered** (heading, tiles, also the last row).
- The "Back" button in dashboard mode now sits at the **bottom left** instead of at the top.

## 1.8.0

- New: **dashboard instead of the tab bar** (Settings → Navigation). Every module gets a square tile with its own icon; one click opens it. "⌂ Dashboard" then appears at the top to get back, the tab bar is hidden, and Tuxdex starts on the dashboard. The "Updates" tile shows the number of pending updates. Your module order and removed modules apply here too; tiles can be used with Tab and Enter. The tab bar remains the default, and switching takes effect immediately.

## 1.7.4

- New: modules can be reordered by **drag and drop in Settings → Modules**. Drag a row by its handle ⠿ to the place you want; a line shows where it will land, and the bar at the top follows immediately. The arrow buttons are gone; with the keyboard, use Alt + ↑ / ↓ on the focused handle.

## 1.7.3

- Fixed: in the graphs during an update the line ran into the number showing the maximum. The maximum now sits in its own strip above the graph, with a dashed line at its height.

## 1.7.2

**Updater: live display at the top of "Update information"**
- New: while updating, two graphs show **network download** and **disk** (read + write) – each with the current value plus **min, avg and max**. The minimum only counts times with activity, otherwise it would always be 0 because of the pauses between downloads. After the update the graph and values stay as "Last update".
- New: below that it shows **which server** the packages come from ("Packages come from geo.mirror.pkgbuild.com"). This is detected from the open connections to the mirror servers in your mirror list and pacman.conf (`ss`, from `iproute2`); only connections to those servers count – never, say, the browser.
- The **progress bar** ("48 / 132") now sits right below it instead of above the table.
- Faster: while an update runs, the display is no longer rebuilt completely on every line (pacman.log was re-read each time).

## 1.7.1

- **English is now the default everywhere:** on GitHub `README.md` is English (German: `README.de.md`), and so is `CHANGELOG.md` (German: `CHANGELOG.de.md`); issue and discussion templates, `SECURITY.md` and `CONTRIBUTING.md` list English first. GitHub releases show the English text first.
- The package description (`pacman -Si tuxdex`) and optional dependencies are in English; the menu entry is English and carries the German texts for German systems.
- The app itself and the installer (`install.sh`) still start in English; German is available in the settings or with `--de`.
- The updater shows the list of changes in German only if German is selected, otherwise in English.
- `yay` is now listed next to `paru` among the optional dependencies.

## 1.7.0

**Updater**
- New: while updating, **installed packages disappear from the list**. The number on the "Updates [n]" tab and at the bottom right drops live, a bar above shows the progress ("12 / 132"), and the badge at the top reads "Update running · 12 of 132 installed". Afterwards the list is checked once more to be safe. (Flatpak apps and AUR packages that still have to be built only show as done after the run.)
- New: **signature check made visible.** "Update information" shows whether package signatures are being checked ("Checking …"), were valid ("✓ All signatures valid") or not ("✕ Signature check failed" with pacman's message). Before that you see the keyring's date and whether an `archlinux-keyring` update is waiting. If the check fails, "Refresh keyring" offers the usual fix: update only `archlinux-keyring` first, then start the update again.
- Settings → Update now honestly shows whether **Tuxdex packages themselves** are signature-checked ("Signature check active" or "not active yet").

**Modules**
- New: set the **order of the modules** yourself (Settings → Modules, arrows ↑ ↓, "Reset order"). The bar follows immediately, Tuxdex starts on the first tab of the bar, and new modules are added at the end automatically.

**Under the hood**
- New tests for progress and signature detection (German and English pacman output) and for the order; the order is protected against stale settings copies just like the module selection.

## 1.6.2

**Safety net**
- Fixed: on a fresh Arch install Tuxdex crashed at start-up because `qt6-svg` was not listed as a dependency. The new automatic check found this on its first run.
- New: every change is checked automatically in a fresh Arch container – linter, more than 40 tests (each module is built once in both languages) and the package build. No release is created without green checks.

**Troubleshooting**
- New: **Settings → Troubleshooting** with "Open log" and "Copy system info". The log (`~/.cache/tuxdex/tuxdex.log`) records unhandled errors and failed commands – no passwords, and the user name is replaced by `~`. The former file `~/tuxdex_error.log` in the home folder is gone.
- "Feedback" now puts the system info (version, distribution, kernel, desktop) on the clipboard.
- Errors that used to be swallowed silently now reach the log – for example when settings can't be saved or the settings file is damaged.

**Signatures (prepared)**
- Installer, pacman repository and updater can verify package signatures. This becomes active once the signing key is published; until then nothing changes. The stable channel will then only install packages with a valid signature.
- Updating from a **third-party** GitHub repository now asks explicitly every time, because its code is installed with root privileges.

**Under the hood**
- The English language catalog lives in its own file (`tuxdex_i18n.py`); `tuxdex.py` is about 17 % smaller.
- Cleanup: removed unused variables and duplicate catalog entries.

## 1.6.1.11

- Fixed: Software → "AUR / foreign packages" (and "Programs") showed the error "'list' object has no attribute 'get'". Cause was a duplicate function name since 1.6.1.5.
- Storage: all percentages in the chart now refer to the whole disk (before, categories referred to the used space and "Free" to the disk, which didn't add up).

## 1.6.1.10

- Battery tile: the power now shows a sign – **+** while charging (energy flows into the battery), **−** while discharging.

## 1.6.1.9

- Fixed: the module selection (Settings → Modules) was sometimes lost because the update check overwrote it with an old copy of the settings. Module selection and beta consent are now only saved when changed on purpose; the file is also written safely (atomically).
- Power consumption: while charging, the tile no longer shows the charging power (that is under Battery) but the processor consumption or "not measurable".

## 1.6.1.8

- Task manager → Performance: the network tile shows the current download speed and **which connection** (e.g. wlan0, Wi-Fi) carries the internet traffic, also with a VPN.
- New: **Power consumption** tile with the current power in watts – from the battery (whole device) or, without a battery, from the processor (RAPL, if readable).

## 1.6.1.7

- New: support for **yay** alongside paru (AUR updates, AUR install, build cache). If both are installed, paru is used.

## 1.6.1.6

- Tuxdex now starts in English by default (German can still be chosen in the settings).
- The console installer `install.sh` is English; German with `--de` or `TUXDEX_LANG=de`.
- In English mode pacman & co. also run in English (log output no longer German).
- Fixed: the time in the user list ("216 Tage 2 Std.") is translated in English mode.
- Fixed: Drivers showed "Packages missing" although everything was installed (replaced packages like `libva-mesa-driver` are now detected via "provides").
- Fixed: the completion message after driver installation was half German in English mode.

## 1.6.1.5

- The "Updates fail" diagnosis now checks every repo in pacman.conf (including CachyOS) and shows which mirrors are down – with a fix via `cachyos-rate-mirrors` or `reflector`.
- New: warning for outdated package lists (404 errors when installing) with one-click refresh.
- New: detects broken IPv6 ("bad address" when loading `tuxdex.db`) and names the fix (force IPv4).
- Kernel installation points to the diagnosis if the databases can't be synchronized.

## 1.6.1.4
Kernel module (beta).

- English display: the sentence under the CPU governor was half German and "Aktuell" was wrongly translated as "Up to date" – fixed.

## 1.6.1.3
Kernel module (beta).

- **Bootloader is also detected without read permission**: if `/boot` (EFI partition) isn't readable for normal users, Tuxdex now also detects GRUB, systemd-boot, Limine and rEFInd from the firmware's boot entries (`efibootmgr`) and the installed packages. Before, it said "Unknown". An unreadable `grub.cfg` is no longer wrongly reported as "kernel missing in boot menu".
- "Package" in the kernel display is now translated.

## 1.6.1.2
Feedback button (beta).

- The feedback button at the top is now **green** like the one in the Kernel module and no longer has an emoji.

## 1.6.1.1
Feedback (beta).

- **Feedback button at the top of the bar** (next to the BETA badge), visible in every module: opens the feedback page on GitHub for bugs, questions, ideas and beta feedback. The button in the Kernel module stays.

## 1.6.1
Kernel management (beta).

- **New module "Kernel"**: shows the running kernel, the **scheduler** (BORE, EEVDF …) and the **CPU governor** (switchable until restart). **Install kernels** from the repositories – including **CachyOS** ones (`linux-cachyos`, `-lts`, `-rc` …) – each with headers and, if an NVIDIA driver is installed, the matching module package.
- **Boot menu**: after installing or removing, Tuxdex rebuilds the boot menu (GRUB with a backup of `grub.cfg`, systemd-boot via `sdboot-manage`, Limine via `limine-update`) and checks that the kernel is really listed. If it's missing, the list points it out. This way the kernel really runs after the restart and is shown correctly by `uname -r` and fastfetch.
- The running kernel can't be removed.
- **Important:** the module has **not been officially tested yet**. Changes to the kernel and boot menu can make the computer stop booting – please try it in a **virtual machine (VM)** first and make a backup beforehand. A notice is shown in the module – with a **"Give feedback"** button. Feedback on what worked and what didn't is explicitly welcome.

## 1.6.0.3
"Updates" tab (beta).

- The number of open updates on the tab now appears in **square brackets and in color**: "Updates [20]" – yellow, red when important updates are pending.

## 1.6.0.2
License (beta).

- **License**: from this version on Tuxdex is under the **GPL-3.0-or-later**. `LICENSE`, `PKGBUILD`, README, security notes, the "About" dialog and the source headers (SPDX) are adjusted. Anyone who modifies and passes on Tuxdex must provide the source code under the same license.

## 1.6.0.1
Drop-down lists (beta).

- **Drop-downs**: all selection lists in Tuxdex now show up to **5 entries completely** and only scroll when there are more. At the bottom edge of the screen the list opens upwards instead of being squeezed into one or two half rows. Operation as usual: mouse, arrow keys, Enter, Esc.

## 1.6.0
Drivers, diagnosis and Windows data (beta).

Three new modules from the roadmap:

- **Drivers**: detects graphics card, Wi-Fi, Bluetooth and printers and sets up missing drivers with one click (pacman). NVIDIA with advice depending on the card generation (open driver from Turing, legacy hint for older ones), kernel-matching packages (also DKMS and CachyOS), hybrid laptops (`prime-run`); AMD and Intel with Vulkan and video acceleration; Wi-Fi with hints for Broadcom, Realtek and Intel firmware and unblocking airplane mode; Bluetooth (bluez, service, block); printers (CUPS, Avahi, HP).
- **Diagnosis**: troubleshooting in plain language for "Internet / Wi-Fi doesn't work", "No sound", "Bluetooth doesn't work", "Screen / graphics", "System starts slowly", "Storage is full", "Updates fail" and "Printer doesn't print". Every finding explains understandably what's going on and offers a fix button where possible. Plus a **device manager** with the driver for each device (yellow: no driver loaded).
- **Windows data**: finds NTFS/Windows drives, mounts them read-only (with clear hints for fast startup/hibernation and BitLocker) and takes over documents, pictures, videos, music, downloads and desktop – into a folder of its own or straight into your folders. Existing files are never overwritten. Detects dual boot and points to os-prober.
- The tab bar and lists now remove old rows immediately (no overlapping when redrawing quickly).

## 1.5.17.2
Login dialog (beta).

- **Pop-ups**: adjust their size after the labels are set up. In the login window the input field and buttons could otherwise be squeezed together when the window stayed too small.

## 1.5.17.1
Tab bar (beta).

- **Arrows ‹ ›** jump exactly **one tab** at a time, with a short animation. The step follows the actual width of the tabs (language, font size) instead of a fixed pixel count.

## 1.5.17
Default apps (beta).

- **Set up → Default apps**: the selection didn't take effect on many systems, especially under KDE. There, `kde-mimeapps.list` takes precedence over `mimeapps.list`, and `xdg-mime` only writes the latter. Tuxdex now writes the default app into all relevant files (including the one of the running desktop), removes it from the "Removed Associations" and then checks what really applies. The result is shown right below the selection – including a warning if the desktop overrides it.

## 1.5.16
Renaming (beta).

- The "USB stick" module is now called **"Flash stick"** (page heading "Flash stick") – "flashing" is the usual term for writing an image to a stick.

## 1.5.15
Tab bar (beta).

- **Small windows**: when not all modules fit in the bar, the names are no longer cut off. The tabs keep their full width, the bar can be scrolled (mouse wheel or the arrows ‹ ›), and the selected tab scrolls into view automatically. The arrows only appear when needed.

## 1.5.14
Language switch without restart (beta).

- **DE | EN**: the language changes immediately – Tuxdex rebuilds the window in the new language and stays in the same place (same tab, same window size and position). If an operation is running (update, backup, scan …), nothing is switched so its display isn't lost; the language then applies from the next start or after switching again.

## 1.5.13
Beta label.

- **Maturity**: the badge at the top of the bar now says **BETA** instead of ALPHA – likewise the notice before the first root action, README, SECURITY.md and the installer. A consent already given stays valid.

## 1.5.12
Version names (beta).

- **Naming scheme**: the stable version is simply "1.5.2", the beta branch "1.5.12-beta". The former "-alpha" after every number is gone. Tuxdex determines the channel of the installed version by comparing with the versions on GitHub (newer than stable = beta) and remembers the values offline. Applies to the status bar, settings, update window and GitHub releases (releases from `main` carry no suffix).

## 1.5.11
Bug fix (beta).

- **Settings → Updating**: the installed version was always labelled "(Stable)", even on the beta. Tuxdex now shows the correct channel – "Stable", "Beta" or "development build" (newer than the beta) – by comparing with the versions on GitHub.

## 1.5.10
Language (beta).

- **Settings → Language**: a **DE | EN** toggle replaces the drop-down list.

## 1.5.9
Install display (beta).

- **"Version … available"** (bottom right): one click opens the settings and jumps straight to the update panel – no scrolling. A second click closes the settings again.
- **Progress in %**: the display no longer jumps to 99% after a few seconds. Tuxdex now calculates a real overall progress from the output of pacman (download, checks, installation package by package) and Flatpak (package i of n). The number never jumps back; 100% only comes when the operation is finished.
- **Own bar per row**: while an installation runs, the program's row is framed and shows a progress bar below the description – so it's immediately clear which program is being installed. Applies to "Popular programs" and "Replacements for Windows programs".

## 1.5.8
Bug fix (beta).

- **Popular programs**: programs installed via Flatpak are now also recognised as installed (with a "Start" button) when the catalog offers them from the Arch repositories – and the other way round. If the ID differs (e.g. fre:ac), the name of the Flatpak app is compared as well.

## 1.5.7
Programs and USB sticks (beta).

- **Software → "Popular programs"**: 23 programs by category to install directly – Discord, Signal, Thunderbird, Obsidian, Super Productivity, KeePassXC, Bitwarden, VeraCrypt, Cryptomator, Brave, qBittorrent, FileZilla, LocalSend, OBS Studio, Spotify, fre:ac, Visual Studio Code, Wireshark, FreeCAD, KiCad, GNU Octave, Prism Launcher, PeaZip. With category filter, search, source on the button (pacman/Flatpak), progress in % and then "Start".
- **New module "USB stick"**: create bootable sticks. Choose **Arch Linux** (current ISO) and **Home Assistant OS** (PC, Raspberry Pi 5/4/3, Green) – or an **own file** (.iso, .img, .img.xz, .img.gz). Downloads are checked against their checksum, then the stick is read back and compared. Only removable drives are offered, never the disk with the system; a clear confirmation comes before overwriting.

## 1.5.6
Settings (beta).

- **Settings**: the "Updating" panel (Tuxdex updates) now sits directly below "System updates".

## 1.5.5
Updates while in use (beta).

- **Update window while Tuxdex is open**: Tuxdex checks in the background every 30 seconds for a new version and shows the update window as soon as one appears – no restart needed. The query is light (only the commit ID via the Git protocol, no rate limit); each version is offered only once.
- **Settings → Updating**: the regular check can be turned off and the interval adjusted (15 to 86400 seconds).

## 1.5.4
User groups (beta).

- **Assign groups**: the checkmarks in the group list weren't visible (checked looked like unchecked) – fixed.
- **Overview**: new "Groups" column as a drop-down – the count on top, below all groups of the user (primary group first).

## 1.5.3
Group management (beta).

- **Users → "Assign groups …"**: add or remove a user's groups with checkboxes. Well-known groups (wheel, video, audio, docker, libvirt …) are explained, with search and the option "Show all system groups". The primary group stays protected; for groups with administrator rights (wheel, sudo, docker) Tuxdex asks first. The change applies from the next login.

## 1.5.2
Bug fix.

- **Pop-ups**: checkboxes in dialogs no longer sit on a black box either.

## 1.5.1
Bug fix.

- **Antivirus**: automatic signature updates can be **turned off** again – the button switches between "enable" and "disable".

## 1.5.0
User management.

- **Add user**: name, full name, password, optionally administrator (group "wheel") and "change password at first login". The user name is validated, the password never shows up in the output field.
- **Change password** for any user, optionally forcing a change at the next login. The list shows **when the password was last changed** (and whether the account is locked).
- **Storage per user**: size of the home folder and memory of all running processes of the user.
- **Active time**: sum of all logins from the system log (wtmp); running sessions count too.
- **Description**: what the user is for (e.g. "office PC", "child account") – when creating or later. Tuxdex stores it only for itself under `~/.config/tuxdex`; nothing changes on the system.

## 1.4.2
Small improvements and bug fixes.

- **Firewall (ufw)**: rules get a name/label (stored as a ufw comment, shown in the rule list).
- **Power profile**: only profiles the machine really supports are offered – "Performance" is missing on many devices and caused an error message.
- **Prompts and text windows**: a "Copy" button for the whole output here too.
- **Pop-ups**: labels and icons no longer sit on a black box (also on KDE).
- **Antivirus**: ClamAV can be installed right in the tab (pacman), with progress in %.

## 1.4.1
Bug fixes and small improvements.

- **Firewall rules with IP address**: rules can now be limited to an IP address or network (e.g. allow SSH only from 192.168.1.20). Port and IP are both optional, at least one is required.
- **Install buttons**: show progress in % ("Installing … 42%") while installing and then turn into a blue **"Start"** button – so you see right away what is already installed (for programs with a window; console tools stay "Installed").
- **Backup**: on long runs with root rights the sudo ticket no longer expires (snapshots weren't completed otherwise). System folders like /etc: Tuxdex asks for root rights, incomplete backups are marked "Incomplete".
- **Output fields**: a "Copy" button copies the whole output.
- **Updater**: missing build tools (`base-devel`) are offered for installation; the update check at startup retries if the network isn't up yet.
- **Leak test**: an invalid reply from ipapi.is no longer causes a crash.

## 1.4.0
Mount drives permanently.

- **Drives → "Mount permanently …"**: a drive is mounted automatically at every start – without editing `/etc/fstab` by hand. Tuxdex adds the entry **by UUID**, picks suitable options per file system (ext4, btrfs, xfs, f2fs, NTFS, exFAT, FAT32) and sets `nofail` so the boot doesn't hang if the drive is ever missing. A backup is made first (`/etc/fstab.tuxdex.bak`); if mounting fails, the `fstab` is reset automatically. For Linux file systems the folder can be assigned to you so you can write to it.
- **"Remove permanent mount"** deletes the entry again. System entries (/, /boot, /home, swap) stay protected; mount points inside system folders (/etc, /usr, /var …) are rejected.

## 1.3.0
System restore and setup for switchers.

- **One-command installer**: `install.sh` adds the pacman repository and installs Tuxdex – one line to paste is enough (see README → Installation). It asks first, backs up `pacman.conf`, repairs the old repository address and offers `--dry-run`.
- **Repository moved** to **github.com/VoxellabDE/Tuxdex**: updater, PKGBUILD and README point to the new address, old settings are switched over automatically. If you use the pacman repo: update the `Server` line in `/etc/pacman.conf` (see README). Install instructions fixed (`pacman -Syu` instead of `-Sy`).
- **New module "Restore"**: system snapshots with snapper (btrfs) or Timeshift. One-click setup (on btrfs with snap-pac, so a snapshot is created before and after every package change), list of all snapshots, create a snapshot now, delete, and **roll back to a state**. Before rolling back, Tuxdex creates a safety snapshot of the current state. Rollback with snapper is blocked when /home isn't on its own subvolume – otherwise your own files would be rolled back too.
- **Snapshot before every update**: once restore is set up, Tuxdex creates a snapshot right before "Start update" (can be turned off; skipped when snap-pac or timeshift-autosnap already do it).
- **New module "Setup"**: one-click basics – fonts for Office documents, audio and video codecs, power profiles with a switch (power saver, balanced, performance). Plus **"Alternatives for Windows programs"**: type "Photoshop", "Office", "Outlook" and so on and install the matching Linux alternative right away (Arch repositories or Flathub).
- **Default apps**: choose browser, email, PDF, images, videos, music and text files (applies right away, no root).
- **Gaming setup**: install Steam, GameMode, MangoHud, Lutris, Heroic, Bottles and Wine one by one or as a recommended set. If 32-bit support (multilib) is missing, Tuxdex turns it on when asked (backing up pacman.conf, followed by a full update) – otherwise Steam comes from Flathub. Plus a note that games with kernel anti-cheat (Valorant, League of Legends, Fortnite) don't run.
- **Storage: pie chart** – what the used space consists of: operating system, applications, system data, photos & videos (incl. GIFs), other personal files and other, plus free space. Approximate values, more accurate when logged in.
- **Source always visible**: every install button shows where the program comes from – "Install (pacman)", "(Flatpak)" or "(AUR)", also in the Software tab and for the security tools.
- **CachyOS**: CachyOS kernels (linux-cachyos, -bore, -lts, -hardened …) are recognized as kernels – for update marking, restart notice, version status and checklist.

## 1.2.0
Modules as a toolkit, clearer audience, roadmap.

- **Settings → Modules**: you can now put Tuxdex together yourself. Every module except Updates can be removed and added back; removed modules disappear from the bar and aren't loaded.
- **Swap, Antivirus and Users are hidden at first** – they're more for advanced users, and ClamAV is of little use on Linux desktops. If you use them: add them back under Settings → Modules. Links from other modules (e.g. from the security check) still open them.
- **README**: new section "Who is Tuxdex for?" (people coming from Windows, GUI fans) and a **roadmap** with goals – learning software for Arch commands, ready-made ISOs with a simple installer, an own security tool instead of ClamAV, a module market.

## 1.1.3
Maturity shown.

- Tuxdex now shows its maturity with the version: **1.1.3-alpha** (status bar, updater, settings, GitHub release, README). The version number itself stays without a suffix so updates and pacman compare correctly.
- Update channel "full version" is now called **"Stable"** – fits an alpha better. Beta stays beta.

## 1.1.2
English changelog.

- **Updater**: with English selected, the list of changes is now shown in English (`CHANGELOG.en.md`), no longer as a half-translated mix.
- GitHub releases contain the notes in German and English.
- "Installed: … (full version)" in the updater is translated too.

## 1.1.1
Bug fixes.

- **Checklist stopped loading** after using "To 500 MB / 1 month" for the system log: with a restrictive umask, Tuxdex created the folder `/etc/systemd/journald.conf.d` without read permission, and the checklist failed with "Permission denied". Unreadable config folders are now skipped, and Tuxdex always creates folders and files readable (755/644), also for core dumps and the I/O scheduler. If you already have the error: just press the button once more and the permissions get repaired.
- **Language switch**: the restart prompt is no longer half German, half English.

## 1.1.0
Security, English and a pacman repository of its own.

**Security**
- **Alpha notice**: before the first action with root rights, a notice appears once ("alpha stage, use at your own risk"). Tuxdex only runs root commands after you tick the box and click "Accept" – without consent every root action is cancelled, internally too. Plus an "ALPHA" badge in the top bar and a note in the password dialog.
- **Security review of all root actions:**
  - Creating a swapfile no longer overwrites existing files (before, a typo in the path could have overwritten any file with zeros as root). System folders (/etc, /usr, /boot …), symlinks and paths with ".." are blocked; an existing file must verifiably be a swapfile. On btrfs the swapfile is created correctly with `btrfs filesystem mkswapfile`.
  - Removing swap only deletes the fstab line whose first field is exactly the path (before: every line containing the text) and creates `/etc/fstab.tuxdex.bak` first.
  - Formatting: the last check before `mkfs` now also detects mounted partitions, open LUKS containers, LVM and active swap below the selected device.
  - Quarantine: restored system files get their original owner and permissions back (never with setuid bits); the target must not exist.
  - Helper files no longer live in a predictable folder in /tmp, but in /run/user/<uid> or ~/.cache.
  - Drive labels must not start with "-" (would otherwise have been read as a command option).
- Please report security issues by email – see `SECURITY.md`.

**English**
- Tuxdex is now available in English. The default is the system language; switch under Settings → Language (takes effect after a restart). Command output stays as it is.
- English README (`README.en.md`) with a switch at the top of both READMEs.

**Installation & project**
- **pacman repository of its own**: every release contains the finished package and a repo database. With `[tuxdex]` in `/etc/pacman.conf`, Tuxdex installs and updates via `pacman -Syu` – no AUR needed (instructions in the README).
- Issue templates for bug reports and ideas (German/English).
- New screenshots (German and English), generated with sample data via `tools/screenshots.py`.
- When updating, the updater only shows real new versions, no pre-releases from the changelog.

## 1.0.0
First official release. Version numbering starts over – earlier entries are the pre-releases up to 1.6.0-beta.12.

- **11 modules** in one window: Updates, Software, Flatpak (permissions via switches), Drives, Storage, Backup, Swap, Task manager, Antivirus (ClamAV), Security, Users.
- **Backup**: snapshots, mirrors or archives to several targets at once, custom names with date, schedule, restore, package list in the backup.
- **Task manager**: processes grouped by program, performance tiles with details on click (CPU, RAM, drives, graphics, network, battery, fans), autostart and boot time.
- **Security**: security check, checklist for maintenance, privacy & performance, DNS leak test, open ports, Mullvad VPN, firewall.
- Tuxdex design throughout, in all pop-ups too; its own color palette independent of the desktop theme.
- Note for installations before 1.0.0: because numbering starts over, the built-in updater does not offer 1.0.0 by itself. Reinstall once (see README → Installation); after that updates work normally again. The PKGBUILD sets `epoch=1` so pacman doesn't treat 1.0.0 as a downgrade.
