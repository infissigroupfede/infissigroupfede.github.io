"""Grafica delle pagine di transizione: unisce i contenuti ai componenti di assets/sito.css.
Testata, menu, footer, preventivatore e cookie stanno in parti/inizio.html e parti/fine.html.
"""
import json
import re
from html import escape
from pathlib import Path

from PIL import Image

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
SITO = "https://infissigroup.com"
INIZIO = (QUI / "parti" / "inizio.html").read_text(encoding="utf8")
FINE = (QUI / "parti" / "fine.html").read_text(encoding="utf8")
CONTATTI = "/contatti/"
OG = "/assets/img/og/anteprima-home-quadrata.jpg"
MISURE = {
    "larga": "(min-width: 1440px) 91vw, 92vw", "colonna": "(min-width: 1440px) 34vw, (min-width: 1024px) 36vw, 92vw",
    "galleria": "(min-width: 1024px) 30vw, 46vw", "scheda": "(min-width: 1024px) 22vw, (min-width: 768px) 30vw, 30vw",
}


def attr(t): return escape(t, quote=True)


def foto(f, misura, classe="media", subito=False):
    """f: {"file": "/assets/img/…/nome" senza larghezza, "alt": "…"}. Usa tutte le larghezze presenti."""
    base = RADICE / f["file"].lstrip("/")
    larghezze = sorted((int(m[1]), p) for p in base.parent.glob(base.name + "-*.webp") if (m := re.fullmatch(re.escape(base.name) + r"-(\d+)\.webp", p.name)))
    if not larghezze: raise SystemExit(f"foto mancante: {f['file']}")
    massima = larghezze[-1][1]
    w, h = Image.open(massima).size
    insieme = ", ".join(f"{f['file']}-{n}.webp {n}w" for n, _ in larghezze)
    src = next((n for n, _ in larghezze if n >= (1536 if misura == "larga" else 768)), larghezze[-1][0])
    carica = 'loading="eager" fetchpriority="high"' if subito else 'loading="lazy"'
    return (f'<img class="{classe}" src="{f["file"]}-{src}.webp" srcset="{insieme}" sizes="{MISURE[misura]}" width="{w}" height="{h}" '
            f'alt="{attr(f["alt"])}" {carica} decoding="async">')


MARCHI = json.loads((QUI / "parti" / "marchi.json").read_text(encoding="utf8"))


def marchio(m):
    """m: nome in parti/marchi.json, oppure lista di nomi; [nome, link] per il collegamento al produttore."""
    pezzi = []
    for x in m:
        nome, link = (x, None) if isinstance(x, str) else x
        f = MARCHI[nome]
        img = f'<img src="{f["file"]}" width="{f["larghezza"]}" height="{f["altezza"]}" alt="{attr(f["nome"])}" decoding="async">'
        pezzi.append(f'<a href="{attr(link)}">{img}</a>' if link else img)
    return f'<p class="brandline">{"".join(pezzi)}</p>'


def testi(b, primo_grande=True):
    return "\n        ".join(f'<p{" class=" + chr(34) + "lead" + chr(34) if primo_grande and i == 0 else ""}>{t}</p>' for i, t in enumerate(b.get("testi", [])))


def bottone(b, classe):
    if not b.get("bottone"): return ""
    categoria = f' data-category="{b["categoria"]}"' if b.get("categoria") else ""
    return f'<a class="btn {classe}" href="{b.get("link", CONTATTI)}"{"" if b.get("link") else " data-quote" + categoria}>{b["bottone"]}</a>'


def azioni(b, classe="btn--secondary", stile=""):
    """Bottone di preventivo ("bottone", "categoria") e collegamenti ("collegamenti": [[testo, indirizzo]])."""
    dentro = bottone(b, classe) + "".join(f'<a class="link" href="{attr(h)}">{t}</a>' for t, h in b.get("collegamenti", []))
    return f'<div class="actions"{stile}>{dentro}</div>' if dentro else ""


def testata(b, d, i):
    media = f'''
    <div class="container page-head__media">
      {foto(b["foto"], "larga", subito=True)}
    </div>''' if b.get("foto") else ""
    return f'''  <section class="page-head" aria-labelledby="page-title">
    <div class="container grid page-head__grid">
      <h1 id="page-title"{' style="font-size:var(--fs-h2)"' if len(d["h1"]) > 60 else ""}>{b.get("h1_html") or escape(d["h1"], quote=False)}</h1>
      <div class="page-head__lead stack">
        {testi(b)}
        {marchio(b["marchi"]) if b.get("marchi") else ""}
        {azioni(b, "btn--primary")}
      </div>
    </div>{media}
  </section>'''


