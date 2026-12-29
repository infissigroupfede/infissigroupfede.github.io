<?php
/* POST: modulo "Scrivici" di /contatti/ e /en/contact/ */
declare(strict_types=1);
require __DIR__ . "/_moduli.php";

apri_modulo("sito");
[$nome, $email, $telefono] = chi_scrive(false);
$messaggio = testo_lungo($_POST, "messaggio");
if ($messaggio === "") errore(422, "messaggio", t(["Scrivi il messaggio.", "Write your message."]));
limita_invii("contatti");

spedisci("contatti", "Messaggio dal sito: $nome", righe([
  "Nome" => $nome,
  "Email" => $email,
  "Telefono" => $telefono,
  "Comune dell'intervento" => testo($_POST, "comune"),
  "Messaggio" => "$messaggio\n",
]), $email, $nome);
