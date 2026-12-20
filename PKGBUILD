# Maintainer: PyloGER (Voxellab) <contact@voxellab.de>
pkgname=tuxdex
pkgver=1.33.1
epoch=1
pkgrel=1
pkgdesc="Graphical system management for Arch Linux: updates, software, backup, Flatpak permissions, disks, storage, task manager, antivirus, security & Mullvad VPN"
arch=('any')
url="https://github.com/VoxellabDE/Tuxdex"
license=('GPL-3.0-or-later')
depends=('python' 'pyside6' 'qt6-svg' 'sudo' 'util-linux' 'iproute2' 'pciutils' 'hwdata' 'pacman-contrib' 'ttf-ibm-plex' 'rsync' 'python-pyte')
optdepends=(
    'archlinux-appstream-data: program logos in the ISO builder search'
    'archiso: build custom Arch Linux ISOs (ISO builder module)'
    'paru: update and install AUR packages'
    'yay: update and install AUR packages (alternative to paru)'
    'flatpak: manage Flatpak apps'
    'udisks2: mount and safely remove USB sticks without a password'
    'dosfstools: format FAT32'
    'exfatprogs: format exFAT'
    'ntfs-3g: format and rename NTFS'
    'btrfs-progs: format btrfs'
    'xfsprogs: format xfs'
    'clamav: virus scanner'
    'ufw: Firewall'
    'mullvad-vpn-daemon: Mullvad VPN'
    'sbctl: set up Secure Boot'
    'arch-audit: check packages for known vulnerabilities'
    'zstd: compress backup archives with zstd'
    'gnupg: encrypt backup archives with a password'
    'pigz: faster gzip backups'
)
# früherer Projektname – wird beim Installieren automatisch ersetzt
conflicts=('arch-manager')
replaces=('arch-manager')
source=(
        tuxdex.py
        tuxdex_i18n.py
        tuxdex_fans.py
        tuxdex_iso.py
        tuxdex_gaming.py
        tuxdex_tuning.py
        tuxdex-tuning.service
        tuxdex_autoupdate.py
        tuxdex_metrics.py
        tuxdex-fans.service
        tuxdex-autoupdate.service
        tuxdex-autoupdate.timer
        tuxdex-autoupdate-user.service
        tuxdex-autoupdate-user.timer
        tuxdex-widget-metadata.json
        tuxdex-widget-main.xml
        tuxdex-widget-config.qml
        tuxdex-widget-configGeneral.qml
        tuxdex-widget-main.qml
        tuxdex-updates-metadata.json
        tuxdex-updates-main.xml
        tuxdex-updates-config.qml
        tuxdex-updates-configGeneral.qml
        tuxdex-updates-main.qml
        tuxdex-ping-metadata.json
        tuxdex-ping-main.xml
        tuxdex-ping-config.qml
        tuxdex-ping-configGeneral.qml
        tuxdex-ping-main.qml
        tuxdex-fps-metadata.json
        tuxdex-fps-main.xml
        tuxdex-fps-config.qml
        tuxdex-fps-configGeneral.qml
        tuxdex-fps-main.qml
        tuxdex
        tuxdex.desktop
        tuxdex.svg
        tuxdex-16.png
        tuxdex-32.png
        tuxdex-48.png
        tuxdex-64.png
        tuxdex-128.png
        tuxdex-256.png
        tuxdex-512.png
        LICENSE)