SOTTO = ' style="margin-top:var(--space-32)"'
SFONDI = {None: "section", "calce": "section section--calce", "unita": "section section--flush"}


def testo(b, d, i):
    """Titolo (ed eventuale foto) a sinistra, testo a destra. "fondo": "calce" per lo sfondo chiaro.
    "etichetta": testo o lista di testi sopra il titolo. "sottotitolo": H3 sopra il testo."""
    etichette = [b["etichetta"]] if isinstance(b.get("etichetta"), str) else b.get("etichetta", [])
    sinistra = [f'<p>{" ".join(f"<span class=" + chr(34) + "tag" + chr(34) + f">{e}</span>" for e in etichette)}</p>' if etichette else "", f'<h2{"" if b.get("foto") or b.get("etichetta") else " class=" + chr(34) + "attach" + chr(34)} id="s{i}">{b["titolo"]}</h2>',
                f'<div class="model__media">{foto(b["foto"], "colonna")}</div>' if b.get("foto") else ""]
    punti = f'<ul class="feats">{"".join(f"<li>{p}</li>" for p in b["punti"])}</ul>' if b.get("punti") else ""
    destra = "\n        ".join(x for x in (f'<h3>{b["sottotitolo"]}</h3>' if b.get("sottotitolo") else "", testi(b), punti, azioni(b)) if x)
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container grid split">
      <div class="split__a stack">
        {(chr(10) + " " * 8).join(x for x in sinistra if x)}
      </div>
      <div class="split__b prose">
        {destra}
      </div>
    </div>
  </section>'''


def galleria(b, d, i):
    """Foto in griglia: "foto": [{"file", "alt", "didascalia"?}]. La prima è più larga."""
    def voce(n, f):
        img = foto(f, "galleria")
        if n == 0 and len(b["foto"]) % 3 != 0: img = f'<div class="gallery__frame">{img}</div>'
        return f'<li><figure>{img}{"<figcaption>" + f["didascalia"] + "</figcaption>" if f.get("didascalia") else ""}</figure></li>'
    larga = " gallery--lead" if len(b["foto"]) % 3 != 0 else ""
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container">
      <div class="section-head">
        <h2 class="attach" id="s{i}">{b["titolo"]}</h2>
        {testi(b)}
      </div>
      <ul class="gallery{larga}">
        {(chr(10) + " " * 8).join(voce(n, f) for n, f in enumerate(b["foto"]))}
      </ul>
      {azioni(b, stile=SOTTO)}
    </div>
  </section>'''


def aree(b, d, i):
    """Schede con foto che portano ad altre pagine: "voci": [{"nome", "link", "foto", "testo"?}]"""
    n = len(b["voci"])
    colonne = " areas--two" if n in (2, 4) and not b.get("strette") else " areas--4" if n % 4 == 0 else ""
    larghe = " areas--wide" if colonne == " areas--two" else ""
    misura = "colonna" if larghe else "scheda"
    voci = "\n        ".join(f'''<li class="area">
          <div class="area__media">{foto(v["foto"], misura)}</div>
          <{b.get("livello", "h3")} class="area__name"><a class="area__link" href="{v["link"]}">{v["nome"]}</a></{b.get("livello", "h3")}>
          {"<p class=" + chr(34) + "area__desc" + chr(34) + ">" + v["testo"] + "</p>" if v.get("testo") else ""}
        </li>''' for v in b["voci"])
    testa = f'''<div class="section-head">
        <h2 class="attach" id="s{i}">{b["titolo"]}</h2>
        {testi(b)}
      </div>''' if b.get("titolo") else ""
    etichetta = f'aria-labelledby="s{i}"' if b.get("titolo") else f'aria-label="{attr(b["nome"])}"'
    return f'''  <section class="{SFONDI[b.get("fondo")]}" {etichetta}>
    <div class="container">
      {testa}
      <ul class="areas{larghe}{colonne}">
        {voci}
      </ul>
      {azioni(b, stile=SOTTO)}
    </div>
  </section>'''


STELLE = '<span class="stars">' + '<svg aria-hidden="true"><use href="#i-star"/></svg>' * 5 + "</span>"


