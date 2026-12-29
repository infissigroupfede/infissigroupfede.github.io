# Immagini del sito: lo standard

Dal 15 dicembre 2026 tutte le foto nuove del sito si preparano così.

| | |
|---|---|
| Formato | WebP |
| Qualità | **90** (`quality=90`, `method=6`) |
| Larghezze | 768, 1024, 1536 px e la larghezza nativa della foto |
| Ingrandimento | mai: si esportano solo larghezze uguali o minori dell'originale |
| Ridimensionamento | Lanczos |
| Colore | sRGB; le foto con un altro profilo (Display P3, Adobe RGB) si convertono |
| Metadati | nessuno: niente EXIF (posizione GPS, fotocamera), niente profilo incorporato |
| Nomi | `<nome>-<larghezza>.webp`, per esempio `castenaso-cucina-768.webp` |

Lo script [`immagini.py`](immagini.py) applica tutto questo:

```
python _sorgenti/immagini.py FOTO-ORIGINALE assets/img/<cartella>/<nome>
```

## Regole

- **Partire sempre dall'originale** (il JPG della fotocamera, un PNG o un TIFF). Non si ricomprime mai un file già preparato per il sito: si perde qualità e il file cresce senza guadagnare nulla.
- **Luci e colori non si toccano.** Si può raddrizzare (verticali e orizzontali) e ritagliare i bordi, nient'altro.
- **In pagina le foto non si ingrandiscono.** Un riquadro può tagliare una foto, ma non la deve ingrandire per riempire lo spazio: una foto orizzontale non va in un riquadro verticale. Le foto dei progetti (copertina, galleria, card) non hanno nemmeno effetti di zoom all'apertura, alla comparsa o al passaggio del mouse.
- Il browser sceglie da solo la larghezza giusta (`srcset` e `sizes`): sugli schermi ad alta densità prende la versione più grande.

## Foto dei progetti (Realizzazioni)

Una sottocartella per progetto in `assets/img/realizzazioni/`, foto numerate nell'ordine della pagina (`01`, `02`, ...).
In `_sorgenti/realizzazioni/progetti.json` si scrive il nome senza larghezza ed estensione, per esempio `appartamento-pvc-filo-muro/01`.

## Le foto già online

Il 29 dicembre 2026 tutte le foto e i loghi JPG e PNG delle pagine sono passati a WebP: le foto a qualità 82 partendo dal JPG già online (gli originali non c'erano), i loghi PNG senza perdita. Le foto dei progetti già in WebP a 90 non sono state toccate.
Quando arrivano gli originali si riesportano a 90 con `immagini.py`.

Restano in JPG solo le copie usate per le anteprime social (`og:image`) e nei dati strutturati per Google, perché non tutte le app leggono WebP.
Le foto che nessuna pagina usa stanno in [`immagini-non-usate`](immagini-non-usate/LEGGIMI.md).
