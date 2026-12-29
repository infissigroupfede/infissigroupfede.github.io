"""Prove degli script di transizione. Uso, dalla cartella del sito: python3 _sorgenti/transizione/test_transizione.py"""
import json
import sys
import unittest
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

VECCHIA = """<html><head><title>Porte &#8211; Bologna</title><meta name="description" content="Porte d'arredo a Bologna">
<link rel="canonical" href="https://infissigroup.com/porte/"><meta name="robots" content="index, follow">
<script type="application/ld+json">{"datePublished":"2025-06-19T09:26:00+00:00","dateModified":"2025-09-16T09:57:54+00:00"}</script></head><body>
<div data-elementor-type="header"><nav><a href="/menu/">Voce di menu</a></nav></div>
<div data-elementor-type="wp-page"><style>.x{}</style><h1>Vendita porte<br>a Bologna</h1><h4>Sottotitolo</h4>
<p>Porte <strong>interne</strong> di design per la tua casa, con posa certificata inclusa.</p>
<div class="elementor-hidden-desktop"><h1></h1><p>Porte interne di design per la tua casa, con posa certificata inclusa.</p></div>
<ul><li><span> </span><span>Colori su misura</span></li></ul><a href="https://infissigroup.com/contatti/">Richiedi un preventivo</a>
<img src="https://infissigroup.com/wp-content/uploads/a.jpg" alt="Porta bianca"><form><label>Il tuo nome</label></form></div>
<div data-elementor-type="footer"><p>Testo del footer</p></div><script>var a="script"</script></body></html>"""

NUOVA = """<html><head><title>Porte – Bologna</title><meta name="description" content="Porte d'arredo a Bologna">
<link rel="canonical" href="https://infissigroup.com/porte/"></head><body><header><a href="/">Menu</a></header>
<main><nav><a href="/">Home</a></nav><h1>Vendita porte a Bologna</h1><h2>Sottotitolo</h2>
<p>Porte interne di design per la tua casa, con posa certificata inclusa.</p><ul><li>Colori su misura</li></ul>
<a href="/contatti/" data-quote>Richiedi un preventivo</a><img src="/a.webp" alt="Porta bianca"></main><footer>Altro footer</footer></body></html>"""


class Estrai(unittest.TestCase):
    def test_estrai(self):
        from scarica import estrai
        d = estrai(VECCHIA)
        self.assertEqual(d["titolo"], "Porte – Bologna")
        self.assertEqual(d["descrizione"], "Porte d'arredo a Bologna")
        self.assertEqual(d["canonical"], "https://infissigroup.com/porte/")
        self.assertEqual(d["h1"], ["Vendita porte a Bologna"])
        self.assertEqual(d["titoletti"], [["h4", "Sottotitolo"]])
        self.assertEqual(d["testo"].count("posa certificata inclusa"), 1)
        for escluso in ("menu", "footer", "script", "Il tuo nome", ".x"):
            self.assertNotIn(escluso, d["testo"])
        self.assertEqual(d["link"], [["Richiedi un preventivo", "/contatti/"]])
        self.assertEqual(d["immagini"], [["https://infissigroup.com/wp-content/uploads/a.jpg", "Porta bianca"]])
        self.assertEqual(d["pubblicato"][:10], "2025-06-19")
        self.assertIn(["p", "Porte <strong>interne</strong> di design per la tua casa, con posa certificata inclusa."], d["blocchi"])
        self.assertIn(["li", "Colori su misura"], d["blocchi"])


class Confronta(unittest.TestCase):
    def errori(self, nuova=NUOVA, correzioni=None):
        from confronta import confronta
        from scarica import estrai
        return confronta(estrai(VECCHIA), estrai(nuova), correzioni or {})

    def uno(self, parola, **k):
        e = self.errori(**k)
        self.assertTrue(any(parola in x for x in e), e)

    def test_uguale(self): self.assertEqual(self.errori(), [])
    def test_titolo_cambiato(self): self.uno("titolo", nuova=NUOVA.replace("<title>Porte", "<title>Portoni"))
    def test_titolo_corretto(self):
        self.assertEqual(self.errori(NUOVA.replace("<title>Porte – Bologna", "<title>Portoni"), {"titolo": "Portoni"}), [])
    def test_h1_doppio(self): self.uno("h1", nuova=NUOVA.replace("<h2>Sottotitolo</h2>", "<h1>Sottotitolo</h1><h2>Sottotitolo</h2>"))
    def test_titoletto_perso(self): self.uno("titoletto", nuova=NUOVA.replace("<h2>Sottotitolo</h2>", "<p>Sottotitolo</p>"))
    def test_paragrafo_mancante(self): self.uno("testo", nuova=NUOVA.replace("<p>Porte interne di design per la tua casa, con posa certificata inclusa.</p>", ""))
    def test_link_perso(self): self.uno("link", nuova=NUOVA.replace('href="/contatti/"', 'href="/faq/"'))
    def test_link_a_rinvio(self): self.uno("rinvio", nuova=NUOVA.replace("</main>", '<a href="/author/x/">.</a></main>'))
    def test_troppo_testo_nuovo(self): self.uno("aggiunte", nuova=NUOVA.replace("</main>", "<p>" + "parola " * 80 + "</p></main>"))
    def test_canonical(self): self.uno("canonical", nuova=NUOVA.replace('com/porte/"', 'com/portoni/"'))
    def test_foto_senza_alt(self): self.uno("alternativo", nuova=NUOVA.replace(' alt="Porta bianca"', ""))


