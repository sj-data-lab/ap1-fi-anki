#!/usr/bin/env python3
"""Baut den Anki-Stapel (.apkg) aus karten/karten.csv und vorlage/*.json.

Der Bau ist reproduzierbar: Gleiche Quelle ergibt Byte für Byte die gleiche
Datei und damit die gleiche SHA-256-Prüfsumme. So kann jeder nachbauen und
vergleichen. Aufruf: python3 scripts/bauen.py [ZIELORDNER]
"""
import csv, json, os, sys, tempfile, zipfile
from pathlib import Path
import genanki

ROOT = Path(__file__).resolve().parent.parent
FIXED_ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def main(out_dir: Path) -> Path:
    nt = json.loads((ROOT / "vorlage/notiztyp.json").read_text(encoding="utf-8"))
    st = json.loads((ROOT / "vorlage/stapel.json").read_text(encoding="utf-8"))
    model = genanki.Model(
        nt["id"], nt["name"],
        fields=[{"name": f} for f in nt["felder"]],
        templates=[{"name": t["name"], "qfmt": t["vorderseite"], "afmt": t["rueckseite"]} for t in nt["vorlagen"]],
        css=nt["css"],
    )
    prefix = st["hauptstapel"] + "::"
    decks = {d["name"]: genanki.Deck(d["id"], prefix + d["name"]) for d in st["unterstapel"]}
    with open(ROOT / "karten/karten.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            decks[row["unterstapel"]].add_note(genanki.Note(
                model=model, guid=row["guid"],
                fields=[row["vorderseite"], row["rueckseite"], row["thema"]],
                tags=row["schlagwoerter"].split(),
            ))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{st['paketname']}.apkg"
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "roh.apkg"
        genanki.Package(list(decks.values())).write_to_file(str(raw), timestamp=st["zeitstempel"])
        # Neu verpacken mit festem Datum, damit die ZIP-Datei reproduzierbar ist
        with zipfile.ZipFile(raw) as src, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as dst:
            for name in sorted(src.namelist()):
                info = zipfile.ZipInfo(name, FIXED_ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                dst.writestr(info, src.read(name))
    return target


if __name__ == "__main__":
    print(main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist"))
