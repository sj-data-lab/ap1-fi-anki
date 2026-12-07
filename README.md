# AP1 FI ab 2025 – Anki-Karten (inoffiziell)

342 Lernkarten für die **Abschlussprüfung Teil 1 (AP1)** der IT-Berufe, sortiert in 13 Themen. Die Karten folgen dem Prüfungskatalog, der seit Frühjahr 2025 gilt. Kostenlos, zum Lernen mit der App [Anki](https://apps.ankiweb.net).

**Direkt zum Download:** [sj-data-lab.github.io/ap1-fi-anki](https://sj-data-lab.github.io/ap1-fi-anki/)

> **Inoffiziell und mit KI erstellt.** Karten, Prüfungen und Texte wurden mit KI-Modellen erstellt und geprüft, u. a. mit Claude (Anthropic). Kein Material der IHK. Die Karten können Fehler enthalten. Im Zweifel gilt, was im Unterricht und im Lehrbuch steht. Wie gut die Karten geprüft sind, steht [weiter unten](#wie-zuverlässig-sind-die-karten).

## So kommst du zu den Karten

1. **Anki installieren:** [apps.ankiweb.net](https://apps.ankiweb.net). Kostenlos für Windows, Mac, Linux und Android (AnkiDroid). Die iPhone-App AnkiMobile kostet Geld.
2. **Datei herunterladen:** [AP1_FI_ab_2025_inoff.apkg](https://github.com/sj-data-lab/ap1-fi-anki/releases/latest/download/AP1_FI_ab_2025_inoff.apkg) (immer die neueste Version, ohne Anmeldung).
3. **Öffnen:** Am PC doppelklicken oder in Anki *Datei → Importieren*. Am Handy die Datei antippen und mit Anki öffnen.

Danach erscheint der Stapel „AP1 FI ab 2025 (inoff.)“ mit 13 Unterstapeln.

**Neue Version?** Einfach genauso herunterladen und importieren. Geänderte Karten werden aktualisiert, dein Lernstand bleibt erhalten. Das ist am PC getestet, auf dem Handy noch nicht.

## Die 13 Themen

| Nr. | Thema | Karten |
|---|---|---|
| 01 | Projektmanagement & Prozesse | 33 |
| 02 | Wirtschaft & Kalkulation | 22 |
| 03 | Kommunikation, Beratung & Präsentation | 12 |
| 04 | Hardware & Energie | 38 |
| 05 | Software, Betriebssysteme & Cloud | 33 |
| 06 | Netzwerke & Protokolle | 53 |
| 07 | IT-Sicherheit | 40 |
| 08 | Datenschutz & Recht | 16 |
| 09 | Qualitätsmanagement | 10 |
| 10 | Programmierung & Modellierung | 39 |
| 11 | Verträge, Rollout & Abnahme | 18 |
| 12 | Künstliche Intelligenz (Grundlagen) | 11 |
| 13 | Teil 2 oder Katalogstatus ungeklärt | 17 |

**Unterstapel 13** enthält SQL und RAID (laut IHK Hannover seit 2025 nur noch in Teil 2) und Themen, deren Streichung bisher nur Lernquellen berichten, nicht die IHK selbst. Nicht einfach weglassen. Details: [Stoffzuordnung](pruefung/STOFFZUORDNUNG.md).

## Wie zuverlässig sind die Karten?

**Wie geprüft wurde**

- **Jede der 342 Karten ist einzeln geprüft und mit einer Quelle belegt.** Ein Audit hat Karten einzeln bewertet. Dabei waren 4 Karten fachlich falsch, 11 ungenau und 2 im falschen Thema. Alle sind korrigiert. Für 165 Karten mit Zahlen, Werten und Aufzählungen wurde zusätzlich je eine Quelle gesucht und die Aussage abgeglichen (Dezember 2026). Für die übrigen 139 Karten wurde im Dezember 2026 ebenfalls je eine Quelle gesucht (meist Wikipedia, dazu BSI, Bundesnetzagentur, Scrum Guide und Hochschulskripte). Dabei wurden 6 Karten präzisiert. Bei 30 dieser Karten deckt die Quelle nur einen Teil der Stichpunkte ab. Den Stand jeder einzelnen Karte zeigt die Liste [`kartenstatus.csv`](pruefung/kartenstatus.csv).
- **Zweiter Durchgang über alle Karten:** Eine weitere, unabhängige KI-Prüfung hat keine zusätzlichen Fehler gefunden.
- **Eigene Formulierungen:** Alle Karten wurden mit einem Lehrbuch abgeglichen. Keine Karte übernimmt eine Folge von 8 Wörtern wörtlich.
- **Technik:** Die Datei wird automatisch aus einer lesbaren Kartenliste gebaut und dabei geprüft. Sie enthält nur Text, keine Programme, Bilder oder Links. Ob die Prüfung funktioniert, wird jedes Mal mit 29 absichtlich manipulierten Testdateien kontrolliert. Einzelheiten: [TECHNIK.md](TECHNIK.md).

**Grenzen**

- **Quellen gesucht und abgeglichen hat eine KI.** Viele Belege stammen aus Wikipedia, nicht aus Fachbüchern. Wo eine Quelle nur einen Teil einer Karte deckt, steht das in der Liste als „BELEGT_TEILWEISE“.
- **Bisher hat keine Lehrkraft und kein IHK-Prüfer die Karten durchgesehen.** Die Prüfungen ersetzen keine Prüfung durch Fachleute.
- **Der amtliche Prüfungskatalog lag nicht vor.** Welche Themen genau zur AP1 gehören, ist nur für einen Teil über die IHK belegt.
- **8 Karten** stützen sich auf Normen, deren Originaltext nicht eingesehen wurde.
- **Handy:** Der Import auf Android und iPhone ist nicht getestet.

## Fehler gefunden?

Am einfachsten: **im Kurs Bescheid sagen.** Wer ein (kostenloses) GitHub-Konto hat, kann unter **[Issues](../../issues/new/choose)** ein kurzes Formular ausfüllen. Jede Korrektur kommt mit der nächsten Version zu allen, ohne dass Lernstände verloren gehen.

Lehrkräfte können alle Karten direkt in [`karten/karten.csv`](karten/karten.csv) lesen, GitHub zeigt sie als Tabelle. Schon eine Stichprobe von ein paar Karten hilft.

Wer Karten selbst bearbeiten will: [CONTRIBUTING.md](CONTRIBUTING.md).

## Passende Erweiterungen (Add-ons)

Anki lässt sich am PC mit Add-ons erweitern: in Anki *Extras → Erweiterungen → Erweiterungen herunterladen* und den Code von der jeweiligen AnkiWeb-Seite eingeben. Add-ons stammen von Freiwilligen, nicht von Anki selbst, und laufen nur in der PC-Version. Beispiele, die zu diesem Stapel passen:

- **[HyperTTS](https://ankiweb.net/shared/info/111623432):** liest die Karten vor (Code `111623432`). Einige Stimmen sind kostenlos, bessere kosten Geld. Da alle Karten reiner Text sind, funktioniert das ohne Anpassung.
- **Synapse:** eine modernere Oberfläche für Anki, auf AnkiWeb unter [Add-ons](https://ankiweb.net/shared/addons) zu finden.
- **Review Heatmap:** zeigt als Kalender, an welchen Tagen du gelernt hast.
- **FSRS Helper:** verteilt fällige Karten gleichmäßiger, wenn du den Planer FSRS nutzt.

Add-ons sollten aus einer vertrauenswürdigen Quelle kommen, weil sie Zugriff auf deine Anki-Sammlung haben.

## Rechtliches

- **Urheberrecht:** Alle Karten sind neu formuliert. Es wurden keine Texte aus Lehrbüchern, IHK-Prüfungen oder anderen Kartenstapeln übernommen. Ein automatischer Abgleich mit einem Lehrbuch fand keine wörtliche Übereinstimmung ab 8 Wörtern.
- **KI-Transparenz:** Inhalte, Prüfskripte und Doku sind KI-generiert. Praktisch alle Commits in diesem Repository wurden von KI erstellt, auch die unter dem Konto des Inhabers. Neue KI-Commits tragen den Autor „Claude (KI)“.
- **Kein amtliches Material:** Der Stapel ist inoffiziell und stammt nicht von der IHK oder der Zentralstelle für Prüfungsaufgaben (ZPA).
- **Datenschutz:** Die Karten enthalten keine personenbezogenen Daten. Die Datei bringt keinen Lernverlauf mit, dein Lernstand bleibt nur in deinem Anki.
- **Lizenz:** [CC BY-SA 4.0](LICENSE). Du darfst die Karten teilen und verändern, wenn du die Quelle nennst und Änderungen unter derselben Lizenz weitergibst.
