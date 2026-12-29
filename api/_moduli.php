<?php
/* Parti comuni ai moduli del sito: preventivo, contatti, candidature, newsletter */
declare(strict_types=1);

const MODULO = true;
require_once __DIR__ . "/_comune.php";

const EMAIL_ERRATA = ["Inserisci un indirizzo email valido.", "Enter a valid email address."];

function t(array $testi): string {
  return $testi[inglese() ? 1 : 0];
}

/* Controlli validi per ogni modulo. Il campo trappola compilato è un bot: si finge un invio riuscito. */
function apri_modulo(string $trappola): void {
  solo_stessa_origine();
  if (!$_POST) errore(413, "dimensioni", t(["I file allegati sono troppo grandi.", "The attached files are too large."])); // oltre post_max_size PHP svuota tutto
  if (testo($_POST, $trappola) !== "") inviato();
}

function inviato(): never {
  if (vuole_json()) rispondi(200, ["ok" => true]);
  pagina(200, t(["Richiesta inviata", "Request sent"]), t(["Grazie: ti rispondiamo al più presto.", "Thank you: we will get back to you as soon as possible."]));
}

/* Al massimo $max invii l'ora per modulo e per indirizzo IP. Usa file temporanei: funziona anche senza database. */
function limita_invii(string $modulo, int $max = 10): void {
  $file = sys_get_temp_dir() . "/ig-" . hash("sha256", __DIR__ . "|$modulo|" . ip());
  $f = @fopen($file, "c+");
  if (!$f) return;
  flock($f, LOCK_EX);
  $ora = time();
  $tempi = array_filter(array_map("intval", explode(",", (string)stream_get_contents($f))), fn($x) => $x > $ora - 3600);
  $troppi = count($tempi) >= $max;
  if (!$troppi) {
    $tempi[] = $ora;
    ftruncate($f, 0);
    rewind($f);
    fwrite($f, implode(",", $tempi));
  }
  fclose($f);
  if ($troppi) errore(429, "troppi_invii", t(["Hai inviato troppe richieste. Riprova tra un'ora o chiamaci allo 051 781570.", "Too many requests. Try again in an hour or call us on +39 051 781570."]));
}

/* Nome, email e telefono: uguali in tutti i moduli */
function chi_scrive(bool $telefono_obbligatorio): array {
  $nome = testo($_POST, "nome", 120);
  $email = testo($_POST, "email", 190);
  $telefono = testo($_POST, "telefono", 40);
  if ($nome === "") errore(422, "nome", t(["Inserisci nome e cognome.", "Enter your full name."]));
  if (!filter_var($email, FILTER_VALIDATE_EMAIL)) errore(422, "email", t(EMAIL_ERRATA));
  if ($telefono !== "" || $telefono_obbligatorio) {
    if (!preg_match('/^[0-9 +().\/-]+$/', $telefono) || strlen(preg_replace('/\D/', "", $telefono)) < 6)
      errore(422, "telefono", t(["Inserisci un numero di telefono valido.", "Enter a valid phone number."]));
  }
  if (testo($_POST, "privacy") !== "si") errore(422, "privacy", t(["Per inviare la richiesta accetta l'informativa privacy.", "To send the request, please accept the privacy notice."]));
  return [$nome, $email, $telefono];
}

/*
  File allegato, oppure null se non c'è. Si controllano dimensione, estensione e contenuto vero del file.
  $tipi: estensione => inizio dei tipi MIME ammessi per il suo contenuto.
*/
function allegato(string $campo, array $tipi, int $max_mb): ?array {
  $f = $_FILES[$campo] ?? null;
  if (!$f || is_array($f["error"]) || $f["error"] === UPLOAD_ERR_NO_FILE) return null;
  $troppo = t(["Il file supera i $max_mb MB.", "The file is larger than $max_mb MB."]);
  if (in_array($f["error"], [UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE], true) || $f["size"] > $max_mb * 1048576) errore(422, $campo, $troppo);
  if ($f["error"] !== UPLOAD_ERR_OK || !is_uploaded_file($f["tmp_name"])) errore(422, $campo, t(["Il file non è arrivato completo. Riprova.", "The file did not upload completely. Please try again."]));
  $est = strtolower(pathinfo($f["name"], PATHINFO_EXTENSION));
  $mime = (new finfo(FILEINFO_MIME_TYPE))->file($f["tmp_name"]) ?: "";
  $ok = array_filter($tipi[$est] ?? [], fn($m) => str_starts_with($mime, $m));
  if (!$ok || $f["size"] === 0) errore(422, $campo, t(["Formato del file non supportato.", "File format not supported."]));
  $nome = mb_substr(trim(preg_replace('/[\p{Cc}\/\\\\"]+/u', "_", mb_scrub(pathinfo($f["name"], PATHINFO_FILENAME)))), 0, 80);
  return ["nome" => ($nome === "" ? $campo : $nome) . ".$est", "tipo" => $mime, "file" => $f["tmp_name"]];
}

/* Righe "Etichetta: valore" per il testo dell'email, saltando le voci vuote */
function righe(array $voci): string {
  $out = "";
  foreach ($voci as $k => $v) if ($v !== "" && $v !== null) $out .= str_contains((string)$v, "\n") ? "\n$k:\n$v\n" : "$k: $v\n";
  return $out;
}

/* Spedisce la richiesta e risponde al visitatore: l'invio risulta riuscito solo se la posta l'ha accettata */
function spedisci(string $destinatario, string $oggetto, string $corpo, string $email, string $nome, array $allegati = []): never {
  $corpo .= "\n--\nInviato dal sito il " . (new DateTime("now", new DateTimeZone("Europe/Rome")))->format("d/m/Y \\a\\l\\l\\e H:i")
    . (inglese() ? " (versione inglese)" : "") . ". Rispondendo a questa email scrivi direttamente a $nome.\n";
  if (!invia_mail(config()["destinatari"][$destinatario], $oggetto, $corpo, $email, $nome, array_values(array_filter($allegati))))
    errore(502, "invio", t(["La richiesta non è stata inviata. Riprova tra poco o chiamaci allo 051 781570.", "Your request was not sent. Please try again in a moment or call us on +39 051 781570."]));
  inviato();
}
