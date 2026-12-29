# Transizione 1: piano operativo

> **Per chi lo esegue:** procedere un compito alla volta, nell'ordine, con la skill superpowers:executing-plans (o superpowers:subagent-driven-development). Ogni compito finisce con un controllo e un commit su `transizione-1`.

**Obiettivo:** pubblicare la grafica nuova mantenendo per Google lo stesso sito di oggi: stessi indirizzi, titoli, descrizioni, H1, testi e link.

**Come:** si fotografa il sito attuale in un file di riferimento. Un generatore unisce quei contenuti ai componenti grafici della bozza finale. Un controllo automatico confronta ogni pagina generata con la fotografia e blocca ogni differenza non elencata in questo piano.

**Strumenti:** Python 3 con Pillow, già usato da `immagini.py`, HTML, CSS e JS già presenti in `assets/`, PHP già presente in `api/`.

**Contesto:** [AGENTS.md](../../AGENTS.md).

## Regole valide per ogni compito

- Si lavora solo su `transizione-1`. `main` e `sito-bozza-finale` non si toccano. Niente push senza richiesta.
- Indirizzi identici a quelli del WordPress, con barra finale.
- Titoli e descrizioni identici, tranne quelli elencati in "Correzioni ammesse".
- Un solo H1 per pagina, con il testo di oggi.
- I testi non si riscrivono, nemmeno per lo stile. Si correggono solo refusi evidenti, annotandoli in `correzioni.json`. `tipografia.py` non va lanciato su questi testi.
- Nessun contenuto nuovo su prodotti, prezzi, recensioni o certificazioni.
- Grafica: solo classi e componenti già in `assets/sito.css` e `assets/pagina-*.css`.
- Fuori da questa versione: `/en/`, le 13 schede dei singoli progetti, `/contatti/professionisti/` e gli articoli che esistono solo nella bozza. Restano al sicuro in `sito-bozza-finale`.

## Decisioni già incluse nel piano

| Tema | Scelta | Motivo |
|---|---|---|
| Lualdi e Bertolotto invertiti | Oggi `/porte/` ha titolo Bertolotto e contenuto Lualdi, `/porte-lualdi/` titolo Lualdi e contenuto Bertolotto. **Si scambiano i contenuti**, non indirizzi e titoli | Indirizzo, titolo e testo tornano a parlare della stessa marca |
| Categorie (7) e tag (19) | Ricreati agli stessi indirizzi | Nessuna perdita. Quelli inutili si tolgono nella transizione 2, con i dati |
| Autori (4) e archivi per data | 301 a `/news-social/` | Pagine senza valore proprio, contengono gli stessi articoli |
| Eventi passati (`/celebration-days/`, 28-29 novembre 2026, e `/fragilita-solidarieta-comunita/`, 23 ottobre 2026) | Pagine mantenute, modulo sostituito da "Evento concluso" | L'indirizzo resta vivo, nessuno si iscrive a un evento finito |
| Privacy, cookie, accessibilità, area riservata | Restano quelle della bozza. L'area riservata in `noindex` | Servono per legge o ai clienti, non competono con le altre pagine |
| Moduli | Tutti su `/api/`, già pronti | Il modulo di preventivo porta a `/contatti/`, come oggi |

## Correzioni ammesse

Sono le **uniche** differenze volute rispetto a oggi. Stanno in `correzioni.json` e il controllo accetta solo queste.

**Titoli e descrizioni sbagliati**

| Pagina | Titolo nuovo | Descrizione nuova |
|---|---|---|
| `/finestre-in-alluminio/` | Vendita Infissi e Finestre in alluminio – Bologna Casalecchio Castenaso – Infissi Group | Infissi Group si occupa della vendita di finestre in alluminio a Bologna. Scopri gli infissi in alluminio presso i punti vendita di Castenaso e Casalecchio |
| `/porte-linvisibile/` | Porte Linvisibile – Bologna – Casalecchio di Reno – Infissi Group | Infissi Group propone le porte Linvisibile a Bologna: porte e sistemi di chiusura a totale filo muro. Scopri le collezioni a Casalecchio di Reno e Castenaso. |
| `/tende-darredo/` | Tende d'arredo – Bologna – Casalecchio di Reno – Infissi Group Mottura | Infissi Group si occupa della vendita e installazione di tende d'arredo a Bologna. Siamo rivenditori ufficiali Mottura. Siamo a Casalecchio di Reno e Castenaso. |

**Descrizioni mancanti nelle pagine**

