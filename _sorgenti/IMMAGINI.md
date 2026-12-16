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

Prima di questo standard si usava la qualità 80. Le foto di Casa ES e della Home Design Gallery di Castenaso sono già a 90.
Le altre restano come sono finché non si hanno gli originali: si riesportano a 90 quando si ricevono.
