# AGENTS.md: sito Infissi Group

Punto di partenza per chiunque lavori a questo repo, persona o agente. Dice cosa stiamo facendo, a che punto siamo e cosa non va toccato.
Aggiornato al **29 dicembre 2026**. Quando cambia una decisione o si chiude una fase, aggiornare questo file nello stesso commit.

> Il repo è pubblico: qui non vanno mai password, dati di clienti o note riservate.

## 1. Obiettivo

Sostituire l'attuale sito WordPress di Infissi Group (<https://infissigroup.com/>) con il nuovo sito statico, ospitato su Hostinger, **senza perdere il posizionamento su Google**.

Il passaggio è graduale, in circa 3 mesi: si parte da un sito di transizione vicino a quello attuale per testi e titoli, e si arriva alla versione definitiva.

## 2. Le versioni

| Versione | Dove | Cos'è | Stato |
|---|---|---|---|
| Sito attuale | infissigroup.com (WordPress) | Quello che Google conosce oggi | Online, da conservare con un backup |
| `main` | GitHub, pubblicato con GitHub Pages | Testi e immagini **definitivi** | **Non si tocca** |
| `sito-bozza-finale` | branch locale (prima si chiamava `sito-v1`) | `main` reso pronto per Hostinger, stessi testi e immagini | Pronto, da sistemare dopo le transizioni |
| `transizione-1` | branch locale, nato da `sito-bozza-finale` | Nuova grafica con indirizzi, titoli, H1 e testi del WordPress | Completo in locale, da rivedere e provare su Hostinger |
| `transizione-2` | branch da creare, se serve | Titoli e testi aggiornati a gruppi | Da fare |

Non serve un secondo repo.

## 3. Regole

1. **Mai modificare `main`**: niente commit, merge o push su quel branch.
2. Commit e push solo quando vengono chiesti.
3. Una variabile per volta: grafica, testi e indirizzi non cambiano nello stesso momento.
4. Se un indirizzo cambia, cambia **una volta sola**, con un 301 verso la pagina equivalente. Mai rinvii in massa alla home.
5. Non eliminare pagine o articoli del sito attuale senza prima averne guardato il traffico in Search Console.
6. Password solo in `api/config.php`, che esiste solo sul server ed è escluso da git.
7. Nei testi non inventare dati, prezzi, recensioni o certificazioni.
8. Gli indirizzi email destinatari restano `info@wonder-web.it` finché non viene deciso altro.

## 4. Cosa è stato fatto su `sito-bozza-finale`

- **Realizzazioni**: i 5 progetti prima segnati come esempio ora sono progetti reali, senza `noindex`.
- **CSS e JS**: raccolti in file comuni (`assets/sito.css`, `assets/sito.js`, `assets/pagina-*.css`). HTML da circa 39 a 13 MB, stesso aspetto nei confronti tra vecchio e nuovo.
- **Immagini**: quelle delle pagine sono in WebP in `assets/img/`. Restano JPG le copie per anteprime social e dati strutturati. 104 foto non mostrate da nessuna parte (circa 11 MB) sono in `_sorgenti/immagini-non-usate/`.
- **Moduli PHP**: preventivo e visita in showroom, contatti, candidature, newsletter con doppia conferma.
- **Area riservata**: registrazione, accesso, recupero password e download di documenti, con MySQL.
- **Server**: `.htaccess` con HTTPS, 301, cache e blocco dei file di lavoro. I motori di ricerca sono ammessi solo su infissigroup.com: ogni altro dominio riceve `noindex`.
- **SEO tecnica**: `sitemap.xml` (220 pagine), `robots-online.txt`, dati strutturati, versione inglese in `/en/`.

**Provato** in una replica locale con Apache, PHP 8.5, MySQL 8 e un finto server email.
**Non provato** su Hostinger, con una casella email vera o con PHP 8.1.

## 5. Analisi SEO: sito attuale e v1

Analisi del 29 dicembre 2026 sulle 134 pagine nella sitemap del WordPress: 54 pagine, 50 articoli, 30 archivi (19 tag, 7 categorie, 4 autori).

**Limite importante:** mancano i dati di Search Console. L'analisi dice cosa cambia tra i due siti, non quali pagine portano visite.

### Rischi se la v1 andasse online così com'è

