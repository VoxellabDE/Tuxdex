# Maintainer: PyloGER (Voxellab) <contact@voxellab.de>
pkgname=tuxdex
pkgver=1.11.0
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
        tuxdex-fans.service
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
sha256sums=('aaed31e727025d381dab2814a25b11d59e9e45c308d8ebbb9e42ae7a789da601'
            'd6a3330f63a3b59cb80d982adc205dff5af88540b784a889f82ace3c1555d68e'
            'b31eb0aae1dca06b33924d2f3be5d465b3ceccd5e86d0249770c681915641a08'
            'd3600ce960ed7e68e49cdfbdcb15bfd9b9b1511286fe65d41d86ca219d815c4d'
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
    install -Dm644 tuxdex-fans.service "$pkgdir/usr/lib/systemd/system/tuxdex-fans.service"
    install -Dm755 tuxdex "$pkgdir/usr/bin/tuxdex"
    install -Dm644 tuxdex.desktop "$pkgdir/usr/share/applications/tuxdex.desktop"
    install -Dm644 tuxdex.svg "$pkgdir/usr/share/icons/hicolor/scalable/apps/tuxdex.svg"
    for s in 16 32 48 64 128 256 512; do
        install -Dm644 "tuxdex-$s.png" "$pkgdir/usr/share/icons/hicolor/${s}x${s}/apps/tuxdex.png"
    done
    install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