| Pagina | Descrizione |
|---|---|
| `/infissi-castenaso-bologna/` | Home Design Gallery di Infissi Group a Castenaso (Bologna): oltre 800 m² con una vera casa per scegliere infissi, porte e sistemi di design. |
| `/infissi-casalecchio-bologna/` | Atelier Infissi Group a Casalecchio di Reno (Bologna): uno spazio raccolto per scegliere finestre, porte e soluzioni di design con un consulente. |
| `/realizzazioni/` | Le realizzazioni di Infissi Group Bologna: i nostri lavori per interni ed esterni con infissi, porte, pergole e vetrate. |
| `/i-nostri-plus/` | Tempistiche certe, posa certificata IFT e una squadra tutta interna: perché affidarsi a Infissi Group per gli infissi a Bologna. |
| `/il-nostro-team/` | Il team di Infissi Group: reparto commerciale, amministrativo e tecnico al lavoro su infissi, serramenti e soluzioni su misura a Bologna. |
| `/infissi-group-per-il-sociale/` | Infissi Group sostiene il sociale: i progetti con Fondazione Sant'Orsola, Ageop Ricerca e Fondazione ANT. |
| `/news-social/` | Approfondimenti, guide e novità di Infissi Group: bonus, detrazioni, finestre, porte, pergole e vita dell'azienda. |

I **27 articoli** senza descrizione la ricevono dalla prima frase dell'articolo, al massimo 155 caratteri. Categorie e tag restano senza, come oggi.
Le descrizioni oltre 160 caratteri **non** si toccano: è lavoro della transizione 2.

**H1**

| Pagina | Oggi | Transizione 1 |
|---|---|---|
| `/il-nostro-team/` | nessuno | Il nostro team |
| `/infissi-group-adv/` | nessuno | Infissi Group ADV |
| `/news-social/` | 8 | News (gli altri diventano H2 o H3) |
| Articoli | titolo, titoli correlati e a volte uno nel testo | solo il titolo dell'articolo |
| Categorie e tag | da 2 a 11 | solo il nome della categoria o del tag |

**Menu:** stesse voci e destinazioni di oggi, tranne tre. "Porte Bertolotto" va a `/porte/` e "Porte Lualdi" a `/porte-lualdi/`, per via dello scambio. "Arredo e Design", che oggi porta per errore alle finestre, apre solo il sottomenu.

## Le pagine da produrre

| Gruppo | Quante | Grafica di partenza nella bozza |
|---|---|---|
| Prodotti | 30 | `finestre/`, `porte/`, `oscuramento/`, `outdoor/`, `arredo-design/` |
| Azienda, servizi, showroom, eventi | 22 | `chi-siamo/`, `bonus-servizi/`, `comunicazione/`, `contatti/`, `faq/`, `realizzazioni/` |
| Home | 1 | `index.html` |
| News: elenco e articoli | 51 | `news/` |
| Categorie e tag | 26 | elenco di `news/` |
| **Totale agli stessi indirizzi** | **130** | più i 4 autori rinviati con 301 = 134 |

Pagine senza equivalente nella bozza, da comporre con i componenti esistenti e le foto del sito attuale: `/zanzariere/`, `/inferriate/`, `/tapparelle-veneziane-bologna/`, `/finestre-effetto-legno/`, `/celebration-days/` e i 4 articoli elencati in AGENTS.md.

## File

| File in `_sorgenti/transizione/` | Compito |
|---|---|
| `scarica.py` | Fotografa il sito attuale e scarica le foto che mancano |
| `dati/riferimento.json` | La fotografia: non si modifica mai a mano |
| `contenuti/*.json` | Un file per pagina: i blocchi che il generatore impagina |
| `correzioni.json` | Le differenze ammesse |
| `parti/inizio.html`, `parti/fine.html` | Testata con menu, footer, preventivatore e cookie |
| `modelli.py` | Pezzi grafici: sezioni, foto, dati strutturati |
| `genera.py` | Scrive le pagine HTML |
| `confronta.py` | Confronta le pagine generate con la fotografia |
| `test_transizione.py` | Prove automatiche degli script |

## Punti dove è facile sbagliare

1. Testo presente due volte nel codice WordPress (versione computer e telefono, caroselli): deve comparire una volta sola.
2. `/𝗖𝗼𝘀𝘁𝗿𝘂𝗶𝗮𝗺𝗼-𝗶𝗻𝘀𝗶𝗲𝗺/` ha caratteri speciali che uno zip può rovinare: la pagina sta in una cartella dal nome semplice, servita da una regola in `.htaccess`.
3. Link interni che oggi passano da un rinvio: vanno puntati direttamente alla destinazione finale.
4. Testi nascosti in fisarmoniche, come le FAQ: devono essere nell'HTML, non caricati dopo.
5. Pagina visitata senza JavaScript: testi, link e moduli devono restare usabili.

