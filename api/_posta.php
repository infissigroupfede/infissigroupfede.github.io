<?php
/*
  Invio delle email: SMTP autenticato se in config.php è compilato mail.host, altrimenti mail() di PHP.
  Solo testo semplice, con allegati facoltativi: [["nome" => "foto.jpg", "tipo" => "image/jpeg", "file" => "/percorso"], ...]
  Ritorna true se il server di posta ha accettato il messaggio; i dettagli degli errori vanno nel registro del server.
*/
declare(strict_types=1);

function invia_mail(string|array $a, string $oggetto, string $corpo, string $rispondi_a = "", string $rispondi_nome = "", array $allegati = []): bool {
  $c = config()["mail"];
  $a = array_values(array_filter((array)$a, fn($x) => filter_var($x, FILTER_VALIDATE_EMAIL)));
  if (!$a || !filter_var($c["mittente"] ?? "", FILTER_VALIDATE_EMAIL)) {
    error_log("[infissigroup] posta: mittente o destinatario mancante in config.php");
    return false;
  }
  $rispondi_a = filter_var($rispondi_a, FILTER_VALIDATE_EMAIL) ? $rispondi_a : ($c["rispondi_a"] ?? "");

  $dominio = substr(strrchr($c["mittente"], "@"), 1);
  $testate = [
    "Date" => date(DATE_RFC2822),
    "Message-ID" => "<" . bin2hex(random_bytes(16)) . "@$dominio>",
    "From" => posta_nome($c["nome_mittente"] ?? "") . "<{$c["mittente"]}>",
    "MIME-Version" => "1.0",
  ];
  if ($rispondi_a !== "") $testate["Reply-To"] = posta_nome($rispondi_nome) . "<$rispondi_a>";

  $testo = chunk_split(base64_encode(str_replace("\n", "\r\n", str_replace("\r\n", "\n", $corpo))));
  if (!$allegati) {
    $testate["Content-Type"] = "text/plain; charset=utf-8";
    $testate["Content-Transfer-Encoding"] = "base64";
    $messaggio = $testo;
  } else {
    $confine = "ig-" . bin2hex(random_bytes(12));
    $testate["Content-Type"] = "multipart/mixed; boundary=\"$confine\"";
    $messaggio = "--$confine\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: base64\r\n\r\n$testo";
    foreach ($allegati as $f) {
      $ascii = preg_replace('/[^A-Za-z0-9._ -]/', "_", $f["nome"]);
      $messaggio .= "--$confine\r\nContent-Type: {$f["tipo"]}\r\nContent-Transfer-Encoding: base64\r\n"
        . "Content-Disposition: attachment; filename=\"$ascii\"; filename*=UTF-8''" . rawurlencode($f["nome"]) . "\r\n\r\n"
        . chunk_split(base64_encode((string)file_get_contents($f["file"])));
    }
    $messaggio .= "--$confine--\r\n";
  }
  $oggetto = posta_codifica($oggetto);

  try {
    if (($c["host"] ?? "") !== "") {
      posta_smtp($c, $a, $testate + ["To" => implode(", ", $a), "Subject" => $oggetto], $messaggio);
      return true;
    }
    unset($testate["Date"]);
    if (!mail(implode(", ", $a), $oggetto, $messaggio, $testate, "-f" . $c["mittente"])) throw new RuntimeException("mail() ha rifiutato il messaggio");
    return true;
  } catch (RuntimeException $e) {
    error_log("[infissigroup] posta: " . $e->getMessage());
    return false;
  }
}

/* Testo di una testata: su una riga e, se non è ASCII, codificato (RFC 2047) */
function posta_codifica(string $s): string {
  $s = trim(preg_replace('/[\r\n\t]+/', " ", $s));
  if (!preg_match('/[^\x20-\x7E]/', $s)) return $s;
  $parti = [];
  foreach (mb_str_split($s, 15) as $p) $parti[] = "=?UTF-8?B?" . base64_encode($p) . "?="; // 15 caratteri: mai oltre 75 byte codificati
  return implode("\r\n ", $parti);
}

function posta_nome(string $s): string {
  $s = trim(preg_replace('/[\r\n\t"\\\\<>]+/', " ", $s));
  if ($s === "") return "";
  return preg_match('/[^\x20-\x7E]/', $s) ? posta_codifica($s) . " " : "\"$s\" ";
}

function posta_smtp(array $c, array $a, array $testate, string $messaggio): void {
  $tls = ($c["sicurezza"] ?? "ssl") === "tls";
  $chiaro = ($c["sicurezza"] ?? "") === "nessuna" && in_array($c["host"], ["127.0.0.1", "localhost"], true); // solo prove in locale
  $s = @stream_socket_client(($tls || $chiaro ? "tcp" : "ssl") . "://{$c["host"]}:{$c["porta"]}", $n, $err, 15);
  if (!$s) throw new RuntimeException("connessione a {$c["host"]}:{$c["porta"]} non riuscita: $err");
  stream_set_timeout($s, 30);

  $di = function (?string $comando, int ...$attesi) use ($s): string {
    if ($comando !== null) posta_scrivi($s, $comando . "\r\n");
    $risposta = "";
    do {
      $riga = fgets($s, 1024);
      if ($riga === false) throw new RuntimeException("il server SMTP non risponde");
      $risposta .= $riga;
    } while (($riga[3] ?? "") === "-");
    if (!in_array((int)substr($riga, 0, 3), $attesi, true)) throw new RuntimeException("risposta SMTP inattesa: " . trim($risposta));
    return $risposta;
  };

  try {
    $nome = preg_replace('/[^A-Za-z0-9.-]/', "", gethostname() ?: "") ?: "localhost";
    $di(null, 220);
    $di("EHLO $nome", 250);
    if ($tls) {
      $di("STARTTLS", 220);
      if (!stream_socket_enable_crypto($s, true, STREAM_CRYPTO_METHOD_TLS_CLIENT)) throw new RuntimeException("STARTTLS non riuscito");
      $di("EHLO $nome", 250);
    }
    if (($c["utente"] ?? "") !== "") {
      $di("AUTH LOGIN", 334);
      $di(base64_encode($c["utente"]), 334);
      $di(base64_encode($c["password"]), 235);
    }
    $di("MAIL FROM:<{$c["mittente"]}>", 250);
    foreach ($a as $x) $di("RCPT TO:<$x>", 250, 251);
    $di("DATA", 354);
    $righe = "";
    foreach ($testate as $k => $v) $righe .= "$k: $v\r\n";
    // il corpo è base64 o confini MIME: nessuna riga inizia con un punto
    posta_scrivi($s, $righe . "\r\n" . rtrim($messaggio, "\r\n") . "\r\n.\r\n");
    $di(null, 250);
    @fwrite($s, "QUIT\r\n");
  } finally {
    fclose($s);
  }
}

function posta_scrivi($s, string $dati): void {
  for ($i = 0, $tot = strlen($dati); $i < $tot; $i += $n) {
    $n = @fwrite($s, substr($dati, $i, 65536));
    if (!$n) throw new RuntimeException("connessione SMTP interrotta");
  }
}
