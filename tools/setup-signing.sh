#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Richtet die Paket-Signatur von Tuxdex ein – einmalig, auf dem eigenen Rechner des Projektinhabers.
#
#   tools/setup-signing.sh
#
# Was passiert (Details: docs/SIGNING.md):
#   1. Ein neuer Signaturschlüssel (ed25519, ohne Passwort) wird in einem Wegwerf-Schlüsselbund erzeugt.
#   2. Privater Schlüssel, öffentlicher Schlüssel und Widerrufszertifikat landen in ~/tuxdex-signing/ (nur für dich lesbar).
#   3. Der öffentliche Schlüssel und sein Fingerabdruck werden ins Repository eingetragen (tools/release.py key).
#   4. Der private Schlüssel wird – wenn die GitHub-CLI (gh) angemeldet ist – als Secret PACMAN_GPG_KEY hinterlegt
#      (mit TUXDEX_NO_GH=1 wird das übersprungen und nur erklärt, wie man es von Hand macht).
# Der private Schlüssel verlässt deinen Rechner nur als GitHub-Secret und gehört NIE ins Repository.
set -euo pipefail
cd "$(dirname "$0")/.."

REPO="${TUXDEX_REPO:-VoxellabDE/Tuxdex}"
OUT="${TUXDEX_KEY_DIR:-$HOME/tuxdex-signing}"
NAME="${TUXDEX_KEY_NAME:-Tuxdex Releases <contact@voxellab.de>}"

die() { printf '\033[1;31mFehler:\033[0m %s\n' "$*" >&2; exit 1; }
say() { printf '\033[1;36m==>\033[0m %s\n' "$*"; }

command -v gpg >/dev/null || die "gpg fehlt (Paket gnupg)."
command -v python3 >/dev/null || die "python3 fehlt."
[ -e "$OUT/private.asc" ] && die "$OUT/private.asc gibt es schon – ein vorhandener Schlüssel wird nie überschrieben. Ordner umbenennen, wenn du wirklich einen neuen willst."
grep -q '^KEY_FPR=""' install.sh || die "In install.sh ist schon ein Schlüssel eingetragen (KEY_FPR). Zum Tauschen siehe docs/SIGNING.md, Abschnitt: Schlüssel tauschen."

mkdir -p "$OUT"; chmod 700 "$OUT"
GNUPGHOME="$(mktemp -d)"; export GNUPGHOME
trap 'rm -rf "$GNUPGHOME"' EXIT
chmod 700 "$GNUPGHOME"
GPG=(gpg --batch --no-tty --quiet --pinentry-mode loopback --passphrase '')

say "Schlüssel wird erzeugt"
"${GPG[@]}" --quick-generate-key "$NAME" ed25519 sign 3y
FPR="$("${GPG[@]}" --with-colons --fingerprint | awk -F: '$1=="fpr"{print $10; exit}')"
[ -n "$FPR" ] || die "Fingerabdruck nicht gefunden."

"${GPG[@]}" --armor --export-secret-keys "$FPR" > "$OUT/private.asc"
"${GPG[@]}" --armor --export "$FPR" > "$OUT/public.asc"
# gen-revoke läuft nicht im Batch-Modus; die Antworten (ja / kein Grund / keine Beschreibung / ja) kommen über stdin
printf 'y\n0\n\ny\n' | gpg --no-tty --quiet --pinentry-mode loopback --passphrase '' --command-fd 0 \
    --output "$OUT/revoke.asc" --gen-revoke "$FPR" >/dev/null 2>&1 || \
    say "Widerrufszertifikat konnte nicht erzeugt werden – bitte später von Hand: gpg --gen-revoke $FPR"
chmod 600 "$OUT"/*.asc

say "Öffentlichen Schlüssel ins Repository eintragen"
python3 tools/release.py key "$OUT/public.asc"

if [ -z "${TUXDEX_NO_GH:-}" ] && command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
    say "Secret PACMAN_GPG_KEY in $REPO setzen"
    gh secret set PACMAN_GPG_KEY --repo "$REPO" < "$OUT/private.asc"
    SECRET_DONE=1
else
    SECRET_DONE=0
fi

cat <<MSG

  Fingerabdruck:  $FPR
  Dateien:        $OUT/   (private.asc, public.asc, revoke.asc – sicher aufbewahren, z. B. Passwortmanager)

  Noch zu tun:
MSG
if [ "$SECRET_DONE" -eq 0 ]; then
cat <<MSG
    1. GitHub → $REPO → Settings → Secrets and variables → Actions → New repository secret
       Name:  PACMAN_GPG_KEY
       Wert:  kompletter Inhalt von $OUT/private.asc   (cat $OUT/private.asc)
MSG
fi
cat <<MSG
    $([ "$SECRET_DONE" -eq 0 ] && echo 2 || echo 1). Änderungen prüfen und committen:   git diff --stat && tools/release.py check
    $([ "$SECRET_DONE" -eq 0 ] && echo 3 || echo 2). Auf beta pushen, später als Release nach main (docs/RELEASE.md). Erst DANN sind die Pakete signiert.
       WICHTIG: Das Secret muss VOR dem Release auf main existieren – sonst bricht der Release-Workflow absichtlich ab.
MSG
