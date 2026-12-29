"""Crea _pacchetto/sito-infissigroup.zip con i soli file da caricare in public_html:
niente .git, _sorgenti, file di lavoro né api/config.php (password), che resta solo sul server.
Restano fuori anche i file di assets/ che nessuna pagina usa.
Prima aggiorna sitemap e versioni di CSS e JS.
Uso, dalla cartella del sito:  python3 _sorgenti/hostinger/pacchetto.py
"""
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for script in ("sitemap.py", "versione.py"):
    subprocess.run([sys.executable, ROOT / "_sorgenti" / script], check=True)

out = ROOT / "_pacchetto" / "sito-infissigroup.zip"
out.parent.mkdir(exist_ok=True)
TESTI = "".join(f.read_text(encoding="utf-8") for f in ROOT.rglob("*") if f.is_file() and (f.suffix in (".html", ".css", ".js", ".php", ".xml", ".webmanifest") or f.name == ".htaccess")
                and not f.relative_to(ROOT).parts[0].startswith("_") and f.relative_to(ROOT).parts[0] != ".git")
n, fuori = 0, []
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(ROOT.rglob("*")):
        r = f.relative_to(ROOT)
        if not f.is_file() or r.parts[0].startswith("_") or (r.parts[0].startswith(".") and r.name != ".htaccess"): continue
        if r.as_posix() == "api/config.php" or r.name in (".DS_Store", "AVVIA-SITO.bat", "AGENTS.md"): continue
        if r.parts[0] == "assets" and f.suffix != ".txt" and f.name not in TESTI: fuori.append(r.as_posix()); continue
        z.write(f, r.as_posix()); n += 1
print(f"{out.relative_to(ROOT)}: {n} file, {out.stat().st_size / 1048576:.0f} MB")
print(f"file di assets non usati, lasciati fuori: {len(fuori)}")
if "--elenco" in sys.argv: print(*fuori, sep="\n")
