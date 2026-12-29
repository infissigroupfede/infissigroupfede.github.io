# Mettere il sito su Hostinger

Serve il piano hosting per siti web con PHP 8.1 o successivo e MySQL.

## 1. Preparare il pacchetto

Dalla cartella del sito:

```bash
python3 _sorgenti/hostinger/pacchetto.py
```

Crea `_pacchetto/sito-infissigroup.zip` con i soli file da pubblicare.

## 2. Caricare i file

1. hPanel > Avanzate > Configurazione PHP: versione 8.1 o successiva. In "Opzioni PHP" `upload_max_filesize` almeno 10M e `post_max_size` almeno 24M.
2. hPanel > File Manager > `public_html`: caricare lo zip ed estrarlo lì dentro. `index.html` deve stare direttamente in `public_html`, non in una sottocartella.
3. Cancellare lo zip dal server. Controllare che ci sia anche `.htaccess` (è un file nascosto).
4. hPanel > Sicurezza > SSL: certificato attivo. Il sito rimanda sempre a HTTPS.

## 3. Database (area riservata e newsletter)

1. hPanel > Database > MySQL: creare database, utente e password.
2. phpMyAdmin > selezionare il database > Importa > `_sorgenti/hostinger/database.sql`.

## 4. Email

Serve una casella vera da cui il sito spedisce, con SMTP autenticato:

| Casella | host | porta | sicurezza |
|---|---|---|---|
| Hostinger | `smtp.hostinger.com` | 465 | `ssl` |
| Google Workspace | `smtp.gmail.com` | 465 | `ssl` (con una "password per le app") |

La posta di infissigroup.com è su Google: quando si trasferisce il dominio **i record MX e SPF di Google vanno mantenuti**, altrimenti la posta aziendale si ferma.

## 5. Configurazione

In `public_html/api/` copiare `config.example.php` in `config.php` e compilare:

- `sito`: indirizzo del dominio temporaneo, con `https://` e senza barra finale
- `destinatari`: ora tutti `info@wonder-web.it`
- `mail`: casella del punto 4 (`mittente` e `utente` sono la stessa casella)
- `db`: dati del punto 3

`config.php` contiene password: non va nel repo né nel pacchetto, e dal web risponde 403.

## 6. Documenti dell'area riservata

Creare la cartella `area-riservata-file` **accanto** a `public_html`, non dentro (per esempio `/home/uXXXX/domains/DOMINIO/area-riservata-file/`).

- I file in cima alla cartella compaiono nella sezione "Documenti".
- Ogni sottocartella è una sezione col suo nome, per esempio `Cataloghi` o `Schede tecniche`.
- Il titolo è il nome del file senza estensione: `Catalogo-Finstral-2026.pdf` diventa "Catalogo Finstral 2026".

Chiunque si registri vede tutti i documenti: non metterci listini riservati o dati di clienti.
Gli iscritti si vedono in phpMyAdmin, tabella `area_utenti` (`marketing` = 1 per chi ha dato il consenso alle email).

## 7. Prova dopo la messa online

1. Home, una pagina interna e un indirizzo inesistente (deve comparire la pagina 404 del sito).
2. `/api/config.php` deve rispondere 403.
3. Un preventivo con foto, un messaggio da Contatti e una candidatura con PDF: devono arrivare al destinatario.
4. Iscrizione alla newsletter (aggiungere `?newsletter` all'indirizzo per rivedere la finestra) e conferma dal link nell'email.
5. Area riservata: registrazione, download di un file, uscita, accesso, password dimenticata.

Se una richiesta non parte, il motivo è nel registro errori PHP (hPanel > Avanzate), nelle righe con `[infissigroup]`.

## 8. Passaggio a infissigroup.com

1. In `api/config.php` cambiare `sito` in `https://infissigroup.com` e, se serve, i destinatari.
2. Non serve toccare robots.txt: `.htaccess` sblocca i motori di ricerca solo su infissigroup.com. Controllare `https://infissigroup.com/robots.txt`.
3. Con il pacchetto di `transizione-1` gli indirizzi sono quelli del WordPress e i pochi 301 sono già in `.htaccess`. Con quello di `sito-bozza-finale` **no**: 124 dei 134 indirizzi di oggi non esistono, quindi prima di pubblicarlo su infissigroup.com vanno preparati i rinvii.
4. Prima di spostare il dominio: backup completo del WordPress (file e database) ed esportazione dei dati di Search Console.
5. Inviare `https://infissigroup.com/sitemap.xml` a Google Search Console.

## Ancora da fare

- **Incontri per i professionisti** (`/contatti/professionisti/`, solo in `sito-bozza-finale`): è ancora una simulazione (`DEMO_MODE` in `assets/prenota.js`). Chi prenota vede la conferma ma non arriva nessuna email.
- **Informativa privacy**: aggiungere area riservata e newsletter (finalità, base giuridica, conservazione). Testo da far verificare al consulente privacy.
- **Newsletter**: il sito raccoglie le iscrizioni confermate (tabella `newsletter_iscritti`), l'invio va fatto con un servizio a parte. In ogni invio mettere il link di cancellazione `SITO/api/newsletter-conferma.php?a=annulla&t=TOKEN`.

## Modifiche al sito

- Stile e script comuni: `assets/sito.css` e `assets/sito.js`; stile di singole pagine in `assets/pagina-*.css`. Dopo una modifica lanciare `python3 _sorgenti/versione.py`.
- Pagine nuove: `python3 _sorgenti/sitemap.py`.
- `pacchetto.py` lancia entrambi da solo.
