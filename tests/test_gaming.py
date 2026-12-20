import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("tuxdex_gaming", os.path.join(ROOT, "tuxdex_gaming.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


def test_gpu_vendors_and_vulkan_packages():
    out = ("00:02.0 VGA compatible controller: Advanced Micro Devices, Inc. [AMD/ATI] Cezanne\n"
           "01:00.0 3D controller: NVIDIA Corporation GA107M [GeForce RTX 3050]\n"
           "00:14.3 Network controller: Intel Corporation Wi-Fi 6\n")
    v = g.parse_gpu_vendors(out)
    assert v == {"amd", "nvidia"}                              # Intel-WLAN zählt nicht
    assert g.vulkan_packages(v) == ["vulkan-radeon", "lib32-vulkan-radeon", "nvidia-utils", "lib32-nvidia-utils"]


def test_launch_options_are_clean():
    assert g.launch_options({}) == "%command%"
    s = g.launch_options({"gamemode": True, "mangohud": True, "nvidia_offload": True, "env": ["FOO=bar", "evil; rm", "x=1"]})
    assert s == ("__NV_PRIME_RENDER_OFFLOAD=1 __VK_LAYER_NV_optimus=NVIDIA_only __GLX_VENDOR_LIBRARY_NAME=nvidia FOO=bar "
                 "gamemoderun mangohud %command%")
    assert g.launch_options({"no_intro": True}).endswith("%command% -skipintro")


def test_multilib_detection_and_fix_steps():
    assert g.multilib_enabled("[core]\n[multilib]\nInclude = x\n") and not g.multilib_enabled("#[multilib]\n#Include = x\n")
    steps = g.fix_steps(("pacman", ["steam", "lib32-mangohud", "bad;name"]), multilib=False)
    assert steps[0][0] == "multilib aktivieren" and steps[1][1][-2:] == ["steam", "lib32-mangohud"]   # Unsauberes fliegt raus
    assert len(g.fix_steps(("pacman", ["steam"]), multilib=True)) == 1
    assert g.fix_steps(("sysctl",), True)[0][1][0] == "bash" and g.fix_steps(None, True) == []


def test_check_status_reports_what_is_missing():
    rows = {r["key"]: r for r in g.check_status({"steam", "vulkan-radeon"}, {"amd"}, multilib=False, map_count=65530)}
    assert not rows["vulkan"]["ok"] and rows["vulkan"]["fix"] == ("pacman", ["lib32-vulkan-radeon"])
    assert rows["steam"]["ok"] and not rows["multilib"]["ok"] and rows["multilib"]["fix"] == ("multilib",)
    assert rows["mapcount"]["fix"] == ("sysctl",) and "65.530" in rows["mapcount"]["detail"]
    everything = {"steam", "vulkan-radeon", "lib32-vulkan-radeon", "gamemode", "lib32-gamemode", "mangohud",
                  "lib32-mangohud", "wine", "winetricks", "game-devices-udev"}
    full = {r["key"]: r for r in g.check_status(everything, {"amd"}, True, 2147483642)}
    assert all(r["ok"] for r in full.values())
    fp = {r["key"]: r for r in g.check_status(set(), set(), True, 2147483642, flatpaks={"com.valvesoftware.Steam"})}
    assert fp["steam"]["ok"]


def test_cache_dirs_and_clear(tmp_path):
    steam = tmp_path / ".local/share/Steam"
    (steam / "steamapps/shadercache/123").mkdir(parents=True)
    (steam / "steamapps/shadercache/123/a.bin").write_bytes(b"x" * 100)
    (steam / "logs").mkdir()
    found = g.cache_dirs(str(tmp_path))
    assert {k for k, _t, _p in found} == {"shader", "logs"}
    shader = next(p for k, _t, p in found if k == "shader")
    assert g.dir_size(shader) == 100
    assert g.clear_dir(shader) == 1 and os.path.isdir(shader) and not os.listdir(shader)


def test_protected_paths_are_never_cleared(tmp_path):
    for p in ("/", "/usr", "/home", os.path.expanduser("~"), str(tmp_path)):    # nur prüfen, nichts löschen
        assert g.protected(p)
    steam_logs = tmp_path / "steam" / "logs"
    steam_logs.mkdir(parents=True)
    assert not g.protected(str(steam_logs))
