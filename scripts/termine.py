#!/usr/bin/env python3
"""Termine aus einer Stammdatei für die interne Seite und die Website.

  python scripts/termine.py intern
      liest intern/termine.json (alle Termine, nur lokal, nicht im Git) und schreibt
      - intern/seite/index.html          interne Seite im Klartext (wird danach verschlüsselt)
      - data/termine-oeffentlich.json    nur öffentliche, feste Termine mit öffentlichen Feldern (im Git)

  python scripts/termine.py website <datei.tsx>
      setzt die öffentlichen Termine in die von Webstudio erzeugte Seite ein (Teil von scripts/build.sh).
      Die Tabellen in Webstudio enthalten je eine Vorlagezeile mit Platzhaltern wie {{anlass}}.
      Kommend/vergangen wird am Build-Tag entschieden (Zeitzone Berlin).

Felder in intern/termine.json (siehe docs/intern.md):
  datum (JJJJ-MM-TT, Pflicht), bis, datum_text, treffen (HH:MM), beginn (HH:MM), anlass (Pflicht),
  ort, notiz (auch öffentlich), notiz_intern, art (öffentlich|privat|intern|offen), status (fest|planung)
"""
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAMM = ROOT / "intern" / "termine.json"
OEFFENTLICH = ROOT / "data" / "termine-oeffentlich.json"
VORLAGE = ROOT / "scripts" / "intern-vorlage.html"
SEITE = ROOT / "intern" / "seite" / "index.html"

ARTEN = {"öffentlich", "privat", "intern", "offen"}
STATUS = {"fest", "planung"}
FELDER = {"datum", "bis", "datum_text", "treffen", "beginn", "anlass", "ort", "notiz", "notiz_intern", "art", "status"}
OEFFENTLICHE_FELDER = ["datum", "bis", "datum_text", "beginn", "anlass", "ort", "notiz"]
TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def heute():
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("Europe/Berlin")).date()
    except Exception:
        return dt.date.today()


def tag(s):
    return dt.date.fromisoformat(s)


def ende(t):
    return tag(t.get("bis") or t["datum"])


def datum_text(t):
    if t.get("datum_text"):
        return t["datum_text"]
    a = tag(t["datum"])
    if not t.get("bis"):
        return f"{TAGE[a.weekday()]}, {a:%d.%m.%Y}"
    b = tag(t["bis"])
    von = f"{a:%d.}" if (a.month, a.year) == (b.month, b.year) else f"{a:%d.%m.}"
    return f"{TAGE[a.weekday()]}–{TAGE[b.weekday()]}, {von}–{b:%d.%m.%Y}"


def uhr(s):
    return f"{s.replace(':', '.')} Uhr" if s else ""


def pruefen(termine):
    fehler = []
    for i, t in enumerate(termine, 1):
        wo = f"Termin {i} ({t.get('anlass', '?')})"
        if set(t) - FELDER:
            fehler.append(f"{wo}: unbekannte Felder {sorted(set(t) - FELDER)}")
        if not t.get("anlass"):
            fehler.append(f"{wo}: anlass fehlt")
        for f in ("datum", "bis"):
            if f in t:
                try:
                    tag(t[f])
                except (TypeError, ValueError):
                    fehler.append(f"{wo}: {f} muss JJJJ-MM-TT sein, ist {t[f]!r}")
        if "datum" not in t:
            fehler.append(f"{wo}: datum fehlt")
        for f in ("treffen", "beginn"):
            if t.get(f) and not re.fullmatch(r"\d{1,2}:\d{2}", t[f]):
                fehler.append(f"{wo}: {f} muss HH:MM sein, ist {t[f]!r}")
        if t.get("art") not in ARTEN:
            fehler.append(f"{wo}: art muss eins von {sorted(ARTEN)} sein")
        if t.get("status") not in STATUS:
            fehler.append(f"{wo}: status muss eins von {sorted(STATUS)} sein")
    if fehler:
        sys.exit("Fehler in intern/termine.json:\n  " + "\n  ".join(fehler))


