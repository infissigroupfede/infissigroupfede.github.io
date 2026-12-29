"""Confronta le pagine del sito nuovo con la fotografia di quello attuale (dati/riferimento.json).
Accetta solo le differenze scritte in correzioni.json. Esce con 0 solo se non trova errori.
Uso, dalla cartella del sito:  python3 _sorgenti/transizione/confronta.py [/percorso/ ...]
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

from scarica import DATI, estrai

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
CORREZIONI = json.loads((QUI / "correzioni.json").read_text(encoding="utf8"))
RINVII = CORREZIONI["rinvii"]
SCAMBIATI = ("testo", "titoletti", "link", "immagini", "blocchi")   # H1, titolo e descrizione restano all'indirizzo
TESTO_MINIMO, AGGIUNTE_MASSIME, PAROLE_LIBERE = 0.98, 0.15, 60


def normale(t): return unicodedata.normalize("NFKC", t).casefold()   # il WordPress scrive alcune parole con lettere matematiche


def pagina_su_disco(p): return RADICE / CORREZIONI["cartelle"].get(p, p.strip("/")) / "index.html"


def parole(t):
    t = normale(t)
    return Counter(re.findall(r"\w+", t.lower().replace("’", "'").replace("‘", "'")))


def attese(foto):
    """La fotografia dopo gli scambi di contenuto ammessi."""
    foto = {k: dict(d) for k, d in foto.items()}
    for a, b in CORREZIONI["scambi"]:
        for campo in SCAMBIATI: foto[a][campo], foto[b][campo] = foto[b][campo], foto[a][campo]
    return foto


def rinvio(href): return href in RINVII or href.startswith(("/author/", "/feed/")) or bool(re.match(r"/20\d\d/", href))


def testo_utile(vecchia):
    """Senza le righe che erano della cornice e non della pagina: copyright, firma dell'agenzia, inviti a condividere."""
    return "\n".join(r for r in vecchia["testo"].split("\n") if r not in CORREZIONI["testi_tolti"])


def titoli_elencati(vecchia):
    """In news, categorie e tag contano i titoli degli articoli: il resto sono righe tagliate e ripetute."""
    return "\n".join(vecchia["h1"][1:])


def confronta(vecchia, nuova, correzioni, elenco=False):
    e = []
    for campo in ("titolo", "descrizione"):
        atteso = correzioni.get(campo, vecchia[campo])
        if nuova[campo] != atteso: e.append(f"{campo}: «{nuova[campo]}» invece di «{atteso}»")
    if unquote(nuova["canonical"]) != vecchia["canonical"]: e.append(f"canonical: {nuova['canonical'] or 'assente'}")
    if "noindex" in nuova["robots"]: e.append("robots: la pagina è in noindex")
    atteso = correzioni.get("h1") or vecchia["h1"][0]
    if nuova["h1"] != [atteso]: e.append(f"h1: {nuova['h1']} invece di uno solo, «{atteso}»")

    # L'H1 si controlla a parte: quelli in più del WordPress diventano titoletti o spariscono.
    prima, dopo = parole(titoli_elencati(vecchia) if elenco else testo_utile(vecchia)), parole(nuova["testo"])
    totale = sum(prima.values())
    perse, nuove = prima - dopo, dopo - prima
    if sum(perse.values()) > totale * (1 - TESTO_MINIMO):
        e.append(f"testo: mancano {sum(perse.values())} parole su {totale}: {', '.join(p for p, _ in perse.most_common(12))}")
    if not elenco and sum(nuove.values()) > max(PAROLE_LIBERE, totale * AGGIUNTE_MASSIME):
        e.append(f"aggiunte: {sum(nuove.values())} parole in più su {totale}: {', '.join(p for p, _ in nuove.most_common(12))}")

    presenti = {normale(t) for t in [t for _, t in nuova["titoletti"]] + nuova["h1"]}
    for t in dict.fromkeys(vecchia["h1"][1:] + [t for _, t in vecchia["titoletti"]]):
        if normale(t) not in presenti: e.append(f"titoletto perso: «{t}»")

    arrivi = {h for _, h in nuova["link"]}
    for h in dict.fromkeys(RINVII.get(h, h) for _, h in vecchia["link"]):
        if h not in arrivi and "/wp-content/" not in h and not rinvio(h) and h not in correzioni.get("link_tolti", []) + CORREZIONI["link_tolti"]: e.append(f"link perso: {h}")
    e += [f"link a un rinvio: {h}" for h in sorted(arrivi) if rinvio(h)]
    e += [f"foto senza testo alternativo: {s}" for s, alt in nuova["immagini"] if alt is None]
    return e


def main():
    foto = attese(json.loads(DATI.read_text(encoding="utf8")))
    scelte = sys.argv[1:] or [k for k in foto if k not in RINVII]
    giuste = 0
    for p in scelte:
        f = pagina_su_disco(p)
        errori = ["pagina assente"] if not f.exists() else confronta(foto[p], estrai(f.read_text(encoding="utf8")), CORREZIONI["pagine"].get(p, {}), p == "/news-social/" or p.startswith(("/category/", "/tag/")))
        giuste += not errori
        if errori: print(p, *errori, sep="\n   ")
    print(f"{giuste} pagine giuste su {len(scelte)}")
    return 0 if giuste == len(scelte) else 1


if __name__ == "__main__":
    sys.exit(main())
