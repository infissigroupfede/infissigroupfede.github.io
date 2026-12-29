"""Scrive le pagine di transizione da contenuti/*.json, poi aggiorna le versioni di CSS e JS.
Titolo, descrizione e H1 arrivano sempre dalla fotografia del sito attuale o da correzioni.json, mai dai contenuti.
Uso, dalla cartella del sito:  python3 _sorgenti/transizione/genera.py [/percorso/ ...]
"""
import json
import subprocess
import sys

from confronta import CORREZIONI, QUI, RADICE, attese
from modelli import pagina
from scarica import DATI


def completa(contenuto, foto):
    p = contenuto["percorso"]
    if p not in foto: raise SystemExit(f"{p}: non esiste sul sito attuale")
    c, f = CORREZIONI["pagine"].get(p, {}), foto[p]
    return {**contenuto, "titolo": c.get("titolo", f["titolo"]), "descrizione": c.get("descrizione", f["descrizione"]), "h1": c.get("h1") or f["h1"][0]}


def main():
    foto = attese(json.loads(DATI.read_text(encoding="utf8")))
    n = 0
    for file in sorted((QUI / "contenuti").rglob("*.json")):
        d = json.loads(file.read_text(encoding="utf8"))
        if sys.argv[1:] and d["percorso"] not in sys.argv[1:]: continue
        dove = RADICE / d["percorso"].strip("/") / "index.html"
        dove.parent.mkdir(parents=True, exist_ok=True)
        dove.write_text(pagina(completa(d, foto)), encoding="utf8"); n += 1
    print("pagine scritte:", n)
    subprocess.run([sys.executable, RADICE / "_sorgenti" / "versione.py"], check=True)


if __name__ == "__main__":
    main()
