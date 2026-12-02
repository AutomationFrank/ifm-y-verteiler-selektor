# ifm Y-Verteiler / Y-Verbindungskabel Selektor

Kleine Web-App (eine HTML-Datei, kein Server nötig), um passende ifm Y-Verteiler und Y-Verbindungskabel zu finden – 171 Artikel.

## Start
**Online:** https://automationfrank.github.io/ifm-y-verteiler-selektor/

**Offline:** Repo herunterladen (Code → Download ZIP), entpacken, `ifm_Y-Verteiler_Selektor.html` per Doppelklick in Edge/Chrome öffnen.

## Funktionen
- Pro Anschluss C (Haupt) / A / B: Typ, Codierung, verdrahtete Pins, Stecker/Buchse – jeweils auch „egal“
- Pin-Verbindungen angeben: `C4-A4` (geht auf), `C1-A1-B1`, `A2-A4` (Brücke im Stecker), `A2!B4` (nicht verbunden), `A5 frei`
- Ergebnisse nach Übereinstimmung in % sortiert (auch Teiltreffer), mit Schaltbild und ifm-Anschlussbelegung
- Filter für LED, Brücken, Bauform; Längen-Varianten werden zusammengefasst
- Editor zum Prüfen/Korrigieren der Pinbelegungen, Export als `pinbelegung.js`

## Dateien
| Datei | Inhalt |
|---|---|
| `ifm_Y-Verteiler_Selektor.html` | die App |
| `daten.js` | Artikel- und Steckerdaten (erzeugt vom Python-Tool) |
| `pinbelegung.js` | Pinbelegungen, Korrekturen (aus der App exportiert) |
| `bilder/` | ifm-Anschlussbelegungen |
| `ifm_datenblatt_tool.py`, `artikel.txt`, `cache.json` | Python-Tool zum Holen neuer Artikel von ifm.com |

Details zu Pflege und neuen Artikeln: [LIESMICH.md](LIESMICH.md).

## Hinweis
Die Pinbelegungen wurden aus den ifm-Anschlussbildern abgelesen und sind noch nicht alle verifiziert.
Vor dem Einsatz bitte mit dem Datenblatt auf ifm.com abgleichen. Produktdaten und Bilder: © ifm electronic gmbh.