sha256sums=('83ccbc5141902f6c94e4689a25d32beecb2f6ea8d022b13f2d5c088a33f26759'
            'da69c21aed67f680e3212460759aae85c46e469300b3df486d25602f3cf1331b'
            'b31eb0aae1dca06b33924d2f3be5d465b3ceccd5e86d0249770c681915641a08'
            'fb0fa5cf2efcf2dc98ed375e3ab99ed60dd4f7fb709b47d4189b1e5b4eeef4a3'
            '4de89439ec5aee476e19912ff35722c81a24ab62a3838d5702b060105c44a50a'
            'df2f7bfeabaf1cf6de39bd680694c344a5ad6219f624455e433de629cc2c685e'
            'c44c9f91e5138e7bdf85f25635065e680078e5f9769038f74b989e129f3a3a6c'
            '2ab317ad8951f834986f7382e9cd13ec88905f79e9fa3c282cf7b94065c4500f'
            '04b76830371e1cbd3c0d14eeb773ec6de356123ee78ec00f38b8bba8e1d5f0ea'
            'd3600ce960ed7e68e49cdfbdcb15bfd9b9b1511286fe65d41d86ca219d815c4d'
            '0901281961daa8ac0b8a6f6b8def5a7cf93fcc582a1056866e63101e6c2e73a4'
            '0e3b9b9fd84f69d4e512a27d2eb74b435c41d88c8ccd3871a52e52659c1ddecc'
            'f78cb7f6fe39506f562f866a0c506545196aa292380841b00ba067588b288a7a'
            '3c5369f59e8f88c2cbcb21d18b1e2ee10c8f37adb5ae56670c067c0c83ce742b'
            '74cf8226a3f141701caec9c486cd602cd12cf096131162cf04cc17904fb6e821'
            '19bc1276f915a73756bfd428034e4030f42a505631bbd24984051b74c23df383'
            '233cc2a9ccb74514c8b62c81fec6396222a0f24a6b0e5abd8059ed18ba7b7df7'
            '87b2b3c656b2af189e2e1057f7d2fcb047d42deef6b92cd6367d201ecaba79cc'
            '4af75392bb89ce24dffd808c4ef436a97ec73e46f6740eb31672e1afee575f5b'
            'abcdba0aeb81f64c570f00290cc10a7f599f5c4e30b190b6d95f4ca1e419efb9'
            'bf5961e84607de17d6a8d2ddeb4bc42483a55876877964f52e61afcaef5eec39'
            '0a667d53448a2fa39d2d97c0b34c68bb833f3b11ae66bb009f9b579ca2e27c87'
            'd67b7e784cb01bedbbd46becbf334b06c4c6840867c0b67c946aa6fdf277340b'
            '691889af1e81bb3d885de28962fe6f8f54df6d5f470d0250de34ab526f2dbecb'
            'b0ec9d8fe459a758c86a46692c2c3aad1211542807ffd8ad2eb0d466140d1479'
            '55e4615da50da20db027d6de9999d7b7636c6d05036000d2c8772a559385f4ed'
            'a3c177424bd4867e7b207e8d94d8da74d539aad10bee5e0a49be6ac4746e7d7e'
            '57602033c8ab01f194c204e3ce36751430232132e50f080c27f8a0ebe594ea11'
            '6cb8ea00431bde89bd8140411fd2d747d758c271aabef83e5715736c5e921b91'
            '25b9f9c41bb60ade9f93711f8cfd7e852bd1f3a2bed26db0bc040f3ef3865cfa'
            '80117f84df08de4cfefe9d46ba4f1189c467bf031b6efcc4284969530238906c'
            'a67852adffe5d12ccd2c9eda437962319560b18e12a3f8352b718ec77d6dcc42'
            'ca852a81ba24273fc41c8229b37e46d1e4cd247ee53488538f73d3f54372ec5c'
            '931645180b683aa87746377aff7a7577283f7fd57f27bb41725865a0d170c123'
            '27c40e4efe990d8cc8e5e3484caab4dfb6c4577e04c9dc1ae903344440f19519'
            'e973c94cf05241e022d98334dce6b69ee2bb01b181b62dffb3fb149d55851eeb'
            '8f26609520915020bbd6da6d90bf3cbf59b8d8eb223072ad53cee0e0d2bdb010'
            'c8b407b7e7a1d1bbfca5e8dc0100e2e56fe53a8ec126fbfa1d91c69b589a4a6b'
            '642904d06d46938c0dbebe6e5d60ec303cd0cf3f3cc5d7d07f73da1b715b8eb8'
            '995e46e56bea4a17be8e90825329a8e707260034166c2d496bc4f79e1808362b'
            '5c90315e0c77778e0222b2afcbce3807eed8841c90274085955f9e8b157f2863'
            'b9c22246ea2913006a81bd665a186cfb79c9f57c31dae090a693b9cd2052ab9f'
            'ab1a61c6f5ab235478564c3e0860f817ef4d89a6298dfcb491356adc54342a1d'
            'f97e0af03c351e904d75bccd38dafa82df884c9bbc37e571540b0687eacbc8ac'
            '3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986')