---

## Compito 1: fotografare il sito attuale

**File:** creare `scarica.py`, `dati/riferimento.json`, `test_transizione.py`.

**Produce:** `estrai(html: str) -> dict` con `titolo, descrizione, canonical, robots, h1: list, titoletti: list[[livello, testo]], testo, link: list[[testo, indirizzo]], immagini: list[[src, alt]], pubblicato, modificato`. `riferimento.json` è un dizionario `{percorso: estrai(...)}`.

- [x] Prova `test_estrai`: da un HTML di esempio con menu, footer, script e un blocco ripetuto, `testo` contiene il blocco una volta sola e non contiene menu e footer.
- [x] Scrivere `estrai` e lo scaricamento: 134 indirizzi dalle sitemap di Yoast, massimo 4 richieste insieme. Testi dal codice pubblicato, date dall'API pubblica `/wp-json/wp/v2/`. Nessun nome di autore salvato.
- [x] Controllo: `riferimento.json` ha 134 voci, nessuna con testo vuoto. `/porte/` contiene "Lualdi", `/faq/` supera 6.000 parole.
- [x] Commit.

## Compito 2: il controllo che protegge la SEO

**File:** creare `confronta.py`, `correzioni.json`; ampliare `test_transizione.py`.

**Produce:** `confronta(vecchia: dict, nuova: dict, correzioni: dict) -> list[str]`, una riga per errore. Da terminale: `python3 _sorgenti/transizione/confronta.py [percorso]`, uscita 0 solo senza errori.

| Controllo | Soglia |
|---|---|
| Titolo e descrizione | identici, o come in `correzioni.json` |
| H1 | esattamente uno, testo atteso |
| Canonical | uguale all'indirizzo della pagina, su `https://infissigroup.com` |
| Testo di oggi ancora presente | almeno 98% delle parole, contando le ripetizioni |
| Parole aggiunte | al massimo 15%, o 60 parole nelle pagine brevi |
| Titoletti di oggi | tutti presenti come H2, H3 o H4 |
| Link interni nel testo | stesse destinazioni, nessuna passa da un rinvio |
| Immagini | tutte con testo alternativo, tranne le decorative |

- [x] Prove: titolo cambiato, H1 doppio, paragrafo mancante, link perso e titolo corretto da `correzioni.json` danno rispettivamente errore, errore, errore, errore, nessun errore.
- [x] Scrivere `confronta` e compilare `correzioni.json` con le tabelle sopra. Lo scambio Lualdi e Bertolotto è la voce `scambi: [["/porte/", "/porte-lualdi/"]]`: vale per testi, titoletti e link, non per titolo e descrizione.
- [x] Controllo: lanciato subito, deve segnalare errori su quasi tutte le pagine. Se passa, il controllo è sbagliato.
- [x] Commit.

## Compito 3: generatore e pagina campione

**File:** creare `modelli.py`, `genera.py`, `contenuti/finestre-in-pvc.json`.

**Produce:** `pagina(dati: dict) -> str` in `modelli.py`. Formato di un contenuto: `{percorso, modello, briciole, blocchi}`. Pronti `testata, testo, invito`; gli altri si aggiungono in `modelli.py` quando servono: `testata, testo, elenco, galleria, faq, schede, marchi, recensioni, mappa, modulo, invito`. Titolo, descrizione e H1 si leggono dal riferimento, mai dal contenuto.

- [x] Ricavare da `finestre/finstral/index.html` testata, footer, preventivatore e script comuni. Sostituire il menu con le voci di oggi. Togliere il cambio lingua e `hreflang`.
- [x] Dati strutturati: `WebPage`, `BreadcrumbList` e l'attività con le due sedi, come nella bozza. Per gli articoli `BlogPosting` con le date originali.
- [x] Generare `/finestre-in-pvc/`. `confronta.py /finestre-in-pvc/` deve dare 0 errori.
- [x] Controllo visivo a 375, 768, 1280 e 1600 px, e senza JavaScript.
- [x] Commit.
- [x] **Fermarsi: mostrare la pagina e aspettare l'ok sulla grafica prima di produrre le altre.** Il 29 dicembre 2026 è stato chiesto di procedere con tutte le pagine e di rivedere la grafica alla fine.