- **Indirizzi**: 124 dei 134 attuali non esistono nella v1. 43 articoli su 50 hanno lo stesso nome ma sotto `/news/`.
- **Parola "infissi"**: da circa 1.200 a 500 presenze nei testi. L'H1 della home passa da "Infissi Bologna" a "il design incontra la tua casa".
- **Testi**: nelle 11 pagine principali confrontate resta tra l'11% e il 68% delle parole attuali.
- **Prodotti senza una pagina propria**: zanzariere, inferriate, tapparelle e veneziane, finestre effetto legno. "Inferriate" non compare mai nella v1.
- **Articoli assenti**:
  - `/guida-completa-alla-scelta-delle-tapparelle-materiali-design-e-prezzi/`
  - `/tapparelle-i-migliori-consigli-per-comfort-sicurezza-ed-efficienza-energetica/`
  - `/infissi-group-larte-di-abitare-gli-spazi-la-home-design-gallery-si-racconta-attraverso-una-nuova-mostra/`
  - `/infissi-group-tra-i-campioni-della-crescita-2027-quarto-anno-consecutivo-e-125-posizioni-guadagnate-in-classifica/`

### Problemi già presenti sul sito attuale

- `/finestre-in-alluminio/`: titolo e descrizione parlano di finestre in legno.
- `/porte-linvisibile/`: titolo e descrizione di Bertolotto, uguali a `/porte/`.
- `/porte/` e `/porte-lualdi/`: contenuti invertiti. La prima ha titolo Bertolotto e presenta Lualdi, la seconda il contrario.
- `/tende-darredo/`: titolo e descrizione uguali a `/tende-tecniche-bologna/`.
- 64 pagine senza descrizione (archivi compresi), 21 con più di 160 caratteri.
- 75 pagine con più di un H1.
- Archivi tag e autore indicizzabili, con poco valore.

## 6. Piano di transizione

| Fase | Cambia | Resta uguale |
|---|---|---|
| **Transizione 1**, mese 1 | Grafica, velocità, moduli, dati strutturati | Indirizzi, titoli, H1, testi |
| **Transizione 2**, mese 2 | Titoli, descrizioni e testi, a gruppi di 10-15 pagine | Indirizzi |
| **Definitivo**, mese 3 | Testi e immagini di `main`, versione inglese | Indirizzi, se la proposta viene accettata |

La gradualità non è richiesta da Google: serve a capire quale modifica ha causato un eventuale calo. Si passa alla fase successiva solo se i dati di Search Console sono stabili.

### Transizione 1: cosa fare

Il piano operativo, con compiti, controlli e correzioni ammesse, è in [`_sorgenti/transizione/PIANO.md`](_sorgenti/transizione/PIANO.md). In breve:

- [x] Commit del lavoro e creazione di `transizione-1`
- [x] 1. Fotografare il sito attuale
- [x] 2. Scrivere il controllo automatico che confronta nuovo e vecchio
- [x] 3. Generatore e pagina campione `/finestre-in-pvc/`
- [x] 4. Pagine prodotto (30)
- [x] 5. Azienda, servizi, showroom, eventi (22)
- [x] 6. Home
- [x] 7. News, categorie e tag (77)
- [x] 8. Indirizzi, rinvii e pulizia
- [x] 9. Prova generale e pacchetto
- [ ] Revisione della grafica e dei contenuti
- [ ] Prova su Hostinger con dominio temporaneo, database e casella email veri

**Esito della prova locale (29 dicembre 2026)**: 130 pagine su 130 superano `confronta.py`. Dei 134 indirizzi di oggi 130 rispondono 200 e i 4 autori fanno un solo 301. 173 foto di `/wp-content/uploads/` rimandano alla copia nuova, le altre danno 404. Moduli, newsletter e area riservata funzionano con un finto server email.

**Cosa resta fuori da questo branch**, ma c'è in `sito-bozza-finale`: versione inglese, 13 pagine sotto `/realizzazioni/` (11 schede di progetto con testimonianze e le due linee), `/contatti/professionisti/`, gli articoli "Edilizia libera 2026" e "Finstral Studio Architect Talk", i testi riscritti delle pagine e le loro sezioni nuove.

### Transizione 2: titoli proposti

| Pagina | Titolo attuale | Proposta |
|---|---|---|
| Home | Migliori Infissi e Finestre a Bologna - Infissi Group Bologna | Infissi e finestre a Bologna \| Infissi Group |
| Finestre | vendita finestre finstral - Bologna - Infissi Group | Finestre Finstral a Bologna \| Infissi Group |
| PVC | Vendita Infissi e Finestre in pvc – Bologna Casalecchio Castenaso – Infissi Group | Finestre e infissi in PVC a Bologna \| Infissi Group |
| Porte | Porte interne – Bologna – Casalecchio di Reno – Porte Bertolotto Infissi Group | Porte interne a Bologna \| Infissi Group |
| Blindati | Porte blindate e infissi blindati – Bologna – Casalecchio di Reno – Infissi Group | Porte blindate a Bologna \| Infissi Group |
| Pergole | Pergole - Vetrate – Bologna – Casalecchio di Reno – Infissi Group - Gaviota | Pergole e vetrate a Bologna \| Infissi Group |

Per la home si propone l'H1 "Infissi e finestre a Bologna", con "il design incontra la tua casa" come frase grande sopra, anche nel definitivo. Sono proposte: vanno riviste con le query di Search Console.

