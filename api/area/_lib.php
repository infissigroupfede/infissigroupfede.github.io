<?php
/*
  AREA RISERVATA: funzioni comuni agli endpoint di /api/area/ (sessione, utente, limite dei tentativi).
  Configurazione, database, email e risposte JSON stanno in /api/_comune.php.
*/
declare(strict_types=1);
require_once __DIR__ . "/../_comune.php";

const AREA_SESSIONE = "ig_area";
const AREA_PASSWORD_MIN = 10;
const AREA_PASSWORD_MAX = 72; // byte: bcrypt ignora quello che viene dopo

/* Sessione su cookie HttpOnly, Secure in HTTPS, SameSite=Lax */
function avvia_sessione(): void {
  if (session_status() === PHP_SESSION_ACTIVE) return;
  session_name(AREA_SESSIONE);
  session_set_cookie_params([
    "lifetime" => 0,
    "path" => "/",
    "secure" => https(),
    "httponly" => true,
    "samesite" => "Lax",
  ]);
  ini_set("session.use_strict_mode", "1");
  session_start();
}

/* Le richieste POST arrivano solo dalle pagine del sito: stessa origine e intestazione aggiunta dallo script */
function solo_post(): array {
  solo_stessa_origine();
  if (($_SERVER["HTTP_X_REQUESTED_WITH"] ?? "") !== "fetch") errore(403, "origine", "Richiesta non valida.");
  $dati = json_decode(file_get_contents("php://input") ?: "", true);
  if (!is_array($dati)) errore(400, "dati", "Dati non validi.");
  return $dati;
}

function password_valida(array $d): string {
  $p = is_string($d["password"] ?? null) ? $d["password"] : "";
  if (mb_strlen($p) < AREA_PASSWORD_MIN) errore(422, "password", "La password deve avere almeno " . AREA_PASSWORD_MIN . " caratteri.");
  if (strlen($p) > AREA_PASSWORD_MAX) errore(422, "password", "La password è troppo lunga: usa al massimo " . AREA_PASSWORD_MAX . " caratteri.");
  return $p;
}

/* Impronta della password in sessione: quando la password cambia, gli accessi aperti altrove si chiudono */
function impronta(string $password_hash): string {
  return hash("sha256", $password_hash);
}

function utente_corrente(): ?array {
  db(); // senza configurazione risponde subito "non_configurato": la pagina mostra l'avviso invece dei moduli
  avvia_sessione();
  $id = $_SESSION["utente_id"] ?? null;
  if (!$id) return null;
  $q = db()->prepare("SELECT id, nome, cognome, email, password_hash FROM area_utenti WHERE id = ?");
  $q->execute([$id]);
  $u = $q->fetch();
  if (!$u || !hash_equals(impronta($u["password_hash"]), $_SESSION["impronta"] ?? "")) return null;
  unset($u["password_hash"]);
  return $u;
}

function richiedi_utente(): array {
  $u = utente_corrente();
  if (!$u) errore(401, "non_autenticato", "Accedi per continuare.");
  return $u;
}

function apri_sessione(int $id): void {
  avvia_sessione();
  session_regenerate_id(true);
  $q = db()->prepare("SELECT password_hash FROM area_utenti WHERE id = ?");
  $q->execute([$id]);
  $_SESSION["utente_id"] = $id;
  $_SESSION["impronta"] = impronta((string)$q->fetchColumn());
  db()->prepare("UPDATE area_utenti SET ultimo_accesso = NOW() WHERE id = ?")->execute([$id]);
}

/* Limite tentativi: al massimo $max eventi dello stesso tipo per chiave negli ultimi $minuti */
function limita(string $tipo, string $chiave, int $max, int $minuti): void {
  $pdo = db();
  $pdo->prepare("DELETE FROM area_tentativi WHERE quando < NOW() - INTERVAL 1 DAY")->execute();
  $h = hash("sha256", $chiave);
  $q = $pdo->prepare("SELECT COUNT(*) FROM area_tentativi WHERE tipo = ? AND chiave = ? AND quando > NOW() - INTERVAL ? MINUTE");
  $q->execute([$tipo, $h, $minuti]);
  if ((int)$q->fetchColumn() >= $max) errore(429, "troppi_tentativi", "Troppi tentativi. Riprova tra qualche minuto.");
  $pdo->prepare("INSERT INTO area_tentativi (tipo, chiave, quando) VALUES (?, ?, NOW())")->execute([$tipo, $h]);
}
