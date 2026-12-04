#!/bin/sh
# Verschlüsselt den internen Terminkalender (intern/index.html, nur lokal, nicht im Git)
# nach static/intern/index.html (im Git, wird mit der Seite unter /intern/ ausgeliefert).
# Passwort: aus STATICRYPT_PASSWORD, sonst fragt das Skript danach. Es landet nirgends im Repo.
# Aufruf im Repo-Ordner: sh scripts/intern.sh
set -eu

[ -f intern/index.html ] || { echo "intern/index.html fehlt (liegt nur lokal, siehe docs/intern.md)"; exit 1; }

npx --yes staticrypt@3.5.4 intern/index.html \
  --directory static/intern \
  --config .staticrypt.json \
  --remember 0 \
  --short \
  --template-title "Elua intern" \
  --template-instructions "Interner Bereich für Mitglieder. Das Passwort bekommst du im Chor." \
  --template-placeholder "Passwort" \
  --template-button "Öffnen" \
  --template-remember "Angemeldet bleiben" \
  --template-error "Falsches Passwort" \
  --template-toggle-show "Passwort anzeigen" \
  --template-toggle-hide "Passwort verbergen" \
  --template-color-primary "#4f46e5" \
  --template-color-secondary "#f4f3fa"

# Passwortseite nicht in Suchmaschinen
sed -i.bak 's|<head>|<head>\n    <meta name="robots" content="noindex, nofollow" />|' static/intern/index.html
rm -f static/intern/index.html.bak
echo "Fertig: static/intern/index.html. Jetzt committen und pushen."
