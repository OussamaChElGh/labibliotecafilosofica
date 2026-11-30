"""Genera public/leer/<slug>/<slug>.epub desde textos/<slug>.txt y textos/<slug>.json.

    python epub_libro.py cuentos-cortos-en-ingles
    python epub_libro.py --textos otra/carpeta --salida archivo.epub <slug>   (para comprobar)

Mismo formato que los EPUB publicados (EPUB 2): portada (public/leer/<slug>/portada.jpg), un XHTML por
capítulo con su título y el resumen del capítulo en cursiva, índice toc.ncx y content.opf. Los párrafos (P|),
versos (V|), títulos internos (H|) y acotaciones (S|) se conservan; las llamadas a nota [[n]] se quitan.
Ejecútalo después de lectura_completa.py y portadas.mjs (que hace portada.jpg).
"""
import argparse
import html
import json
import re
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
XHTML = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" '
         '"http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">\n<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="{lang}">'
         '<head><title>{title}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>{body}</html>')
STYLE = ("body{font-family:Georgia,serif;line-height:1.6;margin:1em;color:#1a1a1a}h1,h2{font-weight:normal;line-height:1.25;"
         "margin:1em 0 .6em}p{margin:0 0 .85em;text-align:justify}.cover-page{margin:0;padding:0;text-align:center}"
         ".cover-page img{max-width:100%;max-height:98vh;height:auto;display:block;margin:0 auto}")


def esc(text):
    return html.escape(text, quote=True)


def chapter_body(meta, blocks, chapter, lang):
    out = [f'<h1>{esc(chapter["title"]).replace("&#x27;", "&apos;")}</h1>']
    if chapter.get("summary"):
        out.append(f'<p class="book-summary"><em>{esc(chapter["summary"])}</em></p>')
    lines = blocks[chapter["start"]:chapter["end"] + 1]
    if lines and lines[0].startswith("H|"):
        lines = lines[1:]  # el título del capítulo ya va en el <h1>
    for line in lines:
        kind, text = line[:2], re.sub(r"\[\[\d+\]\]", "", line[2:]).strip()
        if not text:
            continue
        if kind == "H|":
            out.append(f"<h2>{esc(text)}</h2>")
        elif kind == "S|":
            out.append(f"<p><em>{esc(text)}</em></p>")
        elif kind in ("P|", "V|"):
            out.append(f'<p lang="{lang}">{esc(text)}</p>')
    return "<body>" + "".join(out) + "</body>"


def build(slug, texts, output):
    meta = json.loads((texts / f"{slug}.json").read_text(encoding="utf-8"))
    blocks = (texts / f"{slug}.txt").read_text(encoding="utf-8").split("\n")
    lang = meta.get("language", "es")
    uid = f"labibliotecafilosofica-{slug}"
    cover = PROJECT / "public" / "leer" / slug / "portada.jpg"
    chapters = meta["chapters"]
    with zipfile.ZipFile(output, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        put = lambda name, data: z.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)
        put("META-INF/container.xml", '<?xml version="1.0" encoding="UTF-8"?><container version="1.0" '
            'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" '
            'media-type="application/oebps-package+xml"/></rootfiles></container>')
        put("OEBPS/style.css", STYLE)
        put("OEBPS/cover.jpg", cover.read_bytes())
        put("OEBPS/cover.xhtml", XHTML.format(lang=lang, title="Portada",
            body=f'<body class="cover-page"><img src="cover.jpg" alt="{esc(meta["title"])}"/></body>'))
        for i, chapter in enumerate(chapters, 1):
            put(f"OEBPS/ch-{i:03d}.xhtml", XHTML.format(lang=lang, title=esc(chapter["title"]).replace("&#x27;", "&apos;"),
                                                       body=chapter_body(meta, blocks, chapter, lang)))
        items = "".join(f'<item id="c{i}" href="ch-{i:03d}.xhtml" media-type="application/xhtml+xml"/>' for i in range(1, len(chapters) + 1))
        spine = "".join(f'<itemref idref="c{i}"/>' for i in range(1, len(chapters) + 1))
        put("OEBPS/content.opf",
            '<?xml version="1.0" encoding="UTF-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="uid" version="2.0">'
            '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">'
            f'<dc:title>{esc(meta["title"])}</dc:title><dc:creator opf:role="aut">{esc(meta["author"])}</dc:creator>'
            f'<dc:language>{lang}</dc:language><dc:publisher>La Biblioteca Filosófica</dc:publisher>'
            f'<dc:identifier id="uid">{uid}</dc:identifier><meta name="cover" content="cover-img"/></metadata>'
            '<manifest><item id="css" href="style.css" media-type="text/css"/><item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
            '<item id="cover-img" href="cover.jpg" media-type="image/jpeg"/><item id="cover-page" href="cover.xhtml" media-type="application/xhtml+xml"/>'
            f'{items}</manifest><spine toc="ncx"><itemref idref="cover-page"/>{spine}</spine>'
            '<guide><reference type="cover" title="Portada" href="cover.xhtml"/></guide></package>')
        nav = "".join(f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{esc(c["title"]).replace("&#x27;", "&apos;").replace(chr(39), "&apos;")}</text></navLabel>'
                      f'<content src="ch-{i:03d}.xhtml"/></navPoint>' for i, c in enumerate(chapters, 1))
        put("OEBPS/toc.ncx", '<?xml version="1.0" encoding="UTF-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
            f'<head><meta name="dtb:uid" content="{uid}"/></head><docTitle><text>{esc(meta["title"])}</text></docTitle>'
            f'<navMap>{nav}</navMap></ncx>')
    return len(chapters)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("slugs", nargs="+")
    parser.add_argument("--textos", type=Path, default=PROJECT / "textos")
    parser.add_argument("--salida", type=Path, help="solo con un slug: ruta del EPUB de salida")
    args = parser.parse_args()
    for slug in args.slugs:
        output = args.salida or PROJECT / "public" / "leer" / slug / f"{slug}.epub"
        print(f"{output}: {build(slug, args.textos, output)} capítulos")


if __name__ == "__main__":
    main()
