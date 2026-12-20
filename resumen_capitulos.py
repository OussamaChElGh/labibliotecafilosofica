"""Resumen de cada capítulo arriba de su página de lectura (/leer/<obra>/<capítulo>/).

Los resúmenes ya existen en textos/<obra>.json → guide.chapters (los usa la guía /leer/<obra>/resumen/), pero las
páginas de capítulo solo mostraban «Empieza: «…»». Responden a búsquedas como «resumen capítulo 3 de Niebla» y
a lo que los estudiantes piden a ChatGPT. Para cada capítulo con resumen:

- añade, antes del texto, un desplegable «Resumen de «capítulo»» (cerrado: no destripa a quien solo quiere leer)
  con enlace a la guía completa de la obra;
- cambia la meta description («texto completo online. Empieza: …») por una que empieza por el resumen;
- en la guía /leer/<obra>/resumen/, pone el resumen en lugar del «Empieza: «…»» de ese capítulo.

Ojo: en muchas obras guide.chapters no es un resumen sino el arranque del capítulo copiado del texto (o
«Empieza: …»). Esos no se muestran (is_summary); si un capítulo ya tenía el recuadro con una cita, se quita y la
descripción queda neutra. Idempotente (<!--resumen-capitulo-->): si el resumen del JSON cambia, se actualiza.
Ejecútalo tras escribir resúmenes nuevos en guide.chapters y tras completar.py con obras nuevas.
Uso: python resumen_capitulos.py
"""
import html
import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
PUBLIC = PROJECT / "public"
MARK = "<!--resumen-capitulo-->"
CSS = ("\n/* Resumen del capítulo en las páginas de lectura (resumen_capitulos.py) */\n"
       ".chapter-summary{margin:0 0 20px;padding:12px 16px;border-radius:12px;border:1px solid var(--rule,#d8d3ca);"
       "background:color-mix(in srgb,var(--forest,#064c37) 4%,transparent);font-family:Inter,system-ui,sans-serif;font-size:15px}"
       ".chapter-summary summary{cursor:pointer;font-weight:600;color:var(--forest,#064c37)}"
       ".chapter-summary p{margin:10px 0 0;line-height:1.55}.chapter-summary a{font-size:14px}"
       "body[data-paper=noir] .chapter-summary summary{color:#c9d6cf}\n")


def short(text, limit=155):
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def is_summary(text, doc):
    """Un resumen de verdad no empieza con raya o comillas ni aparece tal cual en el texto del capítulo."""
    text = text.strip()
    if text[:1] in "—«»\"“'-" or text.startswith(("Empieza", "Texto completo")) or len(text) < 60:
        return False
    if text[:20].isupper():  # epígrafe en mayúsculas copiado del capítulo
        return False
    flow = doc[doc.find('<div class="book-flow">'):]
    flow = re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", " ", flow)))
    compact = re.sub(r"\s+", "", text)
    return compact[:30] not in flow and compact[-30:] not in flow


def read(path):
    with path.open(encoding="utf-8", newline="") as fh:  # conserva los saltos de línea del archivo
        return fh.read()


def set_description(doc, description):
    for sel in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        doc = re.sub(rf'(<meta {sel} content=")[^"]*(")', lambda m: m.group(1) + attr(description) + m.group(2), doc)
    return doc


def attr(text):
    return text.replace("&", "&amp;").replace('"', "&quot;")


def main():
    pages = works = guides = 0
    for meta_file in sorted((PROJECT / "textos").glob("*.json")):
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        summaries = (meta.get("guide") or {}).get("chapters") or {}
        if not isinstance(summaries, dict) or not meta.get("chapters"):
            continue
        slug, title = meta["slug"], meta["title"]
        author = meta.get("author", "")
        guide_route = f"/leer/{slug}/resumen/"
        has_guide = (PUBLIC / guide_route.strip("/") / "index.html").is_file()
        touched = False
        guide_path = PUBLIC / guide_route.strip("/") / "index.html"
        guide_doc = read(guide_path) if has_guide else ""
        guide_before = guide_doc
        for chapter in meta["chapters"]:
            text = (summaries.get(chapter["slug"]) or "").strip()
            path = PUBLIC / "leer" / slug / chapter["slug"] / "index.html"
            if not text or not path.is_file():
                continue
            with path.open(encoding="utf-8", newline="") as fh:
                doc = fh.read()
            plain = html.unescape(re.sub(r"<[^>]+>", "", text))
            if '<div class="book" ' not in doc:
                continue
            if not is_summary(plain, doc):
                if MARK in doc:  # recuadro puesto con una cita en una pasada anterior: fuera
                    doc = re.sub(re.escape(MARK) + r'<details class="chapter-summary">.*?</details>', "", doc, count=1, flags=re.S)
                    doc = set_description(doc, short(f"«{chapter['title']}» de {title}{', de ' + author if author else ''}: "
                                                     "texto completo para leer online gratis, con índice de capítulos y resumen de la obra."))
                    path.write_text(doc, encoding="utf-8", newline="")
                continue
            if has_guide:
                read_link = f'<a class="gr-read" href="/leer/{slug}/{chapter["slug"]}/"'
                guide_doc = re.sub(r"<p>[^<]*</p>(?=" + re.escape(read_link) + ")",
                                   lambda _m: f"<p>{html.escape(plain, quote=False)}</p>", guide_doc, count=1)
            before = doc
            if MARK in doc:  # actualiza el recuadro si el resumen cambió
                doc = re.sub(re.escape(MARK) + r'<details class="chapter-summary">.*?</details>', "", doc, count=1, flags=re.S)
            link = (f'<p><a href="{guide_route}">Resumen completo y análisis de {html.escape(title)} →</a></p>'
                    if has_guide else "")
            box = (f'{MARK}<details class="chapter-summary"><summary>Resumen de «{html.escape(chapter["title"])}»</summary>'
                   f"<p>{html.escape(plain, quote=False)}</p>{link}</details>")
            doc = doc.replace('<div class="book" ', box + '<div class="book" ', 1)
            description = short(f"Resumen y texto completo de «{chapter['title']}» ({title}"
                                f"{', ' + author if author else ''}): {plain}")
            doc = set_description(doc, description)
            if doc != before:
                path.write_text(doc, encoding="utf-8", newline="")
                pages += 1
                touched = True
        if guide_doc != guide_before:
            guide_path.write_text(guide_doc, encoding="utf-8", newline="")
            guides += 1
        works += touched
    css = PUBLIC / "lector-libro.css"
    with css.open(encoding="utf-8", newline="") as fh:
        text = fh.read()
    if ".chapter-summary{" not in text:  # el CSS va en CRLF
        css.write_text(text.rstrip("\r\n") + "\r\n" + CSS.lstrip("\n").replace("\n", "\r\n"), encoding="utf-8", newline="")
    print(f"{pages} capítulos con resumen nuevo o cambiado en {works} obras; {guides} guías actualizadas")


if __name__ == "__main__":
    main()
