#!/bin/sh
# Termine aus intern/termine.json (nur lokal, nicht im Git) erzeugen und verschlüsseln:
# - data/termine-oeffentlich.json: öffentliche, feste Termine für die Website (im Git)
# - static/intern/index.html: verschlüsselte interne Seite unter /intern/ (im Git)
# Passwort: aus STATICRYPT_PASSWORD, sonst fragt das Skript danach. Es landet nirgends im Repo.
# Aufruf im Repo-Ordner: sh scripts/intern.sh
set -eu

[ -f intern/termine.json ] || { echo "intern/termine.json fehlt (liegt nur lokal, siehe docs/intern.md)"; exit 1; }

PY=python3; "$PY" -c "" 2>/dev/null || PY=python
"$PY" scripts/termine.py intern

npx --yes staticrypt@3.5.4 intern/seite/index.html \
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
echo "Fertig. Jetzt committen und pushen: git add data/termine-oeffentlich.json static/intern/index.html"
