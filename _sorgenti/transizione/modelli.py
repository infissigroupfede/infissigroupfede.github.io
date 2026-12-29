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
MISURE = {"larga": "(min-width: 1440px) 91vw, 92vw", "colonna": "(min-width: 1440px) 34vw, (min-width: 1024px) 36vw, 92vw"}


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


def marchio(m):
    """m: {"file": "/assets/img/partner/…", "nome", "larghezza", "altezza", "link"?, "etichetta"?}"""
    img = f'<img src="{m["file"]}" width="{m["larghezza"]}" height="{m["altezza"]}" alt="{attr(m["nome"])}" decoding="async">'
    if m.get("link"): img = f'<a href="{attr(m["link"])}">{img}</a>'
    etichetta = f'<span class="brandline__label">{m["etichetta"]}</span>' if m.get("etichetta") else ""
    return f'<p class="brandline">{etichetta}{img}</p>'


def testi(b, primo_grande=True):
    return "\n        ".join(f'<p{" class=" + chr(34) + "lead" + chr(34) if primo_grande and i == 0 else ""}>{t}</p>' for i, t in enumerate(b.get("testi", [])))


def bottone(b, classe):
    if not b.get("bottone"): return ""
    categoria = f' data-category="{b["categoria"]}"' if b.get("categoria") else ""
    return f'<a class="btn {classe}" href="{b.get("link", CONTATTI)}"{"" if b.get("link") else " data-quote" + categoria}>{b["bottone"]}</a>'


def testata(b, d, i):
    media = f'''
    <div class="container page-head__media">
      {foto(b["foto"], "larga", subito=True)}
    </div>''' if b.get("foto") else ""
    return f'''  <section class="page-head" aria-labelledby="page-title">
    <div class="container grid page-head__grid">
      <h1 id="page-title">{escape(d["h1"], quote=False)}</h1>
      <div class="page-head__lead stack">
        {testi(b)}
        {marchio(b["marchio"]) if b.get("marchio") else ""}
      </div>
    </div>{media}
  </section>'''


def testo(b, d, i):
    """Titolo (ed eventuale foto) a sinistra, testo a destra. "fondo": "calce" per lo sfondo chiaro."""
    sezione = {"calce": "section section--calce", "unita": "section section--flush"}.get(b.get("fondo"), "section")
    sinistra = [f'<span class="tag model__brand">{b["etichetta"]}</span>' if b.get("etichetta") else "", f'<h2{"" if b.get("foto") or b.get("etichetta") else " class=" + chr(34) + "attach" + chr(34)} id="s{i}">{b["titolo"]}</h2>',
                f'<div class="model__media">{foto(b["foto"], "colonna")}</div>' if b.get("foto") else ""]
    punti = f'<ul class="feats">{"".join(f"<li>{p}</li>" for p in b["punti"])}</ul>' if b.get("punti") else ""
    azioni = f'<div class="actions">{bottone(b, "btn--secondary")}</div>' if b.get("bottone") else ""
    destra = "\n        ".join(x for x in (testi(b), punti, azioni) if x)
    return f'''  <section class="{sezione}" aria-labelledby="s{i}">
    <div class="container grid split">
      <div class="split__a stack">
        {(chr(10) + " " * 8).join(x for x in sinistra if x)}
      </div>
      <div class="split__b prose">
        {destra}
      </div>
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


BLOCCHI = {"testata": testata, "testo": testo, "invito": invito}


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
