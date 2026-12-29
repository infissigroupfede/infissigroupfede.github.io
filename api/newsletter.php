<?php
/*
  POST { email, consenso, lingua, pagina }: iscrizione alla newsletter con doppia conferma via email.
  La risposta è la stessa anche se l'indirizzo è già iscritto, così non rivela chi c'è nell'elenco.
*/
declare(strict_types=1);
require __DIR__ . "/_moduli.php";

apri_modulo("website");
$email = mb_strtolower(testo($_POST, "email", 190));
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) errore(422, "email", t(EMAIL_ERRATA));
if (testo($_POST, "consenso") !== "si") errore(422, "consenso", t(["Per iscriverti spunta la casella del consenso.", "To subscribe, please tick the consent box."]));
limita_invii("newsletter");

$q = db()->prepare("SELECT confermato_il, chiesto_il > NOW() - INTERVAL 5 MINUTE AS appena FROM newsletter_iscritti WHERE email = ?");
$q->execute([$email]);
$c = $q->fetch();
if ($c && ($c["confermato_il"] !== null || $c["appena"])) inviato();

$token = bin2hex(random_bytes(32));
$lingua = inglese() ? "en" : "it";
db()->prepare("INSERT INTO newsletter_iscritti (email, lingua, pagina, token, chiesto_il) VALUES (?, ?, ?, ?, NOW())
  ON DUPLICATE KEY UPDATE lingua = VALUES(lingua), pagina = VALUES(pagina), token = VALUES(token), chiesto_il = NOW()")
  ->execute([$email, $lingua, testo($_POST, "pagina", 200), $token]);

$link = rtrim(config()["sito"], "/") . "/api/newsletter-conferma.php?l=$lingua&t=$token";
$ok = invia_mail($email, t(["Conferma l'iscrizione alla newsletter", "Confirm your newsletter subscription"]), t([
  "Ciao,\n\nper ricevere la newsletter di Infissi Group conferma il tuo indirizzo aprendo questo link:\n\n$link\n\nSe non hai chiesto tu l'iscrizione, ignora questa email: non riceverai altro.\n\nInfissi Group\n",
  "Hello,\n\nto receive the Infissi Group newsletter, confirm your address by opening this link:\n\n$link\n\nIf you did not ask to subscribe, ignore this email: you will not receive anything else.\n\nInfissi Group\n",
]));
if (!$ok) {
  db()->prepare("DELETE FROM newsletter_iscritti WHERE email = ? AND confermato_il IS NULL")->execute([$email]);
  errore(502, "invio", t(["Non siamo riusciti a inviare l'email di conferma. Riprova tra poco.", "We could not send the confirmation email. Please try again in a moment."]));
}
inviato();
