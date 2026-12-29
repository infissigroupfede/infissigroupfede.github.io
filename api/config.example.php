<?php
/*
  CONFIGURAZIONE del server: moduli, newsletter e area riservata.
  Su Hostinger copia questo file in config.php nella stessa cartella (/api/) e compila i valori.
  config.php non va nel repo (è in .gitignore) e non è raggiungibile dal web (.htaccess).
*/
return [
  // Indirizzo del sito, senza barra finale: serve per i link nelle email.
  // Finché si usa il dominio temporaneo va messo quello, poi https://infissigroup.com
  "sito" => "https://DOMINIO-TEMPORANEO",

  // Chi riceve le richieste del sito. Più indirizzi: ["uno@esempio.it", "due@esempio.it"]
  "destinatari" => [
    "preventivi" => "info@wonder-web.it",
    "contatti" => "info@wonder-web.it",
    "candidature" => "info@wonder-web.it",
    "newsletter" => "info@wonder-web.it",
  ],

  // Casella da cui partono le email. "mittente" deve essere la stessa casella di "utente" (o un suo alias).
  // Hostinger: smtp.hostinger.com, 465, ssl. Google Workspace: smtp.gmail.com, 465, ssl, con una password per le app.
  // Con "host" vuoto si usa mail() di PHP: funziona solo con una casella del dominio e finisce più spesso nello spam.
  "mail" => [
    "mittente" => "",
    "nome_mittente" => "Infissi Group",
    "rispondi_a" => "info@infissigroup.com",
    "host" => "",
    "porta" => 465,
    "sicurezza" => "ssl", // "ssl" per la porta 465, "tls" per la 587
    "utente" => "",
    "password" => "",
  ],

  // hPanel > Database > MySQL: nome database, utente e password creati lì. L'host è quasi sempre localhost.
  // Serve per area riservata e newsletter; preventivi, contatti e candidature funzionano anche senza.
  "db" => [
    "host" => "localhost",
    "nome" => "",
    "utente" => "",
    "password" => "",
  ],

  // Cartella dei file scaricabili dell'area riservata, FUORI da public_html: così nessuno li scarica senza accesso.
  // Su Hostinger public_html sta in /home/uXXXX/domains/DOMINIO/public_html: questa è la cartella accanto.
  // Le sottocartelle diventano le sezioni della pagina (es. "Cataloghi", "Schede tecniche").
  "cartella_file" => dirname(__DIR__, 2) . "/area-riservata-file",
];
