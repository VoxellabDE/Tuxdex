# Maintainer: PyloGER (Voxellab) <contact@voxellab.de>
pkgname=tuxdex
pkgver=1.18.0
epoch=1
pkgrel=1
pkgdesc="Graphical system management for Arch Linux: updates, software, backup, Flatpak permissions, disks, storage, task manager, antivirus, security & Mullvad VPN"
arch=('any')
url="https://github.com/VoxellabDE/Tuxdex"
license=('GPL-3.0-or-later')
depends=('python' 'pyside6' 'qt6-svg' 'sudo' 'util-linux' 'iproute2' 'pciutils' 'hwdata' 'pacman-contrib' 'ttf-ibm-plex' 'rsync')
optdepends=(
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
        tuxdex-updates-bell.svg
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
sha256sums=('45f6ae34035ce35ae6b80e847444f3b7921ad43317ca24c7fea5aebec0f8d892'
            'b5333167cfb7eab2b163744ce287a9cafc126adbb5186da6b838fdf26dba2f84'
            'b31eb0aae1dca06b33924d2f3be5d465b3ceccd5e86d0249770c681915641a08'
            '2ab317ad8951f834986f7382e9cd13ec88905f79e9fa3c282cf7b94065c4500f'
            '465f1b57ea1d1c923331f86dbbc3613b7ab4901a15007c6c422c48bbe79804e7'
            'd3600ce960ed7e68e49cdfbdcb15bfd9b9b1511286fe65d41d86ca219d815c4d'
            '0901281961daa8ac0b8a6f6b8def5a7cf93fcc582a1056866e63101e6c2e73a4'
            '0e3b9b9fd84f69d4e512a27d2eb74b435c41d88c8ccd3871a52e52659c1ddecc'
            'f78cb7f6fe39506f562f866a0c506545196aa292380841b00ba067588b288a7a'
            '3c5369f59e8f88c2cbcb21d18b1e2ee10c8f37adb5ae56670c067c0c83ce742b'
            '973ebaad20cd79c7acd986e6b928898a49d65969d72ab817c1cf29265d55149a'
            '2e036be5c8fb5698b6f3bf994f9a37372aec6ea50b8f9be842a248bfca587641'
            '233cc2a9ccb74514c8b62c81fec6396222a0f24a6b0e5abd8059ed18ba7b7df7'
            'd486907d6970fcc719f351e136d22c0b88e165f279701d2c2a65e31480d85ba6'
            'a7bd903c4a24dcb3069e76aaf621fe8fde7bc469488d06e9019343c713c6e636'
            'ee66fd0703fa0a3588381f1da7d0c2745abd2dcfbab7c44755cde1e348a74a5e'
            'bb9c5720e989cba98aa423450964900c4783d57f176a489adf354bc6f6555877'
            '18b51fcc057a1ede64b3dd698155f8bd1c002ee8fad2b40649b0526cff3866f4'
            'df6b74dcb35bc16336ddddbe0bcc101744dfd2e7da76fb0a6523122235462088'
            'd41503d62e8b451911f25ad7142471be5aa1961bb2cafb677b61df8f8b6fb508'
            'df0930e39b7c5b704e8bd800902111f402ab46c35ec0921d38409e7d658fb6d1'
            '2d73bbb657d63ebf49460871a9ca5cbd4b4b11b7b80f9754177d04004ba0450d'
            '55e4615da50da20db027d6de9999d7b7636c6d05036000d2c8772a559385f4ed'
            'a3c177424bd4867e7b207e8d94d8da74d539aad10bee5e0a49be6ac4746e7d7e'
            '57602033c8ab01f194c204e3ce36751430232132e50f080c27f8a0ebe594ea11'
            '6cb8ea00431bde89bd8140411fd2d747d758c271aabef83e5715736c5e921b91'
            'f645e3b3e79cf7194e433128b42b10a50609900403399b44f577d2b5e7e32c37'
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
    install -Dm644 tuxdex-updates-bell.svg "$_u/contents/ui/bell.svg"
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
