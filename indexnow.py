"""Avisa a Bing, Yandex, Seznam y Naver (IndexNow) de las páginas nuevas o cambiadas, tras un deploy.

Las URL salen de los HTML de public/ que difieren de una referencia de git (por defecto, el último deploy:
el commit que se le pase con --desde). Se excluyen las páginas noindex y las que no son canónicas.
La clave ya está publicada en /87d1795549df48a7a32e5d10f1c201be.txt.

Uso:
  python indexnow.py --desde 48648ee06            # solo lista lo que enviaría
  python indexnow.py --desde 48648ee06 --enviar   # lo envía (después de que el deploy esté en producción)
  python indexnow.py --todas --enviar             # todas las URL de los sitemaps
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
PUBLIC = PROJECT / "public"
HOST = "labibliotecafilosofica.com"
SITE = f"https://{HOST}"
KEY = "87d1795549df48a7a32e5d10f1c201be"
ENDPOINT = "https://api.indexnow.org/indexnow"
BATCH = 10000  # máximo por petición según el protocolo


def changed_routes(ref):
    out = subprocess.run(["git", "-C", str(PROJECT), "-c", "core.quotepath=false", "diff", "--name-only", ref, "--", "public"],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout.split("\n")
    out += subprocess.run(["git", "-C", str(PROJECT), "-c", "core.quotepath=false", "ls-files", "--others",
                           "--exclude-standard", "--", "public"],
                          capture_output=True, text=True, encoding="utf-8", check=True).stdout.split("\n")
    routes = set()
    for name in filter(None, out):
        if name.endswith("/index.html") and (PROJECT / name).is_file():
            routes.add("/" + name[len("public/"):-len("index.html")])
    return routes


def sitemap_routes():
    routes = set()
    for sitemap in PUBLIC.glob("sitemap-*.xml"):
        routes |= {u[len(SITE):] for u in re.findall(r"<loc>([^<]+)</loc>", sitemap.read_text(encoding="utf-8"))}
    return routes


def indexable(route):
    path = PUBLIC / route.strip("/") / "index.html" if route != "/" else PUBLIC / "index.html"
    if not path.is_file():
        return False
    head = path.read_text(encoding="utf-8").split("</head>", 1)[0]
    if re.search(r'<meta name="robots" content="[^"]*noindex', head):
        return False
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    return not canonical or canonical.group(1) == SITE + route


def send(urls):
    for i in range(0, len(urls), BATCH):
        payload = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt",
                              "urlList": urls[i:i + BATCH]}).encode("utf-8")
        request = urllib.request.Request(ENDPOINT, data=payload, method="POST",
                                         headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(request, timeout=60) as response:
            print(f"Lote {i // BATCH + 1}: {len(urls[i:i + BATCH])} URL → HTTP {response.status}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--desde", help="commit o rama del deploy anterior")
    group.add_argument("--todas", action="store_true", help="todas las URL de los sitemaps")
    parser.add_argument("--enviar", action="store_true", help="enviar de verdad (sin esto solo lista)")
    args = parser.parse_args()

    routes = sitemap_routes() if args.todas else changed_routes(args.desde)
    urls = sorted(SITE + r for r in routes if indexable(r))
    print(f"{len(urls)} URL indexables")
    if not args.enviar:
        print("\n".join(urls[:20]) + ("\n…" if len(urls) > 20 else ""))
        print("Prueba: no se ha enviado nada. Añade --enviar después del deploy.")
        return
    send(urls)


if __name__ == "__main__":
    sys.exit(main())
