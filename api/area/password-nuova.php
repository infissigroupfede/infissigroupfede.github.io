<?php
/* POST { token, password }: imposta la nuova password, annulla il link e apre la sessione */
require __DIR__ . "/_lib.php";

$d = solo_post();
$token = testo($d, "token", 100);
if (!preg_match('/^[a-f0-9]{64}$/', $token)) errore(400, "link", "Il link non è valido. Chiedi un nuovo link.");
$password = password_valida($d);

limita("reset_nuova", ip(), 10, 60);

$q = db()->prepare("SELECT utente_id FROM area_reset WHERE token_hash = ? AND scade_il > NOW()");
$q->execute([hash("sha256", $token)]);
$id = $q->fetchColumn();
if (!$id) errore(410, "link", "Il link è scaduto o è già stato usato. Chiedi un nuovo link.");

db()->prepare("UPDATE area_utenti SET password_hash = ? WHERE id = ?")->execute([password_hash($password, PASSWORD_DEFAULT), $id]);
db()->prepare("DELETE FROM area_reset WHERE utente_id = ?")->execute([$id]);
apri_sessione((int)$id);
rispondi(200, ["ok" => true]);
