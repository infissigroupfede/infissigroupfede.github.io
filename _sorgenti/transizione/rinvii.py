"""Scrive in .htaccess i rinvii della transizione, tra le righe "INIZIO RINVII" e "FINE RINVII":
indirizzi del WordPress che non sono pagine (autori, date, feed), pagine rinviate da correzioni.json e foto di wp-content/uploads (dati/foto-wp.json).
Uso, dalla cartella del sito:  python3 _sorgenti/transizione/rinvii.py
"""
import json
import re
from urllib.parse import quote

from confronta import CORREZIONI, QUI, RADICE

INIZIO, FINE = "  # INIZIO RINVII (scritti da _sorgenti/transizione/rinvii.py)\n", "  # FINE RINVII\n"


def regole():
    r = []
    for p, cartella in CORREZIONI["cartelle"].items():   # indirizzo con caratteri speciali: la pagina sta in una cartella con nome normale
        codificato = quote(p.strip("/"))
        r += [f"  # {p} sta nella cartella {cartella}/",
              f"  RewriteCond %{{REQUEST_URI}} !^/{cartella}/",
              rf"  RewriteCond %{{THE_REQUEST}} \s/+{codificato}/?[\s?] [NC]",
              f"  RewriteRule ^ /{cartella}/index.html [L]"]
    r += ["  # Pagine unite ad altre"]
    r += [f"  RewriteRule ^{re.escape(da.strip('/'))}/?$ {a} [R=301,L]" for da, a in sorted(CORREZIONI["rinvii"].items()) if not da.startswith("/author/")]
    r += ["  # Archivi e feed del WordPress",
          "  RewriteRule ^author(/|$) /news-social/ [R=301,L]",
          "  RewriteRule ^20[0-9][0-9](/[0-9]+)*/?$ /news-social/ [R=301,L]",
          "  RewriteRule ^(comments/)?feed(/.*)?$ /news-social/ [R=301,L]",
          "  RewriteRule ^((?:category|tag)/[^/]+|news-social)/page/[0-9]+/?$ /$1/ [R=301,L]",
          "  RewriteRule ^page/[0-9]+/?$ / [R=301,L]",
          "  RewriteRule ^(.+?)/feed(/.*)?$ /$1/ [R=301,L]",
          "  RewriteRule ^preventivo/?$ /contatti/ [R=301,L]",
          r"  RewriteRule ^(sitemap_index|wp-sitemap|[a-z_-]+-sitemap[0-9]*)\.xml$ /sitemap.xml [R=301,L]"]
    foto = json.loads((QUI / "dati" / "foto-wp.json").read_text(encoding="utf8"))
    r += [f"  # {len(foto)} foto del WordPress che ci sono anche qui, con le loro copie ridotte"]
    for da, a in sorted(foto.items()):
        base, _, est = da.rpartition(".")
        base = re.sub(r"-scaled$", "", base)
        r.append(rf"  RewriteRule ^wp-content/uploads/{re.escape(base)}(-scaled|-[0-9]+x[0-9]+)?\.{est}$ {a} [R=301,L]")
    return "\n".join(r) + "\n"


def main():
    f = RADICE / ".htaccess"
    t = f.read_text(encoding="utf8")
    prima, resto = t.split(INIZIO, 1)
    dopo = resto.split(FINE, 1)[1]
    f.write_text(prima + INIZIO + regole() + FINE + dopo, encoding="utf8")
    print("rinvii:", regole().count("[R=301"))


if __name__ == "__main__":
    main()
