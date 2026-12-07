# Technik: Bau, Prüfung und Nachweis

Diese Seite ist für alle, die genauer wissen wollen, wie die Datei entsteht und geprüft wird. Zum Lernen braucht man sie nicht.

## Wie die Datei entsteht
Die Karten liegen als lesbare Klartext-Datei in [`karten/karten.csv`](karten/karten.csv). Jede Änderung ist im Verlauf sichtbar. Die `.apkg` wird **nicht von Hand hochgeladen**, sondern von GitHub automatisch aus dieser Quelle gebaut ([Workflow](.github/workflows/pruefen-und-bauen.yml)). Dabei passiert jedes Mal:

| Schritt | Was geprüft wird |
|---|---|
| Strukturprüfung ([`scripts/pruefen.py`](scripts/pruefen.py)) | Das Paket muss genau dem festen Format entsprechen, das `bauen.py` erzeugt: nur die zwei erwarteten Dateien im Archiv, keine Mediendateien, bekanntes Datenbankschema ohne Trigger, ein Notiztyp mit erlaubten HTML-Elementen und Attributen, CSS nur mit erlaubten Eigenschaften und ohne externe Quellen, keine Stapelbeschreibungen, kein Lernverlauf. Unbekannte Strukturen und Lesefehler gelten als Fehler. |
| Musterprüfung (ebenfalls `pruefen.py`) | Sichtbarer Text und Metadaten werden auf bekannte Muster durchsucht: verstecktes HTML, unsichtbare Unicode-Zeichen, fremde Schriftzeichen, Links, kodierte Zeichenketten und typische Formulierungen von Anweisungen an eine KI („Prompt Injection“). Das ist eine Suche nach bekannten Mustern, keine Garantie. |
| Gegenprobe ([`tests/selbsttest.py`](tests/selbsttest.py)) | 29 absichtlich manipulierte, harmlose Kopien müssen alle beanstandet werden, der saubere Stapel darf nicht beanstandet werden. Abgedeckt: 8 Textmuster in Karten, 3 Vorlagen-Fälle, 5 CSS-Fälle, Stapelbeschreibung, Feldname, Schlagwort, ein verstecktes Feld, 4 Archiv-Fälle und 5 Datenbank-Fälle. Schlägt eine fehl, schlägt der Bau fehl. |
| Prüfsumme | SHA-256 der fertigen Datei steht im Release. |
| Herkunftsnachweis | GitHub signiert, aus welchem Commit und mit welchem Workflow genau diese Datei gebaut wurde ([Attestation](https://docs.github.com/de/actions/security-for-github-actions/using-artifact-attestations)). |

Bau, Prüfung und Gegenprobe laufen bei jedem Push und Pull Request. Ein Release entsteht nur bei einem Versions-Tag und nur, wenn vorher Bau, Prüfung, Gegenprobe und Herkunftsnachweis erfolgreich waren.

**Wann es einen Herkunftsnachweis gibt.** GitHub bietet Attestierungen im kostenlosen Plan nur für öffentliche Repositories an. In einem privaten Repository schlägt der Schritt fehl, und dann entsteht bewusst kein Release. Ob eine Version attestiert ist, erkennst du daran, dass die Release-Notiz auf die Attestierung verweist und `gh attestation verify` (siehe unten) für genau deine Datei Erfolg meldet.

## Update ohne Verlust des Lernstands
Anki aktualisiert eine Karte beim normalen Import, wenn drei Dinge zutreffen: Die Karte hat dieselbe Kennung (GUID), der Notiztyp ist unverändert, und die Karte in der Datei ist neuer als deine. So ist dieser Stapel gebaut. Fälligkeit, Intervall und Wiederholungen bleiben erhalten. Gemessen mit [`tests/importtest.py`](tests/importtest.py) über die Import-Funktion von Anki (Python-Paket), Ergebnisse in [`pruefung/ABNAHME.md`](pruefung/ABNAHME.md). AnkiDroid und AnkiMobile sind nicht getestet.

Ab Anki 23.10 gibt es beim Import die Wahl, Notizen *immer* oder *nie* zu aktualisieren. „Immer“ überschreibt auch eigene Änderungen. Für diesen Stapel ist das nicht nötig.

Einschränkung: Beim Update bleiben vorhandene Karten in ihrem bisherigen Unterstapel. Wurde eine Karte in der Quelle verschoben, muss man sie bei Bedarf selbst verschieben (Kartenverwaltung → *Stapel ändern*).

## Selbst nachprüfen
**Prüfsumme** der heruntergeladenen Datei mit der im Release vergleichen:
- Windows (PowerShell): `Get-FileHash AP1_FI_ab_2025_inoff.apkg -Algorithm SHA256`
- macOS/Linux: `shasum -a 256 AP1_FI_ab_2025_inoff.apkg`

**Herkunft** mit der GitHub-CLI bestätigen:
```
gh attestation verify AP1_FI_ab_2025_inoff.apkg --repo sj-data-lab/ap1-fi-anki
```

**Sicherheitsprüfung selbst ausführen** (nur Python 3, keine Zusatzpakete):
```
python3 scripts/pruefen.py AP1_FI_ab_2025_inoff.apkg
```

**Nachbauen:** Der Bau ist reproduzierbar. In derselben Umgebung wie der Workflow (Ubuntu 24.04, Python 3.12, `pip install -r requirements.txt`) ergibt `python scripts/bauen.py` dieselbe Datei mit derselben Prüfsumme. Andere Python- oder SQLite-Versionen erzeugen inhaltsgleiche Karten, aber eine andere Prüfsumme.

## Grenzen der technischen Prüfung
Die Strukturprüfung stellt sicher, dass im Paket nur das feste Format steckt: kein Code, keine Medien, kein Text an versteckten Stellen. Die Musterprüfung findet bekannte Formulierungen. Sie beweist nicht, dass ein Text niemals ein KI-Programm beeinflussen kann; neue oder umschriebene Formulierungen können durchrutschen. Umgehungsversuche über die 29 Gegenproben hinaus sind nicht getestet.

**Faustregel:** Fremde Lernkarten (auch diese) nur als Lernmaterial nutzen und nicht ungeprüft in KI-Agenten einspeisen, die Zugriff auf Mails, Dateien oder Konten haben.

## Aufbau des Repositorys
```
karten/karten.csv          alle Karten im Klartext (Quelle)
vorlage/notiztyp.json      Kartenvorlage und CSS
vorlage/stapel.json        Unterstapel
scripts/bauen.py           baut die .apkg aus der Quelle
scripts/pruefen.py         Sicherheitsprüfung
tests/selbsttest.py        Gegenprobe mit Fallen
tests/importtest.py        Update-Test (Lernstand bleibt erhalten)
pruefung/kartenstatus.csv  fachlicher Prüfstand je Karte (GUID)
pruefung/STOFFZUORDNUNG.md Katalogstatus der Themen mit Belegen
pruefung/ABNAHME.md        Messergebnisse der Abnahme
docs/index.html            Anleitungsseite (GitHub Pages)
```
