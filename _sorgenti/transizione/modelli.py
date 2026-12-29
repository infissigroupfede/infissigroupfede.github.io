"""Grafica delle pagine di transizione: unisce i contenuti ai componenti di assets/sito.css.
Testata, menu, footer, preventivatore e cookie stanno in parti/inizio.html e parti/fine.html.
"""
import json
import re
import unicodedata
from html import escape
from pathlib import Path
from urllib.parse import quote

from PIL import Image

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
SITO = "https://infissigroup.com"
INIZIO = (QUI / "parti" / "inizio.html").read_text(encoding="utf8")
FINE = (QUI / "parti" / "fine.html").read_text(encoding="utf8")
CONTATTI = "/contatti/"
OG = "/assets/img/og/anteprima-home-quadrata.jpg"
AZIENDA = json.loads((QUI / "parti" / "azienda.json").read_text(encoding="utf8"))   # dati strutturati di azienda, sito e sedi
MISURE = {
    "schermo": "(min-width: 768px) 100vw, 130vw",
    "larga": "(min-width: 1440px) 91vw, 92vw", "colonna": "(min-width: 1440px) 34vw, (min-width: 1024px) 36vw, 92vw",
    "galleria": "(min-width: 1024px) 30vw, 46vw", "scheda": "(min-width: 1024px) 22vw, (min-width: 768px) 30vw, 30vw",
    "news": "(min-width: 1440px) 29vw, (min-width: 768px) 30vw, 92vw", "articolo": "(min-width: 768px) 720px, 92vw",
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
    src = next((n for n, _ in larghezze if n >= (1536 if misura in ("larga", "schermo") else 768)), larghezze[-1][0])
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


def apertura(b, d, i):
    """Prima fascia della home: "foto" a rotazione con "frase" sopra (non è un titolo), poi H1, testo e bottone. Vuole pagina-home.css."""
    foto_ = "\n        ".join(foto(f, "schermo", "media hero__slide" + (" media--up is-active" if n == 0 else ""), subito=n == 0) for n, f in enumerate(b["foto"]))
    return f'''  <section class="hero" aria-labelledby="page-title">
    <div class="hero__frame">
      <div class="hero__slides" id="hero-slides" role="group" aria-roledescription="carosello" aria-label="Infissi Group in foto">
        {foto_}
      </div>
      <div class="hero__over">
        <div class="container grid"><p class="hero__claim">{b["frase"]}</p></div>
      </div>
    </div>
    <div class="container grid hero__grid">
      <h1 class="hero__title" id="page-title">{escape(d["h1"], quote=False)}</h1>
      <div class="hero__aside">
        {testi(b)}
        {azioni(b, "btn--primary")}
      </div>
    </div>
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
    destra = "\n        ".join(x for x in (f'<h3>{b["sottotitolo"]}</h3>' if b.get("sottotitolo") else "", video(b) if b.get("video") else "", testi(b), punti, azioni(b), marchio(b["marchi"]) if b.get("marchi") else "") if x)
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


MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
CATEGORIE = {"news": "News", "blog": "Blog", "bonus": "Bonus", "sport": "Sport", "sociale": "Sociale", "adv": "ADV", "senza-categoria": "Senza categoria"}


def articoli():
    """Tutti gli articoli di contenuti/articoli, dal più recente: {percorso: contenuto}."""
    if not hasattr(articoli, "dati"):
        letti = [json.loads(f.read_text(encoding="utf8")) for f in (QUI / "contenuti" / "articoli").glob("*.json")]
        articoli.dati = {d["percorso"]: d for d in sorted(letti, key=lambda d: d["scheda"]["pubblicato"], reverse=True)}
    return articoli.dati


def riga_articolo(s, sopra=""):
    """Categorie (con link alla loro pagina) e data."""
    g = s["pubblicato"][:10]
    a, m, giorno = g.split("-")
    voci = " ".join(f'<a class="tag" href="/category/{c}/"{sopra}>{CATEGORIE[c]}</a>' for c in s["categorie"])
    return f'<p class="news__meta">{voci} <time datetime="{g}">{int(giorno)} {MESI[int(m) - 1]} {a}</time></p>'


def scheda_articolo(d, livello, estratto, riga=True):
    """Il titolo è quello della pagina, o "nome" quando negli elenchi del WordPress era diverso. estratto: True per le prime righe dell'articolo, oppure il testo da scrivere."""
    s = d["scheda"]
    c = s["copertina"]
    if list((RADICE / c["file"].lstrip("/")).parent.glob(Path(c["file"]).name + "-scheda-*.webp")): c = {**c, "file": c["file"] + "-scheda"}   # ritaglio per le schede
    return f'''<article class="news__item" data-cat="{" ".join(s["categorie"])}">
          <div class="news__media">{foto(c, "news")}</div>
          {riga_articolo(s, ' style="position:relative;z-index:1"') if riga else ""}
          <{livello} class="news__title"><a class="news__link" href="{quote(d["percorso"])}">{s.get("nome", d["briciole"][-1][0])}</a></{livello}>
          {f"<p>{s['estratto'] if estratto is True else estratto}</p>" if estratto else ""}
        </article>'''


def schede(b, d, i):
    """Schede di articoli. "voci": lista di percorsi, "tutte", oppure quante delle più recenti. "filtro": bottoni per categoria. "estratti": con le prime righe,
    oppure la lista dei testi da usare, e allora niente data e categorie."""
    elenco = articoli()
    scelti = list(elenco.values())[:b["voci"] if isinstance(b["voci"], int) else None] if b["voci"] == "tutte" or isinstance(b["voci"], int) else [elenco[p] for p in b["voci"]]
    livello, propri = "h2" if not b.get("titolo") else "h3", b.get("estratti")
    griglia = f'''<div class="news">
        {(chr(10) + " " * 8).join(scheda_articolo(x, livello, e, riga=not isinstance(propri, list)) for x, e in zip(scelti, propri if isinstance(propri, list) else [propri] * len(scelti)))}
      </div>'''
    voci = {"tutte": "Tutte", **{k: v for k, v in CATEGORIE.items() if k != "senza-categoria"}}
    filtro = '<fieldset class="news-filter"><legend>Filtra per categoria</legend>' + "".join(
        f'<input type="radio" name="categoria" id="f-{k}"{" checked" if k == "tutte" else ""}><label for="f-{k}">{v}</label>' for k, v in voci.items()) + "</fieldset>" if b.get("filtro") else ""
    testa = f'''<div class="section-head">
        <h2 id="s{i}">{b["titolo"]}</h2>
        {"".join(f'<a class="link" href="{h}">{t}</a>' for t, h in b.get("collegamenti", []))}
      </div>''' if b.get("titolo") else ""
    etichetta = f'aria-labelledby="s{i}"' if b.get("titolo") else 'aria-label="Articoli"'
    return f'''  <section class="{SFONDI[b.get("fondo")]}{" news-list" if not b.get("titolo") else ""}" {etichetta}{" data-correlati" if d.get("scheda") else ""}>
    <div class="container">
      {testa}
      {filtro}
      {griglia}
    </div>
  </section>'''


def recenti(b, d, i):
    """Gli articoli più recenti in elenco, sotto le categorie e i tag. "voci": quanti."""
    voci = "".join(f'<li><h3><a class="text-link" href="{quote(a["percorso"])}">{a["scheda"].get("nome", a["briciole"][-1][0])}</a></h3><p>{a["scheda"]["estratto"]}</p></li>' for a in list(articoli().values())[:b["voci"]])
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container grid bonus">
      <div class="bonus__head stack"><h2 id="s{i}">{b["titolo"]}</h2></div>
      <ul class="rows bonus__list">{voci}</ul>
    </div>
  </section>'''


def pezzo(x):
    """Un pezzo del testo di un articolo: HTML già pronto, oppure {"foto"}, {"galleria"} o {"tabella": righe, la prima di intestazione}."""
    if isinstance(x, str): return x
    if "foto" in x:
        f = x["foto"]
        return f'<figure>{foto(f, "articolo")}{"<figcaption>" + f["didascalia"] + "</figcaption>" if f.get("didascalia") else ""}</figure>'
    if "galleria" in x:
        def voce(f):
            img = foto(f, "galleria")
            return f'<li><figure style="margin:0">{img}<figcaption>{f["didascalia"]}</figcaption></figure></li>' if f.get("didascalia") else f"<li>{img}</li>"
        return f'<ul class="masonry article__gallery">{"".join(voce(f) for f in x["galleria"])}</ul>'
    testa, *righe = x["tabella"]
    nomi = [attr(re.sub("<[^>]*>", "", t)) for t in testa]
    corpo = "".join("<tr>" + "".join(f'<td data-label="{n}">{c}</td>' for n, c in zip(nomi, r)) + "</tr>" for r in righe)
    return f'<div class="table-wrap table-wrap--stack"><table><thead><tr>{"".join(f"<th scope=" + chr(34) + "col" + chr(34) + f">{t}</th>" for t in testa)}</tr></thead><tbody>{corpo}</tbody></table></div>'


def articolo(b, d, i):
    """Pagina di un articolo: "corpo" è la lista dei pezzi. Data, categorie e copertina stanno in d["scheda"]."""
    s = d["scheda"]
    tag = "".join(f'<a class="link" href="/tag/{t}/">{NOMI_TAG[t]}</a>' for t in s["tag"])
    return f'''  <article aria-labelledby="page-title">
    <div class="container article__head">
      {riga_articolo(s)}
      <h1 id="page-title"{' style="font-size:var(--fs-h2);max-width:32ch"' if len(d["h1"]) > 80 else ""}>{escape(d["h1"], quote=False)}</h1>
    </div>
    <div class="container article__cover">{foto(s["copertina"], "larga", subito=True)}</div>
    <div class="container">
      <div class="article__body">
        {(chr(10) + " " * 8).join(pezzo(x) for x in b["corpo"])}
      </div>
      <p class="article__foot"><a class="link" href="/news-social/">Tutte le news</a>{tag}</p>
    </div>
  </article>'''


def leggi_parte(nome): return (QUI / "parti" / nome).read_text(encoding="utf8").strip()


def video(b):
    """Video YouTube: finché non si preme il bottone si vede solo la foto. {"id", "nome", "foto"}"""
    v = b["video"]
    return f'''<div class="video" data-video="{v["id"]}" data-video-title="Video: {attr(v["nome"])}">
          {foto(v["foto"], "colonna")}
          <a class="video__play" href="https://www.youtube.com/watch?v={v["id"]}" aria-label="Guarda il video {attr(v["nome"])}"><span class="video__btn"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5Z"/></svg></span></a>
        </div>'''


def testa_sezione(b, i, attacco=True):
    return f'''<div class="section-head">
        <h2{' class="attach"' if attacco else ""} id="s{i}">{b["titolo"]}</h2>
        {testi(b)}
      </div>'''


def numeri(b, d, i):
    """"voci": [[numero, etichetta]]"""
    voci = "".join(f'<li class="fact"><span class="fact__num">{n}</span> <span class="fact__label">{t}</span></li>' for n, t in b["voci"])
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container">
      {testa_sezione(b, i)}
      <ul class="facts">{voci}</ul>
    </div>
  </section>'''


ATTESTATI = {   # immagine piccola, ingrandimento, testo alternativo, scala
    "iso": ("/assets/img/partner/iso-9001-2015-240.webp", "/assets/img/certificazioni/iso-9001-2015-zoom-v2.webp", "Certificazione ISO 9001:2015", 1),
    "crescita": ("/assets/img/certificazioni/campione-crescita-2027-240.webp", "/assets/img/certificazioni/campione-crescita-2027-zoom.webp", "Campione della Crescita, La Repubblica Affari&Finanza e Istituto Tedesco Qualità ITQF", 1.24),
    "cribis": ("/assets/img/certificazioni/cribis-prime-company-80.webp", "/assets/img/certificazioni/cribis-prime-company-attestato-694.webp", "Attestato CRIBIS Prime Company di Infissi Group Bologna", 0.56),
    "soa": ("/assets/img/certificazioni/soa-ic-240.webp", "/assets/img/certificazioni/soa-ic-zoom-v2.webp", "Attestazione SOA", 1.14),
}


def attestati(b, d, i):
    """"voci": [[titolo, testo, chiave in ATTESTATI o None]]. Vuole pagina-azienda.css."""
    def voce(t, x, k):
        if not k: return f"<li><h3>{t}</h3><p>{x}</p></li>"
        img, grande, alt, scala = ATTESTATI[k]
        w, h = Image.open(RADICE / img.lstrip("/")).size
        return (f'<li><h3>{t}</h3><p>{x}</p><a class="zoomable" href="{grande}" data-lightbox data-caption="{attr(alt)}">'
                f'<img style="--k: {scala}" class="cert-badge" src="{img}" width="{w}" height="{h}" alt="{attr(alt)}" loading="lazy" decoding="async"></a></li>')
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container grid bonus">
      <div class="bonus__head stack">
        <h2 id="s{i}">{b["titolo"]}</h2>
        {testi(b, primo_grande=False)}
      </div>
      <ul class="rows bonus__list">
        {(chr(10) + " " * 8).join(voce(*v) for v in b["voci"])}
      </ul>
    </div>
  </section>
  {leggi_parte("ingrandimento.html")}'''


def righe(b, d, i):
    """Elenco a righe: "voci": [[titolo, testo]]. "livello": h3 oppure p quando i titoli non erano titoletti."""
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container grid bonus">
      <div class="bonus__head stack">
        <h2{"" if b.get("foto") else ' class="attach"'} id="s{i}">{b["titolo"]}</h2>
        {testi(b, primo_grande=False)}
        {f'<div class="model__media">{foto(b["foto"], "colonna")}</div>' if b.get("foto") else ""}
        {azioni(b)}
      </div>
      <ul class="rows bonus__list">
        {(chr(10) + " " * 8).join(f"<li><h3>{t}</h3><p>{x}</p></li>" for t, x in b["voci"])}
      </ul>
    </div>
  </section>'''


def persone(b, d, i):
    """"voci": [[nome, ruolo, file in assets/img/team senza .webp]]"""
    def voce(nome, ruolo, f):
        w, h = Image.open(RADICE / "assets/img/team" / f"{f}.webp").size
        return (f'<li class="person"><img class="media" src="/assets/img/team/{f}.webp" width="{w}" height="{h}" alt="Ritratto di {attr(nome)}" loading="lazy" decoding="async">'
                f'<h3 class="person__name">{nome}</h3>{f"<p class=" + chr(34) + "person__role" + chr(34) + f">{ruolo}</p>" if ruolo else ""}</li>')
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container">
      {testa_sezione(b, i, attacco=False)}
      <ul class="people">
        {(chr(10) + " " * 8).join(voce(*v) for v in b["voci"])}
      </ul>
    </div>
  </section>'''


def muro(b, d, i):
    """Tante foto a colonne, ciascuna con le sue proporzioni. "griglia": tutte uguali (vuole pagina-castenaso.css o pagina-casalecchio.css). "fila": loghi affiancati."""
    voci = (chr(10) + " " * 8).join(f"<li>{foto(f, 'galleria')}</li>" for f in b["foto"])
    forma = "loghi" if b.get("fila") else "masonry masonry--griglia" if b.get("griglia") else "masonry"
    testa = testa_sezione(b, i) if b.get("titolo") else ""
    etichetta = f'aria-labelledby="s{i}"' if b.get("titolo") else f'aria-label="{attr(b["nome"])}"'
    return f'''  <section class="{SFONDI[b.get("fondo")]}" {etichetta}>
    <div class="container">
      {testa}
      <ul class="{forma}">
        {voci}
      </ul>
      {azioni(b, stile=SOTTO)}
    </div>
  </section>'''


def partner(b, d, i):
    """Tutti i marchi trattati, dal file parti/marchi.json."""
    voci = "".join(f'<li class="partner"><img src="{m["file"]}" width="{m["larghezza"]}" height="{m["altezza"]}" alt="{attr(m["nome"])}" loading="lazy" decoding="async"></li>'
                   for k, m in MARCHI.items() if not k.startswith(("iso", "ift")))
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container">
      {testa_sezione(b, i)}
      <ul class="partners">{voci}</ul>
    </div>
  </section>'''


def dati(voci): return '<dl class="sede__info">' + "".join(f"<div><dt>{t}</dt><dd>{x}</dd></div>" for t, x in voci) + "</dl>"


def recapiti(b, d, i):
    """Titolo e bottoni a sinistra, dati a destra: "voci": [[etichetta, testo]]. "visita": sede per il modulo di appuntamento."""
    visita = f'<a class="btn btn--primary" href="{CONTATTI}" data-visit="{b["visita"]}">Fissa un appuntamento</a>' if b.get("visita") else ""
    return f'''  <section class="{SFONDI[b.get("fondo")]}" aria-labelledby="s{i}">
    <div class="container grid split">
      <div class="split__a stack">
        <h2 class="attach" id="s{i}">{b["titolo"]}</h2>
        {testi(b)}
        <div class="actions">{visita}{bottone(b, "btn--secondary" if visita else "btn--primary")}{"".join(f'<a class="link" href="{attr(h)}">{t}</a>' for t, h in b.get("collegamenti", []))}</div>
      </div>
      <div class="split__b">
        {dati(b["voci"])}
      </div>
    </div>
  </section>'''


def sedi(b, d, i):
    """Le sedi con foto: "voci": [{"nome", "link", "foto", "dati": [[etichetta, testo]], "visita"}]"""
    def sede(v):
        nome = f'<a class="text-link" href="{v["link"]}">{v["nome"]}</a>' if v.get("link") else v["nome"]
        return f'''<article class="sede">
        <div class="sede__media">{foto(v["foto"], "colonna")}</div>
        <h3 class="sede__name">{nome}</h3>
        {dati(v["dati"])}
        <div class="actions"><a class="btn btn--secondary" href="{v.get("link", CONTATTI)}" data-visit="{v["visita"]}">Fissa un appuntamento</a></div>
      </article>'''
    return f'''  <section class="{SFONDI[b.get("fondo")]}" id="sedi" aria-labelledby="s{i}">
    <div class="container grid sedi">
      <div class="sedi__head stack">
        <h2 class="attach" id="s{i}">{b["titolo"]}</h2>
        {testi(b, primo_grande=False)}
        {dati(b["dati"]) if b.get("dati") else ""}
      </div>
      {(chr(10) + " " * 6).join(sede(v) for v in b["voci"])}
    </div>
  </section>'''


def modulo(b, d, i):
    """Modulo di parti/modulo-NOME.html: "modulo" è il nome, contatti o candidature."""
    return f'''  <section class="{SFONDI[b.get("fondo")]}" id="modulo" aria-labelledby="s{i}">
    <div class="container grid split">
      <div class="split__a stack">
        <h2 id="s{i}">{b["titolo"]}</h2>
        {testi(b)}
        {dati(b["dati"]) if b.get("dati") else ""}
      </div>
      <div class="split__b">
        {leggi_parte(f'modulo-{b["modulo"]}.html')}
      </div>
    </div>
  </section>'''


def ancora(t): return re.sub(r"[^a-z]+", "-", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()).strip("-")


def indice(b, d, i):
    """Collegamenti rapidi alle sezioni di domande della pagina."""
    voci = "".join(f'<li><a href="#{ancora(x["titolo"])}">{x["titolo"]}</a></li>' for x in d["blocchi"] if x["tipo"] == "domande")
    return f'''  <nav class="section section--flush" aria-label="Argomenti">
    <div class="container"><ul class="faq-index">{voci}</ul></div>
  </nav>'''


def domande(b, d, i):
    """"voci": [[domanda, [paragrafi]]]: le risposte sono sempre nell'HTML. Vuole pagina-faq.css."""
    freccia = '<svg class="icon" aria-hidden="true"><use href="#i-chevron-down"/></svg>'
    voci = (chr(10) + " " * 8).join(f'<li><details><summary>{q}{freccia}</summary><div class="faq__a">{"".join(f"<p>{p}</p>" for p in r)}</div></details></li>' for q, r in b["voci"])
    return f'''  <section class="{SFONDI[b.get("fondo")]}" id="{ancora(b["titolo"])}" aria-labelledby="s{i}">
    <div class="container grid bonus">
      <div class="bonus__head stack">
        <h2 id="s{i}">{b["titolo"]}</h2>
      </div>
      <ul class="faq">
        {voci}
      </ul>
    </div>
  </section>'''


NOMI_TAG = json.loads((QUI / "dati" / "tag.json").read_text(encoding="utf8"))
BLOCCHI = {"testata": testata, "apertura": apertura, "testo": testo, "galleria": galleria, "aree": aree, "recensioni": recensioni, "invito": invito, "schede": schede, "articolo": articolo,
           "recenti": recenti, "numeri": numeri, "attestati": attestati, "righe": righe, "persone": persone, "muro": muro, "partner": partner, "recapiti": recapiti, "sedi": sedi, "modulo": modulo,
           "indice": indice, "domande": domande}


def dati_strutturati(d):
    url = SITO + quote(d["percorso"])
    tappe = [["Home", "/"]] + d["briciole"]
    if d["percorso"] == "/":
        grafo = [AZIENDA["organizzazione"], AZIENDA["sito"], *AZIENDA["sedi"].values(), {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": d["titolo"], "description": d["descrizione"],
                 "inLanguage": "it", "isPartOf": {"@id": SITO + "/#sito"}, "about": {"@id": SITO + "/#organizzazione"}}]
        return json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False, indent=2).replace("</", "<\\/")
    grafo = [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": nome, "item": SITO + quote(dove or d["percorso"])} for n, (nome, dove) in enumerate(tappe, 1)]},
        {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": d["titolo"], "description": d["descrizione"], "inLanguage": "it", "isPartOf": {"@id": SITO + "/#sito"}},
    ]
    if not d["descrizione"]: del grafo[1]["description"]
    if d["percorso"] in AZIENDA["sedi"]: grafo.append(AZIENDA["sedi"][d["percorso"]])
    if s := d.get("scheda"):
        grafo[1] = {"@type": "BlogPosting", "@id": url + "#articolo", "url": url, "headline": d["h1"], "description": d["descrizione"], "datePublished": s["pubblicato"], "dateModified": s["modificato"],
                    "inLanguage": "it", "image": SITO + anteprima(d), "articleSection": [CATEGORIE[c] for c in s["categorie"]],
                    "author": {"@id": SITO + "/#organizzazione"}, "publisher": {"@id": SITO + "/#organizzazione"}, "isPartOf": {"@id": SITO + "/#sito"}}
    if faq := [v for b in d["blocchi"] if b["tipo"] == "domande" for v in b["voci"]]:
        nudo = lambda t: re.sub("<[^>]*>", "", t)
        grafo.append({"@type": "FAQPage", "@id": url + "#domande", "mainEntity": [
            {"@type": "Question", "name": nudo(q), "acceptedAnswer": {"@type": "Answer", "text": " ".join(map(nudo, r))}} for q, r in faq]})
    return json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False, indent=2).replace("</", "<\\/")


def anteprima(d):
    """Foto per le condivisioni: quella indicata, la copertina dell'articolo o quella del sito."""
    if d.get("og"): return d["og"]
    if not d.get("scheda"): return OG
    base = d["scheda"]["copertina"]["file"].lstrip("/")
    jpg = sorted((RADICE / base).parent.glob(Path(base).name + "-*.jpg"))
    webp = sorted((RADICE / base).parent.glob(Path(base).name + "-*.webp"), key=lambda p: int(p.stem.rsplit("-", 1)[1]))
    return "/" + str((jpg or webp)[-1].relative_to(RADICE))


def corrente(html, percorso): return html.replace(f'<a href="{percorso}">', f'<a href="{percorso}" aria-current="page">')


def pagina(d):
    """d: percorso, titolo, descrizione, h1, briciole [[nome, indirizzo o None]], blocchi, og?, css? [nomi in assets/]"""
    url, titolo, descrizione = SITO + quote(d["percorso"]), attr(d["titolo"]), attr(d["descrizione"])
    briciole = "".join(f'<li><a href="{dove}">{nome}</a></li>' if dove else f'<li><span aria-current="page">{nome}</span></li>' for nome, dove in [["Home", "/"]] + d["briciole"])
    percorso = f'''  <nav class="container breadcrumb" aria-label="Percorso">
    <ol>{briciole}</ol>
  </nav>
''' if d["briciole"] else ""
    inizio = INIZIO if d["briciole"] else INIZIO.replace('<header class="header"', '<header class="header header--overlay"')
    stili = "\n".join(f'<link rel="stylesheet" href="/assets/{c}">' for c in ["sito.css", *d.get("css", []), "accessibilita.css"])
    corpo = "\n\n".join(re.sub(r"\n\s*\n", "\n", BLOCCHI[b["tipo"]](b, d, i)) for i, b in enumerate(d["blocchi"], 1))
    return re.sub(r"\n{2,}(?=<(?:meta|link))", "\n", f'''<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(d["titolo"], quote=False)}</title>
{f'<meta name="description" content="{descrizione}">' if descrizione else ""}
<link rel="canonical" href="{url}">
<meta property="og:type" content="{"article" if d.get("scheda") else "website"}">
<meta property="og:site_name" content="Infissi Group">
<meta property="og:locale" content="it_IT">
<meta property="og:title" content="{titolo}">
{f'<meta property="og:description" content="{descrizione}">' if descrizione else ""}
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITO}{anteprima(d)}">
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
{corrente(inizio, d["percorso"])}
<main id="main" tabindex="-1">
{percorso}{corpo}
</main>

{corrente(FINE, d["percorso"])}''')
