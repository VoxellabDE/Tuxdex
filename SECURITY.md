# Security / Sicherheit

**English:** Please do **not** report security issues as public issues. Send an email to **contact@voxellab.de** with the version, steps to reproduce and the possible impact. You'll get a reply once the report has been reviewed.

**Deutsch:** Sicherheitslücken bitte **nicht** als öffentliches Issue melden, sondern per Mail an **contact@voxellab.de** – mit Version, Schritten zum Nachstellen und möglichen Folgen. Du bekommst eine Antwort, sobald die Meldung geprüft ist.

Tuxdex is in beta. Actions with root privileges only run after a one-time consent and are always shown in the output box.
Tuxdex ist in der Beta-Phase. Aktionen mit root-Rechten laufen nur nach einmaliger Zustimmung und immer sichtbar im Ausgabefeld.

## Current state / Stand der Absicherung

- **Packages:** not signed yet (`SigLevel = Optional TrustAll`). Signature verification in the installer, the pacman repository and the updater is built in and becomes active once the key is published – see [docs/SIGNING.md](docs/SIGNING.md) (German).
- **Beta channel:** built directly from the `beta` branch and not signed.
- **Custom update repository:** entering another GitHub repository in the settings means building and installing its code as root. Tuxdex asks explicitly before each such update.
- **Checks:** every push runs through linter, tests and package build ([CI](https://github.com/VoxellabDE/Tuxdex/actions/workflows/ci.yml)); no release is created without green checks.

*Deutsch: Pakete sind noch unsigniert; die Signaturprüfung ist eingebaut und wird aktiv, sobald der Schlüssel veröffentlicht ist. Der Beta-Kanal wird aus dem Branch `beta` gebaut und ist nicht signiert. Wer ein fremdes Update-Repository einträgt, lässt dessen Code mit root-Rechten installieren – Tuxdex fragt vor jedem solchen Update ausdrücklich nach.*