## Compito 4: le 30 pagine prodotto

**File:** `contenuti/` per ciascuna pagina.

Finestre: `/vendita-finestre-finstral-bologna-infissi-group/`, `/finestre-in-pvc/`, `/finestre-in-alluminio/`, `/finestre-in-legno/`, `/finestre-in-legno-alluminio/`, `/finestre-effetto-legno/`
Porte e sicurezza: `/porte/`, `/porte-lualdi/`, `/porte-linvisibile/`, `/blindati/`, `/blindati-dierre/`, `/blindati-oikos/`, `/sicurezza/`, `/inferriate/`
Oscuramento: `/sistemi-oscuranti-per-finestre-bologna/`, `/tapparelle-veneziane-bologna/`, `/avvolgibili-di-sicurezza/`, `/persiane-bologna/`, `/frangisole-bologna/`, `/schermature-solari-bologna/`, `/tende-tecniche-bologna/`, `/zanzariere/`
Esterni: `/infissi-per-esterno/`, `/pergole-vetrate-bologna/`, `/tende-da-sole/`
Arredo: `/cabine-armadio/`, `/scale-darredo/`, `/superfici-e-applicazioni/`, `/tende-darredo/`
Riepilogo: `/prodotti/`

- [x] Scaricare in WebP (qualità 82, larghezze 768 e 1536) le foto delle pagine senza equivalente e quelle degli articoli mancanti, in `assets/img/transizione/`. Copiare il PDF del regolamento Celebration Days in `assets/documenti/`.
- [x] Prova `test_scambio`: il testo di `/porte/` contiene "Bertolotto" e non la presentazione di Lualdi, `/porte-lualdi/` il contrario.
- [x] Scrivere i contenuti un gruppo alla volta. Dopo ogni gruppo: `confronta.py` con 0 errori sulle sue pagine, poi commit.
- [x] Aggiungere un link in evidenza alle pagine che oggi non sono nel menu: `/zanzariere/`, `/inferriate/`, `/tapparelle-veneziane-bologna/`, `/finestre-effetto-legno/`, `/blindati/`, `/sicurezza/`, `/infissi-per-esterno/`, `/sistemi-oscuranti-per-finestre-bologna/`. Vanno nel footer, colonna "Prodotti".

## Compito 5: azienda, servizi, showroom, eventi

**File:** `contenuti/` per 22 pagine.

`/chi-siamo/`, `/i-nostri-plus/`, `/il-nostro-team/`, `/servizi-bonus/`, `/detrazioni-fiscali/`, `/finanziamenti/`, `/posa-certificata/`, `/comunicazione/`, `/infissi-group-per-lo-sport/`, `/infissi-group-per-il-sociale/`, `/infissi-group-adv/`, `/realizzazioni/`, `/infissi-group-inliving/`, `/infissi-group-outdoor/`, `/faq/`, `/lavora-con-noi/`, `/contatti/`, `/infissi-castenaso-bologna/`, `/infissi-casalecchio-bologna/`, `/infissi-group-a-casalecchio/`, `/celebration-days/`, `/fragilita-solidarieta-comunita/`

- [x] FAQ: tutte le domande in `<details>`, risposte nell'HTML.
- [x] Realizzazioni, InLiving e Outdoor: gallerie di foto senza link alle schede dei progetti e senza testimonianze.
- [x] Moduli: contatti e showroom su `/api/`, candidature su `/api/candidature.php`. Eventi senza modulo.
- [x] `confronta.py` con 0 errori su tutte e 22. Commit.

## Compito 6: home

**File:** `contenuti/home.json`; usa `assets/pagina-home.css`.

- [x] H1 "Infissi Bologna", come oggi. "Il design incontra la tua casa" resta come frase grande sopra, non come titolo HTML.
- [x] Mantenere testi e ordine degli argomenti: finestre, porte, outdoor, zanzariere, sicurezza, linea prodotti, perché sceglierci, recensioni. I testi ripetuti dai caroselli compaiono una volta.
- [x] Recensioni: solo quelle già pubblicate oggi, con le stesse parole.
- [x] `confronta.py /` con 0 errori e controllo visivo alle 4 larghezze. Commit.

## Compito 7: news, categorie e tag

**File:** `contenuti/articoli/*.json` generati da `scarica.py`, poi rivisti.

