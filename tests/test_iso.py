import importlib.util
import os
import stat

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("tuxdex_iso", os.path.join(ROOT, "tuxdex_iso.py"))
iso = importlib.util.module_from_spec(spec)
spec.loader.exec_module(iso)


@pytest.fixture
def base(tmp_path):
    b = tmp_path / "releng"
    (b / "airootfs/etc").mkdir(parents=True)
    (b / "profiledef.sh").write_text(
        '#!/usr/bin/env bash\niso_name="archlinux"\niso_label="ARCH_$(date +%Y%m)"\n'
        "bootmodes=('bios.syslinux' 'uefi-x64.systemd-boot.esp')\n"
        "airootfs_image_tool_options=('-comp' 'xz')\n"
        'file_permissions=(\n  ["/etc/shadow"]="0:0:400"\n)\n')
    (b / "packages.x86_64").write_text("base\nlinux\nlinux-firmware\n# c\n")
    (b / "airootfs/etc/passwd").write_text("root:x:0:0:root:/root:/usr/bin/zsh\n")
    (b / "airootfs/etc/shadow").write_text("root::14871::::::\n")
    (b / "airootfs/etc/group").write_text("root:x:0:root\nwheel:x:998:\n")
    (b / "airootfs/etc/gshadow").write_text("root:!*::root\nwheel:!*::\n")
    return str(b)


def fake_hash(pw):
    return "$6$salt$HASH" + str(len(pw))


def cfg(**kw):
    c = iso.default_config()
    c.update(kw)
    return c


def test_normalize_errors():
    _, e = iso.normalize(cfg(hostname="bad host", username="root", iso_name="a b"))
    assert len(e) == 3
    c, e = iso.normalize(cfg(wifi=[{"ssid": "x", "psk": "short"}, {"ssid": "", "psk": "12345678"}]))
    assert c["wifi"] == [] and e


def test_clean_packages():
    assert iso.clean_packages("vim, git  vim ; --noconfirm $(x) nano") == ["vim", "git", "nano"]


def test_profile_users_and_secrets(base, tmp_path):
    c = cfg(username="max", password="geheim123!", root_password="rootpw", hostname="box", desktop="plasma",
            locale="de_DE.UTF-8", keymap="de-latin1", timezone="Europe/Berlin", autologin=True, ssh=True,
            ssh_key="ssh-ed25519 AAAAC3Nza max@x",
            wifi=[{"ssid": "Home WLAN", "psk": "supersecret1", "hidden": False}, {"ssid": "Café", "psk": "", "hidden": True}])
    dest = str(tmp_path / "p")
    iso.build_profile(c, dest, base=base, hasher=fake_hash, now=86400 * 20000)
    air = dest + "/airootfs"
    shadow = open(air + "/etc/shadow").read()
    assert "root:$6$salt$HASH6:20000:" in shadow and "max:$6$salt$HASH10:20000" in shadow
    assert "geheim123" not in shadow
    assert "max:x:1000:1000" in open(air + "/etc/passwd").read()
    assert "wheel:x:998:max" in open(air + "/etc/group").read()
    assert open(air + "/etc/hostname").read() == "box\n"
    assert os.readlink(air + "/etc/localtime").endswith("Europe/Berlin")
    assert "KEYMAP=de-latin1" in open(air + "/etc/vconsole.conf").read()
    assert os.path.islink(air + "/etc/systemd/system/display-manager.service")
    assert "Passphrase=supersecret1" in open(air + "/var/lib/iwd/Home WLAN.psk").read()
    assert os.path.exists(air + "/var/lib/iwd/=" + "Café".encode().hex() + ".open")
    nm = open(air + "/etc/NetworkManager/system-connections/Home_WLAN.nmconnection").read()
    assert "psk=supersecret1" in nm
    assert stat.S_IMODE(os.stat(air + "/var/lib/iwd/Home WLAN.psk").st_mode) == 0o600
    assert stat.S_IMODE(os.stat(dest).st_mode) == 0o700
    assert "authorized_keys" in " ".join(os.listdir(air + "/root/.ssh"))
    pd = open(dest + "/profiledef.sh").read()
    assert 'iso_name="arch-custom"' in pd and "'zstd'" in pd
    assert '["/etc/NetworkManager/system-connections/Home_WLAN.nmconnection"]="0:0:600"' in pd
    assert '["/home/max"]="1000:1000:750"' in pd
    assert "--autologin max" in open(air + "/etc/systemd/system/getty@tty1.service.d/autologin.conf").read()
    assert "User=max" in open(air + "/etc/sddm.conf.d/autologin.conf").read()
    pk = open(dest + "/packages.x86_64").read().split()
    assert "plasma-desktop" in pk and "networkmanager" in pk and pk.count("linux-firmware") == 1


