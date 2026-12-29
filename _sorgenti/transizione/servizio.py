"""Mette menu, footer e preventivatore della transizione su pagina 404 e pagine legali, poi rigenera l'area riservata.
I testi di queste pagine non cambiano. Da rilanciare dopo ogni modifica a parti/inizio.html o parti/fine.html.
Uso, dalla cartella del sito:  python3 _sorgenti/transizione/servizio.py
"""
import re
import subprocess
import sys

from modelli import FINE, INIZIO, RADICE, corrente

PAGINE = {"404.html": "/404.html", "privacy/index.html": "/privacy/", "cookie/index.html": "/cookie/", "accessibilita/index.html": "/accessibilita/"}


def main():
    for nome, percorso in PAGINE.items():
        f = RADICE / nome
        t = f.read_text(encoding="utf8")
        testa, resto = t.split("<body>", 1)
        testa = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n|<meta property="og:locale:alternate"[^>]*>\n', "", testa)   # qui la versione inglese non c'è
        centro = re.search(r"<main .*?</main>", resto, re.S)[0]
        centro = re.sub(r'\s*<(h2|p|div)[^>]* lang="en">.*?</\1>', "", centro, flags=re.S)
        f.write_text(testa + corrente(INIZIO, percorso).rstrip("\n") + "\n\n" + centro + "\n\n" + FINE.lstrip("\n"), encoding="utf8")
    print("pagine di servizio:", len(PAGINE))
    subprocess.run([sys.executable, RADICE / "_sorgenti" / "area-riservata" / "genera.py"], check=True)
    subprocess.run([sys.executable, RADICE / "_sorgenti" / "versione.py"], check=True)


if __name__ == "__main__":
    main()
