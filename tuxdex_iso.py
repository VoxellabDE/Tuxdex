#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tuxdex ISO-Builder: erzeugt aus einer Auswahl ein archiso-Profil (Arch-Linux-Live-ISO).

Reine Logik ohne Qt (nur Standardbibliothek), damit sie testbar ist. tuxdex.py zeigt die Oberfläche
und ruft am Ende `mkarchiso` auf. Passwörter werden nur als Hash (SHA-512) ins Profil geschrieben;
WLAN-Schlüssel müssen im Klartext ins Abbild (so speichern iwd/NetworkManager sie) – die Datei bekommt
Modus 600, und die Hinweise warnen davor, ein solches Abbild weiterzugeben.
"""
import os
import re
import shutil
import subprocess
import time

ARCHISO_CONFIGS = "/usr/share/archiso/configs"

# Desktop-Umgebungen: Name -> (Beschreibung, Pakete, Anmelde-Dienst, SDDM-Sitzung, ungefähre Größe in MB)
DESKTOPS = {
    "none": ("Kein Desktop (nur Konsole)", [], "", "", 0),
    "plasma": ("KDE Plasma", ["plasma-desktop", "sddm", "konsole", "dolphin", "kate", "plasma-nm", "plasma-pa",
                              "kscreen", "xorg-xwayland", "breeze-gtk", "xdg-desktop-portal-kde"],
               "sddm.service", "plasma", 1500),
    "gnome": ("GNOME", ["gnome-shell", "gdm", "gnome-console", "nautilus", "gnome-control-center",
                        "gnome-text-editor", "xdg-desktop-portal-gnome"], "gdm.service", "", 1300),
    "xfce": ("Xfce (leicht)", ["xfce4", "xfce4-goodies", "lightdm", "lightdm-gtk-greeter", "xorg-server",
                               "network-manager-applet"], "lightdm.service", "", 800),
    "cinnamon": ("Cinnamon", ["cinnamon", "lightdm", "lightdm-gtk-greeter", "xorg-server", "nemo",
                              "gnome-terminal", "network-manager-applet"], "lightdm.service", "", 1100),
    "lxqt": ("LXQt (sehr leicht)", ["lxqt", "sddm", "xorg-server", "breeze-icons"], "sddm.service", "lxqt", 700),
    "i3": ("i3 (Kachel-Fenstermanager)", ["i3-wm", "i3status", "dmenu", "xterm", "lightdm", "lightdm-gtk-greeter",
                                          "xorg-server", "network-manager-applet"], "lightdm.service", "", 450),
    "hyprland": ("Hyprland (Wayland, Kacheln)", ["hyprland", "kitty", "sddm", "xdg-desktop-portal-hyprland",
                                                  "waybar", "wofi"], "sddm.service", "hyprland", 600),
}

KERNELS = {
    "linux": ("linux", "Standard – passt für fast alle"),
    "linux-lts": ("linux-lts", "Langzeit-Version – sehr stabil, etwas älter"),
    "linux-zen": ("linux-zen", "Auf Desktop-Reaktion getrimmt"),
    "linux-hardened": ("linux-hardened", "Zusätzliche Härtung, kann manche Programme stören"),
}

# Software-Gruppen: Schlüssel -> (Titel, Hinweis, Pakete, ungefähre Größe in MB)
SOFTWARE = {
    "browser": ("Webbrowser (Firefox)", "Sinnvoll auf jedem Desktop-Stick.", ["firefox"], 260),
    "office": ("Office (LibreOffice)", "Groß – nur mitnehmen, wenn du es wirklich brauchst.", ["libreoffice-fresh"], 900),
    "dev": ("Entwicklung (git, base-devel, Python, Editor)", "Nützlich zum Reparieren und Bauen.",
            ["base-devel", "git", "python", "vim", "nano", "wget", "curl"], 400),
    "media": ("Medien (VLC, mpv)", "Video und Musik abspielen.", ["vlc", "mpv"], 350),
    "rescue": ("Rettungswerkzeuge (GParted, TestDisk, ddrescue …)", "Für kaputte Systeme und Datenrettung.",
               ["gparted", "testdisk", "ddrescue", "smartmontools", "hdparm", "nvme-cli", "ntfs-3g", "dosfstools",
                "btrfs-progs", "xfsprogs", "e2fsprogs", "cryptsetup"], 120),
    "network": ("Netzwerk-Werkzeuge (nmap, tcpdump, mtr …)", "Für Fehlersuche im Netz.",
                ["nmap", "tcpdump", "mtr", "bind", "traceroute", "openssh", "rsync", "wireguard-tools"], 60),
    "fonts": ("Schriften und Emoji", "Sonst fehlen Umlaute/Emoji in manchen Programmen.",
              ["noto-fonts", "noto-fonts-emoji", "ttf-dejavu", "ttf-liberation"], 150),
    "firmware": ("Mehr Firmware (SOF-Audio, Mikrocode)", "Hilft bei neuer Hardware: Ton, WLAN, CPU-Fehlerkorrekturen.",
                 ["sof-firmware", "intel-ucode", "amd-ucode", "alsa-firmware"], 30),
    "tools": ("Komfort (htop, fastfetch, tmux, man-pages)", "Kleine nützliche Helfer im Terminal.",
              ["htop", "fastfetch", "tmux", "man-db", "man-pages", "bash-completion", "less"], 40),
}

SHELLS = {"bash": ("bash", "/bin/bash", []), "zsh": ("zsh", "/usr/bin/zsh", ["zsh", "zsh-completions"]),
          "fish": ("fish", "/usr/bin/fish", ["fish"])}

COMPRESSION = {
    "zstd": ("zstd (schnell zu bauen, etwas größer)", ["-comp", "zstd", "-Xcompression-level", "15", "-b", "1M"]),
    "xz": ("xz (kleiner, baut langsamer)", ["-comp", "xz", "-Xbcj", "x86", "-b", "1M", "-Xdict-size", "1M"]),
}

_BUILD_MB = 1000          # grobe Größe der Basis (releng) in MB
_SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
_USER_RE = re.compile(r"^[a-z_][a-z0-9_-]{0,31}$")
_HOST_RE = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
_PKG_RE = re.compile(r"^[a-z0-9@_+][a-z0-9@._+-]*$")
_LOCALE_RE = re.compile(r"^[a-z]{2,3}_[A-Z]{2}(\.[A-Za-z0-9-]+)?(@[a-z]+)?$")
_KEYMAP_RE = re.compile(r"^[A-Za-z0-9._-]+$")
_UNIT_RE = re.compile(r"^[A-Za-z0-9@._-]+\.(service|socket|timer|target)$")
_GROUP_RE = re.compile(r"^[a-z_][a-z0-9_-]{0,31}$")
_ARG_RE = re.compile(r"^[A-Za-z0-9._:=,/@+-]+$")
_TZ_RE = re.compile(r"^[A-Za-z0-9_+-]+(/[A-Za-z0-9_+-]+){0,2}$")


def default_config():
    return {
        "iso_name": "arch-custom", "label": "ARCH_CUSTOM", "publisher": "", "hostname": "archiso",
        "locale": "en_US.UTF-8", "keymap": "us", "timezone": "UTC",
        "kernel": "linux", "desktop": "none", "software": [], "extra_packages": "",
        "compression": "zstd", "uefi_only": False, "shell": "bash",
        "username": "", "password": "", "root_password": "", "sudo": True, "sudo_nopasswd": False,
        "autologin": False, "ssh": False, "ssh_key": "", "wifi": [],
        # gesuchte Einzelpakete (Normal und Experte) und Expertenoptionen
        "packages": [], "extra_locales": [], "user_groups": "", "motd": "", "multilib": False,
        "kernel_args": "", "enable_services": "", "remove_packages": "", "overlay_dir": "", "firstboot_script": "",
        "application": "",
    }


def valid_hostname(s):
    return bool(_HOST_RE.match(s or ""))


def valid_username(s):
    return bool(_USER_RE.match(s or "")) and s != "root"


def clean_packages(text):
    """Freitext (Leerzeichen/Komma/Zeilen) -> geprüfte Paketliste. Unbrauchbares wird ausgelassen."""
    out = []
    for tok in re.split(r"[\s,]+", text or ""):
        if tok and _PKG_RE.match(tok) and tok not in out:
            out.append(tok)
    return out


def normalize(cfg):
    """Gibt (config, fehler) zurück. config ist bereinigt und vollständig, fehler eine Liste von Texten."""
    base = default_config()
    base.update({k: v for k, v in (cfg or {}).items() if k in base})
    c, errors = base, []
    if not _SAFE_NAME.match(str(c["iso_name"])):
        errors.append("ISO-Name: nur Buchstaben, Ziffern, Punkt, Bindestrich, Unterstrich (max. 32 Zeichen).")
    c["label"] = re.sub(r"[^A-Za-z0-9_]", "_", str(c["label"] or c["iso_name"]).upper())[:32] or "ARCH_CUSTOM"
    c["publisher"] = re.sub(r"[\r\n\"$`\\]", "", str(c["publisher"]))[:80]
    if not valid_hostname(c["hostname"]):
        errors.append("Rechnername ungültig (Buchstaben, Ziffern, Bindestrich).")
    if not _LOCALE_RE.match(str(c["locale"])):
        errors.append("Sprache/Locale ungültig (z. B. de_DE.UTF-8).")
    if not _KEYMAP_RE.match(str(c["keymap"])):
        errors.append("Tastaturbelegung ungültig.")
    if not _TZ_RE.match(str(c["timezone"])):
        errors.append("Zeitzone ungültig (z. B. Europe/Berlin).")
    if c["kernel"] not in KERNELS:
        c["kernel"] = "linux"
    if c["desktop"] not in DESKTOPS:
        c["desktop"] = "none"
    if c["shell"] not in SHELLS:
        c["shell"] = "bash"
    if c["compression"] not in COMPRESSION:
        c["compression"] = "zstd"
    c["software"] = [k for k in (c["software"] or []) if k in SOFTWARE]
    c["uefi_only"] = bool(c["uefi_only"])
    for k in ("sudo", "sudo_nopasswd", "autologin", "ssh"):
        c[k] = bool(c[k])
    if c["username"]:
        if not valid_username(c["username"]):
            errors.append("Benutzername ungültig (klein geschrieben, keine Leerzeichen, nicht „root“).")
    elif c["autologin"]:
        c["autologin"] = False
    wifi = []
    for w in (c["wifi"] or []):
        ssid = str((w or {}).get("ssid", "")).strip()
        psk = str((w or {}).get("psk", ""))
        if not ssid:
            continue
        if len(ssid.encode()) > 32:
            errors.append(f"WLAN „{ssid[:20]}…“: Name länger als 32 Bytes.")
            continue
        if psk and not 8 <= len(psk) <= 63:
            errors.append(f"WLAN „{ssid}“: Passwort muss 8 bis 63 Zeichen haben (oder leer für offenes WLAN).")
            continue
        wifi.append({"ssid": ssid, "psk": psk, "hidden": bool((w or {}).get("hidden"))})
    c["wifi"] = wifi
    key = str(c["ssh_key"]).strip()
    if key and not re.match(r"^(ssh-(rsa|ed25519)|ecdsa-sha2-\S+|sk-\S+) [A-Za-z0-9+/=]+( .*)?$", key):
        errors.append("SSH-Schlüssel sieht nicht wie eine öffentliche Schlüsselzeile aus (ssh-ed25519 AAAA…).")
        key = ""
    c["ssh_key"] = key.splitlines()[0] if key else ""
    # --- Einzelpakete und Expertenoptionen
    c["packages"] = clean_packages(" ".join(c["packages"] or []))
    c["remove_packages"] = " ".join(clean_packages(c["remove_packages"]))
    c["extra_locales"] = [x for x in (c["extra_locales"] or []) if _LOCALE_RE.match(str(x))]
    c["user_groups"] = " ".join(g for g in re.split(r"[\s,]+", str(c["user_groups"] or "")) if _GROUP_RE.match(g))
    c["multilib"] = bool(c["multilib"])
    c["application"] = re.sub(r"[\r\n\"$`\\]", "", str(c["application"]))[:80]
    c["motd"] = str(c["motd"] or "")[:2000]
    bad_args = [a for a in str(c["kernel_args"] or "").split() if not _ARG_RE.match(a)]
    if bad_args:
        errors.append("Kernel-Parameter: nur einfache Parameter wie quiet oder nomodeset erlaubt (nicht: " + bad_args[0][:20] + ").")
    c["kernel_args"] = " ".join(a for a in str(c["kernel_args"] or "").split() if _ARG_RE.match(a))
    units = [u for u in re.split(r"[\s,]+", str(c["enable_services"] or "")) if u]
    bad = [u for u in units if not _UNIT_RE.match(u)]
    if bad:
        errors.append("Dienst „" + bad[0][:30] + "“: Name muss auf .service, .socket, .timer oder .target enden.")
    c["enable_services"] = " ".join(u for u in units if _UNIT_RE.match(u))
    od = str(c["overlay_dir"] or "").strip()
    if od and not os.path.isdir(os.path.expanduser(od)):
        errors.append("Ordner mit eigenen Dateien existiert nicht: " + od[:60])
        od = ""
    c["overlay_dir"] = os.path.expanduser(od) if od else ""
    c["firstboot_script"] = str(c["firstboot_script"] or "")[:20000]
    return c, errors


def all_packages(cfg):
    """Zusätzliche Pakete (ohne die des Basisprofils), ohne Duplikate."""
    pk = []

    def add(items):
        for p in items:
            if p not in pk:
                pk.append(p)

    add([KERNELS.get(cfg["kernel"], KERNELS["linux"])[0]])
    add(DESKTOPS[cfg["desktop"]][1])
    for k in cfg["software"]:
        add(SOFTWARE[k][2])
    add(SHELLS[cfg["shell"]][2])
    if cfg["sudo"]:
        add(["sudo"])
    if cfg["wifi"] or cfg["desktop"] != "none":
        add(["networkmanager", "iwd", "wireless-regdb", "linux-firmware"])
    if cfg["ssh"]:
        add(["openssh"])
    add(clean_packages(cfg["extra_packages"]))
    add(cfg.get("packages", []))
    return pk


def estimate_size_mb(cfg):
    n = _BUILD_MB + DESKTOPS[cfg["desktop"]][4] + sum(SOFTWARE[k][3] for k in cfg["software"])
    n += 40 * len(clean_packages(cfg["extra_packages"]))
    return int(n * (0.9 if cfg["compression"] == "xz" else 1.0))


def password_strength(pw):
    """0 = leer, 1 = schwach, 2 = ok, 3 = gut."""
    if not pw:
        return 0
    classes = sum(bool(re.search(p, pw)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^A-Za-z0-9]"))
    if len(pw) < 8 or classes < 2:
        return 1
    if len(pw) >= 12 and classes >= 3:
        return 3
    return 2


def hints(cfg, archiso_installed=True, free_gb=None, t=lambda s: s):
    """Liste von (stufe, text) mit Stufe 'ok' | 'info' | 'warn'. t übersetzt die Textvorlagen."""
    out = []
    if not archiso_installed:
        out.append(("warn", t("Das Paket „archiso“ ist nicht installiert – ohne kann keine ISO gebaut werden.")))
    size = estimate_size_mb(cfg)
    out.append(("info", t("Geschätzte ISO-Größe: ca. {} GB. Beim Bauen brauchst du etwa das Dreifache "
                         "als freien Platz ({} GB).").format(f"{size / 1000:.1f}", f"{size * 3 / 1000:.0f}")))
    if free_gb is not None and free_gb < size * 3 / 1000:
        out.append(("warn", t("Nur {} GB frei am Zielort – das wird knapp.").format(f"{free_gb:.0f}")))
    if cfg["desktop"] == "none":
        out.append(("info", t("Ohne Desktop startet der Stick nur in der Konsole – ideal für Rettung und Installation.")))
    if cfg["desktop"] != "none" and not cfg["software"]:
        out.append(("info", t("Tipp: Mit „Webbrowser“ und „Schriften“ ist ein Desktop-Stick gleich viel nutzbarer.")))
    if cfg["kernel"] == "linux-hardened":
        out.append(("warn", t("linux-hardened kann Treiber und Programme (z. B. virtuelle Maschinen) einschränken.")))
    if cfg["username"] and not cfg["password"]:
        out.append(("warn", t("Der Benutzer hat kein Passwort – dann lässt sich nur per Auto-Anmeldung einloggen.")))
    elif cfg["password"] and password_strength(cfg["password"]) <= 1:
        out.append(("warn", t("Das Benutzer-Passwort ist schwach (kurz oder nur eine Zeichenart).")))
    if not cfg["root_password"]:
        out.append(("info", t("Root hat kein Passwort (wie beim offiziellen Arch-Stick). Setze eins, wenn der Stick "
                            "Netzwerkzugriff per SSH bekommt.")))
    if cfg["ssh"] and not cfg["ssh_key"] and not (cfg["root_password"] or cfg["password"]):
        out.append(("warn", t("SSH ist an, aber es gibt weder Passwort noch Schlüssel – du kämst nicht hinein.")))
    if cfg["ssh"] and cfg["root_password"] and password_strength(cfg["root_password"]) <= 1:
        out.append(("warn", t("SSH mit schwachem Root-Passwort ist gefährlich – nimm einen Schlüssel oder ein starkes Passwort.")))
    if cfg["wifi"]:
        out.append(("warn", t("Die WLAN-Passwörter stehen im Klartext im Abbild. Gib diese ISO nicht weiter und lade sie "
                            "nirgends hoch.")))
    if cfg["autologin"] and cfg["desktop"] == "none":
        out.append(("info", t("Auto-Anmeldung meldet den Benutzer an der Konsole (tty1) an.")))
    if cfg["sudo_nopasswd"]:
        out.append(("warn", t("sudo ohne Passwort: bequem, aber jeder, der den Stick startet, ist Administrator.")))
    if cfg.get("firstboot_script", "").strip():
        out.append(("warn", t("Das eigene Startskript läuft beim Start des Sticks als root – prüfe es genau.")))
    if cfg.get("overlay_dir"):
        out.append(("info", t("Dateien aus deinem Ordner landen 1:1 im Abbild (Pfade relativ zu /). Enthält er Schlüssel oder Passwörter, steckt das in der ISO.")))
    if cfg.get("multilib"):
        out.append(("info", t("multilib ist aktiv: 32-Bit-Pakete (z. B. Steam) lassen sich auf dem Stick installieren.")))
    if cfg.get("packages"):
        out.append(("info", t("{} einzeln gewählte Pakete werden fest in die ISO eingebaut.").format(len(cfg["packages"]))))
    if cfg["uefi_only"]:
        out.append(("warn", t("Nur UEFI: Ältere PCs mit BIOS-Start können den Stick nicht booten.")))
    if cfg["locale"] != "en_US.UTF-8" and not cfg["locale"].startswith("en_US"):
        out.append(("info", t("Die Sprache wird beim ersten Start des Sticks erzeugt (dauert ein paar Sekunden).")))
    if cfg["desktop"] in ("hyprland", "i3"):
        out.append(("info", t("Dieser Desktop startet ohne vorkonfigurierte Oberfläche – Konfiguration musst du selbst anlegen.")))
    if not out or all(h[0] == "info" for h in out):
        out.append(("ok", t("Keine Probleme erkannt.")))
    return out


# ---------------------------------------------------------------- Passwort-Hash

def hash_password(password, run=subprocess.run):
    """SHA-512-Hash ($6$…) über openssl (Passwort kommt über stdin, nie in der Prozessliste). Leer -> ''."""
    if not password:
        return ""
    for cmd in (["openssl", "passwd", "-6", "-stdin"], ["mkpasswd", "-m", "sha-512", "-s"]):
        if not shutil.which(cmd[0]):
            continue
        try:
            r = run(cmd, input=password + "\n", capture_output=True, text=True, timeout=20)
        except Exception:
            continue
        h = (r.stdout or "").strip()
        if r.returncode == 0 and h.startswith("$6$"):
            return h
    raise RuntimeError("Kein Werkzeug für den Passwort-Hash gefunden (openssl oder whois/mkpasswd).")


# ---------------------------------------------------------------- Profil schreiben

def wifi_name(ssid):
    """iwd-Dateiname: reiner Name bei Buchstaben/Ziffern/Leerzeichen/_/-, sonst '=' + Hex."""
    if re.fullmatch(r"[A-Za-z0-9 _-]+", ssid):
        return ssid
    return "=" + ssid.encode().hex()


def _nm_connection(w, uuid):
    sec = ""
    if w["psk"]:
        sec = f"\n[wifi-security]\nkey-mgmt=wpa-psk\npsk={w['psk']}\n"
    return (f"[connection]\nid={w['ssid']}\nuuid={uuid}\ntype=wifi\nautoconnect=true\n\n"
            f"[wifi]\nmode=infrastructure\nssid={w['ssid']}\n{'hidden=true' + chr(10) if w['hidden'] else ''}"
            f"{sec}\n[ipv4]\nmethod=auto\n\n[ipv6]\nmethod=auto\n")


def _uuid_for(ssid):
    import uuid
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "tuxdex-iso-" + ssid))


def _iwd_file(w):
    lines = ["[Settings]", "AutoConnect=true"]
    if w["hidden"]:
        lines.append("Hidden=true")
    if w["psk"]:
        lines += ["", "[Security]", f"Passphrase={w['psk']}"]
    return "\n".join(lines) + "\n"


def _write(path, text, mode=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    if mode is not None:
        os.chmod(path, mode)


def _link(path, target):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.lexists(path):
        os.remove(path)
    os.symlink(target, path)


def _set_var(text, name, value):
    """Setzt name="value" in profiledef.sh (ersetzt vorhandene Zeile oder hängt sie an)."""
    line = f'{name}="{value}"'
    pat = re.compile(rf"^{re.escape(name)}=.*$", re.M)
    if pat.search(text):
        return pat.sub(lambda m: line, text, count=1)
    return text.rstrip("\n") + "\n" + line + "\n"


def _add_group_member(text, group, user):
    out, found = [], False
    for ln in text.splitlines():
        parts = ln.split(":")
        if parts and parts[0] == group and len(parts) >= 4:
            found = True
            members = [m for m in parts[-1].split(",") if m]
            if user not in members:
                members.append(user)
            parts[-1] = ",".join(members)
            ln = ":".join(parts)
        out.append(ln)
    return "\n".join(out) + "\n", found


def _add_kernel_args(dest, args):
    """Hängt Kernel-Parameter an alle Bootmenü-Einträge des Profils (syslinux APPEND, systemd-boot options)."""
    n = 0
    for root, _d, files in os.walk(dest):
        for name in files:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, dest)
            if not (rel.startswith("syslinux") and name.endswith(".cfg") or rel.startswith("efiboot") and name.endswith(".conf")
                    or rel.startswith("grub") and name.endswith(".cfg")):
                continue
            try:
                with open(path, encoding="utf-8") as f:
                    lines = f.read().split("\n")
            except (OSError, UnicodeDecodeError):
                continue
            changed = False
            for i, ln in enumerate(lines):
                st = ln.lstrip()
                if st.startswith("APPEND ") or st.startswith("options ") or re.match(r"^linux\s+\S+\s+", st):
                    lines[i] = ln.rstrip() + " " + args
                    changed = True
            if changed:
                _write(path, "\n".join(lines))
                n += 1
    return n


def copy_overlay(src, air):
    """Eigene Dateien in das Abbild übernehmen (Pfade relativ zu /). Symlinks bleiben Symlinks, nichts verlässt air."""
    src = os.path.realpath(src)
    for root, dirs, files in os.walk(src, followlinks=False):
        rel = os.path.relpath(root, src)
        tgt = air if rel == "." else os.path.join(air, rel)
        os.makedirs(tgt, exist_ok=True)
        for name in files + [d for d in dirs if os.path.islink(os.path.join(root, d))]:
            f = os.path.join(root, name)
            out = os.path.join(tgt, name)
            if os.path.realpath(os.path.dirname(out)) != os.path.realpath(tgt) or not os.path.realpath(out).startswith(os.path.realpath(air)):
                continue
            if os.path.islink(f):
                if os.path.lexists(out):
                    os.remove(out)
                os.symlink(os.readlink(f), out)
            else:
                shutil.copy2(f, out)


def parse_pacman_search(text, limit=60):
    """Ausgabe von `pacman -Ss` -> [{repo, name, version, desc, installed}]; die Beschreibung steht eingerückt darunter."""
    out, cur = [], None
    for line in (text or "").splitlines():
        m = re.match(r"^([\w.+-]+)/(\S+)\s+(\S+)(.*)$", line)
        if m and not line.startswith(" "):
            cur = {"repo": m.group(1), "name": m.group(2), "version": m.group(3), "desc": "",
                   "installed": "[installed" in m.group(4)}
            out.append(cur)
        elif cur is not None and line.startswith(" "):
            cur["desc"] = (cur["desc"] + " " + line.strip()).strip()
        if len(out) >= limit and not line.startswith(" "):
            break
    return [r for r in out if _PKG_RE.match(r["name"])][:limit]


ICON_DIRS = ("/usr/share/swcatalog/icons", "/usr/share/app-info/icons")


def package_icon_path(name, dirs=ICON_DIRS):
    """Logo eines Pakets aus den AppStream-Daten (Paket archlinux-appstream-data), sonst None."""
    if not _PKG_RE.match(name or ""):
        return None
    import glob
    for size in ("128x128", "64x64", "48x48"):
        for base in dirs:
            hits = sorted(glob.glob(os.path.join(glob.escape(base), "*", size, glob.escape(name) + "_*.png")))
            if hits:
                return hits[0]
    return None


def find_base(configs_dir=ARCHISO_CONFIGS):
    """Pfad zum mitgelieferten releng-Profil, sonst None."""
    p = os.path.join(configs_dir, "releng")
    return p if os.path.isfile(os.path.join(p, "profiledef.sh")) else None


def build_profile(cfg, dest, base=None, hasher=hash_password, now=None):
    """Schreibt das fertige archiso-Profil nach dest (muss leer sein/neu angelegt werden).
    Gibt die Liste der geschriebenen Besonderheiten zurück (nur zur Anzeige – keine Geheimnisse)."""
    cfg, errors = normalize(cfg)
    if errors:
        raise ValueError("\n".join(errors))
    base = base or find_base()
    if not base or not os.path.isdir(base):
        raise RuntimeError("archiso-Profil „releng“ nicht gefunden – Paket archiso installieren.")
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(base, dest, symlinks=True)
    os.chmod(dest, 0o700)            # enthält ggf. WLAN-Schlüssel
    air = os.path.join(dest, "airootfs")
    os.makedirs(air, exist_ok=True)
    perms = {}                         # Pfad im Abbild -> "uid:gid:modus"
    notes = []
    days = int((now if now is not None else time.time()) // 86400)

    # --- profiledef.sh
    pdef_path = os.path.join(dest, "profiledef.sh")
    with open(pdef_path, encoding="utf-8") as f:
        pdef = f.read()
    pdef = _set_var(pdef, "iso_name", cfg["iso_name"])
    pdef = _set_var(pdef, "iso_label", cfg["label"])
    if cfg["publisher"]:
        pdef = _set_var(pdef, "iso_publisher", cfg["publisher"])
    if cfg["uefi_only"]:
        pdef = re.sub(r"^bootmodes=\(.*?\)\s*$", "bootmodes=('uefi-x64.systemd-boot.esp' 'uefi-x64.systemd-boot.eltorito')",
                      pdef, count=1, flags=re.M | re.S)
        if "bootmodes=(" not in pdef:
            pdef += "\nbootmodes=('uefi-x64.systemd-boot.esp' 'uefi-x64.systemd-boot.eltorito')\n"
    opts = COMPRESSION[cfg["compression"]][1]
    pdef = re.sub(r"^airootfs_image_tool_options=\(.*?\)\s*$",
                  "airootfs_image_tool_options=(" + " ".join(f"'{o}'" for o in opts) + ")", pdef,
                  count=1, flags=re.M | re.S)
    if "airootfs_image_tool_options=(" not in pdef:
        pdef += "\nairootfs_image_tool_options=(" + " ".join(f"'{o}'" for o in opts) + ")\n"

    # --- Pakete
    pk_path = os.path.join(dest, "packages.x86_64")
    existing = []
    if os.path.isfile(pk_path):
        with open(pk_path, encoding="utf-8") as f:
            existing = f.read().splitlines()
    have = {ln.strip() for ln in existing if ln.strip() and not ln.startswith("#")}
    add = [p for p in all_packages(cfg) if p not in have]
    kernel = cfg["kernel"]
    drop = set(cfg["remove_packages"].split())
    if drop:
        existing = [ln for ln in existing if ln.strip() not in drop]
        add = [p for p in add if p not in drop]
    if kernel != "linux" and "linux" in have:
        # Standard-Kernel ersetzen, damit nur der gewählte im Abbild landet
        existing = [ln for ln in existing if ln.strip() != "linux"]
    _write(pk_path, "\n".join(existing + [""] + ["# Tuxdex ISO-Builder"] + add) + "\n")

    # --- Rechnername, Sprache, Tastatur, Zeitzone
    _write(os.path.join(air, "etc/hostname"), cfg["hostname"] + "\n")
    _write(os.path.join(air, "etc/locale.conf"), f"LANG={cfg['locale']}\n")
    charset = cfg["locale"].split(".", 1)[1] if "." in cfg["locale"] else "UTF-8"
    gen = f"{cfg['locale']} {charset.upper() if charset.lower() == 'utf-8' else charset}\n"
    if not cfg["locale"].startswith("en_US"):
        gen += "en_US.UTF-8 UTF-8\n"
    for extra in cfg["extra_locales"]:
        line = f"{extra} {extra.split('.', 1)[1].upper() if '.' in extra and extra.split('.', 1)[1].lower() == 'utf-8' else extra.split('.', 1)[1] if '.' in extra else 'UTF-8'}\n"
        if line not in gen:
            gen += line
    _write(os.path.join(air, "etc/locale.gen"), gen)
    _write(os.path.join(air, "etc/vconsole.conf"), f"KEYMAP={cfg['keymap']}\n")
    _link(os.path.join(air, "etc/localtime"), f"../usr/share/zoneinfo/{cfg['timezone']}")
    if not cfg["locale"].startswith("en_US") or cfg["extra_locales"]:
        _write(os.path.join(air, "etc/systemd/system/tuxdex-locale-gen.service"),
               "[Unit]\nDescription=Generate locales (Tuxdex ISO-Builder)\nBefore=getty.target display-manager.service\n"
               "After=local-fs.target\n\n[Service]\nType=oneshot\nExecStart=/usr/bin/locale-gen\n\n"
               "[Install]\nWantedBy=multi-user.target\n")
        _link(os.path.join(air, "etc/systemd/system/multi-user.target.wants/tuxdex-locale-gen.service"),
              "/etc/systemd/system/tuxdex-locale-gen.service")
    notes.append(f"Sprache {cfg['locale']}, Tastatur {cfg['keymap']}, Zeitzone {cfg['timezone']}")

    # --- Benutzer und Passwörter (nur Hashes)
    shadow_p = os.path.join(air, "etc/shadow")
    passwd_p = os.path.join(air, "etc/passwd")
    group_p = os.path.join(air, "etc/group")
    gshadow_p = os.path.join(air, "etc/gshadow")

    def read(p, default=""):
        try:
            with open(p, encoding="utf-8") as f:
                return f.read()
        except OSError:
            return default

    passwd = read(passwd_p, "root:x:0:0:root:/root:/usr/bin/zsh\n")
    shadow = read(shadow_p, "root::14871::::::\n")
    group = read(group_p, "root:x:0:root\nwheel:x:998:\n")
    gshadow = read(gshadow_p, "root:!*::root\nwheel:!*::\n")
    shell_path = SHELLS[cfg["shell"]][1]

    if cfg["root_password"]:
        rh = hasher(cfg["root_password"])
        shadow = re.sub(r"^root:[^:]*:[^:]*:", lambda m: f"root:{rh}:{days}:", shadow, count=1, flags=re.M)
        notes.append("Root-Passwort gesetzt")
    if cfg["username"]:
        u = cfg["username"]
        uh = hasher(cfg["password"]) if cfg["password"] else ""
        passwd = passwd.rstrip("\n") + f"\n{u}:x:1000:1000:{u}:/home/{u}:{shell_path}\n"
        shadow = shadow.rstrip("\n") + f"\n{u}:{uh or '!'}:{days}:0:99999:7:::\n"
        group = group.rstrip("\n") + f"\n{u}:x:1000:\n"
        gshadow = gshadow.rstrip("\n") + f"\n{u}:!::\n"
        groups = ["wheel"] if cfg["sudo"] else []
        groups += ["audio", "video", "storage", "optical"] + cfg["user_groups"].split()
        for g in groups:
            group, found = _add_group_member(group, g, u)
            if not found and g == "wheel":
                group = group.rstrip("\n") + f"\nwheel:x:998:{u}\n"
            elif not found and g in cfg["user_groups"].split():
                group = group.rstrip("\n") + f"\n{g}:x:{960 + len(group.splitlines())}:{u}\n"
            gshadow, found = _add_group_member(gshadow, g, u)
            if not found and g == "wheel":
                gshadow = gshadow.rstrip("\n") + f"\nwheel:!::{u}\n"
        home = os.path.join(air, "home", u)
        os.makedirs(home, exist_ok=True)
        perms[f"/home/{u}"] = "1000:1000:750"
        notes.append(f"Benutzer {u}")
    _write(passwd_p, passwd)
    _write(shadow_p, shadow, 0o600)
    _write(group_p, group)
    _write(gshadow_p, gshadow, 0o600)
    perms["/etc/shadow"] = "0:0:400"
    perms["/etc/gshadow"] = "0:0:400"

    if cfg["sudo"]:
        rule = "%wheel ALL=(ALL:ALL) NOPASSWD: ALL" if cfg["sudo_nopasswd"] else "%wheel ALL=(ALL:ALL) ALL"
        _write(os.path.join(air, "etc/sudoers.d/10-wheel"), rule + "\n", 0o440)
        perms["/etc/sudoers.d"] = "0:0:750"
        perms["/etc/sudoers.d/10-wheel"] = "0:0:440"

    # --- Auto-Anmeldung
    if cfg["autologin"] and cfg["username"]:
        d = os.path.join(air, "etc/systemd/system/getty@tty1.service.d")
        _write(os.path.join(d, "autologin.conf"),
               "[Service]\nExecStart=\nExecStart=-/sbin/agetty -o '-p -f -- \\\\u' --noclear --autologin "
               f"{cfg['username']} - $TERM\n")
        sess = DESKTOPS[cfg["desktop"]][3]
        if DESKTOPS[cfg["desktop"]][2] == "sddm.service" and sess:
            _write(os.path.join(air, "etc/sddm.conf.d/autologin.conf"),
                   f"[Autologin]\nUser={cfg['username']}\nSession={sess}\n")
        notes.append("Auto-Anmeldung")

    # --- Dienste
    wants = os.path.join(air, "etc/systemd/system/multi-user.target.wants")
    dm = DESKTOPS[cfg["desktop"]][2]
    if dm:
        _link(os.path.join(air, "etc/systemd/system/display-manager.service"), f"/usr/lib/systemd/system/{dm}")
    if cfg["wifi"] or cfg["desktop"] != "none":
        _link(os.path.join(wants, "NetworkManager.service"), "/usr/lib/systemd/system/NetworkManager.service")
        _link(os.path.join(air, "etc/systemd/system/dbus-org.freedesktop.nm-dispatcher.service"),
              "/usr/lib/systemd/system/NetworkManager-dispatcher.service")
    if cfg["ssh"]:
        _link(os.path.join(wants, "sshd.service"), "/usr/lib/systemd/system/sshd.service")
        if cfg["ssh_key"]:
            for who, home, uid in (("root", "root", "0:0"),) + (((cfg["username"], f"home/{cfg['username']}", "1000:1000"),)
                                                              if cfg["username"] else ()):
                ssh_dir = os.path.join(air, home, ".ssh")
                _write(os.path.join(ssh_dir, "authorized_keys"), cfg["ssh_key"] + "\n", 0o600)
                os.chmod(ssh_dir, 0o700)
                perms[f"/{home}/.ssh"] = f"{uid}:700"
                perms[f"/{home}/.ssh/authorized_keys"] = f"{uid}:600"
        if cfg["root_password"] or cfg["ssh_key"]:
            _write(os.path.join(air, "etc/ssh/sshd_config.d/10-tuxdex.conf"),
                   "PermitRootLogin " + ("yes" if cfg["root_password"] else "prohibit-password") + "\n")
        notes.append("SSH aktiv")

    # --- WLAN (zwei Wege, damit es mit iwd und NetworkManager klappt)
    for w in cfg["wifi"]:
        _write(os.path.join(air, "var/lib/iwd", wifi_name(w["ssid"]) + (".psk" if w["psk"] else ".open")),
               _iwd_file(w), 0o600)
        nm = f"/etc/NetworkManager/system-connections/{re.sub(r'[^A-Za-z0-9_-]', '_', w['ssid'])}.nmconnection"
        _write(os.path.join(air, nm.lstrip("/")), _nm_connection(w, _uuid_for(w["ssid"])), 0o600)
        perms[nm] = "0:0:600"
        perms["/var/lib/iwd/" + wifi_name(w["ssid"]) + (".psk" if w["psk"] else ".open")] = "0:0:600"
    if cfg["wifi"]:
        perms["/var/lib/iwd"] = "0:0:700"
        perms["/etc/NetworkManager/system-connections"] = "0:0:700"
        notes.append(f"{len(cfg['wifi'])} WLAN-Netz(e) vorgespeichert")

    # --- Expertenoptionen
    if cfg["multilib"]:
        pc = os.path.join(dest, "pacman.conf")
        if os.path.isfile(pc):
            with open(pc, encoding="utf-8") as f:
                txt = f.read()
            txt = re.sub(r"^#\s*\[multilib\]\s*\n#\s*Include", "[multilib]\nInclude", txt, flags=re.M)
            if "[multilib]" not in txt:
                txt += "\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n"
            _write(pc, txt)
            notes.append("multilib aktiv")
    if cfg["kernel_args"]:
        n = _add_kernel_args(dest, cfg["kernel_args"])
        notes.append(f"Kernel-Parameter in {n} Bootdatei(en)")
    for unit in cfg["enable_services"].split():
        _link(os.path.join(wants, unit), f"/usr/lib/systemd/system/{unit}")
    if cfg["motd"].strip():
        _write(os.path.join(air, "etc/motd"), cfg["motd"].rstrip("\n") + "\n")
    if cfg["application"]:
        pdef = _set_var(pdef, "iso_application", cfg["application"])
    if cfg["overlay_dir"]:
        copy_overlay(cfg["overlay_dir"], air)
        notes.append("eigene Dateien übernommen")
    if cfg["firstboot_script"].strip():
        _write(os.path.join(air, "usr/local/bin/tuxdex-firstboot.sh"),
               "#!/usr/bin/env bash\n" + re.sub(r"^#!.*\n", "", cfg["firstboot_script"].replace("\r\n", "\n")).rstrip("\n")
               + "\n", 0o755)
        perms["/usr/local/bin/tuxdex-firstboot.sh"] = "0:0:755"
        _write(os.path.join(air, "etc/systemd/system/tuxdex-firstboot.service"),
               "[Unit]\nDescription=Eigenes Startskript (Tuxdex ISO-Builder)\nAfter=network-online.target\n"
               "Wants=network-online.target\n\n[Service]\nType=oneshot\nExecStart=/usr/local/bin/tuxdex-firstboot.sh\n\n"
               "[Install]\nWantedBy=multi-user.target\n")
        _link(os.path.join(wants, "tuxdex-firstboot.service"), "/etc/systemd/system/tuxdex-firstboot.service")
        notes.append("eigenes Startskript")

    # --- Dateirechte anhängen (bash-Syntax: assoziatives Array erweitern)
    pdef = pdef.rstrip("\n") + "\n\n# Tuxdex ISO-Builder\n"
    for path, mode in sorted(perms.items()):
        pdef += f'file_permissions+=(["{path}"]="{mode}")\n'
    _write(pdef_path, pdef)
    return notes


def build_commands(profile, work, out):
    return ["mkarchiso", "-v", "-w", work, "-o", out, profile]