def test_profiledef_is_valid_bash(base, tmp_path):
    import shutil
    import subprocess
    if not shutil.which("bash"):
        pytest.skip("bash fehlt")
    dest = str(tmp_path / "p")
    iso.build_profile(cfg(username="u", password="x" * 9, uefi_only=True), dest, base=base, hasher=fake_hash)
    r = subprocess.run(["bash", "-c", 'declare -A file_permissions; source "$1"; echo "${bootmodes[@]}"; echo "${file_permissions[/home/u]}"', "_",
                        dest + "/profiledef.sh"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "bios" not in r.stdout and "1000:1000:750" in r.stdout


def test_kernel_replaces_default(base, tmp_path):
    dest = str(tmp_path / "p")
    iso.build_profile(cfg(kernel="linux-lts"), dest, base=base, hasher=fake_hash)
    pk = open(dest + "/packages.x86_64").read().split()
    assert "linux-lts" in pk and "linux" not in pk


def test_invalid_config_raises(base, tmp_path):
    with pytest.raises(ValueError):
        iso.build_profile(cfg(hostname="a b"), str(tmp_path / "p"), base=base, hasher=fake_hash)


def test_hints():
    h = iso.hints(iso.normalize(cfg(wifi=[{"ssid": "a", "psk": "12345678"}], username="u", password="abc"))[0])
    txt = " ".join(t for _l, t in h)
    assert "Klartext" in txt and "schwach" in txt
    assert iso.password_strength("") == 0 and iso.password_strength("Abcdef1234!x") == 3


def test_hash_password_uses_stdin():
    calls = []

    class R:
        returncode, stdout = 0, "$6$x$y\n"

    def run(cmd, **kw):
        calls.append((cmd, kw))
        return R()

    import shutil
    if not (shutil.which("openssl") or shutil.which("mkpasswd")):
        pytest.skip("kein Hash-Werkzeug")
    assert iso.hash_password("pw", run=run) == "$6$x$y"
    assert "pw" not in " ".join(calls[0][0]) and calls[0][1]["input"] == "pw\n"
    assert iso.hash_password("") == ""


@pytest.fixture
def base2(base, tmp_path):
    import pathlib
    b = pathlib.Path(base)
    (b / "syslinux").mkdir()
    (b / "syslinux/archiso_sys-linux.cfg").write_text("LABEL arch\n    LINUX /x\n    APPEND archisobasedir=%INSTALL_DIR% quiet\n")
    (b / "efiboot/loader/entries").mkdir(parents=True)
    (b / "efiboot/loader/entries/01.conf").write_text("title Arch\nlinux /vmlinuz\noptions archisobasedir=%INSTALL_DIR%\n")
    (b / "pacman.conf").write_text("[options]\n\n#[multilib]\n#Include = /etc/pacman.d/mirrorlist\n")
    return base


def test_expert_options(base2, tmp_path):
    ov = tmp_path / "ov"
    (ov / "etc").mkdir(parents=True)
    (ov / "etc/hello").write_text("hi")
    (ov / "opt").mkdir()
    os.symlink("/etc/hello", ov / "opt/link")
    c = cfg(packages=["vlc", "evil;rm", "git"], remove_packages="linux-firmware", kernel_args="nomodeset quiet",
            enable_services="sshd.service cups.socket", motd="Willkommen", multilib=True, overlay_dir=str(ov),
            firstboot_script="#!/bin/sh\necho hallo > /tmp/x", extra_locales=["fr_FR.UTF-8"], user_groups="docker, kvm",
            username="max", password="x" * 9, application="Mein Stick")
    n, e = iso.normalize(c)
    assert not e and n["packages"] == ["vlc", "git"]          # Unsauberes fliegt raus
    dest = str(tmp_path / "p")
    iso.build_profile(c, dest, base=base2, hasher=fake_hash)
    air = dest + "/airootfs"
    pk = open(dest + "/packages.x86_64").read().split()
    assert "vlc" in pk and "git" in pk and "linux-firmware" not in pk
    assert "nomodeset" in open(dest + "/syslinux/archiso_sys-linux.cfg").read()
    assert open(dest + "/efiboot/loader/entries/01.conf").read().rstrip().endswith("nomodeset quiet")
    assert os.path.islink(air + "/etc/systemd/system/multi-user.target.wants/cups.socket")
    assert open(air + "/etc/motd").read() == "Willkommen\n"
    assert "\n[multilib]\nInclude" in open(dest + "/pacman.conf").read()
    assert open(air + "/etc/hello").read() == "hi" and os.readlink(air + "/opt/link") == "/etc/hello"
    sh = open(air + "/usr/local/bin/tuxdex-firstboot.sh").read()
    assert sh.startswith("#!/usr/bin/env bash\n") and "echo hallo" in sh and stat.S_IMODE(os.stat(air + "/usr/local/bin/tuxdex-firstboot.sh").st_mode) == 0o755
    assert "fr_FR.UTF-8 UTF-8" in open(air + "/etc/locale.gen").read()
    assert "docker:x:" in open(air + "/etc/group").read() and "max" in [l for l in open(air + "/etc/group") if l.startswith("kvm")][0]
    assert 'iso_application="Mein Stick"' in open(dest + "/profiledef.sh").read()


def test_expert_validation():
    _, e = iso.normalize(cfg(kernel_args="quiet $(evil)", enable_services="foo.exe", overlay_dir="/gibt/es/nicht"))
    assert len(e) == 3


def test_parse_pacman_search_and_icons(tmp_path):
    out = ("extra/vlc 3.0.21-1 [installed]\n    Multi-platform MPEG, VCD/DVD, and DivX player\n"
           "extra/vlc-plugin-ffmpeg 3.0-1 (vlc-plugins)\n    FFmpeg plugin\n    zweite Zeile\n")
    r = iso.parse_pacman_search(out)
    assert [x["name"] for x in r] == ["vlc", "vlc-plugin-ffmpeg"] and r[0]["installed"] and "DivX" in r[0]["desc"]
    assert r[1]["desc"] == "FFmpeg plugin zweite Zeile"
    d = tmp_path / "icons/archlinux-arch-extra/64x64"
    d.mkdir(parents=True)
    (d / "vlc_vlc.png").write_bytes(b"x")
    assert iso.package_icon_path("vlc", (str(tmp_path / "icons"),)).endswith("vlc_vlc.png")
    assert iso.package_icon_path("nope", (str(tmp_path / "icons"),)) is None
    assert iso.package_icon_path("../x", (str(tmp_path / "icons"),)) is None