def intern():
    termine = json.loads(STAMM.read_text(encoding="utf-8"))
    pruefen(termine)
    termine.sort(key=lambda t: (t["datum"], t.get("beginn") or ""))
    h = heute()
    e = html.escape
    zeilen = []
    for t in (t for t in termine if ende(t) >= h):
        notizen = "".join(f'<span class="note">{e(t[f])}</span>' for f in ("notiz", "notiz_intern") if t.get(f))
        zelle = lambda klasse, wert: f'<td class="{klasse}">{e(wert)}</td>' if wert else f'<td class="{klasse} leer">–</td>'
        art = {"öffentlich": '<span class="art oeffentlich">öffentlich</span>'}.get(t["art"], f'<span class="art">{t["art"]}</span>')
        status = '<span class="badge fest">fest</span>' if t["status"] == "fest" else '<span class="badge planung">in Planung</span>'
        zeilen.append(
            f'        <tr><td class="date">{e(datum_text(t))}</td>{zelle("meet", uhr(t.get("treffen")))}{zelle("time", uhr(t.get("beginn")))}'
            f'<td class="event">{e(t["anlass"])}{notizen}</td>{zelle("place", t.get("ort"))}'
            f'<td class="kind">{art}</td><td class="status">{status}</td></tr>')
    seite = VORLAGE.read_text(encoding="utf-8").replace("<!--ZEILEN-->", "\n".join(zeilen)).replace("<!--STAND-->", f"{h:%d.%m.%Y}")
    SEITE.parent.mkdir(parents=True, exist_ok=True)
    SEITE.write_text(seite, encoding="utf-8", newline="\n")

    oeffentlich = [{f: t[f] for f in OEFFENTLICHE_FELDER if t.get(f)}
                   for t in termine if t["art"] == "öffentlich" and t["status"] == "fest"]
    OEFFENTLICH.parent.mkdir(parents=True, exist_ok=True)
    OEFFENTLICH.write_text(json.dumps(oeffentlich, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(zeilen)} Termine auf der internen Seite, {len(oeffentlich)} öffentliche Termine in {OEFFENTLICH.relative_to(ROOT)}")


def platzhalter(name):
    return '{"{{' + name + '}}"}'


def website(tsx_pfad):
    pfad = Path(tsx_pfad)
    code = pfad.read_text(encoding="utf-8")
    termine = json.loads(OEFFENTLICH.read_text(encoding="utf-8"))
    termine.sort(key=lambda t: (t["datum"], t.get("beginn") or ""))
    h = heute()
    kommend = [t for t in termine if ende(t) >= h]
    vergangen = [t for t in termine if ende(t) < h][::-1]

    vorlagen = []
    pos = 0
    while (i := code.find(platzhalter("anlass"), pos)) != -1:
        start = code.rfind("<tr\n", 0, i)
        stop = code.index("</tr>", i) + len("</tr>")
        vorlagen.append((start, stop))
        pos = stop
    if len(vorlagen) != 2:
        sys.exit(f"Erwartet 2 Vorlagezeilen mit {{{{anlass}}}} in {pfad}, gefunden: {len(vorlagen)}")

    def zeile(vorlage, t):
        werte = {"anlass": t.get("anlass", ""), "ort": t.get("ort", ""), "datum": datum_text(t) if "datum" in t else "",
                 "beginn": uhr(t.get("beginn")), "notiz": t.get("notiz", "")}
        if not werte["notiz"]:
            vorlage = re.sub(r'<span\nclassName=\{`[^`]*`\}>\n\{"\{\{notiz\}\}"\}\n</span>\n?', "", vorlage)
        for k, v in werte.items():
            vorlage = vorlage.replace(platzhalter(k), "{" + json.dumps(v, ensure_ascii=False) + "}")
        return vorlage

    for start, stop in reversed(vorlagen):
        vorlage = code[start:stop]
        liste = kommend if platzhalter("beginn") in vorlage else vergangen
        if not liste:
            liste = [{"anlass": "Neue Termine folgen in Kürze."}]
        code = code[:start] + "\n".join(zeile(vorlage, t) for t in liste) + code[stop:]
    if "{{" in code and re.search(r'\{"\{\{\w+\}\}"\}', code):
        sys.exit(f"Nicht ersetzte Platzhalter in {pfad}")
    pfad.write_text(code, encoding="utf-8", newline="\n")
    print(f"Termine eingesetzt: {len(kommend)} kommend, {len(vergangen)} vergangen (Stand {h:%d.%m.%Y})")


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    if sys.argv[1:2] == ["intern"]:
        intern()
    elif sys.argv[1:2] == ["website"] and len(sys.argv) == 3:
        website(sys.argv[2])
    else:
        sys.exit(__doc__)
