"""Quita los bloques manuales de AdSense que apenas se ven (datos de AdSense, 19 nov-19 dic 2026):

- «en artículo» (slot 7374922556, in-article): 21 % de visibilidad, RPM 0,52 €.
- «lector-bottom» (slot 6569903387) cuando está al final de la página (último 20 % de <main>):
  18 % de visibilidad y 0 clics.

Se mantienen los bloques de arriba (4644817436 «lector-top», 57 % de visibilidad; 1377286456 «ficha-top»)
y el 6569903387 cuando va arriba o en medio. Los anuncios automáticos siguen activos.

Trabaja sobre el HTML publicado y es idempotente. Uso: python limpiar_anuncios.py [--informe]
"""
import re
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent / "public"
ASIDE = re.compile(r'<aside class="ad-slot[^"]*"[^>]*>(?:(?!</aside>).)*?data-ad-slot="(\d+)"(?:(?!</aside>).)*?</aside>', re.S)
BOTTOM_FROM = 0.8


def clean(doc):
    main, end = doc.find("<main"), doc.find("</main>")
    if main < 0 or end < 0:
        return doc, 0
    removed = []
    for m in ASIDE.finditer(doc, main, end):
        slot = m.group(1)
        at = (m.start() - main) / (end - main)
        if slot == "7374922556" or (slot == "6569903387" and at >= BOTTOM_FROM):
            removed.append(m.span())
    for start, stop in reversed(removed):
        doc = doc[:start] + doc[stop:]
    return doc, len(removed)


def main():
    report = "--informe" in sys.argv
    pages = blocks = 0
    for path in PUBLIC.rglob("*.html"):
        with path.open(encoding="utf-8", newline="") as fh:  # conserva CRLF si lo hay
            doc = fh.read()
        new, n = clean(doc)
        if n:
            pages += 1
            blocks += n
            if not report:
                path.write_text(new, encoding="utf-8", newline="")
    print(f"{'Se quitarían' if report else 'Quitados'} {blocks} bloques en {pages} páginas")


if __name__ == "__main__":
    main()
