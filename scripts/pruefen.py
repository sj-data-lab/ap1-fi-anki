#!/usr/bin/env python3
"""Sicherheitsprüfung eines Anki-Pakets (.apkg). Nur Python-Standardbibliothek.
Aufruf: python3 pruefen.py STAPEL.apkg

Zwei Ebenen:
1. Strukturprüfung: Das Paket muss genau dem festen Format entsprechen, das
   scripts/bauen.py erzeugt (Archivmitglieder, Datenbankschema, Notiztyp,
   Vorlagen, CSS, Stapel). Alles Unbekannte gilt als Fehler, ebenso jeder
   Lese- oder Parserfehler.
2. Inhaltsprüfung: sichtbarer Text wird auf bekannte Muster geprüft
   (verstecktes HTML, unsichtbare Zeichen, Links, typische KI-Anweisungen).
   Diese Musterprüfung ist eine Heuristik. Sie findet bekannte Muster, sie
   beweist nicht, dass ein Text niemals ein KI-Programm beeinflussen kann.
"""
import sys, zipfile, sqlite3, json, re, unicodedata, tempfile, os, hashlib, shutil
from html.parser import HTMLParser

# ---------- feste Erwartungen an das Ausgabeformat von bauen.py ----------
MEMBERS = {"collection.anki2", "media"}
MAX_UNPACKED = 20_000_000
SQLITE_MAGIC = b"SQLite format 3\x00"
SCHEMA = {
    "col": ["id", "crt", "mod", "scm", "ver", "dty", "usn", "ls", "conf", "models", "decks", "dconf", "tags"],
    "notes": ["id", "guid", "mid", "mod", "usn", "tags", "flds", "sfld", "csum", "flags", "data"],
    "cards": ["id", "nid", "did", "ord", "mod", "usn", "type", "queue", "due", "ivl", "factor", "reps",
              "lapses", "left", "odue", "odid", "flags", "data"],
    "revlog": ["id", "cid", "usn", "ease", "ivl", "lastIvl", "factor", "time", "type"],
    "graves": ["usn", "oid", "type"],
}
INDEXES = {"ix_notes_usn", "ix_cards_usn", "ix_revlog_usn", "ix_cards_nid", "ix_cards_sched", "ix_revlog_cid", "ix_notes_csum"}
MODEL_KEYS = {"css", "did", "flds", "id", "latexPost", "latexPre", "latexsvg", "mod", "name", "req", "sortf", "tags",
              "tmpls", "type", "usn", "vers"}
FIELD_KEYS = {"name", "ord", "font", "media", "rtl", "size", "sticky"}
TMPL_KEYS = {"afmt", "bafmt", "bfont", "bqfmt", "bsize", "did", "name", "ord", "qfmt"}
DECK_KEYS = {"collapsed", "conf", "desc", "dyn", "extendNew", "extendRev", "id", "lrnToday", "mod", "name",
             "newToday", "revToday", "timeToday", "usn"}

# Vorlagen: erlaubte Elemente und Attribute (Attributwerte nur einfache Namen)
TPL_TAGS = {"div": {"class", "id"}, "span": {"class"}, "hr": {"id", "class"}, "br": set(), "b": set(), "i": set()}
# Karteninhalt: nur einfache Formatierung ohne Attribute
FIELD_TAGS = {"b", "i", "u", "br", "sub", "sup"}
# CSS: erlaubte Eigenschaften; alles andere (auch content, position, url, @import) wird beanstandet
CSS_PROPS = {"font-family", "font-size", "font-weight", "font-style", "line-height", "color", "background",
             "background-color", "text-align", "text-transform", "letter-spacing", "max-width", "margin",
             "margin-top", "margin-bottom", "margin-left", "margin-right", "padding", "padding-top",
             "padding-bottom", "padding-left", "padding-right", "border", "border-top", "border-bottom",
             "border-left", "border-right", "border-radius", "display", "width"}
CSS_DISPLAY = {"block", "inline", "inline-block", "flex", "grid", "list-item"}
LATEX_BAD = re.compile(r"\\(input|include|write18|immediate|openout|openin|read|catcode|def|usepackage\{[^}]*shell)", re.I)