package() {
    install -Dm755 tuxdex.py "$pkgdir/usr/lib/$pkgname/tuxdex.py"
    install -Dm644 tuxdex_i18n.py "$pkgdir/usr/lib/$pkgname/tuxdex_i18n.py"
    install -Dm644 tuxdex_fans.py "$pkgdir/usr/lib/$pkgname/tuxdex_fans.py"
    install -Dm644 tuxdex_iso.py "$pkgdir/usr/lib/$pkgname/tuxdex_iso.py"
    install -Dm644 tuxdex_gaming.py "$pkgdir/usr/lib/$pkgname/tuxdex_gaming.py"
    install -Dm644 tuxdex_tuning.py "$pkgdir/usr/lib/$pkgname/tuxdex_tuning.py"
    install -Dm644 tuxdex-tuning.service "$pkgdir/usr/lib/systemd/system/tuxdex-tuning.service"
    install -Dm644 tuxdex_autoupdate.py "$pkgdir/usr/lib/$pkgname/tuxdex_autoupdate.py"
    install -Dm644 tuxdex_metrics.py "$pkgdir/usr/lib/$pkgname/tuxdex_metrics.py"
    _w="$pkgdir/usr/share/plasma/plasmoids/de.voxellab.tuxdex.monitor"
    install -Dm644 tuxdex-widget-metadata.json "$_w/metadata.json"
    install -Dm644 tuxdex-widget-main.xml "$_w/contents/config/main.xml"
    install -Dm644 tuxdex-widget-config.qml "$_w/contents/ui/config.qml"
    install -Dm644 tuxdex-widget-configGeneral.qml "$_w/contents/ui/configGeneral.qml"
    install -Dm644 tuxdex-widget-main.qml "$_w/contents/ui/main.qml"
    _u="$pkgdir/usr/share/plasma/plasmoids/de.voxellab.tuxdex.updates"
    install -Dm644 tuxdex-updates-metadata.json "$_u/metadata.json"
    install -Dm644 tuxdex-updates-main.xml "$_u/contents/config/main.xml"
    install -Dm644 tuxdex-updates-config.qml "$_u/contents/ui/config.qml"
    install -Dm644 tuxdex-updates-configGeneral.qml "$_u/contents/ui/configGeneral.qml"
    install -Dm644 tuxdex-updates-main.qml "$_u/contents/ui/main.qml"
    _p="$pkgdir/usr/share/plasma/plasmoids/de.voxellab.tuxdex.ping"
    install -Dm644 tuxdex-ping-metadata.json "$_p/metadata.json"
    install -Dm644 tuxdex-ping-main.xml "$_p/contents/config/main.xml"
    install -Dm644 tuxdex-ping-config.qml "$_p/contents/ui/config.qml"
    install -Dm644 tuxdex-ping-configGeneral.qml "$_p/contents/ui/configGeneral.qml"
    install -Dm644 tuxdex-ping-main.qml "$_p/contents/ui/main.qml"
    _f="$pkgdir/usr/share/plasma/plasmoids/de.voxellab.tuxdex.fps"
    install -Dm644 tuxdex-fps-metadata.json "$_f/metadata.json"
    install -Dm644 tuxdex-fps-main.xml "$_f/contents/config/main.xml"
    install -Dm644 tuxdex-fps-config.qml "$_f/contents/ui/config.qml"
    install -Dm644 tuxdex-fps-configGeneral.qml "$_f/contents/ui/configGeneral.qml"
    install -Dm644 tuxdex-fps-main.qml "$_f/contents/ui/main.qml"
    install -Dm644 tuxdex-fans.service "$pkgdir/usr/lib/systemd/system/tuxdex-fans.service"
    install -Dm644 tuxdex-autoupdate.service "$pkgdir/usr/lib/systemd/system/tuxdex-autoupdate.service"
    install -Dm644 tuxdex-autoupdate.timer "$pkgdir/usr/lib/systemd/system/tuxdex-autoupdate.timer"
    install -Dm644 tuxdex-autoupdate-user.service "$pkgdir/usr/lib/systemd/user/tuxdex-autoupdate-user.service"
    install -Dm644 tuxdex-autoupdate-user.timer "$pkgdir/usr/lib/systemd/user/tuxdex-autoupdate-user.timer"
    install -Dm755 tuxdex "$pkgdir/usr/bin/tuxdex"
    install -Dm644 tuxdex.desktop "$pkgdir/usr/share/applications/tuxdex.desktop"
    install -Dm644 tuxdex.svg "$pkgdir/usr/share/icons/hicolor/scalable/apps/tuxdex.svg"
    for s in 16 32 48 64 128 256 512; do
        install -Dm644 "tuxdex-$s.png" "$pkgdir/usr/share/icons/hicolor/${s}x${s}/apps/tuxdex.png"
    done
    install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
