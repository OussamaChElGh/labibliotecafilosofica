"""Quita los anuncios automáticos de AdSense del texto de las lecturas de /leer/.

AdSense mete anuncios automáticos entre los párrafos de los capítulos aunque /leer/* está en
«Páginas excluidas» del panel. Los anuncios automáticos se activan con el parámetro ?client= del
script adsbygoogle.js; en los capítulos se carga sin él. El bloque fijo de arriba sigue funcionando
porque su <ins> lleva data-ad-client.

Solo toca páginas con paginación de capítulo (chapter-pager). Idempotente; --informe solo cuenta.
Ejecútalo después de generar capítulos nuevos (pulir.py pone el script con ?client=).
"""
import sys
from pathlib import Path

CON = 'pagead/js/adsbygoogle.js?client=ca-pub-6008420349068161"'
SIN = 'pagead/js/adsbygoogle.js"'


def main():
    informe = "--informe" in sys.argv
    cambiadas = 0
    for path in Path("public/leer").glob("*/*/index.html"):
        with open(path, encoding="utf-8", newline="") as f:
            doc = f.read()
        if "chapter-pager" not in doc or CON not in doc:
            continue
        cambiadas += 1
        if not informe:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(doc.replace(CON, SIN, 1))
    print(f"{cambiadas} capítulos {'por cambiar' if informe else 'cambiados'}")


if __name__ == "__main__":
    main()
