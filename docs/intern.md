# Interner Bereich

Unter `/intern/` liegt ein passwortgeschützter Terminkalender für die Mitglieder (auch geplante, noch nicht sichere Auftritte). Die Seite ist nicht verlinkt und für Suchmaschinen gesperrt (`noindex`).

## Wie der Schutz funktioniert

Die Seite wird mit [StaticCrypt](https://github.com/robinmoisson/staticrypt) im Browser verschlüsselt (AES, Schlüssel aus dem Passwort per PBKDF2). Im Repo und auf dem Server liegt nur der verschlüsselte Inhalt. Ohne Passwort ist er nicht lesbar. Für unkritische Termine reicht das. Personenbezogene oder vertrauliche Daten gehören trotzdem nicht hinein.

| Datei | Inhalt | Im Git? |
|---|---|---|
| `intern/index.html` | Klartext-Quelle mit den Terminen | **nein** (`.gitignore`), nur lokal |
| `static/intern/index.html` | verschlüsselte Seite, wird ausgeliefert | ja |
| `.staticrypt.json` | Salt (nicht geheim). Bleibt gleich, damit "Angemeldet bleiben" nach Updates weiter gilt | ja |
| `scripts/intern.sh` | Verschlüsseln | ja |

Das Repo ist öffentlich: Die Klartext-Quelle darf deshalb nie committet werden.

## Termine ändern

1. `intern/index.html` bearbeiten: eine `<tr>`-Zeile kopieren, anpassen, chronologisch einsortieren. Status `fest` oder `vorläufig` (Klassen `badge fest` / `badge vorlaeufig`). "Stand"-Datum unten anpassen.
2. Verschlüsseln: `sh scripts/intern.sh` (fragt nach dem Passwort; alternativ `STATICRYPT_PASSWORD` setzen). Immer dasselbe Passwort verwenden.
3. `git add static/intern/index.html && git commit -m "intern: Termine" && git push`

Vergangene Termine einfach löschen.

## Passwort ändern

Skript mit dem neuen Passwort laufen lassen, committen, pushen, neues Passwort im Chor verteilen. Wer "Angemeldet bleiben" gewählt hatte, muss das neue Passwort einmal eingeben. Das alte Passwort öffnet nur noch alte Kopien der Seite (z. B. im Git-Verlauf), nicht die aktuellen Termine.
