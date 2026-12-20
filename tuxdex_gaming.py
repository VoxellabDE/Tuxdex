#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tuxdex Gaming: Bereitschafts-Prüfung für Spiele unter Linux (Steam, Proton, Wine, GameMode, MangoHud, Treiber),
Steam-Startoptionen und Aufräumen von Caches. Reine Logik ohne Qt (nur Standardbibliothek) – testbar;
tuxdex.py zeigt die Oberfläche und führt die Reparaturen aus."""
import glob
import os
import re

# Paketbündel: Schlüssel -> (Titel, Hinweis, Pakete)
BUNDLES = {
    "steam": ("Steam", "Der Spiele-Launcher von Valve. Braucht multilib (32-Bit-Pakete).", ["steam"]),
    "gamemode": ("GameMode + MangoHud", "GameMode hebt die Leistung beim Spielen kurz an, MangoHud zeigt FPS und Auslastung.",
                 ["gamemode", "lib32-gamemode", "mangohud", "lib32-mangohud"]),
    "wine": ("Wine + Winetricks", "Für Windows-Programme und Spiele außerhalb von Steam.",
             ["wine", "winetricks", "wine-mono", "wine-gecko"]),
    "lutris": ("Lutris", "Ein Ort für Spiele aus GOG, Epic, Battle.net und mehr.", ["lutris"]),
    "controller": ("Controller-Regeln", "udev-Regeln, damit PlayStation-, Xbox-, Switch- und Steam-Controller erkannt werden.",
                   ["game-devices-udev"]),
}

VULKAN = {
    "amd": ["vulkan-radeon", "lib32-vulkan-radeon"],
    "intel": ["vulkan-intel", "lib32-vulkan-intel"],
    "nvidia": ["nvidia-utils", "lib32-nvidia-utils"],
}


def parse_gpu_vendors(lspci_text):
    """Hersteller der Grafikchips aus `lspci` -> Menge aus 'amd', 'intel', 'nvidia'."""
    out = set()
    for line in (lspci_text or "").splitlines():
        low = line.lower()
        if not re.search(r"vga compatible|3d controller|display controller", low):
            continue
        if "nvidia" in low:
            out.add("nvidia")
        elif "intel" in low:
            out.add("intel")
        elif "amd" in low or "ati " in low or "advanced micro devices" in low or "radeon" in low:
            out.add("amd")
    return out


def vulkan_packages(vendors):
    pk = []
    for v in sorted(vendors):
        pk += [p for p in VULKAN.get(v, []) if p not in pk]
    return pk


def multilib_enabled(pacman_conf_text):
    """True, wenn [multilib] in /etc/pacman.conf nicht auskommentiert ist."""
    return bool(re.search(r"^\[multilib\]\s*$", pacman_conf_text or "", re.M))


MULTILIB_SCRIPT = ("set -e; sed -i '/^#\\[multilib\\]/,/^#Include/ s/^#//' /etc/pacman.conf; "
                   "grep -q '^\\[multilib\\]' /etc/pacman.conf || printf '\\n[multilib]\\nInclude = /etc/pacman.d/mirrorlist\\n' "
                   ">> /etc/pacman.conf; pacman -Sy")

SYSCTL_FILE = "/etc/sysctl.d/80-gamecompatibility.conf"
SYSCTL_SCRIPT = (f"set -e; printf 'vm.max_map_count = 2147483642\\n' > {SYSCTL_FILE}; sysctl --system >/dev/null")
MAP_COUNT_MIN = 1048576


def launch_options(opts):
    """Steam-Startoptionen aus Schaltern: {'gamemode','mangohud','nvidia_offload','amd_offload','no_intro','nvapi','wayland','fsr','env':[…]} -> Zeile.
    Unbekannte oder unsaubere Werte werden ignoriert; am Ende steht immer %command%."""
    env, pre, post = [], [], []
    if opts.get("nvidia_offload"):
        env += ["__NV_PRIME_RENDER_OFFLOAD=1", "__VK_LAYER_NV_optimus=NVIDIA_only", "__GLX_VENDOR_LIBRARY_NAME=nvidia"]
    if opts.get("amd_offload"):
        env += ["DRI_PRIME=1"]
    if opts.get("nvapi"):
        env += ["PROTON_ENABLE_NVAPI=1"]
    if opts.get("wayland"):
        env += ["PROTON_ENABLE_WAYLAND=1"]
    if opts.get("fsr"):
        env += ["WINE_FULLSCREEN_FSR=1"]
    for e in opts.get("env", []):
        if re.fullmatch(r"[A-Z_][A-Z0-9_]*=[A-Za-z0-9_.:/,+-]*", str(e)) and e not in env:
            env.append(e)
    if opts.get("mangohud"):
        pre.append("mangohud")
    if opts.get("gamemode"):
        pre.insert(0, "gamemoderun")
    if opts.get("no_intro"):
        post.append("-skipintro")
    return " ".join(env + pre + ["%command%"] + post)


def read_text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def max_map_count(path="/proc/sys/vm/max_map_count"):
    try:
        return int(read_text(path).strip())
    except ValueError:
        return 0


def check_status(installed, vendors, multilib, map_count, flatpaks=()):
    """Bereitschafts-Liste. installed: Menge installierter pacman-Pakete; flatpaks: installierte Flatpak-IDs.
    Rückgabe: [{key, ok, title, detail, fix}] mit fix = None | ("pacman", [Pakete]) | ("multilib",) | ("sysctl",)."""
    rows = []
    have = lambda p: p in installed                               # noqa: E731
    vk = vulkan_packages(vendors)
    missing_vk = [p for p in vk if not have(p)]
    rows.append({"key": "vulkan", "ok": bool(vk) and not missing_vk, "title": "Vulkan-Treiber (64 und 32 Bit)",
                 "detail": ("Grafikkarte nicht erkannt." if not vk else
                            ("Fehlt: " + ", ".join(missing_vk)) if missing_vk else "Vorhanden für " + ", ".join(sorted(vendors)) + "."),
                 "fix": ("pacman", missing_vk) if missing_vk else None})
    rows.append({"key": "multilib", "ok": multilib, "title": "multilib (32-Bit-Pakete)",
                 "detail": "Aktiv." if multilib else "Aus – Steam und viele Spiele brauchen 32-Bit-Bibliotheken.",
                 "fix": None if multilib else ("multilib",)})
    steam = have("steam") or "com.valvesoftware.Steam" in flatpaks
    rows.append({"key": "steam", "ok": steam, "title": "Steam",
                 "detail": "Installiert." if steam else "Nicht installiert.", "fix": None if steam else ("pacman", ["steam"])})
    gm = [p for p in BUNDLES["gamemode"][2] if not have(p)]
    rows.append({"key": "gamemode", "ok": not gm, "title": "GameMode + MangoHud",
                 "detail": "Installiert." if not gm else "Fehlt: " + ", ".join(gm), "fix": ("pacman", gm) if gm else None})
    wine = [p for p in ("wine", "winetricks") if not have(p)]
    rows.append({"key": "wine", "ok": not wine, "title": "Wine + Winetricks",
                 "detail": "Installiert." if not wine else "Fehlt: " + ", ".join(wine),
                 "fix": ("pacman", list(BUNDLES["wine"][2])) if wine else None})
    ctrl = have("game-devices-udev") or have("steam-devices")
    rows.append({"key": "controller", "ok": ctrl, "title": "Controller-Regeln (udev)",
                 "detail": "Installiert." if ctrl else "Fehlen – manche Controller werden nicht erkannt.",
                 "fix": None if ctrl else ("pacman", ["game-devices-udev"])})
    ok_map = map_count >= MAP_COUNT_MIN
    rows.append({"key": "mapcount", "ok": ok_map, "title": "Speicher-Limit für Spiele (vm.max_map_count)",
                 "detail": f"{map_count:,}".replace(",", ".") + (" – ausreichend." if ok_map else " – zu niedrig, manche Spiele stürzen ab."),
                 "fix": None if ok_map else ("sysctl",)})
    return rows


def fix_steps(fix, multilib):
    """Befehle für eine Reparatur: Liste von (Beschriftung, Argumentliste); alle mit Administratorrechten."""
    if not fix:
        return []
    kind = fix[0]
    if kind == "multilib":
        return [("multilib aktivieren", ["bash", "-c", MULTILIB_SCRIPT])]
    if kind == "sysctl":
        return [("vm.max_map_count erhöhen", ["bash", "-c", SYSCTL_SCRIPT])]
    pk = [p for p in fix[1] if re.fullmatch(r"[a-z0-9@._+-]+", p)]
    steps = []
    if any(p.startswith("lib32-") or p == "steam" for p in pk) and not multilib:
        steps.append(("multilib aktivieren", ["bash", "-c", MULTILIB_SCRIPT]))
    if pk:
        steps.append(("pacman -S " + " ".join(pk), ["pacman", "-S", "--needed", "--noconfirm", "--"] + pk))
    return steps


def cache_dirs(home):
    """Aufräumbare Steam-Ordner (nur vorhandene): [(Schlüssel, Titel, Pfad)]."""
    out = []
    for base in (os.path.join(home, ".local/share/Steam"), os.path.join(home, ".steam/steam"),
                 os.path.join(home, ".var/app/com.valvesoftware.Steam/.local/share/Steam")):
        real = os.path.realpath(base)
        if not os.path.isdir(real):
            continue
        for key, title, rel in (("shader", "Shader-Cache der Spiele", "steamapps/shadercache"),
                                ("html", "Steam-Browser-Cache", "config/htmlcache"),
                                ("logs", "Steam-Protokolle", "logs")):
            path = os.path.join(real, rel)
            if os.path.isdir(path) and not any(o[2] == path for o in out):
                out.append((key, title, path))
    return out


def dir_size(path, limit_files=200000):
    total = n = 0
    for root, _d, files in os.walk(path):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
            n += 1
            if n > limit_files:
                return total
    return total


def protected(path):
    """Ordner, deren Inhalt nie gelöscht wird (Wurzel, Home, Systemordner) – nur Steam-Cache-Ordner sind erlaubt."""
    real = os.path.realpath(path)
    home = os.path.realpath(os.path.expanduser("~"))
    return real in ("/", home, "/usr", "/etc", "/home", "/var", "/boot", "/root") or os.path.dirname(real) == "/" \
        or "steam" not in real.lower()


def clear_dir(path):
    """Inhalt eines Steam-Cache-Ordners löschen (der Ordner bleibt). Gibt die Zahl der entfernten Einträge zurück."""
    import shutil
    n = 0
    path = os.path.realpath(path)
    if protected(path) or not os.path.isdir(path):
        return 0
    for name in os.listdir(path):
        p = os.path.join(path, name)
        try:
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
            n += 1
        except OSError:
            pass
    return n


def installed_flatpaks(text):
    return {ln.strip() for ln in (text or "").splitlines() if ln.strip()}


__all__ = ["BUNDLES", "launch_options", "check_status", "fix_steps", "cache_dirs", "dir_size", "clear_dir", "glob"]
