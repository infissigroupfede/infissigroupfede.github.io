"""Fotografa il sito WordPress attuale in dati/riferimento.json: è il termine di paragone di confronta.py.
Uso, dalla cartella del sito:  python3 _sorgenti/transizione/scarica.py [CARTELLA_HTML]
Con CARTELLA_HTML conserva anche le pagine originali. Da rilanciare subito prima della messa online.
"""
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

SITO = "https://infissigroup.com"
DATI = Path(__file__).resolve().parent / "dati" / "riferimento.json"
VUOTI = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
FUORI = {"script", "style", "noscript", "svg", "nav", "header", "footer", "form", "dialog", "iframe", "template"}
BLOCCO = {"address", "article", "blockquote", "dd", "details", "div", "dl", "dt", "figcaption", "figure", "h1", "h2", "h3", "h4", "h5", "h6",
          "li", "main", "ol", "p", "section", "summary", "table", "td", "th", "tr", "ul"}
NOTI = {"h1", "h2", "h3", "h4", "h5", "h6", "li", "p", "summary", "td", "th", "figcaption", "blockquote"}
WIDGET_ARTICOLO = {"theme-post-title.default", "theme-post-content.default"}


class Nodo:
    def __init__(self, tag, attr=(), padre=None):
        self.tag, self.attr, self.padre, self.figli = tag, dict(attr), padre, []

    def tutti(self):
        yield self
        for f in self.figli:
            if isinstance(f, Nodo): yield from f.tutti()