## 7. Corrispondenza degli indirizzi

Serve per sapere da quale pagina della v1 prendere la grafica. Se un giorno si adottano gli indirizzi della v1, è la base per i 301. Gli abbinamenti segnati con * sono approssimativi.

| Sito attuale | Pagina v1 |
|---|---|
| `/` | `/` |
| `/prodotti/` | nessuna (sezione prodotti della home) |
| `/vendita-finestre-finstral-bologna-infissi-group/` | `/finestre/` |
| `/finestre-in-pvc/` | `/finestre/finstral/` |
| `/finestre-in-alluminio/` | `/finestre/alluminio/` |
| `/finestre-in-legno/` | `/finestre/legno/` |
| `/finestre-in-legno-alluminio/` | `/finestre/legno-alluminio/` |
| `/finestre-effetto-legno/` | **manca** |
| `/porte/` (titolo Bertolotto, contenuto Lualdi) | `/porte/bertolotto/` |
| `/porte-lualdi/` (titolo Lualdi, contenuto Bertolotto) | `/porte/lualdi/` |
| `/porte-linvisibile/` | `/porte/linvisibile/` |
| `/blindati/` | `/porte/` * |
| `/blindati-dierre/` | `/porte/blindati-dierre/` |
| `/blindati-oikos/` | `/porte/blindati-oikos/` |
| `/sicurezza/` | `/porte/` * |
| `/inferriate/` | **manca** |
| `/zanzariere/` | **manca** |
| `/tapparelle-veneziane-bologna/` | **manca** (vicina: `/oscuramento/avvolgibili-sicurezza/`) |
| `/avvolgibili-di-sicurezza/` | `/oscuramento/avvolgibili-sicurezza/` |
| `/sistemi-oscuranti-per-finestre-bologna/` | `/oscuramento/` |
| `/persiane-bologna/` | `/oscuramento/persiane-scuri/` |
| `/frangisole-bologna/` | `/oscuramento/frangisole/` |
| `/schermature-solari-bologna/` | `/oscuramento/schermature/` |
| `/tende-tecniche-bologna/` | `/oscuramento/tende-tecniche/` |
| `/tende-darredo/` | `/arredo-design/tessuti-tendaggi/` |
| `/infissi-per-esterno/` | `/outdoor/` |
| `/pergole-vetrate-bologna/` | `/outdoor/pergole-vetrate/` |
| `/tende-da-sole/` | `/outdoor/tende-da-sole/` |
| `/cabine-armadio/` | `/arredo-design/cabine-armadio/` |
| `/scale-darredo/` | `/arredo-design/scale/` |
| `/superfici-e-applicazioni/` | `/arredo-design/superfici/` |
| `/servizi-bonus/` | `/bonus-servizi/` |
| `/detrazioni-fiscali/` | `/bonus-servizi/detrazioni-fiscali/` |
| `/finanziamenti/` | `/bonus-servizi/finanziamenti/` |
| `/posa-certificata/` | `/bonus-servizi/posa-certificata/` |
| `/chi-siamo/` | `/chi-siamo/azienda/` |
| `/i-nostri-plus/` | `/chi-siamo/plus/` |
| `/il-nostro-team/` | `/chi-siamo/team/` |
| `/realizzazioni/` | `/realizzazioni/` |
| `/infissi-group-inliving/`, `/infissi-group-outdoor/` | pagine di linea in `/realizzazioni/` * |
| `/comunicazione/` | `/comunicazione/` |
| `/infissi-group-per-lo-sport/` | `/comunicazione/sport/` |
| `/infissi-group-per-il-sociale/` | `/comunicazione/sociale/` |
| `/infissi-group-adv/` | `/comunicazione/adv/` |
| `/news-social/` | `/news/` |
| `/contatti/` | `/contatti/` |
| `/infissi-castenaso-bologna/` | `/contatti/castenaso/` |
| `/infissi-casalecchio-bologna/`, `/infissi-group-a-casalecchio/` | `/contatti/casalecchio/` |
| `/lavora-con-noi/` | `/contatti/lavora-con-noi/` |
| `/faq/` | `/faq/` |
| `/fragilita-solidarieta-comunita/` | `/news/fragilita-solidarieta-comunita-incontro-home-design-gallery/` * |
| `/celebration-days/` | **manca** |

**Articoli**: `/nome-articolo/` diventa `/news/nome-articolo/` per 43 su 50. Quattro mancano (punto 5). Gli altri tre:

