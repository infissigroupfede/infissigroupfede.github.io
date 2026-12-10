"""Uniforma la tipografia del testo visibile: apostrofi ’, puntini …, virgolette (IT « », EN “ ”),
virgola fuori dalle virgolette, unità (W/m²K, spazio prima di °C e €). Non tocca script, stili, commenti, URL.
Usato da realizzazioni/genera.py e lanciabile da solo su tutto il sito."""

import pathlib, re, sys, json, collections, time
L = "A-Za-zÀ-ÖØ-öø-ÿ"
NB = " "
stats = collections.Counter()

def common(t, lang, attr=False):
    o = t
    t = re.sub(rf"(?<=[{L}])(?:'|&#x27;|&#39;)(?=[{L}])", "’", t)
    t = re.sub(r"(?<=[\s(])(?:'|&#x27;|&#39;)(?=\d\d\b)", "’", t)          # anni '70
    if lang == "en":
        t = re.sub(r"(?<=s)(?:'|&#x27;|&#39;)(?=[\s,.;:)])", "’", t)       # customers'
    t = re.sub(r"(?<!\.)\.\.\.(?!\.)", "…", t)
    if lang == "it":
        t = t.replace("“", "«").replace("”", "»")
        t = re.sub(r",»", "»,", t)
        t = re.sub(r"W/m2K", "W/m²K", t); t = re.sub(r"W/m2(?![0-9²])", "W/m²", t)
        t = re.sub(r"(?<=\d)\.(?=\d\s?W/m²)", ",", t)
        t = re.sub(r"(?<=\d)€", NB + "€", t)
    else:
        t = t.replace("«", "“").replace("»", "”")
        t = re.sub(r",”", "”,", t)
    t = re.sub(r"(?<=\d) ?°C", NB + "°C", t)
    if t != o: stats["mod"] += 1
    return t

TOKEN = re.compile(r"<!--.*?-->|<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<[^>]+>|[^<]+", re.S)
ATTRS = ("alt", "title", "aria-label", "data-caption", "placeholder")
def fix_tag(tag, lang):
    def rep(m):
        name, q, val = m.group(1), m.group(2), m.group(3)
        if name.lower() in ATTRS:
            return f'{name}={q}{common(val, lang, True)}{q}'
        return m.group(0)
    t = re.sub(r'\b([a-zA-Z-]+)=(["\'])(.*?)\2', rep, tag)
    if re.match(r'<meta\b', tag) and re.search(r'(name|property)="(description|og:title|og:description|og:image:alt|twitter:[a-z:]+)"', tag):
        t = re.sub(r'(content=")([^"]*)(")', lambda m: m.group(1) + common(m.group(2), lang, True) + m.group(3), t)
    return t

def fix_html(s, lang):
    out = []; in_title = False
    for m in TOKEN.finditer(s):
        tok = m.group(0)
        if tok.startswith("<!--") or tok.startswith("<style"):
            out.append(tok)
        elif tok.startswith("<script"):
            if 'application/ld+json' in tok[:80]:
                # solo dentro le stringhe JSON: apostrofi, puntini, virgolette tipografiche
                tok = re.sub(r'"((?:[^"\\]|\\.)*)"', lambda mm: '"' + (common(mm.group(1), lang) if not mm.group(1).startswith(("http", "@", "/")) else mm.group(1)) + '"', tok)
            out.append(tok)
        elif tok.startswith("<"):
            out.append(fix_tag(tok, lang))
        else:
            out.append(common(tok, lang))
    return "".join(out)


def lang_of(s):
    return "en" if '<html lang="en"' in s else "it"


if __name__ == "__main__":
    # Uso: python -I _sorgenti/tipografia.py [--dry]  (dalla radice del sito)
    ROOT = pathlib.Path(__file__).resolve().parents[1]; DRY = "--dry" in sys.argv
    files = []
    for p in ROOT.rglob("index.html"):
        if ".git" in p.parts or "_sorgenti" in p.parts or "api" in p.parts: continue
        s = p.read_bytes().decode("utf-8")
        if 'http-equiv="refresh"' in s: continue
        lang = "en" if '<html lang="en"' in s else "it"
        n = fix_html(s, lang)
        # controllo: nessun cambiamento fuori dal testo (stesso numero di tag e stessi URL)
        assert len(re.findall(r"<[a-zA-Z]", n)) == len(re.findall(r"<[a-zA-Z]", s)), p
        assert re.findall(r'(?:href|src)="[^"]*"', n) == re.findall(r'(?:href|src)="[^"]*"', s), p
        if n != s:
            files.append(p)
            if not DRY:
                for i in range(5):
                    try: p.write_bytes(n.encode("utf-8")); break
                    except OSError: time.sleep(0.5)
    print("file modificati:", len(files), "| segmenti modificati:", stats["mod"])
    
