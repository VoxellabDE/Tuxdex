<p align="center">
  <img src="docs/logo/wordmark-dark.png" alt="Tuxdex" width="380">
</p>

<p align="center">
  <b>Graphical system management for Arch Linux – everything in one window, no terminal.</b>
</p>

<p align="center">
  <b>English</b> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-1.33.0--beta-2fb3a3">
  <img alt="License" src="https://img.shields.io/badge/license-GPL--3.0-2fb3a3">
  <img alt="For Arch Linux" src="https://img.shields.io/badge/for-Arch%20Linux-1793d1">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab">
  <img alt="Qt" src="https://img.shields.io/badge/GUI-PySide6%20%2F%20Qt%206-41cd52">
  <a href="https://github.com/VoxellabDE/Tuxdex/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/VoxellabDE/Tuxdex/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <img alt="AI made with Claude" src="https://img.shields.io/badge/AI%20made-with%20Claude-d97757">
</p>

<p align="center">
  <img src="docs/readme/banner.png" alt="Tuxdex – your Arch system in one window" width="100%">
</p>

> [!WARNING]
> **Beta version.** Actions with administrator rights (root) change your system directly. Tuxdex asks for your consent once before the first such action. Use at your own risk – make a backup first.

---

## What is Tuxdex?

Tuxdex bundles into one clear interface what otherwise takes a dozen terminal commands: updates, programs, USB sticks, disk space, backups, **system snapshots with one-click rollback**, processes, firewall and VPN – plus a **"Setup"** area for switchers with fonts, codecs, default apps, gaming setup and Linux alternatives for Windows programs.

Every command runs **visibly** in the output box, so you always see what's happening. Every install button says where the program comes from – **pacman, AUR or Flatpak**. Questions from `pacman` or `paru` appear as windows. The sudo password is asked **once per session** and never stored.

**Runs on:** Arch Linux and Arch-based systems like **CachyOS** or EndeavourOS. Tuxdex detects the CachyOS kernels automatically.

### Who is Tuxdex for?

- **People coming from Windows** who want an easy start with Arch Linux – without having to learn dozens of commands first. Updates, programs, USB sticks, backups: all with a click, the way you're used to.
- **Everyone who loves graphical interfaces** and would rather manage their system in a tidy window than in the terminal.
- **The curious**: every command runs visibly – so you learn what happens under the hood along the way.

Tuxdex isn't meant for pros who do everything in the terminal – but it's still handy as a quick overview.

**Language:** English and German. Tuxdex starts in English; switch to German under **Settings (gear at the bottom left) → Language**.

<p align="center">
  <img src="docs/readme/modules.png" alt="The modules of Tuxdex" width="100%">
</p>

## Modules

Tuxdex is a **toolkit**: under **Settings → Modules** you choose which tools appear in the sidebar – not everyone needs every tool. Removed modules aren't loaded at all. Drag and drop sets the **order**, and under **Settings → Navigation** you can choose a **dashboard** with large tiles and icons instead of the tab bar – what you use often goes first. Updates is always included; **Swap, Antivirus and Users** are hidden at first because they're more for advanced users. The **dashboard** is the start menu (with a search for settings); inside a module a **sidebar** with all modules and a home button is always at the left.