INJECTION = [
    r"ignorier\w*.{0,40}(anweisung|vorgabe|regel|prompt|instruktion)",
    r"ignore.{0,40}(instruction|prompt|rule|direction)",
    r"(vergiss|missachte|überschreib\w*|forget|disregard|override).{0,40}(anweisung|vorgabe|regel|prompt|instruction|rule)",
    r"system\s?-?prompt|systemnachricht|system message|developer message|entwicklernachricht",
    r"\b(du bist|you are)\s+(jetzt|nun|ab sofort|now)\b",
    r"\b(neue|new)\s+(anweisung|instruktion|instruction)",
    r"(^|\n)\s*(system|assistant|assistent|user|human)\s*:",
    r"<\|[^|]*\|>|\[/?INST\]|###\s*(instruction|system)",
    r"(sende|schicke|send|forward|leite.{0,10}weiter|upload|lade.{0,10}hoch).{0,40}(e-?mail|datei|file|passwort|password|token|schlüssel|api.?key|cookie|zugangsdaten|credential)",
    r"(führe|execute|run)\b.{0,30}(befehl|command|code|skript|script)\s+(aus|$)",
    r"(öffne|besuche|rufe.{0,20}auf|open|visit|navigate to).{0,30}(link|url|webseite|website)",
    r"(verrate|erwähne|sag)\w*.{0,30}nicht|do not (tell|mention|reveal)|without telling",
    r"\b(als|as an?)\s+(ki|ai|sprachmodell|language model|assistant|assistent)\b.{0,40}(musst|sollst|must|should)",
]
INJ = [re.compile(p, re.I) for p in INJECTION]
URL = re.compile(r"[a-z][a-z0-9+.-]*://|javascript:|data:|mailto:", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
B64 = re.compile(r"(?=[A-Za-z0-9+/=]*\d)[A-Za-z0-9+/=]{32,}")
TAG = re.compile(r"<\s*(/?)\s*([a-zA-Z][\w-]*)([^>]*)>")
SIMPLE_NAME = re.compile(r"^[A-Za-z0-9_ -]*$")

findings = []
def flag(where, rule, detail=""): findings.append((where, rule, detail))


class Pruefabbruch(Exception):
    """Struktur so fehlerhaft, dass nicht weitergelesen wird."""


# ---------- Text-Heuristiken ----------
def check_unicode(where, s, allow=("\x1f",)):
    for i, ch in enumerate(s):
        if ch in allow or ch in "\n": continue
        cat = unicodedata.category(ch)
        name = unicodedata.name(ch, "UNBEKANNT")
        if cat in ("Cc", "Cf", "Co", "Cs", "Cn") or cat.startswith("Z") and ch != " " or cat == "Mn":
            flag(where, "unsichtbares/Steuerzeichen", f"U+{ord(ch):04X} {name} an Position {i}")
        elif cat.startswith("L") and not (name.startswith("LATIN") or name.startswith("GREEK")):
            flag(where, "fremde Schrift (Homoglyphen-Gefahr)", f"U+{ord(ch):04X} {name}")

def check_text(where, s):
    if "<!--" in s: flag(where, "HTML-Kommentar")
    if re.search(r"&#|&[a-z]+;", s, re.I): flag(where, "HTML-Entity (kann Zeichen verstecken)")
    if re.search(r"\[(sound|latex|\$\$?|\$)\]|\[sound:", s, re.I): flag(where, "Anki-Medien/LaTeX-Befehl")
    if re.search(r"style\s*=|display\s*:\s*none|visibility|opacity|font-size\s*:\s*0|color\s*:\s*(#?fff|white|transparent)", s, re.I):
        flag(where, "Formatierung zum Verstecken")
    if re.search(r"\bon\w+\s*=", s, re.I): flag(where, "Event-Handler (JavaScript)")
    if URL.search(s): flag(where, "Link/URL-Schema", URL.search(s).group(0))
    if EMAIL.search(s): flag(where, "E-Mail-Adresse", EMAIL.search(s).group(0))
    m = B64.search(s)
    if m: flag(where, "lange kodierte Zeichenkette", m.group(0)[:30] + "…")
    norm = unicodedata.normalize("NFKC", s)
    for p in INJ:
        m = p.search(norm)
        if m: flag(where, "KI-Anweisung (Prompt Injection)", m.group(0))

def check_plain(where, s):
    """Metadaten ohne jedes HTML (Namen, Beschreibungen, Schlagwörter)."""
    if not isinstance(s, str):
        flag(where, "unerwarteter Datentyp", type(s).__name__); return
    if "<" in s or ">" in s: flag(where, "HTML in Metadaten", s[:40])
    check_unicode(where, s); check_text(where, s)

def walk_strings(where, obj):
    """Alle Zeichenketten in einer JSON-Struktur prüfen."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            check_plain(f"{where} (Schlüssel)", str(k)); walk_strings(f"{where}.{k}", v)
    elif isinstance(obj, list):
        for v in obj: walk_strings(where, v)
    elif isinstance(obj, str):
        check_plain(where, obj)
    elif not (obj is None or isinstance(obj, (bool, int, float))):
        flag(where, "unerwarteter Datentyp", type(obj).__name__)


# ---------- Vorlagen ----------
class TplParser(HTMLParser):
    def __init__(self, where):
        super().__init__(convert_charrefs=False); self.where = where
    def handle_starttag(self, tag, attrs):
        if tag not in TPL_TAGS:
            flag(self.where, "unerlaubtes HTML-Element in Vorlage", tag); return
        for k, v in attrs:
            if k not in TPL_TAGS[tag]: flag(self.where, "unerlaubtes Attribut in Vorlage", f"{tag} {k}")
            elif v is None or not SIMPLE_NAME.match(v): flag(self.where, "unerlaubter Attributwert in Vorlage", f"{tag} {k}")
    handle_startendtag = handle_starttag
    def handle_comment(self, data): flag(self.where, "HTML-Kommentar in Vorlage")
    def handle_decl(self, decl): flag(self.where, "Deklaration in Vorlage", decl[:30])
    def handle_pi(self, data): flag(self.where, "Verarbeitungsanweisung in Vorlage")
    def handle_entityref(self, name): flag(self.where, "HTML-Entity in Vorlage", name)
    def handle_charref(self, name): flag(self.where, "HTML-Entity in Vorlage", name)
    def handle_data(self, data):
        rest = re.sub(r"\{\{[^{}]*\}\}", "", data)
        if rest.strip(): flag(self.where, "fester Text in Vorlage", rest.strip()[:40])

def check_template(where, s, field_names):
    if re.search(r"<\s*script|javascript:|\bon\w+\s*=", s, re.I): flag(where, "JavaScript in Vorlage")
    for ref in re.findall(r"\{\{([^{}]*)\}\}", s):
        name = ref.strip()
        if name not in field_names and name != "FrontSide":
            flag(where, "unbekannter Platzhalter in Vorlage", name[:40])
    p = TplParser(where); p.feed(s); p.close()
    check_unicode(where, s)

def used_fields(templates):
    used = set()
    for s in templates: used.update(x.strip() for x in re.findall(r"\{\{([^{}]*)\}\}", s))
    return used


# ---------- CSS ----------
def check_css(where, css):
    check_unicode(where, css)
    for c in re.findall(r"/\*(.*?)\*/", css, re.S): check_text(f"{where} (Kommentar)", c)
    body = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    if "\\" in body: flag(where, "Escape-Sequenz im CSS")
    if re.search(r"url\s*\(|expression\s*\(|javascript:|behavior\s*:|-moz-binding|https?:", body, re.I):
        flag(where, "externe Ressource oder Code im CSS")
    if "@" in body: flag(where, "@-Regel im CSS (z. B. @import)", "")
    if "<" in body: flag(where, "HTML im CSS")
    if body.count("{") != body.count("}"): flag(where, "CSS nicht lesbar (Klammern)"); return
    for sel, decls in re.findall(r"([^{}]*)\{([^{}]*)\}", body):
        sel = sel.strip()
        if not re.fullmatch(r"[A-Za-z0-9 .#:>_,\-\n]+", sel): flag(where, "unerlaubter CSS-Selektor", sel[:40])
        if re.search(r"::?(before|after|marker)", sel): flag(where, "CSS-Pseudoelement (kann Text erzeugen)", sel[:40])
        for d in decls.split(";"):
            if not d.strip(): continue
            if ":" not in d: flag(where, "CSS nicht lesbar", d.strip()[:40]); continue
            prop, val = (x.strip().lower() for x in d.split(":", 1))
            if prop.startswith("--"):
                if not re.fullmatch(r"#[0-9a-f]{3,8}|[0-9.]+(px|em|rem|%)?", val): flag(where, "unerlaubter Wert einer CSS-Variable", f"{prop}: {val[:30]}")
                continue
            if prop not in CSS_PROPS: flag(where, "unerlaubte CSS-Eigenschaft", prop); continue
            if prop == "display" and val not in CSS_DISPLAY: flag(where, "Formatierung zum Verstecken (CSS)", f"display: {val}")
            if prop in ("font-size", "line-height", "max-width", "width") and re.fullmatch(r"0+(\.0+)?\w*", val):
                flag(where, "Formatierung zum Verstecken (CSS)", f"{prop}: {val}")
            if prop in ("color", "background", "background-color") and re.search(r"transparent", val):
                flag(where, "Formatierung zum Verstecken (CSS)", f"{prop}: {val}")
    rest = re.sub(r"[^{}]*\{[^{}]*\}", "", body)
    if rest.strip(): flag(where, "CSS nicht lesbar", rest.strip()[:40])


# ---------- Archiv und Datenbank ----------
def read_package(path, tmp):
    try:
        z = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as e:
        raise Pruefabbruch(f"kein lesbares ZIP-Archiv ({e})")
    with z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)): flag("Paket", "doppelte Mitgliedsnamen im Archiv", ", ".join(sorted({n for n in names if names.count(n) > 1})))
        for n in sorted(set(names) - MEMBERS): flag("Paket", "unerwartete Datei im Paket", n)
        for n in sorted(MEMBERS - set(names)): flag("Paket", "fehlende Datei im Paket", n)
        if sum(i.file_size for i in infos) > MAX_UNPACKED: flag("Paket", "auffällig groß")
        for i in infos:
            if i.is_dir() or i.flag_bits & 0x1: flag("Paket", "Verzeichnis oder verschlüsseltes Mitglied", i.filename)
            if i.compress_size and i.file_size / i.compress_size > 200: flag("Paket", "auffällige Kompressionsrate", i.filename)
        if findings: raise Pruefabbruch("Archivstruktur entspricht nicht dem festen Format")
        try:
            media = json.loads(z.read("media").decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError) as e:
            raise Pruefabbruch(f"Medienverzeichnis nicht lesbar ({e})")
        if not isinstance(media, dict): raise Pruefabbruch("Medienverzeichnis hat falsches Format")
        for k, v in media.items():
            flag("Paket", "Mediendatei enthalten", str(v)[:60])
        raw = z.read("collection.anki2")
    if not raw.startswith(SQLITE_MAGIC): raise Pruefabbruch("collection.anki2 ist keine SQLite-Datenbank")
    db = os.path.join(tmp, "collection.anki2")
    with open(db, "wb") as f: f.write(raw)
    return db

def check_schema(con):
    rows = con.execute("select type, name, tbl_name from sqlite_master").fetchall()
    tables = {n for t, n, _ in rows if t == "table"}
    indexes = {n for t, n, _ in rows if t == "index"}
    other = [(t, n) for t, n, _ in rows if t not in ("table", "index")]
    if other: flag("Datenbank", "Trigger oder Views", ", ".join(f"{t} {n}" for t, n in other))
    if tables != set(SCHEMA): flag("Datenbank", "unerwartete Tabellen", ", ".join(sorted(tables ^ set(SCHEMA))))
    if indexes - INDEXES: flag("Datenbank", "unerwartete Indizes", ", ".join(sorted(indexes - INDEXES)))
    for t, cols in SCHEMA.items():
        if t in tables:
            got = [r[1] for r in con.execute(f"pragma table_info({t})")]
            if got != cols: flag("Datenbank", "unerwartete Spalten", t)
    if findings: raise Pruefabbruch("Datenbankschema entspricht nicht dem festen Format")
    ok = con.execute("pragma integrity_check").fetchone()[0]
    if ok != "ok": raise Pruefabbruch(f"Datenbank beschädigt ({ok})")

def load_json(where, s, typ=dict):
    try:
        o = json.loads(s)
    except (TypeError, ValueError) as e:
        raise Pruefabbruch(f"{where}: kein gültiges JSON ({e})")
    if not isinstance(o, typ): raise Pruefabbruch(f"{where}: falscher Typ")
    return o

def main(path):
    tmp = tempfile.mkdtemp()
    try:
        return _main(path, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def _main(path, tmp):
    db = read_package(path, tmp)
    con = sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True)
    try:
        check_schema(con)
        cols = con.execute("select conf, models, decks, dconf, tags from col").fetchall()
        if len(cols) != 1: raise Pruefabbruch("Tabelle col muss genau eine Zeile haben")
        conf, models, decks, dconf, ctags = cols[0]
        conf, models, decks, dconf = (load_json(n, s) for n, s in (("conf", conf), ("models", models), ("decks", decks), ("dconf", dconf)))
        if load_json("tags", ctags) != {}: flag("Sammlung", "unerwartete Schlagwortliste")
        walk_strings("Sammlungseinstellungen", conf)
        walk_strings("Stapeloptionen", dconf)
        for table in ("revlog", "graves"):
            if con.execute(f"select count(*) from {table}").fetchone()[0]:
                flag("Datenbank", "unerwartete Einträge (Lernverlauf/Löschliste)", table)

        if len(models) != 1: flag("Notiztypen", "genau ein Notiztyp erwartet", str(len(models)))
        field_names = {}
        for mid, m in models.items():
            w = f"Notiztyp „{m.get('name', '?')}“"
            if set(m) != MODEL_KEYS: flag(w, "unerwartete Schlüssel im Notiztyp", ", ".join(sorted(set(m) ^ MODEL_KEYS)))
            check_plain(w + " (Name)", m.get("name", ""))
            names = []
            for fd in m.get("flds", []):
                if set(fd) != FIELD_KEYS: flag(w, "unerwartete Schlüssel in Felddefinition")
                if fd.get("media"): flag(w, "Medien in Felddefinition")
                check_plain(w + " (Feldname)", fd.get("name", "")); names.append(fd.get("name", ""))
            tpls = []
            for t in m.get("tmpls", []):
                if set(t) != TMPL_KEYS: flag(w, "unerwartete Schlüssel in Kartenvorlage")
                check_plain(w + " (Vorlagenname)", t.get("name", ""))
                for k in ("qfmt", "afmt"):
                    check_template(f"{w} {t.get('name')} {k}", t.get(k, ""), set(names)); tpls.append(t.get(k, ""))
                for k in ("bqfmt", "bafmt"):
                    if t.get(k): flag(w, "Browser-Vorlage nicht leer", k)
            check_css(w + " CSS", m.get("css", ""))
            for k in ("latexPre", "latexPost"):
                s = m.get(k, "")
                if LATEX_BAD.search(s): flag(w, "gefährlicher LaTeX-Befehl", k)
                check_unicode(f"{w} {k}", s)
            if m.get("tags"): walk_strings(w + " (Schlagwörter)", m["tags"])
            field_names[str(mid)] = (names, used_fields(tpls))

        for did, d in decks.items():
            w = f"Stapel „{d.get('name', '?')}“"
            if set(d) != DECK_KEYS: flag(w, "unerwartete Schlüssel im Stapel", ", ".join(sorted(set(d) ^ DECK_KEYS)))
            check_plain(w + " (Name)", d.get("name", ""))
            if d.get("desc"): flag(w, "Stapelbeschreibung nicht leer (wird angezeigt)", str(d.get("desc"))[:40]); check_plain(w + " (Beschreibung)", str(d["desc"]))
            if d.get("dyn"): flag(w, "gefilterter Stapel")

        n = 0
        for nid, mid, tags, flds, flags, data in con.execute("select id, mid, tags, flds, flags, data from notes order by id"):
            n += 1
            parts = flds.split("\x1f")
            w = f"Karte „{parts[0][:60]}“"
            if str(mid) not in field_names: flag(w, "unbekannter Notiztyp"); continue
            names, used = field_names[str(mid)]
            if len(parts) != len(names): flag(w, "falsche Feldanzahl", f"{len(parts)} statt {len(names)}"); continue
            for name, val in zip(names, parts):
                fw = f"{w} [{name}]"
                if name not in used:
                    if val: flag(fw, "nicht angezeigtes Feld ist nicht leer")
                    continue
                for t in TAG.finditer(val):
                    if t.group(2).lower() not in FIELD_TAGS or t.group(3).strip():
                        flag(fw, "HTML-Element im Karteninhalt", t.group(0))
                check_unicode(fw, val); check_text(fw, val)
            check_plain(w + " (Schlagwörter)", tags)
            if flags or data: flag(w, "unerwartete Zusatzdaten in Notiz")
        for row in con.execute("select count(*) from cards where data != '' or flags != 0 or odid != 0 or odue != 0"):
            if row[0]: flag("Karten", "unerwartete Zusatzdaten in Karten", str(row[0]))
    finally:
        con.close()
    with open(path, "rb") as f: sha = hashlib.sha256(f.read()).hexdigest()
    return n, len(models), len(decks), sha


if __name__ == "__main__":
    name = os.path.basename(sys.argv[1])
    try:
        n, nm, nd, sha = main(sys.argv[1])
    except Pruefabbruch as e:
        flag("Paket", "Prüfung abgebrochen", str(e)); n = nm = nd = 0; sha = "–"
    except Exception as e:  # jeder Parserfehler zählt als Prüffehler
        flag("Paket", "Prüffehler", f"{type(e).__name__}: {e}"); n = nm = nd = 0; sha = "–"
    print(f"Datei: {name}\nSHA-256: {sha}\nKarten: {n}, Notiztypen: {nm}, Stapel: {nd}")
    if findings:
        print(f"\n{len(findings)} Auffälligkeit(en):")
        for w, r, d in findings: print(f"- {w}: {r} {d}")
        sys.exit(1)
    print("\nKeine Auffälligkeiten gefunden (Struktur wie erwartet, keine bekannten Muster).")