class Albero(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.radice = self.qui = Nodo("radice")
        self.feed(html); self.close()

    def handle_starttag(self, tag, attr):
        if tag == "p" and self.qui.tag == "p": self.qui = self.qui.padre
        n = Nodo(tag, attr, self.qui); self.qui.figli.append(n)
        if tag not in VUOTI: self.qui = n

    def handle_startendtag(self, tag, attr): self.qui.figli.append(Nodo(tag, attr, self.qui))

    def handle_endtag(self, tag):
        n = self.qui
        while n.padre and n.tag != tag: n = n.padre
        if n.padre: self.qui = n.padre

    def handle_data(self, testo): self.qui.figli.append(testo)


def pulito(t):
    return re.sub(r"\s+", " ", re.sub("[\u200b\u200c\u200d\ufeff\u00ad]", "", t)).strip()


def indirizzo(href):
    """Indirizzo interno senza dominio, con barra finale e senza ancora; gli esterni restano interi."""
    href = (href or "").strip()
    u = urlsplit(href)
    if u.scheme in ("http", "https") and u.netloc.removeprefix("www.") != "infissigroup.com": return href
    if u.scheme not in ("", "http", "https") or not u.path.startswith("/") and not u.netloc: return ""
    p = re.sub("/{2,}", "/", unquote(u.path)) or "/"
    return p if p.endswith("/") or "." in p.rsplit("/", 1)[-1] else p + "/"


def zone(radice):
    """Le parti della pagina che contano: <main> nel sito nuovo, il contenuto Elementor nel WordPress."""
    tipi = [(n.attr.get("data-elementor-type"), n) for n in radice.tutti() if "data-elementor-type" in n.attr]
    for tipo in ("single-post", "archive", "wp-page", "wp-post"):
        for t, n in tipi:
            if t != tipo: continue
            if tipo != "single-post": return [n]
            return [w for w in n.tutti() if w.attr.get("data-widget_type") in WIDGET_ARTICOLO
                    and not any(p.attr.get("data-elementor-type") == "loop-item" for p in antenati(w))]
    return [n for n in radice.tutti() if n.tag == "main"][:1]


def antenati(n):
    while n.padre: n = n.padre; yield n


def estrai(html):
    radice = Albero(html).radice
    meta = {(n.attr.get("name") or n.attr.get("property") or "").lower(): n.attr.get("content") or "" for n in radice.tutti() if n.tag == "meta"}
    titolo = next((n for n in radice.tutti() if n.tag == "title"), None)
    canonical = next((n.attr.get("href", "") for n in radice.tutti() if n.tag == "link" and n.attr.get("rel") == "canonical"), "")
    data = lambda k: (re.search(rf'"{k}"\s*:\s*"([^"]+)"', html) or [None, ""])[1]
    link, immagini, grezzi = [], [], []          # grezzi: [tipo, html, testo, nascosto]
    corrente = {"tipo": "testo", "html": "", "testo": "", "nascosto": False}

    def chiudi(tipo="testo", nascosto=False):
        t = pulito(corrente["testo"])
        if re.search(r"\w", t): grezzi.append([corrente["tipo"], pulito(re.sub(r"<(\w+)[^>]*>\s*</\1>", "", corrente["html"])), t, corrente["nascosto"]])
        corrente.update(tipo=tipo, html="", testo="", nascosto=nascosto)

    def visita(n, tipo, nascosto):
        for f in n.figli:
            if isinstance(f, str):
                corrente["testo"] += f; corrente["html"] += escape(f, quote=False); continue
            if f.tag in FUORI or "data-correlati" in f.attr: continue   # gli articoli correlati sono esclusi anche nel WordPress
            if f.tag == "br": corrente["testo"] += " "; corrente["html"] += " "; continue
            if f.tag == "img":
                src = f.attr.get("data-src") or f.attr.get("src") or ""
                if "googleusercontent.com" in src or "trustindex.io" in src: continue   # volti e stelle del widget recensioni
                immagini.append([src, f.attr.get("alt")])
                chiudi(tipo, nascosto); grezzi.append(["img", src, "", nascosto]); continue
            nasc = nascosto or "elementor-hidden-desktop" in (f.attr.get("class") or "")
            if f.tag in BLOCCO:
                t = f.tag if f.tag in NOTI else tipo
                chiudi(t, nasc); visita(f, t, nasc); chiudi(tipo, nascosto); continue
            segno = {"b": "strong", "strong": "strong", "i": "em", "em": "em", "a": "a"}.get(f.tag)
            if segno == "a":
                href = indirizzo(f.attr.get("href"))
                inizio = len(corrente["testo"])
                corrente["html"] += f'<a href="{escape(href)}">' if href else ""
                visita(f, tipo, nasc)
                corrente["html"] += "</a>" if href else ""
                if href: link.append([pulito(corrente["testo"][inizio:]), href])
            elif segno:
                corrente["html"] += f"<{segno}>"; visita(f, tipo, nasc); corrente["html"] += f"</{segno}>"
            else: visita(f, tipo, nasc)

    for z in zone(radice): visita(z, "testo", False); chiudi()
    # Il WordPress ripete gli stessi blocchi per computer e telefono e nei caroselli: ne resta uno.
    visibili = {t for _, _, t, nasc in grezzi if not nasc}
    visti, blocchi, testi = set(), [], []
    for tipo, h, t, nasc in grezzi:
        if tipo == "img":
            if h not in visti: blocchi.append(["img", h]); visti.add(h)
            continue
        if (nasc and t in visibili) or ((nasc or len(t.split()) >= 6) and t in visti): continue
        visti.add(t); blocchi.append([tipo, h]); testi.append([tipo, t])
    unici = []
    for x in link:
        if x not in unici: unici.append(x)
    return {
        "titolo": pulito("".join(f for f in titolo.figli if isinstance(f, str))) if titolo else "",
        "descrizione": pulito(meta.get("description", "")), "canonical": unquote(canonical), "robots": meta.get("robots", ""),
        "h1": [t for k, t in testi if k == "h1"], "titoletti": [[k, t] for k, t in testi if re.fullmatch("h[2-6]", k)],
        "testo": "\n".join(t for _, t in testi), "link": unici, "immagini": immagini,
        "pubblicato": data("datePublished"), "modificato": data("dateModified"), "blocchi": blocchi,
    }


def leggi(url):
    richiesta = urllib.request.Request(quote(unescape(url), safe=":/%?=&"), headers={"User-Agent": "Mozilla/5.0 (compatible; site-audit)"})
    for prova in range(3):
        try: return urllib.request.urlopen(richiesta, timeout=60).read().decode("utf8", "replace")
        except OSError:
            if prova == 2: raise
            time.sleep(3)


def main():
    mappe = re.findall(r"<loc>(.*?)</loc>", leggi(f"{SITO}/sitemap_index.xml"))
    indirizzi = [u for m in mappe for u in re.findall(r"<loc>(https?://[^<]+/)</loc>", leggi(m))]
    with ThreadPoolExecutor(4) as ex: pagine = list(ex.map(leggi, indirizzi))
    if len(sys.argv) > 1:
        cartella = Path(sys.argv[1]); cartella.mkdir(parents=True, exist_ok=True)
        for i, h in enumerate(pagine): (cartella / f"{i:03}.html").write_text(h, encoding="utf8")
    foto = {unquote(urlsplit(u).path): estrai(h) for u, h in zip(indirizzi, pagine)}
    DATI.parent.mkdir(exist_ok=True)
    DATI.write_text(json.dumps(foto, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
    print(f"{len(foto)} pagine in {DATI.name}, {DATI.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
