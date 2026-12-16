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