def recensioni(b, d, i):
    """"voci": [[nome, testo]], "media", "nota", "link", "tutte": le recensioni già sul sito, con le stesse parole."""
    voci = "\n        ".join(f'''<li class="review"><figure>
          <div class="review__top">{STELLE}</div>
          <blockquote><p>{t}</p></blockquote>
          <figcaption><img class="g-logo" src="/assets/img/google-g.svg" width="18" height="18" alt=""><span class="review__name">{n}</span></figcaption>
        </figure></li>''' for n, t in b["voci"])
    return f'''  <section class="{SFONDI[b.get("fondo")]}" id="recensioni" aria-labelledby="s{i}">
    <div class="container">
      <div class="section-head reviews-head">
        <h2 class="attach" id="s{i}">{b["titolo"]}</h2>
        <div class="rating">
          <p class="rating__score"><span class="rating__num">{b["media"]}</span> <span class="rating__of">su 5</span></p>
          <div class="rating__meta">{STELLE}<p class="rating__count">{b["nota"]}</p><p class="rating__count"><a class="rating__link" href="{attr(b["link"])}">{b["tutte"]}</a></p></div>
        </div>
      </div>
      <ul class="reviews" id="reviews-list" tabindex="0" aria-label="Recensioni dei clienti, scorri per vederle tutte">
        {voci}
      </ul>
    </div>
  </section>'''


def invito(b, d, i):
    return f'''  <section class="cta-band on-ink" aria-labelledby="s{i}">
    <div class="container grid cta-band__inner">
      <h2 id="s{i}">{b["titolo"]}</h2>
      <div class="cta-band__aside">
        {testi(b, primo_grande=False)}
        {bottone(b, "btn--on-ink")}
      </div>
    </div>
  </section>'''


BLOCCHI = {"testata": testata, "testo": testo, "galleria": galleria, "aree": aree, "recensioni": recensioni, "invito": invito}


def dati_strutturati(d):
    url = SITO + d["percorso"]
    tappe = [["Home", "/"]] + d["briciole"]
    grafo = [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": nome, "item": SITO + (dove or d["percorso"])} for n, (nome, dove) in enumerate(tappe, 1)]},
        {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": d["titolo"], "description": d["descrizione"], "inLanguage": "it", "isPartOf": {"@id": SITO + "/#sito"}},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False, indent=2).replace("</", "<\\/")


def corrente(html, percorso): return html.replace(f'<a href="{percorso}">', f'<a href="{percorso}" aria-current="page">')


def pagina(d):
    """d: percorso, titolo, descrizione, h1, briciole [[nome, indirizzo o None]], blocchi, og?, css? [nomi in assets/]"""
    url, titolo, descrizione = SITO + d["percorso"], attr(d["titolo"]), attr(d["descrizione"])
    briciole = "".join(f'<li><a href="{dove}">{nome}</a></li>' if dove else f'<li><span aria-current="page">{nome}</span></li>' for nome, dove in [["Home", "/"]] + d["briciole"])
    stili = "\n".join(f'<link rel="stylesheet" href="/assets/{c}">' for c in ["sito.css", *d.get("css", []), "accessibilita.css"])
    corpo = "\n\n".join(re.sub(r"\n\s*\n", "\n", BLOCCHI[b["tipo"]](b, d, i)) for i, b in enumerate(d["blocchi"], 1))
    return f'''<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(d["titolo"], quote=False)}</title>
<meta name="description" content="{descrizione}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Infissi Group">
<meta property="og:locale" content="it_IT">
<meta property="og:title" content="{titolo}">
<meta property="og:description" content="{descrizione}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITO}{d.get("og", OG)}">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/inter-tight-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<script>document.documentElement.classList.add("js");</script>
<script type="application/ld+json">
{dati_strutturati(d)}
</script>
{stili}
<script>try{{var a=localStorage.getItem("ig-a11y");if(a)document.documentElement.className+=" "+a}}catch(e){{}}</script>
<script src="/assets/accessibilita.js" defer></script>
<script src="/assets/newsletter.js" defer></script>
</head>
{corrente(INIZIO, d["percorso"])}
<main id="main" tabindex="-1">
  <nav class="container breadcrumb" aria-label="Percorso">
    <ol>{briciole}</ol>
  </nav>
{corpo}
</main>

{corrente(FINE, d["percorso"])}'''
