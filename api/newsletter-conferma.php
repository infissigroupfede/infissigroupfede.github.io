<?php
/*
  Conferma (?t=TOKEN) e cancellazione (?t=TOKEN&a=annulla) dell'iscrizione alla newsletter.
  Il link mostra una pagina con un pulsante: i controlli antispam aprono i link da soli e non devono confermare al posto della persona.
*/
declare(strict_types=1);
require __DIR__ . "/_moduli.php";

$token = testo($_GET, "t", 64);
$annulla = testo($_GET, "a") === "annulla";
$en = testo($_GET, "l") === "en";
$_POST["lingua"] = $en ? "en" : "it"; // lingua del link, anche per i messaggi comuni

$q = db()->prepare("SELECT email, confermato_il FROM newsletter_iscritti WHERE token = ?");
$q->execute([$token]);
$c = preg_match('/^[a-f0-9]{64}$/', $token) ? $q->fetch() : false;
if (!$c) pagina(410, t(["Link non valido", "Link not valid"]), t(["Il link è già stato usato per cancellarti oppure è stato sostituito da uno più recente.", "This link was already used to unsubscribe or was replaced by a newer one."]));

if ($_SERVER["REQUEST_METHOD"] === "POST") {
  solo_stessa_origine();
  if ($annulla) {
    db()->prepare("DELETE FROM newsletter_iscritti WHERE token = ?")->execute([$token]);
    pagina(200, t(["Iscrizione cancellata", "Unsubscribed"]), t(["Non riceverai più la nostra newsletter.", "You will no longer receive our newsletter."]));
  }
  if ($c["confermato_il"] === null) {
    db()->prepare("UPDATE newsletter_iscritti SET confermato_il = NOW() WHERE token = ?")->execute([$token]);
    invia_mail(config()["destinatari"]["newsletter"], "Nuovo iscritto alla newsletter", "{$c["email"]} ha confermato l'iscrizione alla newsletter.\n");
  }
  pagina(200, t(["Iscrizione confermata", "Subscription confirmed"]), t(["Grazie: riceverai le nostre novità via email.", "Thank you: you will receive our news by email."]));
}

if (!$annulla && $c["confermato_il"] !== null) pagina(200, t(["Iscrizione confermata", "Subscription confirmed"]), t(["Il tuo indirizzo è già confermato.", "Your address is already confirmed."]));
$testo = $annulla ? t(["Vuoi cancellare l'iscrizione alla newsletter?", "Do you want to unsubscribe from the newsletter?"]) : t(["Un ultimo passo: conferma che vuoi ricevere la nostra newsletter.", "One last step: confirm that you want to receive our newsletter."]);
$pulsante = $annulla ? t(["Cancella l'iscrizione", "Unsubscribe"]) : t(["Conferma l'iscrizione", "Confirm subscription"]);
pagina(200, "Newsletter", $testo, '<form method="post"><button class="btn btn--primary" type="submit">' . htmlspecialchars($pulsante) . "</button></form>");
