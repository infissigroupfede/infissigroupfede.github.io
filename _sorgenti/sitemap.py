"""Crea /sitemap.xml con le pagine indicizzabili con le versioni IT/EN, se ci sono, e la data di modifica degli articoli. Da rilanciare quando si aggiungono pagine.
Uso, dalla cartella del sito:  python3 _sorgenti/sitemap.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
voci = []
for f in sorted(ROOT.rglob("index.html")):
    if f.relative_to(ROOT).parts[0].startswith(("_", ".")): continue
    testa = f.read_text(encoding="utf-8").split("</head>")[0]
    if 'name="robots" content="noindex' in testa: continue
    url = re.search(r'<link rel="canonical" href="([^"]+)"', testa)[1]
    lingue = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', testa)
    alt = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>' for h, u in lingue)
    data = re.search(r'"dateModified": "([^"]+)"', testa)
    if data: alt = f"\n    <lastmod>{data[1][:10]}</lastmod>" + alt
    voci.append(f"  <url>\n    <loc>{url}</loc>{alt}\n  </url>")
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                                  + "\n".join(voci) + "\n</urlset>\n", encoding="utf-8")
print("pagine nella sitemap:", len(voci))
