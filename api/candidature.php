<?php
/* POST: modulo "Lavora con noi" di /contatti/lavora-con-noi/ e /en/contact/careers/, con curriculum allegato */
declare(strict_types=1);
require __DIR__ . "/_moduli.php";

apri_modulo("sito");
[$nome, $email, $telefono] = chi_scrive(true);
$profilo = testo($_POST, "profilo");
if ($profilo === "") errore(422, "profilo", t(["Scegli un profilo.", "Choose a profile."]));
$cv = allegato("cv", [
  "pdf" => ["application/pdf"],
  "doc" => ["application/msword", "application/vnd.ms-office", "application/x-ole-storage", "application/CDFV2"],
  "docx" => ["application/vnd.openxmlformats-officedocument.wordprocessingml", "application/zip"],
], 5);
if (!$cv) errore(422, "cv", t(["Allega il curriculum.", "Attach your CV."]));
limita_invii("candidature", 5);

spedisci("candidature", "Candidatura dal sito: $nome ($profilo)", righe([
  "Nome" => $nome,
  "Email" => $email,
  "Telefono" => $telefono,
  "Profilo" => $profilo,
  "Presentazione" => ($p = testo_lungo($_POST, "messaggio")) === "" ? "" : "$p\n",
  "Curriculum" => $cv["nome"] . " (allegato)",
]), $email, $nome, [$cv]);