class Pagina(unittest.TestCase):
    def test_pagina(self):
        from modelli import pagina
        from scarica import estrai
        dati = {"percorso": "/porte/", "titolo": "Porte d'arredo & \"design\" – Bologna", "descrizione": "Porte d'arredo a Bologna", "h1": "Vendita porte a Bologna",
                "briciole": [["Porte", None]],
                "blocchi": [{"tipo": "testata", "testi": ["Valorizza la tua casa."]},
                            {"tipo": "testo", "titolo": "Sottotitolo", "testi": ["Porte <strong>interne</strong>."], "punti": ["Colori su misura"]},
                            {"tipo": "invito", "titolo": "Progetta con noi", "bottone": "Richiedi un preventivo"}]}
        html = pagina(dati); d = estrai(html)
        self.assertEqual((d["titolo"], d["descrizione"], d["h1"]), (dati["titolo"], dati["descrizione"], [dati["h1"]]))
        self.assertEqual(d["canonical"], "https://infissigroup.com/porte/")
        self.assertEqual([t for _, t in d["titoletti"]], ["Sottotitolo", "Progetta con noi"])
        self.assertIn(["Richiedi un preventivo", "/contatti/"], d["link"])
        self.assertIn('<a href="/porte/" aria-current="page">Porte Bertolotto</a>', html)
        for vietato in ("hreflang", 'href="/en/', 'href="/preventivo/"', "/contatti/professionisti/", "{{"): self.assertNotIn(vietato, html)
        dati_strutturati = json.loads(html.split('application/ld+json">')[1].split("</script>")[0])
        self.assertEqual([g["@type"] for g in dati_strutturati["@graph"]], ["BreadcrumbList", "WebPage"])

    def test_menu_porta_a_pagine_esistenti(self):
        import re
        from modelli import FINE, INIZIO
        foto = json.loads((QUI / "dati/riferimento.json").read_text(encoding="utf8"))
        nuove = {"/privacy/", "/cookie/", "/accessibilita/", "/area-riservata/"}
        self.assertEqual({h for h in re.findall(r'<a\b[^>]*href="(/[^"#]*)"', INIZIO + FINE)} - set(foto) - nuove, set())


@unittest.skipUnless((QUI / "dati/riferimento.json").exists(), "manca la fotografia")
class Fotografia(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = json.loads((QUI / "dati/riferimento.json").read_text(encoding="utf8"))
    def test_complete(self):
        self.assertEqual(len(self.r), 134)
        self.assertEqual([k for k, d in self.r.items() if not d["testo"].strip()], [])
    def test_porte(self): self.assertIn("Lualdi", self.r["/porte/"]["testo"])
    def test_faq(self): self.assertGreater(len(self.r["/faq/"]["testo"].split()), 6000)
    def test_scambio(self):
        from confronta import attese
        a = attese(self.r)
        self.assertIn("Bertolotto", a["/porte/"]["testo"]); self.assertNotIn("Lualdi è sinonimo", a["/porte/"]["testo"])
        self.assertIn("Lualdi è sinonimo", a["/porte-lualdi/"]["testo"])
        self.assertIn("Bertolotto", a["/porte/"]["titolo"])

class Scambio(unittest.TestCase):
    def test_scambio(self):
        from scarica import estrai
        radice = Path(__file__).resolve().parents[2]
        def testo(p): return estrai((radice / p / "index.html").read_text(encoding="utf8"))["testo"]
        self.assertIn("rivenditore ufficiale Bertolotto", testo("porte"))
        self.assertNotIn("Lualdi è sinonimo", testo("porte"))
        self.assertIn("Lualdi è sinonimo", testo("porte-lualdi"))
        self.assertNotIn("rivenditore ufficiale Bertolotto", testo("porte-lualdi"))


class Articoli(unittest.TestCase):
    def test_descrizione(self):
        from confronta import CORREZIONI
        from modelli import articoli
        mancanti = [CORREZIONI["pagine"][p]["descrizione"] for p in articoli() if "descrizione" in CORREZIONI["pagine"].get(p, {})]
        self.assertEqual(len(mancanti), 27)
        for d in mancanti:
            self.assertLessEqual(len(d), 155)
            self.assertRegex(d, r"[.!?]$")
            self.assertNotIn("…", d)

    def test_numeri(self):
        from modelli import articoli
        a = articoli()
        self.assertEqual(len(a), 50)
        for p, d in a.items():
            voci = d["blocchi"][1]["voci"]
            self.assertEqual(len(set(voci) - {p}), 3, p)


if __name__ == "__main__":
    unittest.main()
