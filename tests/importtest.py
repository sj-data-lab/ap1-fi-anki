#!/usr/bin/env python3
"""Import-Test mit echtem Anki (pip install anki): importiert eine alte Version in eine leere
Sammlung, lernt eine Karte, importiert die neue Version und prüft Kartenanzahl, GUIDs,
Lernstand und aktualisierten Inhalt. Nicht Teil des Workflows (großes Paket).
Die erwartete Kartenanzahl kommt aus karten/karten.csv.
Aufruf: python tests/importtest.py ALT.apkg NEU.apkg"""
import sys, tempfile, os, json, csv, pathlib
from anki.collection import Collection, ImportAnkiPackageRequest, ImportAnkiPackageOptions
alt, neu = sys.argv[1], sys.argv[2]
QUELLE = pathlib.Path(__file__).resolve().parent.parent / "karten" / "karten.csv"
guids_csv = {r["guid"] for r in csv.DictReader(open(QUELLE, encoding="utf-8-sig"))}
d = tempfile.mkdtemp(); col = Collection(os.path.join(d, "t.anki2"))
def imp(p):
    req = ImportAnkiPackageRequest(package_path=p, options=ImportAnkiPackageOptions(with_scheduling=False, with_deck_configs=False))
    return col.import_anki_package(req)
r = imp(alt); print("Import alt:", len(r.log.new), "neu,", len(r.log.updated), "aktualisiert")
guids_alt = {g for (g,) in col.db.all("select guid from notes")}
# eine Karte lernen
nid = col.db.scalar("select id from notes where guid = ?", "y?<V]EuI8b")
cid = col.db.scalar("select id from cards where nid = ?", nid)
did_alt_zahl = col.db.scalar("select did from cards c join notes n on c.nid=n.id where n.guid='HmLRIjO%l$'")

card = col.get_card(cid); card.start_timer()
col.sched.answerCard(card, 3)
card = col.get_card(cid)
vorher = (card.type, card.queue, card.due, card.ivl, card.reps, col.db.scalar("select count(*) from revlog where cid=?", cid))
print("Lernstand vorher:", vorher)
r = imp(neu); print("Import neu:", len(r.log.new), "neu,", len(r.log.updated), "aktualisiert,", len(r.log.duplicate), "unverändert")
card = col.get_card(cid)
nachher = (card.type, card.queue, card.due, card.ivl, card.reps, col.db.scalar("select count(*) from revlog where cid=?", cid))
print("Lernstand nachher:", nachher)
guids_neu = {g for (g,) in col.db.all("select guid from notes")}
flds = col.get_note(nid).fields[1]
did_neu_zahl = col.db.scalar("select did from cards c join notes n on c.nid=n.id where n.guid='HmLRIjO%l$'")
ok = [
 (f"Kartenanzahl {len(guids_csv)} wie in karten.csv", col.note_count() == len(guids_csv)),
 ("alle bisherigen GUIDs noch vorhanden", guids_alt <= guids_neu),
 ("GUIDs genau wie in karten.csv", guids_neu == guids_csv),
 ("Lernstand erhalten", vorher == nachher and vorher[4] >= 1),
 ("Inhalt aktualisiert (Gewinnschwelle)", "Gewinn null" in flds),
]
print("Zahlensystemkarte im Stapel:", col.decks.name(did_alt_zahl), "->", col.decks.name(did_neu_zahl))
for n, v in ok: print("OK " if v else "FEHLER", n)
print("Stapel:", sorted(n.name for n in col.decks.all_names_and_ids() if "13" in n.name or "04" in n.name)); col.close(); sys.exit(0 if all(v for _, v in ok) else 1)
