# Mitmachen

Danke, dass du hilfst, den Stapel besser zu machen!

## Ohne GitHub-Kenntnisse
Lege ein **Issue** an: *Issues → New issue → „Fehler in einer Karte“* oder *„Neue Karte vorschlagen“*. Ein Formular fragt alles Nötige ab. Die Änderung wird dann eingepflegt.

## Mit GitHub-Kenntnissen
1. Repository forken, Branch anlegen.
2. `karten/karten.csv` bearbeiten (UTF-8, Komma als Trenner, Texte mit Komma in Anführungszeichen; ein Tabellenprogramm oder der GitHub-Editor reicht).
   - **Bestehende Karte ändern:** nur `vorderseite`, `rueckseite` usw. anpassen, die Spalte `guid` **nie ändern**. Über sie erkennt Anki die Karte wieder, und der Lernfortschritt aller bleibt erhalten.
   - **Neue Karte:** neue Zeile, `guid` eindeutig wählen, z. B. `neu-netz-0001`.
   - `unterstapel` muss genau einem Namen aus `vorlage/stapel.json` entsprechen.
   - Aufbau der Rückseite: `<b>Kernaussage.</b>`, danach Stichpunkte mit `• ` und `<br>`, Beispiele in `<i>…</i>`.
   - Erlaubt sind nur `<b>`, `<i>`, `<u>`, `<br>`, `<sub>`, `<sup>` ohne Attribute. Andere HTML-Elemente, Links, HTML-Entities wie `&amp;` und Sonderzeichen wie unsichtbare Leerzeichen lehnt die automatische Prüfung ab.
   - Eine Karte in einen anderen Unterstapel zu verschieben wirkt nur bei neuen Nutzern. Wer den Stapel schon hat, behält die Karte beim Update im alten Unterstapel. Solche Verschiebungen bitte im PR erwähnen.
   - Fachliche Änderungen in [`pruefung/kartenstatus.csv`](pruefung/kartenstatus.csv) mit Quelle eintragen.
   - Bei jeder inhaltlichen Änderung `zeitstempel` in `vorlage/stapel.json` erhöhen, sonst übernimmt Anki beim erneuten Import nichts.
3. Pull Request stellen. Die Prüfung (Struktur, Muster, Gegenprobe) läuft automatisch. Übernommen wird nur, was grün ist und gesichtet wurde.

Lokal testen (optional):
```
pip install -r requirements.txt
python scripts/bauen.py dist
python -I scripts/pruefen.py dist/AP1_FI_ab_2025_inoff.apkg
python -I tests/selbsttest.py dist/AP1_FI_ab_2025_inoff.apkg
```

## Regeln
- **Eigene Worte.** Keine Texte aus Lehrbüchern, IHK-Prüfungen (U-Form-Verlag) oder anderen Stapeln kopieren. Das wäre eine Urheberrechtsverletzung.
- **Fachlich belegbar.** Bei Normen, Gesetzen oder Zahlen bitte eine Quelle im PR angeben.
- Beiträge stehen wie der ganze Stapel unter CC BY-SA 4.0.
- Freundlicher Umgangston.

Jede Änderung wird vor der Übernahme gesichtet. Ein neues Release mit Prüfsumme entsteht erst, wenn eine neue Version veröffentlicht wird.