| Sito attuale | Pagina v1 |
|---|---|
| `/𝗖𝗼𝘀𝘁𝗿𝘂𝗶𝗮𝗺𝗼-𝗶𝗻𝘀𝗶𝗲𝗺/` (caratteri speciali nell'indirizzo) | `/news/costruiamo-insieme-il-parco-della-luna/` |
| `/premio-eubiosia-2026-fondazione-ant-riconosce-limpegno-di-infissi-group/` | `/news/premio-eubiosia-2026-fondazione-ant/` |
| `/federazione-edilizia-ascom-bologna-infissi-group-nel-direttivo/` | `/news/nasce-la-federazione-imprese-e-servizi-edilizia-confcommercio-ascom-bologna/` * |

## 8. Decisioni

**Prese**
- `main` è la versione definitiva per testi e immagini e resta intatto.
- Il passaggio è graduale, su circa 3 mesi.
- Prima un dominio temporaneo su Hostinger, poi il trasferimento di infissigroup.com.
- La prenotazione degli incontri per i professionisti resta com'è, per ora.
- Tutti i moduli inviano a `info@wonder-web.it`.
- La transizione 1 mantiene indirizzi, titoli, descrizioni, H1, testi e link del WordPress; cambia la grafica. Le sole eccezioni sono elencate nel piano.

**Aperte**
- Tenere gli indirizzi del WordPress anche nel definitivo? È la proposta: evita la modifica più rischiosa.
- Zanzariere, inferriate, tapparelle, veneziane e finestre effetto legno sono ancora in vendita? Se sì, le pagine restano anche nel definitivo.
- H1 della home nella versione definitiva.
- Serve una transizione 2 separata, o bastano aggiornamenti a gruppi sullo stesso branch?

## 9. Cosa serve dall'esterno

- [ ] Search Console: pagine e query degli ultimi 12-16 mesi
- [ ] Backup completo del WordPress (file e database) e vecchio hosting attivo durante il passaggio
- [ ] Su Hostinger: database MySQL, casella email per l'invio, `api/config.php` compilato
- [ ] Documenti da mettere nell'area riservata
- [ ] Conferma del cliente su testi e testimonianze delle realizzazioni
- [ ] Informativa privacy aggiornata per area riservata e newsletter, vista da un consulente

## 10. Problemi noti

- `/contatti/professionisti/` (solo in `sito-bozza-finale`, anche in inglese) è una simulazione: `DEMO_MODE` in `assets/prenota.js`. Chi prenota vede la conferma ma non parte nessuna email.
- La newsletter raccoglie le iscrizioni, ma l'invio va fatto con un servizio a parte.
- Le anteprime social puntano a infissigroup.com: sul dominio temporaneo l'immagine non si vede.
- Al trasferimento del dominio vanno mantenuti i record MX e SPF di Google, altrimenti si ferma la posta aziendale.

## 11. Struttura e comandi

| Percorso | Contenuto |
|---|---|
| pagine in cartelle con `index.html` | Sito in italiano; inglese in `en/` |
| `assets/` | CSS, JS, font e immagini |
| `api/` | PHP dei moduli, newsletter e area riservata (`api/area/`) |
| `_sorgenti/` | Generatori, dati e documenti: mai online |
| `_sorgenti/realizzazioni/progetti.json` | Dati delle realizzazioni |
| `_sorgenti/transizione/PIANO.md` | Piano operativo della transizione 1 |
| `_sorgenti/transizione/contenuti/` | Testi e struttura delle pagine di transizione: si modificano qui, non nell'HTML |
| `_sorgenti/transizione/correzioni.json` | Differenze volute rispetto al WordPress, con il motivo |
| `_sorgenti/transizione/dati/` | Fotografia del WordPress e abbinamento delle foto |
| `_sorgenti/hostinger/GUIDA.md` | Pubblicazione passo per passo |
| `_sorgenti/IMMAGINI.md` | Regole per le foto |

Dalla cartella del sito:

```bash
python3 _sorgenti/transizione/genera.py        # scrive le pagine di transizione da contenuti/*.json
python3 _sorgenti/transizione/confronta.py     # confronta le pagine con il sito attuale (0 errori = si può pubblicare)
python3 _sorgenti/transizione/test_transizione.py
python3 _sorgenti/transizione/servizio.py      # menu e footer su 404, pagine legali e area riservata
python3 _sorgenti/transizione/rinvii.py        # scrive i 301 del WordPress in .htaccess
python3 _sorgenti/realizzazioni/genera.py      # solo su sito-bozza-finale: rigenera le realizzazioni
python3 _sorgenti/area-riservata/genera.py     # rigenera le pagine dell'area riservata
python3 _sorgenti/sitemap.py                   # aggiorna sitemap.xml
python3 _sorgenti/versione.py                  # aggiorna ?v= dopo modifiche a CSS o JS
python3 _sorgenti/hostinger/pacchetto.py       # sitemap, versioni e zip per Hostinger
```

Prima di pubblicare: nessun link rotto, moduli provati con invio reale, `/api/config.php` risponde 403, `robots.txt` corretto per il dominio.
