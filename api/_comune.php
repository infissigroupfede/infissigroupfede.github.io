<?php
/*
  Funzioni comuni a tutti gli endpoint di /api/ (PHP 8.1+, hosting condiviso Hostinger).
  Configurazione in config.php, copia di config.example.php.
  Gli endpoint rispondono in JSON: { ok: true, ... } oppure { ok: false, errore: "codice", messaggio: "..." }.
*/
declare(strict_types=1);

ini_set("display_errors", "0"); // mai dettagli tecnici al visitatore: finiscono nel registro errori del server
mb_internal_encoding("UTF-8");
require_once __DIR__ . "/_posta.php";

set_exception_handler(function (Throwable $e): void {
  error_log("[infissigroup] " . $e::class . ": " . $e->getMessage() . " in " . $e->getFile() . ":" . $e->getLine());
  errore(500, "server", inglese() ? "Something went wrong. Please try again in a moment." : "Qualcosa non ha funzionato. Riprova tra poco.");
});

function config(): array {
  static $cfg = null;
  if ($cfg === null) {
    $file = __DIR__ . "/config.php";
    if (!is_file($file)) errore(503, "non_configurato", inglese() ? "This service is not active yet." : "Il servizio non è ancora attivo.");
    $cfg = require $file;
  }
  return $cfg;
}

function db(): PDO {
  static $pdo = null;
  if ($pdo === null) {
    $c = config()["db"] ?? [];
    if (empty($c["nome"])) errore(503, "non_configurato", inglese() ? "This service is not active yet." : "Il servizio non è ancora attivo.");
    $pdo = new PDO("mysql:host={$c["host"]};dbname={$c["nome"]};charset=utf8mb4", $c["utente"], $c["password"], [
      PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
      PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
      PDO::ATTR_EMULATE_PREPARES => false,
    ]);
  }
  return $pdo;
}

function rispondi(int $stato, array $dati): never {
  http_response_code($stato);
  header("Content-Type: application/json; charset=utf-8");
  header("Cache-Control: no-store");
  header("X-Content-Type-Options: nosniff");
  echo json_encode($dati, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);
  exit;
}

/* Errore in JSON per gli script, in una pagina leggibile per chi invia un modulo senza JavaScript */
function errore(int $stato, string $codice, string $messaggio): never {
  if (defined("MODULO") && !vuole_json()) pagina($stato, inglese() ? "Request not sent" : "Richiesta non inviata", $messaggio);
  rispondi($stato, ["ok" => false, "errore" => $codice, "messaggio" => $messaggio]);
}

function vuole_json(): bool {
  return str_contains($_SERVER["HTTP_ACCEPT"] ?? "", "application/json");
}

/* Lingua del visitatore: campo "lingua" del modulo, altrimenti la pagina da cui arriva */
function inglese(): bool {
  if (isset($_POST["lingua"])) return $_POST["lingua"] === "en";
  return str_starts_with((string)parse_url($_SERVER["HTTP_REFERER"] ?? "", PHP_URL_PATH), "/en/");
}

function https(): bool {
  return (!empty($_SERVER["HTTPS"]) && $_SERVER["HTTPS"] !== "off") || ($_SERVER["HTTP_X_FORWARDED_PROTO"] ?? "") === "https";
}

/* Solo richieste POST partite dalle pagine di questo sito */
function solo_stessa_origine(): void {
  if (($_SERVER["REQUEST_METHOD"] ?? "") !== "POST") {
    header("Allow: POST");
    errore(405, "metodo", "Metodo non consentito.");
  }
  $origine = $_SERVER["HTTP_ORIGIN"] ?? "";
  if ($origine === "") return;
  $host = parse_url("//" . ($_SERVER["HTTP_HOST"] ?? ""), PHP_URL_HOST);
  if (parse_url($origine, PHP_URL_HOST) !== $host) errore(403, "origine", "Richiesta non valida.");
}

function ip(): string {
  return $_SERVER["REMOTE_ADDR"] ?? "";
}

/* Testo su una riga, senza caratteri di controllo */
function testo(array $d, string $k, int $max = 120): string {
  $v = is_scalar($d[$k] ?? null) ? (string)$d[$k] : "";
  $v = mb_scrub($v);
  return mb_substr(trim(preg_replace('/[\s\p{Cc}]+/u', " ", $v)), 0, $max);
}

/* Testo su più righe */
function testo_lungo(array $d, string $k, int $max = 5000): string {
  $v = is_scalar($d[$k] ?? null) ? mb_scrub((string)$d[$k]) : "";
  $v = str_replace(["\r\n", "\r"], "\n", $v);
  return mb_substr(trim(preg_replace('/[^\P{Cc}\n\t]/u', "", $v)), 0, $max);
}

/* Pagina semplice con lo stile del sito, per i link nelle email e per chi naviga senza JavaScript */
function pagina(int $stato, string $titolo, string $testo, string $azioni = ""): never {
  $en = inglese() || ($_GET["l"] ?? "") === "en";
  $e = fn(string $s): string => htmlspecialchars($s, ENT_QUOTES);
  http_response_code($stato);
  header("Content-Type: text/html; charset=utf-8");
  header("Cache-Control: no-store");
  header("X-Robots-Tag: noindex");
  $lingua = $en ? "en" : "it";
  $home = $en ? "/en/" : "/";
  $torna = $en ? "Back to the website" : "Torna al sito";
  echo <<<HTML
  <!doctype html>
  <html lang="$lingua">
  <head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <meta name="referrer" content="same-origin">
  <title>{$e($titolo)}: Infissi Group</title>
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="stylesheet" href="/assets/sito.css">
  </head>
  <body>
  <main class="container" style="padding-block: 48px 96px">
    <p><a href="$home"><img src="/assets/img/logo-infissi-group.svg" alt="Infissi Group" width="140" height="50"></a></p>
    <div class="stack" style="max-width: 46ch; margin-top: 64px">
      <h1>{$e($titolo)}</h1>
      <p class="lead">{$e($testo)}</p>
      $azioni
      <p><a class="link" href="$home">$torna</a></p>
    </div>
  </main>
  </body>
  </html>
  HTML;
  exit;
}
