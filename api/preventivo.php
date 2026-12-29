<?php
/* POST: finestra "Richiedi preventivo" e "Fissa un appuntamento" (visita in showroom), presente in tutte le pagine */
declare(strict_types=1);
require __DIR__ . "/_moduli.php";

const PROFILI = ["privato" => "Privato", "professionista" => "Professionista", "impresa" => "Impresa edile"];
const CATEGORIE = ["finestre" => "Finestre", "porte" => "Porte", "outdoor" => "Outdoor", "schermature" => "Frangisole e schermature",
  "persiane" => "Persiane e scuri", "tende" => "Tende tecniche", "avvolgibili" => "Avvolgibili di sicurezza", "cabine-armadio" => "Cabine armadio",
  "superfici" => "Superfici", "tessuti" => "Tessuti e tendaggi", "scale" => "Scale d'arredo", "altro" => "Altro"];
const INTERVENTI = ["sostituzione" => "Sostituzione", "nuova-costruzione" => "Nuova costruzione", "ristrutturazione" => "Ristrutturazione"];
const MATERIALI = ["consiglio" => "Non sa, vuole un consiglio", "pvc" => "PVC", "alluminio" => "Alluminio", "legno" => "Legno", "legno-alluminio" => "Legno-alluminio"];
const SERVIZI = ["rilievo" => "Rilievo misure a domicilio", "posa" => "Posa", "detrazioni" => "Pratiche per le detrazioni", "finanziamento" => "Finanziamento"];
const SEDI = ["castenaso" => "Home Design Gallery, Castenaso", "casalecchio" => "Atelier, Casalecchio di Reno", "indifferente" => "Indifferente"];
const FASCE = ["mattina" => "Mattina", "pomeriggio" => "Pomeriggio"];
const FOTO = ["image/jpeg", "image/png", "image/webp", "image/gif", "image/heic", "image/heif"];
const MB = 8; // per file: due allegati insieme restano sotto i 25 MB accettati da quasi tutte le caselle. Uguale a data-max-mb nelle pagine.

/* Etichetta di una scelta singola; una scelta obbligatoria mancante o inventata ferma l'invio */
function scelta(string $campo, array $voci, bool $obbligatoria = true): string {
  $v = $voci[testo($_POST, $campo)] ?? "";
  if ($v === "" && $obbligatoria) errore(422, $campo, t(["Manca una risposta: torna indietro e completa il modulo.", "An answer is missing: go back and complete the form."]));
  return $v;
}
function scelte(string $campo, array $voci): string {
  $v = is_array($_POST[$campo] ?? null) ? array_filter($_POST[$campo], "is_string") : [];
  return implode(", ", array_intersect_key($voci, array_flip($v)));
}

apri_modulo("website");
$visita = testo($_POST, "modalita") === "visit";
[$nome, $email, $telefono] = chi_scrive(true);
$contatti = [
  "Nome" => $nome,
  "Email" => $email,
  "Telefono" => $telefono,
];
$coda = [
  "Novità e inviti via email" => testo($_POST, "marketing") === "si" ? "Sì, ha dato il consenso" : "No",
  "Pagina di partenza" => testo($_POST, "pagina", 200),
];

if ($visita) {
  $sede = scelta("visita_sede", array_slice(SEDI, 0, 2));
  $giorno = DateTime::createFromFormat("!Y-m-d", testo($_POST, "visita_giorno"));
  if (!$giorno || $giorno <= new DateTime("today")) errore(422, "visita_giorno", t(["Scegli un giorno a partire da domani.", "Choose a day from tomorrow onwards."]));
  $quando = $giorno->format("d/m/Y") . ", " . mb_strtolower(scelta("visita_fascia", FASCE));
  limita_invii("preventivo");
  spedisci("preventivi", "Visita in showroom: $nome, " . $giorno->format("d/m/Y"),
    righe(["Showroom" => $sede, "Giorno preferito" => $quando]) . "\n" . righe($contatti) . "\n" . righe($coda), $email, $nome);
}

$categorie = scelte("categorie", CATEGORIE);
if ($categorie === "") errore(422, "categorie", t(["Scegli almeno una categoria.", "Choose at least one category."]));
$comune = testo($_POST, "comune");
if ($comune === "") errore(422, "comune", t(["Indica il comune in cui si trova l'immobile.", "Enter the town where the property is located."]));
$richiesta = [
  "Profilo" => scelta("profilo", PROFILI),
  "Prodotti" => $categorie,
  "Intervento" => scelta("intervento", INTERVENTI),
  "Numero di serramenti" => ($n = (int)testo($_POST, "serramenti_numero")) > 0 ? (string)min($n, 500) : "",
  "Materiale preferito" => scelta("serramenti_materiale", MATERIALI, false),
  "Misure dello spazio esterno" => testo($_POST, "outdoor_misure", 200),
  "Servizi" => scelte("servizi", SERVIZI),
  "Sede preferita" => scelta("sede", SEDI),
];
$foto = allegato("outdoor_foto", array_fill_keys(["jpg", "jpeg", "png", "webp", "gif", "heic", "heif"], FOTO), MB);
$documento = allegato("documento", [
  "pdf" => ["application/pdf"],
  "xls" => ["application/vnd.ms-excel", "application/vnd.ms-office", "application/x-ole-storage", "application/CDFV2"],
  "xlsx" => ["application/vnd.openxmlformats-officedocument.spreadsheetml", "application/zip"],
  "dwg" => ["image/vnd.dwg", "application/acad", "application/octet-stream"],
], MB);
$note = testo_lungo($_POST, "note");
limita_invii("preventivo");

spedisci("preventivi", "Richiesta di preventivo: $nome, $comune",
  righe($contatti + ["Comune dell'immobile" => $comune]) . "\n" . righe($richiesta)
  . righe(["Allegati" => implode(", ", array_column(array_filter([$foto, $documento]), "nome")), "Note" => $note === "" ? "" : "$note\n"])
  . "\n" . righe($coda), $email, $nome, [$foto, $documento]);
