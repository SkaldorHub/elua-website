# Termine und interner Bereich

Alle Termine stehen in **einer** Stammdatei. Daraus entstehen automatisch:

- der passwortgeschützte interne Kalender unter `/intern/` (alle kommenden Termine mit Treffzeit, Art und Status), nicht verlinkt und für Suchmaschinen gesperrt (`noindex`);
- die Tabellen "Kommende Termine" und "Vergangene Konzerte" auf der Startseite (nur **öffentliche und feste** Termine, ohne Treffzeit und interne Notizen).

## Dateien

| Datei | Inhalt | Im Git? |
|---|---|---|
| `intern/termine.json` | Stammdatei mit allen Terminen | **nein** (`.gitignore`), nur lokal |
| `intern/seite/index.html` | daraus erzeugte interne Seite im Klartext | **nein** |
| `data/termine-oeffentlich.json` | daraus erzeugt: nur öffentliche, feste Termine | ja |
| `static/intern/index.html` | verschlüsselte interne Seite, wird ausgeliefert | ja |
| `scripts/termine.py` | erzeugt beides und setzt die Termine beim Build in die Startseite ein | ja |
| `scripts/intern-vorlage.html` | Design der internen Seite (ohne Daten) | ja |
| `scripts/intern.sh` | `termine.py intern` + Verschlüsseln | ja |
| `.staticrypt.json` | Salt (nicht geheim). Bleibt gleich, damit "Angemeldet bleiben" nach Updates weiter gilt | ja |

Das Repo ist öffentlich: `intern/` darf nie committet werden.

## Termine ändern

1. `intern/termine.json` bearbeiten. Ein Termin pro Zeile, Reihenfolge egal (wird nach Datum sortiert):
   ```json
   {"datum": "2027-03-14", "treffen": "17:30", "beginn": "18:00", "anlass": "Beispielkonzert", "ort": "Musterkirche, Berlin", "notiz_intern": "Ende ca. 20.00 Uhr", "art": "öffentlich", "status": "fest"}
   ```
   | Feld | Pflicht | Bedeutung |
   |---|---|---|
   | `datum` | ja | `JJJJ-MM-TT`, bei mehrtägigen Terminen der erste Tag |
   | `bis` | | letzter Tag bei mehrtägigen Terminen |
   | `datum_text` | | ersetzt die Datumsanzeige, z. B. `"Herbstferien 2027"`. `datum` trotzdem setzen (für Sortierung) |
   | `treffen`, `beginn` | | `HH:MM`. Treffzeit erscheint nur intern |
   | `anlass` | ja | Titel |
   | `ort` | | Ort |
   | `notiz` | | Zusatzzeile, intern **und öffentlich**, z. B. "Mit dem Kammerchor Slunovrat" |
   | `notiz_intern` | | Zusatzzeile nur intern |
   | `art` | ja | `öffentlich`, `privat`, `intern` oder `offen` |
   | `status` | ja | `fest` oder `planung` |

   Auf die Website kommt ein Termin genau dann, wenn `art` = `öffentlich` **und** `status` = `fest`.
2. `sh scripts/intern.sh` (fragt nach dem Passwort, immer dasselbe verwenden). Das Skript prüft die Datei und meldet Tippfehler.
3. `git add data/termine-oeffentlich.json static/intern/index.html && git commit -m "content: Termine" && git push`

Vergangene Termine nicht löschen: Auf der Website wandern öffentliche Termine nach ihrem Datum automatisch unter "Vergangene Konzerte". Die interne Seite zeigt nur kommende Termine (Stand: letzter Lauf von `intern.sh`).

## Wie die Website die Termine bekommt

In Webstudio enthalten beide Termintabellen nur je **eine Vorlagezeile** mit Platzhaltern (`{{anlass}}`, `{{notiz}}`, `{{ort}}`, `{{datum}}`, `{{beginn}}`). `scripts/build.sh` ruft nach `webstudio build` und vor dem Vite-Build `scripts/termine.py website` auf. Das Skript vervielfältigt die Vorlagezeilen mit den Daten aus `data/termine-oeffentlich.json`. Weil das vor dem Vite-Build passiert, sind Server-HTML und Client-Code gleich, die Hydration ersetzt nichts.

- Design der Tabellen (Tokens, Spalten) bleibt in Webstudio änderbar. Die Vorlagezeilen und ihre Platzhalter dort nicht löschen; fehlt eine, bricht der Build mit einer Meldung ab.
- Termine **nicht** im Cloud-Editor eintragen, sie würden beim Build nicht angezeigt.
- Kommend/vergangen entscheidet der Build-Tag (Zeitzone Berlin). Der Deploy-Workflow läuft deshalb zusätzlich täglich um 03:15 UTC. GitHub pausiert geplante Läufe, wenn 60 Tage lang nichts ins Repo gepusht wurde; dann im Tab Actions wieder aktivieren.

## Wie der Schutz funktioniert

Die interne Seite wird mit [StaticCrypt](https://github.com/robinmoisson/staticrypt) im Browser verschlüsselt (AES, Schlüssel aus dem Passwort per PBKDF2). Im Repo und auf dem Server liegt nur der verschlüsselte Inhalt. Ohne Passwort ist er nicht lesbar. Für unkritische Termine reicht das. Personenbezogene oder vertrauliche Daten gehören trotzdem nicht hinein.

## Passwort ändern

`sh scripts/intern.sh` mit dem neuen Passwort ausführen, committen, pushen, neues Passwort im Chor verteilen. Wer "Angemeldet bleiben" gewählt hatte, muss das neue Passwort einmal eingeben. Das alte Passwort öffnet nur noch alte Kopien der Seite (z. B. im Git-Verlauf), nicht die aktuellen Termine.
