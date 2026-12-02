# ifm Y-Verteiler-Selektor – Vorgehen

## Einrichtung (einmalig)
1. ZIP in den bisherigen Tool-Ordner entpacken (dort liegen schon `cache.json` und `bilder\`).
2. `python ifm_datenblatt_tool.py --nur-js` → erzeugt `daten.js` aus den schon geholten Daten.
3. `ifm_Y-Verteiler_Selektor.html` per Doppelklick öffnen (Edge/Chrome).

## Ordner
| Datei | Inhalt | Schreibt |
|---|---|---|
| ifm_Y-Verteiler_Selektor.html | App | – |
| artikel.txt | Artikelliste | du / Tool (`--kategorien`) |
| cache.json | geholte ifm-Daten (Arbeitsstand) | Tool |
| daten.js | Daten für die App | Tool (jedes Mal neu) |
| bilder\ | ifm-Anschlussbelegungen | Tool |
| pinbelegung.js | gezeichnete Verbindungen, „verifiziert“, Korrekturen | App („pinbelegung.js speichern“) |

Das Tool fasst pinbelegung.js nie an → ein neuer ifm-Lauf löscht keine Handarbeit.

## Suche (v2)
- Pro Anschluss C / A / B: Typ, Codierung, Polzahl, Stecker/Buchse – jeweils auch „egal“.
- Verbindungen als Zeilen, Schnelleingabe oder Grafik: `C4-A4` (geht auf), `C1-A1-B1`, `A2!B4` (nicht verbunden), `A5 frei`.
- Ergebnis sortiert nach Übereinstimmung (nicht nur 100 %); Steckermerkmal = 1 Punkt, Verbindung = 2 Punkte.
- Längen-Varianten mit identischer Belegung werden zu einer Karte zusammengefasst.
- Polzahl in der Suche = verdrahtete Pins (aus der Pinbelegung berechnet); Datenblatt-Kontaktzahl steht in Klammern. Der Editor zeigt weiter die Datenblattwerte.
- Brücken werden automatisch erkannt: „Brücke im Stecker“ (z. B. A2–A4) und „Querverbindung“ A↔B ohne C; Filter „Brücken“, Suche mit `A2-A4`.
- `alt\ifm_Y-Verteiler_Selektor_v1.html` = erste Version (Backup).

## Pinbelegungen prüfen
`pinbelegung.js` enthält seit 30.11.2026 für alle 171 Artikel die aus den ifm-Schemata abgelesenen Verbindungen
(Status „gezeichnet“). Im Reiter „Artikel & Pinbelegung“ → Filter „gezeichnet, nicht verifiziert“ jeweils Original
und App-Grafik vergleichen, Häkchen „verifiziert“, „Speichern + nächster“, am Ende „pinbelegung.js speichern“.
Sonderfälle: offene Kabelenden = Aderfarben (`ABN`, `BWH` …), Schutzleiter = `CPE`; E11569 ist umbenannt (Stecker = C).

## Pinbelegungen eintragen
1. Reiter „Artikel & Pinbelegung“ → Filter „Pinbelegung fehlt (mit Schema)“ → „Bearbeiten“.
2. Links ifm-Schema, rechts nachzeichnen (Pin → Pin klicken). Häkchen „verifiziert“.
3. „Speichern + nächster“.
4. Am Ende **„pinbelegung.js speichern“** und die Datei im App-Ordner ersetzen
   (Änderungen liegen bis dahin nur im Browser = Badge „lokal“).

## Neue Artikel
1. `python ifm_datenblatt_tool.py --kategorien`
   – sucht in den ifm-Kategorien nach neuen Artikeln, ergänzt artikel.txt, holt nur die neuen.
   – alternativ Nummer von Hand in artikel.txt eintragen und `python ifm_datenblatt_tool.py` starten.
2. App neu laden (F5) → neue Artikel haben Status „Pinbelegung fehlt“.
3. Pinbelegung eintragen (siehe oben) und pinbelegung.js speichern.

## Pflege
- Geänderte ifm-Daten (z. B. 1x pro Jahr): `python ifm_datenblatt_tool.py --alle-neu`
- Einzelne Artikel neu holen: `python ifm_datenblatt_tool.py --nur EVC431,EBC113`
- Abgekündigte Artikel: Zeile in artikel.txt mit `#` auskommentieren, dann `--nur-js`.
- Backup: ganzen Ordner in OneDrive/SharePoint – für Kollegen reicht der Ordner ohne `browserprofil\`.