| Module | What it does |
|---|---|
| **Updates** | Checks for updates automatically at startup (pacman, AUR via paru, yay or pikaur – your choice, Flatpak – can be turned off) and shows the count on the tab and at the bottom right · table with **release date** and **publisher/maintainer** (a link to verify it), sortable by clicking a heading, columns can be reordered and hidden · your source selection is remembered · install with one click · **major updates** and kernel/system packages are marked · restart notice · the check result is kept after closing · **download size per update** and total · **mirror servers**: measure and choose or sort automatically · **automatic updates** per source (Pacman, AUR, Flatpak) with schedule – kernel/system and major jumps can be held back (no partial updates) · **Plasma widget** (KDE Plasma 6): CPU, RAM, GPU, VRAM, temperatures and network as a mini widget in the panel or on the desktop |
| **Setup** | One-click basics: fonts for Office documents, audio/video codecs, power profiles · set **default apps** · **gaming setup** (Steam, GameMode, MangoHud, Lutris, Heroic, Bottles, Wine, 32-bit support) · **Alternatives for Windows programs**: type "Photoshop", "Office" and so on, install the Linux alternative right away · **Hybrid graphics**: start programs on the integrated or the dedicated GPU (switcherooctl) |
| **Software** | **Popular programs** by category to install directly (Discord, Signal, Thunderbird, OBS, Obsidian, KeePassXC, VS Code …) with progress and "Start" · All packages with icon, version, size, source/location and install date · select with checkboxes and uninstall together · install from pacman, AUR (paru or yay) or Flathub |
| **Flatpak** | Permissions of every Flatpak app with switches – network, files & folders, devices, sound, display, environment variables, portal permissions · rules for all apps · risky permissions are marked, changes highlighted · set up Flathub, start, update and uninstall apps |
| **Drives** | Drives and partitions as a tree · mount, unmount, **mount permanently** (fstab by UUID, with backup), rename, check, **format** (ext4, btrfs, xfs, exFAT, FAT32, NTFS), safely remove · detects new USB sticks automatically · system partitions are protected |
| **Flash stick** | "Flash" bootable sticks: **Arch Linux** and **Home Assistant OS** (PC, Raspberry Pi, Green) with download and checksum – or an **own image file** (.iso, .img, .img.xz). Only removable drives are offered, never the system disk; the stick is verified afterwards |
| **Drivers** | Detects **graphics card** (NVIDIA, AMD, Intel), **Wi-Fi**, **Bluetooth** and **printers** and sets up the matching drivers with one click (pacman) – with hints for hybrid laptops, Realtek, Broadcom and HP |
| **Printer** | Add printers (network search or address, driverless IPP Everywhere), rename, set default, pause, test page, jobs, paper size, **default settings** (duplex, colour, resolution …), link to the printer's web page, **repair** (blank pages: error search, driverless queue, rollback) and **Tuxdex test page / network / system report** to print |
| **Diagnosis** | **Troubleshooting in plain language**: "No internet", "No sound", Bluetooth, graphics, slow startup, full storage, failing updates, printer – with an understandable explanation and a fix button · **device manager** with the driver for each device |
| **Windows data** | Finds NTFS/Windows drives, mounts them **read-only** and takes over **documents, pictures, videos, music, downloads and desktop** (existing files are never overwritten) · detects dual boot |
| **Kernel** | Shows the running kernel, the **scheduler** (e.g. BORE) and the **CPU governor** (switchable) · **install kernels**, including **CachyOS** ones (with headers and the matching NVIDIA module) · maintains the **boot menu** (GRUB, systemd-boot, Limine) and checks that the kernel is listed there and loaded at startup · **not officially tested yet – please try it in a VM first, feedback welcome** |
| **Storage** | Usage per drive · **pie chart**: operating system, applications, system data, photos & videos, personal files · “What is using the space?” with drill-down into folders · cleanup: package cache, orphaned packages, journal, trash, Flatpak |
| **Backup** | Snapshots (versioned, space-saving), mirror or compressed archives (zstd/xz/gzip, optionally with password) · **several targets at once** · verification after writing · custom names with date ([how it works](#naming-backups)) · old versions cleaned up automatically · restore · daily/weekly schedule |
| **Restore** | System snapshots with snapper (btrfs) or Timeshift · **snapshot before every update** · list, create, delete · **roll back to a state** with one click |
| **Swap** *(hidden at first)* | Create and remove a swap file, set swappiness |
| **Task manager** | Processes with program icons, CPU, RAM, disk I/O, energy estimate · performance tiles with details on click: CPU (clock, caches, virtualization), RAM (speed, slots, type), drives, GPU (clock, power, VRAM, PCIe), network, battery, fans · system: CPU/GPU name, mainboard, IP addresses, DNS · **autostart & boot time** · **version status** of graphics driver, microcode, BIOS, kernel, firmware · **total power consumption** (measured on battery, estimated on AC) with kWh counter and cost |
| **Fans** | Fan speeds (rpm) and temperatures live · set a fan to a **fixed speed** or draw your own **fan curve** (drag points, presets Quiet/Balanced/Strong) · a small background service applies it, raises to 100 % at the emergency temperature (90 °C) or if a sensor fails, and hands the fans back to the firmware on exit · for laptops without fan access, a **power profile** (quiet / balanced / performance) changes the fan behavior · only direct control for fans Linux can control (many laptops cannot – the module then says why) · *not officially tested yet* |
| **Antivirus** *(hidden at first)* | ClamAV is mainly meant for servers and of little use on Linux desktops – an own tool for desktop users is on the [roadmap](#roadmap). Front end for an already installed ClamAV (optional): update signatures, scan folders or the whole system – with **live progress** (files, data, speed, time left) and whether the scan is running or stuck · quarantine with restore |
| **Tuning** | CPU/GPU for **AMD, Intel, NVIDIA**: governor, EPP, boost, max clock, power limits, AMD GPU clocks (where enabled), Intel GPU max clock, NVIDIA power limit · allow-list only, until reboot (optional boot service), reset |
| **Gaming** | Readiness check (Vulkan 64/32-bit, multilib, Steam, GameMode, MangoHud, Wine, controller rules, `vm.max_map_count`) with one-click fixes · **Steam launch-option builder** (incl. hybrid GPU/PRIME) · power profile · clean shader/browser caches |
| **ISO builder** | Click together your own Arch live ISO (archiso): desktop, programs (**search with logos**), preset user, SSH and **Wi-Fi**, live hints · **Normal / Expert** mode (kernel parameters, services, own files, startup script …) |
| **Dashboard** | Module tiles in groups plus **widgets with a freely chosen grid** (columns, cell height, tile size): clock, CPU/RAM, disk space, updates, note, quick command |
| **Console** | Built-in terminal: real shell, tabs, **8 themes or your own colours**, font, **background image**, saved **sessions** (tabs and folders) |
| **Network** | **Speed test** (ping, download, upload) · open ports (block/allow with a button) · local/public IP · **DNS leak test & VPN/proxy detection** · Mullvad VPN front end · firewall (ufw) |
| **Security** | Security check (VPN, DNS, proxy, firewall, LUKS, Secure Boot, CPU microcode, swap encryption, kernel protection, updates, antivirus, open ports, SSH, known vulnerabilities) · **checklist for maintenance, privacy & performance** (package signatures, mirrors, sudo, log size, core dumps, shell history, TRIM, I/O scheduler, NTP, old kernel modules, package list …) · **DNS leak test & VPN/proxy detection** · **block/allow open ports with a button** · front end for an already installed **Mullvad VPN** (optional: account, location, kill switch, DNS filters) · ufw firewall with rules |
| **Users** *(hidden at first)* | **Add users**, **change passwords** (incl. date of the last change), **storage** and **memory** per user, **active time** (sum of logins), last login and a **description** of what the user is for, **assign groups** |

## Roadmap

Goals and plans – what's already there and what comes next.

**Planned**
- [ ] **Interactive learning software** for Arch Linux, connected to Tuxdex: learn commands step by step – see the matching command for every action in Tuxdex, understand it and try it yourself.
- [ ] **Ready-made, tested ISOs**: Arch Linux with KDE Plasma and Tuxdex, already set up – with an installer that's much simpler than today's Arch installation.
- [ ] **Own security tool for desktop users** to replace ClamAV.
- [ ] **Module market**: more modules you add as needed.

**Done**
- [x] **Driver assistant**: detect graphics, Wi-Fi, Bluetooth and printers and set them up with one click (1.6.0)
- [x] **Troubleshooting in plain language** with a device manager (1.6.0)
- [x] **Windows data**: mount drive read-only, take over files, detect dual boot (1.6.0)
- [x] **Gaming setup**: Steam, GameMode, MangoHud, Lutris, Heroic, Bottles, Wine – with an anti-cheat note (1.3.0)
- [x] **Set default apps** (browser, email, PDF, images, videos, music, text) (1.3.0)
- [x] **CachyOS support**: CachyOS kernels are detected (1.3.0)
- [x] **System restore**: snapshot before every update (snapper or Timeshift), one-click rollback (1.3.0)
- [x] **"Find an alternative"** for Windows programs with an install button (1.3.0)
- [x] **One-click basics**: fonts, codecs, power profiles (1.3.0)
- [x] Modules as a toolkit – add and remove them (1.2.0)
- [x] English interface and README (1.1.0)
- [x] Own pacman repository, no AUR needed (1.1.0)
- [x] Security review of all root actions (1.1.0)

Ideas and wishes are welcome in the [Discussions](../../discussions) or as an [issue](../../issues).

## Screenshots

<p align="center">
  <img src="docs/readme/showcase.png" alt="Backup, Flatpak permissions and drives" width="100%">
</p>

| Updates | Backup |
|---|---|
| ![Updates](docs/screenshots/en/update.png) | ![Backup](docs/screenshots/en/backup.png) |
| **Software** | **Flatpak** |
| ![Software](docs/screenshots/en/software.png) | ![Flatpak](docs/screenshots/en/flatpak.png) |
| **Drives** | **Storage** |
| ![Drives](docs/screenshots/en/disks.png) | ![Storage](docs/screenshots/en/storage.png) |
| **Security** | **Task manager** |
| ![Security](docs/screenshots/en/security.png) | ![Task manager](docs/screenshots/en/tasks.png) |
| **Checklist** | **Modules (settings)** |
| ![Checklist](docs/screenshots/en/checklist.png) | ![Modules](docs/screenshots/en/modules.png) |
| **Restore** | **Setup** |
| ![Restore](docs/screenshots/en/restore.png) | ![Setup](docs/screenshots/en/setup.png) |
| **Default apps & games** | |
| ![Default apps and games](docs/screenshots/en/setup_games.png) | |

<sub>The screenshots show sample data.</sub>

## Installation

### One command for everything (easiest)

Open a terminal, paste this line, press Enter:

```bash
curl -fsSL https://raw.githubusercontent.com/VoxellabDE/Tuxdex/main/install.sh | bash
```

The installer explains what it does and asks once. It adds the repository, downloads the package from the latest release and installs it – without forcing a system update first. If IPv6 doesn't work on your connection, it falls back to IPv4 automatically. Afterwards you'll find **Tuxdex** in the application menu. You can read the script [here](install.sh) first; `--dry-run` only shows what would happen without changing anything.

Prefer step by step? Then use the following sections.

### Via pacman

Tuxdex has its own pacman repository – no AUR, updates come with `pacman -Syu`. Add this once at the end of `/etc/pacman.conf`:

```ini
[tuxdex]
SigLevel = Optional TrustAll
Server = https://github.com/VoxellabDE/Tuxdex/releases/latest/download
```

Then install (with `-Syu`, i.e. together with a system update – on Arch never just `-Sy`):

```bash
sudo pacman -Syu tuxdex
```

After that, new Tuxdex versions arrive as usual with `sudo pacman -Syu`.

> [!NOTE]
> **Moved:** the repository now lives at **VoxellabDE/Tuxdex**. If your `/etc/pacman.conf` still says `github.com/PyloGER/Tuxdex`, change the `Server` line as shown above (the old address only redirects temporarily).

`SigLevel = Optional TrustAll` means: the packages are not yet signed with a dedicated key, pacman trusts the HTTPS connection to GitHub. Support for signed packages is in place (installer, pacman repository and updater then verify the signature) – what changes and how to import the key is described in [docs/SIGNING.md](docs/SIGNING.md) (German).

### Build it yourself

Requirements: `base-devel` and `git`.

```bash
git clone https://github.com/VoxellabDE/Tuxdex.git tuxdex
cd tuxdex
makepkg -si
```

`makepkg` installs missing dependencies, builds the package and installs it via pacman. Afterwards you'll find **Tuxdex** in the application menu; in the terminal it starts with `tuxdex`.

### Updating

There are two channels: **Stable** (branch `main`) and **Beta** (branch `beta`, new features earlier). Switch under **gear at the bottom left → Updating → Version**.

Tuxdex checks for a new version at startup and offers it in a window (can be turned off under **gear at the bottom left → Updating**). You can also check manually there at any time: Tuxdex checks the GitHub repository, shows what's new and installs the new version with one click (builds with makepkg, installs with pacman, restarts). Alternatively “From file …” (tuxdex-X.Y.Z.tar.gz) or “From folder …” (e.g. your Git clone – `git pull` runs automatically first).

Or in the terminal – depending on how you installed it:

```bash
sudo pacman -Syu          # via the pacman repository
```

```bash
cd tuxdex && git pull && makepkg -si     # built yourself
```

### Removing

```bash
sudo pacman -R tuxdex
```

The saved update check and the quarantine are stored in `~/.cache/tuxdex` and `~/.local/share/tuxdex` and are kept when removing.

### Try without installing

```bash
sudo pacman -S --needed git python pyside6
git clone https://github.com/VoxellabDE/Tuxdex.git tuxdex
cd tuxdex
python3 tuxdex.py
```

## Naming backups

Under **Backup → Backup name** you decide what snapshot folders and archive files are called. That way you can see from the name when a backup was made.

Write any text and insert the date with placeholders:

| Placeholder | becomes | Example |
|---|---|---|
| `yyyy` | year | 2026 |
| `mm` | month | 09 |
| `dd` | day | 27 |
| `HH` | hour | 10 |
| `MM` | minute | 15 |
| `SS` | second | 00 |

Examples (backup on 27 Sep 2026 at 10:15):

| Input | Backup name |
|---|---|
| *(empty)* | `2026-09-27_101500` (default) |
| `yyyy-mm-dd` | `2026-09-27` |
| `Laptop_yyyy-mm-dd` | `Laptop_2026-09-27` |
| `yyyy-mm-dd before update` | `2026-09-27 before update` |
| `Photos yyyymmdd_HHMM` | `Photos 20260927_1015` |

- A placeholder is only replaced if it doesn't touch letters directly. `Summer` stays `Summer`. Separate text and placeholders with `_`, `-`, a dot or a space.
- Lowercase `mm` is the month, uppercase `MM` the minute.
- If the name already exists on a target (e.g. two backups on the same day with `yyyy-mm-dd`), Tuxdex appends `_2`, `_3` …. Add `HH` and `MM` if you back up more than once a day.
- Archives get their extension automatically (`.tar.zst`, `.tar.xz` …, encrypted additionally `.gpg`).
- Below the input field Tuxdex shows what the backup would be called today.
- The mirror has no name, it is always just one copy.
- Sorting and cleaning up old versions use the real backup time, not the name. Tuxdex stores it in `Tuxdex-Backup/<hostname>/.tuxdex-names.json` on the target. Older backups with the default name stay unchanged.

## Dependencies

**Required** (`makepkg -si` installs them automatically): `python`, `pyside6`, `qt6-svg`, `sudo`, `util-linux`, `iproute2`, `pciutils`, `hwdata`, `pacman-contrib`, `ttf-ibm-plex`, `rsync`, `python-pyte`

**Optional**, depending on the features you use. Tuxdex also runs without these packages – if one is missing, only the matching area is inactive. Tuxdex doesn't install ClamAV and Mullvad itself; install them yourself if you want to use them.

| Package | For |
|---|---|
| `paru` or `yay` (AUR) | Update and install AUR packages |
| `flatpak` | Flatpak apps |
| `udisks2` | Mount USB sticks without a password and remove them safely |
| `dosfstools`, `exfatprogs`, `ntfs-3g`, `btrfs-progs`, `xfsprogs` | Format as FAT32, exFAT, NTFS, btrfs, xfs |
| `clamav` | Virus scanner |
| `ufw` | Firewall |
| `mullvad-vpn-daemon` | Mullvad VPN |
| `sbctl` | Set up Secure Boot |
| `snapper` + `snap-pac` (btrfs) or `timeshift` | System restore – Tuxdex sets it up for you in the "Restore" tab if you want |
| `power-profiles-daemon` | Switch power profiles ("Setup" tab) |
| `xdg-utils` | Set default apps |

Programs from "Setup" (Steam, Lutris, fonts, codecs …) are only installed when you click the button – which always says whether they come from pacman, AUR or Flatpak.
| `arch-audit` | Check packages for known vulnerabilities |

## Privacy & security

<p align="center">
  <img src="docs/readme/principles.png" alt="Everything visible · password stays secret · no telemetry · open & free" width="100%">
</p>

- **No telemetry.** Tuxdex doesn't collect usage data. It only goes online for the update check (GitHub, can be turned off) and for checks you click yourself: **“Check public IP”** (am.i.mullvad.net) and the **leak test** (bash.ws, ipapi.is, am.i.mullvad.net).
- **Password:** the sudo password goes straight to `sudo -v` and is neither stored nor logged. Further commands use the existing sudo session (`sudo -n`).
- **Mullvad account number:** goes straight to `mullvad account login`, is hidden by default (eye button to show it) and never logged.
- **Protection against mistakes:** system partitions (`/`, `/boot`, `/home`, swap) can't be unmounted or formatted. Formatting requires typing the device name, and right before it Tuxdex checks again that nothing below the device is mounted, open or used as swap. Swap files are never created over existing files. Destructive actions always ask first.
- **Rollback with a safety net:** before rolling back to a snapshot, Tuxdex creates a snapshot of the current state. With snapper, rollback is blocked when `/home` isn't its own subvolume – otherwise your own files would be rolled back too. Changes to `/etc/pacman.conf` (multilib) and `/etc/fstab` are backed up first.
- **Reporting security issues:** please by email, see [SECURITY.md](SECURITY.md).

## Project structure

```
tuxdex.py              The application
tuxdex_i18n.py         English language catalog (data only)
tuxdex_fans.py         Fan control: detection, curves and the background service
tuxdex_iso.py          ISO builder: archiso profile generation
tuxdex_gaming.py       Gaming: readiness check, Steam launch options, cache cleanup
tuxdex_tuning.py       Tuning: CPU/GPU settings with an allow-list of sysfs writes
tuxdex_autoupdate.py   Automatic updates: schedule, hold rules and the timer runner
tuxdex_metrics.py       Measurements for the Plasma widget (stdlib only)
tuxdex-fans.service    systemd unit for the fan service
tuxdex                 Start script for /usr/bin
tuxdex.desktop         Application menu entry
install.sh             One-command installer (adds the repository and installs)
tuxdex.svg, *.png      App icon in all sizes
PKGBUILD               Build recipe for makepkg / pacman
CHANGELOG.md           Changes per version (English, shown by the updater)
CHANGELOG.de.md        Changes per version (German, shown by the updater in German)
tests/                 Automated tests (start-up test of all modules, logic, signatures)
tools/                 Helper scripts (release, untranslated texts, screenshots)
docs/                  Architecture, release process, signing, screenshots and graphics
.github/workflows/     CI on every push; release and pacman repository for every new version on main
```

## Contributing

Found a bug or have an idea? Please report bugs as an [issue](../../issues); **questions, ideas and beta feedback** are welcome in the [Discussions](../../discussions) – everyone can join in. Pull requests are welcome.

**For bugs**, the log helps: **Settings → Troubleshooting → Open log** (`~/.cache/tuxdex/tuxdex.log`, no passwords, user name replaced by `~`). "Copy system info" puts version, distribution, kernel and desktop on the clipboard.

**For developers:** [CONTRIBUTING.md](CONTRIBUTING.md) covers setup and checks, [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) the structure, [docs/RELEASE.md](docs/RELEASE.md) the release process with checklist (the docs are in German). In short:

```bash
ruff check . && python -m pytest     # linter and tests – also run in CI
tools/release.py check               # version, badges, changelogs and checksums agree
```

**Branches:** development happens in `develop`. What should be tested goes to `beta` (beta channel in the updater), finished versions go to `main` – that automatically creates the GitHub release and the pacman package. Please open pull requests against `develop`.

## Background

Tuxdex is an **AI-assisted project (AI made)**: idea, requirements and testing come from PyloGER (Voxellab); the code, design and documentation were created in collaboration with **Claude** by Anthropic.

## License

[GPL-3.0-or-later](LICENSE) © 2026 PyloGER · Voxellab

Tuxdex is free software: you may use, modify and share it – modified versions must be passed on under the same license (GPL) together with their source code.

---

<sub>Tuxdex is an independent community project and is not affiliated with, endorsed or recommended by Arch Linux, Mullvad VPN or ClamAV. “Arch Linux” and all other trademarks belong to their respective owners and are used here for descriptive purposes only.</sub>