- [x] Prova `test_descrizione`: la descrizione automatica non supera 155 caratteri e non taglia una parola a metà.
- [x] 50 articoli all'indirizzo di oggi, senza `/news/`, con date originali. Correlati come H3.
- [x] `/news-social/` con tutti gli articoli in una sola pagina. 7 categorie e 19 tag generati dai dati, con gli stessi titoli di oggi.
- [x] Rileggere una per una le 27 descrizioni automatiche.
- [x] `confronta.py` con 0 errori su 77 pagine (per categorie e tag la soglia sul testo vale sui titoli degli articoli elencati). Commit.

## Compito 8: indirizzi, rinvii e pulizia

**File:** modificare `.htaccess`, `_sorgenti/sitemap.py`, `sitemap.xml`, `404.html`; togliere le pagine della bozza che non servono qui.

- [x] Togliere dal branch `en/`, `finestre/`, `outdoor/`, `oscuramento/`, `arredo-design/`, `bonus-servizi/`, `news/`, `preventivo/`, `persiane/`, `tende/` e le sottopagine di `porte/`, `chi-siamo/`, `contatti/`, `comunicazione/`, `realizzazioni/`, `sicurezza/`.
- [x] Togliere da `.htaccess` i 32 rinvii della bozza e mettere questi:

| Da | A |
|---|---|
| `/author/…` | `/news-social/` |
| `/2024/…`, `/2025/…`, `/2026/…` (archivi per data) | `/news-social/` |
| `/news-social/page/N/`, `/category/X/page/N/` | la prima pagina dell'elenco |
| `/feed/` | `/news-social/` |
| `/detrazioni-fiscali-infissi-2025-2/` | `/detrazioni-fiscali-infissi-2026/` |
| `/schermature-solari/` | `/schermature-solari-bologna/` |
| `/preventivo/` | `/contatti/` |
| `/sitemap_index.xml` | `/sitemap.xml` |

- [x] Foto in `/wp-content/uploads/`: 301 verso la stessa foto nel sito nuovo, dove esiste. Le altre rispondono 404.
- [x] Sitemap con le 130 pagine più le legali. Area riservata esclusa e in `noindex`.
- [x] `git grep -nE '"/(en|finestre|news|preventivo)/' -- '*.html' '*.js' '*.php'` non trova link a pagine tolte.
- [x] Commit.

## Compito 9: prova generale

- [x] `python3 _sorgenti/transizione/test_transizione.py` e `confronta.py`: tutto verde.
- [x] Replica locale con Apache, PHP e MySQL: i 134 indirizzi di oggi danno 200, o un solo 301 verso una pagina 200 (solo i 4 autori). Nessuna catena di rinvii.
- [x] Nessun link, foto o ancora rotti. Moduli e area riservata provati con invio. Fatto a 390, 768 e 1280 px, con un finto server email.
- [x] Rigenerare lo zip e aggiornare AGENTS.md e [GUIDA.md](../hostinger/GUIDA.md).
- [x] Commit.

---

## Pubblicazione

**Prima**
1. Esportare da Search Console pagine e query degli ultimi 16 mesi: è il termine di paragone.
2. Backup completo del WordPress e vecchio hosting attivo per almeno 3 mesi.
3. Rilanciare `scarica.py`: se nel frattempo sono usciti articoli o modifiche sul WordPress, riportarli. Da qui in poi non si pubblica più niente lì.
4. Provare il pacchetto sul dominio temporaneo, che resta nascosto a Google.

**Il giorno del passaggio**, evitando venerdì e periodi di alta richiesta
5. Spostare il dominio mantenendo i record MX e SPF della posta.
6. Controllare `robots.txt`, assenza di `noindex`, HTTPS, 10 indirizzi a campione e un invio per ogni modulo.
7. Inviare `sitemap.xml` a Search Console e chiedere l'indicizzazione di home e pagine principali.

**Dopo**
8. Prima settimana, ogni giorno: errori 404 e copertura in Search Console.
9. Dalla seconda, ogni settimana: clic, impressioni e posizione delle 20 pagine più visitate, contro lo stesso periodo precedente.
10. Oscillazioni nelle prime settimane sono normali. Se una pagina importante cala nettamente e non recupera, si confrontano testo e titolo con la fotografia. Se il problema è generale, si torna al WordPress.
11. La transizione 2 parte solo dopo almeno 4 settimane di dati stabili.

## Da chiarire con il cliente

Non blocca l'inizio dei lavori:
- Zanzariere MV Line, inferriate, tapparelle, veneziane e porte blindate Maestro sono ancora in vendita? Nella transizione 1 le pagine restano comunque.
- Le recensioni in home e i nomi del team sono aggiornati?
- Lo scambio Lualdi e Bertolotto va bene?
