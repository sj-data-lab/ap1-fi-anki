# Abnahme nach dem Audit (Dezember 2026)

Grundlage: Audit des Ausgangsstands (308 Karten), Fixauftrag Teil A. Hier steht, was umgesetzt und gemessen ist und was offen bleibt.

## Gemessen

Umgebung: Debian, Python 3.13.18, SQLite 3.53.1, genanki laut `requirements.txt`, Anki 25.9 (Python-Paket).

| Prüfung | Ergebnis |
|---|---|
| Zwei Bauten in getrennten Zielordnern, aus verschiedenen Arbeitsverzeichnissen | bytegleich, SHA-256 `e59f4ac0ed423be9a3fae905865c1f9795e37e865e8a4bba326da658c0f68b34` |
| Ausgangsstand nachgebaut | SHA-256 `3723911a…8c47` wie im Audit |
| `scripts/pruefen.py` auf dem neuen Paket | keine Auffälligkeiten |
| `tests/selbsttest.py` | 29 von 29 Fallen erkannt, 2 saubere Kontrollen bestanden |
| `tests/importtest.py` (alt importieren, eine Karte lernen, neu importieren) | 308 Karten, alle GUIDs gleich, Lernstand der gelernten Karte unverändert, Inhalt aktualisiert |

Die SHA-256 gilt für diese Umgebung. Der Workflow baut mit Python 3.12 auf Ubuntu 24.04; dessen Prüfsumme steht im Prüfprotokoll des Laufs.

## Beim Update beobachtet

- Anki aktualisiert alle 308 Notizen, weil der Zeitstempel in `vorlage/stapel.json` erhöht wurde.
- Vorhandene Karten bleiben in ihrem bisherigen Unterstapel. Die zwei Zahlensystem-Karten liegen bei bestehenden Nutzern also weiter in Unterstapel 13.
- Weil Unterstapel 13 umbenannt wurde, legt Anki bei bestehenden Nutzern den neuen Namen zusätzlich an. Der alte Unterstapel behält seine Karten. Wer aufräumen will: Karten aus dem alten in den neuen Unterstapel verschieben und den alten löschen, oder den neuen leeren Unterstapel löschen.

## Nachtrag: 9 neue Karten (Dezember 2026)

Lücken aus einem Abgleich mit einem Lehrbuch: Speicherbedarf von Bild und Audio (4 Karten, Unterstapel 04), Zeichencodierung (3 Karten) und Komprimierung (2 Karten, beide Unterstapel 10). Eigene Formulierungen. Belege je Karte in `kartenstatus.csv`.

| Prüfung | Ergebnis |
|---|---|
| Zwei Bauten | bytegleich, SHA-256 `cb62a8b8b79200b3b5b40c582312430ff5cf896a293ee27caadcb5b30f51ca5c` (gleiche Umgebung wie oben) |
| `scripts/pruefen.py` | keine Auffälligkeiten, 317 Karten |
| `tests/selbsttest.py` | 29 von 29 Fallen erkannt, 2 saubere Kontrollen bestanden |
| `tests/importtest.py` vom Stand nach dem Audit und vom Ausgangsstand | je 9 neu, 308 aktualisiert, alle bisherigen GUIDs vorhanden, Lernstand erhalten |
| Wortgleichheit mit dem Lehrbuch (alle 317 Karten, Folgen von 8 Wörtern) | keine Übereinstimmung |

## Nachtrag: 25 weitere Karten (Dezember 2026)

Lücken aus einem Abgleich durch ein zweites KI-Modell, in eigener Fassung und mit Korrekturen (USB-Geschwindigkeiten, Merkmale eines Algorithmus, keine veralteten Druckerauflösungen). Themen: Geschäftsprozess, EVA, Speicherhierarchie, USB, Druckertypen, Zweierkomplement, Prozess und Thread, virtueller Speicher, Windows-Befehle, Linux-Verzeichnisse, TCP/IP-Modell, Netzreichweiten, CSMA/CD und CSMA/CA, Unicast/Broadcast/Multicast, 1000BASE-T, Portbereiche, DNS-Auflösung, HTTP-Statuscodes, feste Adressen und DHCP, Virus/Wurm/Trojaner, DoS/DDoS, Algorithmus, Operatoren, UML-Zustandsdiagramm, ML-Aufgabentypen. Belege je Karte in `kartenstatus.csv`.

| Prüfung | Ergebnis |
|---|---|
| Zwei Bauten | bytegleich, SHA-256 `05146ec0630527e11f7bdca9cc08f9d06c2f996a384de8865891b98c6842d08d` |
| `scripts/pruefen.py` | keine Auffälligkeiten, 342 Karten |
| `tests/selbsttest.py` | 29 von 29 Fallen erkannt, 2 saubere Kontrollen bestanden |
| `tests/importtest.py` von den Ständen mit 317 und 308 Karten und vom Ausgangsstand | alle bisherigen GUIDs vorhanden, Lernstand erhalten |
| Wortgleichheit mit dem Lehrbuch (alle 342 Karten, Folgen von 8 Wörtern) | keine Übereinstimmung |

## Offen

| Punkt | Status |
|---|---|
| Attestierung | offen. Läuft nur bei Versions-Tags und im Free-Plan nur in öffentlichen Repositories. Im privaten Repository stoppt der Release-Schritt absichtlich. |
| Verpflichtende PR-Checks (Branch-Schutz) | Einstellung beim Repository-Inhaber, nicht gesetzt |
| Import unter AnkiDroid (Android) | nicht getestet |
| Import unter AnkiMobile (iOS) | nicht getestet |
| Import in der Anki-Desktop-Oberfläche | nicht eigens getestet; gemessen wurde mit derselben Import-Funktion über das Python-Paket |
| Katalogstatus „ungeklärt“ | amtlicher Beleg fehlt, siehe `STOFFZUORDNUNG.md` |
| 231 Karten ohne Einzelbeleg, 8 mit nicht eingesehenem Normtext | siehe `kartenstatus.csv` |
