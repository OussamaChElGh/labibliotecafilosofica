"""Pone ?v=<huella del archivo> a los CSS y JS compartidos en todas las páginas de public/.

vercel.json los sirve con caché de un día (más una semana de stale-while-revalidate), así que sin
cambiar la URL los lectores habituales siguen viendo la versión antigua tras un deploy.
Ejecútalo después de tocar cualquiera de ASSETS. Idempotente: python version_assets.py
"""
import hashlib
import time
import re
from pathlib import Path

PUB = Path(__file__).parent / "public"
ASSETS = ["biblioteca.js", "marcapaginas.js", "lector-libro.js", "sync-biblioteca.js", "supabase-config.js",
          "folio-reference.css", "lector-libro.css"]
# Scripts que cargan otros sobre la marcha: primero se versionan sus referencias, luego se calcula su huella.
LOADED = ["sync-biblioteca.js", "supabase-config.js"]
LOADERS = ["biblioteca.js", "marcapaginas.js"]


def pattern_for(names):
    return re.compile(r'(["\'])/(' + "|".join(map(re.escape, names)) + r')(?:\?v=[0-9A-Za-z]+)?\1')


def rewrite(path, pattern, hashes):
    with open(path, encoding="utf-8", newline="") as f:
        d = f.read()
    new = pattern.sub(lambda m: f'{m.group(1)}/{m.group(2)}?v={hashes[m.group(2)]}{m.group(1)}', d)
    if new != d:
        path.write_text(new, encoding="utf-8", newline="")
        return 1
    return 0


def main():
    leaf = {a: hashlib.sha256((PUB / a).read_bytes()).hexdigest()[:8] for a in LOADED}
    for js in LOADERS:
        rewrite(PUB / js, pattern_for(leaf), leaf)
    hashes = {a: hashlib.sha256((PUB / a).read_bytes()).hexdigest()[:8] for a in ASSETS if (PUB / a).exists()}
    pattern = re.compile(r'(["\'])/(' + "|".join(map(re.escape, hashes)) + r')(?:\?v=[0-9A-Za-z]+)?\1')
    changed = 0
    for page in PUB.rglob("*.html"):
        with open(page, encoding="utf-8", newline="") as f:
            d = f.read()
        new = pattern.sub(lambda m: f'{m.group(1)}/{m.group(2)}?v={hashes[m.group(2)]}{m.group(1)}', d)
        if new != d:
            for intento in range(5):  # en Windows el antivirus a veces bloquea un instante el archivo
                try:
                    with open(page, "r+", encoding="utf-8", newline="") as f:
                        f.write(new)
                        f.truncate()
                    break
                except OSError:
                    if intento == 4:
                        raise
                    time.sleep(1)
            changed += 1
    print(f"{changed} páginas actualizadas: " + ", ".join(f"{a}?v={h}" for a, h in hashes.items()))


if __name__ == "__main__":
    main()
