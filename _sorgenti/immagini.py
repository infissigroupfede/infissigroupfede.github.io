"""Prepara una foto per il sito secondo lo standard in _sorgenti/IMMAGINI.md:
WebP qualità 90, in più larghezze (768, 1024, 1536 e la nativa), mai ingrandita, senza EXIF, in sRGB.

Uso, dalla cartella del sito:
    python _sorgenti/immagini.py FOTO-ORIGINALE assets/img/<cartella>/<nome>
crea assets/img/<cartella>/<nome>-768.webp, -1024.webp, ... fino alla larghezza nativa.
Partire sempre dall'originale (JPG della fotocamera, PNG, TIFF): mai da un WebP o JPG già compresso per il sito.
"""
import io
import sys
from pathlib import Path
from PIL import Image, ImageCms, ImageOps

QUALITA = 90
LARGHEZZE = (768, 1024, 1536)


def in_srgb(im):
    """Converte in sRGB se la foto ha un altro profilo colore (es. Display P3 degli iPhone, Adobe RGB)."""
    icc = im.info.get("icc_profile")
    im = im.convert("RGB")
    if icc:
        src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
        if "srgb" not in ImageCms.getProfileDescription(src).lower().replace(" ", ""):
            im = ImageCms.profileToProfile(im, src, ImageCms.createProfile("sRGB"), renderingIntent=0)
    return im


def esporta(origine, destinazione):
    im = in_srgb(ImageOps.exif_transpose(Image.open(origine)))
    dest = Path(destinazione)
    dest.parent.mkdir(parents=True, exist_ok=True)
    larghezze = [w for w in LARGHEZZE if w < im.width] + [im.width]  # mai più larga dell'originale
    for w in larghezze:
        h = round(im.height * w / im.width)
        out = dest.with_name(f"{dest.name}-{w}.webp")
        (im if w == im.width else im.resize((w, h), Image.LANCZOS)).save(out, "WEBP", quality=QUALITA, method=6)
        print(f"{out}  {w}x{h}  {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    esporta(sys.argv[1], sys.argv[2])
