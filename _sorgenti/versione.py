"""Aggiorna ?v= di CSS e JS in tutte le pagine: i browser tengono questi file un anno e li riscaricano solo se cambia ?v=.
Il numero si ricava dal contenuto del file, quindi cambia da solo a ogni modifica.
Uso, dalla cartella del sito, dopo aver modificato un file in /assets/:  python3 _sorgenti/versione.py
"""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RIF = re.compile(r'(/assets/([\w-]+\.(?:css|js)))(?:\?v=\w+)?(?=["\'])')


def versione(m):
    f = ROOT / "assets" / m[2]
    if not f.is_file(): raise SystemExit(f"file mancante: {f}")
    return f"{m[1]}?v={hashlib.sha256(f.read_bytes()).hexdigest()[:8]}"


# prima gli script (newsletter.js richiama newsletter.css), poi le pagine
n = 0
for f in sorted((ROOT / "assets").glob("*.js")) + [f for f in sorted(ROOT.rglob("*.html")) if not f.relative_to(ROOT).parts[0].startswith(("_", "."))]:
    s = f.read_bytes().decode("utf-8")
    t = RIF.sub(versione, s)
    if t != s:
        f.write_bytes(t.encode("utf-8")); n += 1
print("file aggiornati:", n)
