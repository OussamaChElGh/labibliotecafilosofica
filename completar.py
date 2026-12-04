"""Completa las páginas de obras nuevas con el mismo proceso que pulir.py, sin tocar el resto del sitio.

    python completar.py el-gato-negro-poe el-corazon-delator-poe
    python completar.py --todas-las-nuevas      # obras de textos/ que aún no están en git

Por qué existe: pulir.py, ejecutado entero, también reescribe miles de páginas ya publicadas que hoy
difieren de lo que generaría (ver README). Este script carga todas las páginas para tener el mismo
contexto que pulir.py (sugerencias de «Sigue explorando», autores, guías), aplica exactamente sus
funciones, pero solo escribe las páginas de las obras indicadas: la ficha, /leer/<slug>/ y sus
capítulos y el resumen. Además deja el lector en sepia, como el resto del sitio, y añade los bloques
de AdSense que llevan las fichas y los resúmenes publicados.

Se ejecuta después de lectura_completa.py y antes de catalogo.py. Es idempotente.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import pulir

PROJECT = Path(__file__).resolve().parent
PUBLIC = PROJECT / "public"
AD = ('<aside class="ad-slot ad-slot--{kind}" aria-label="Publicidad"><p class="ad-slot-label">Publicidad</p>'
      '<ins class="adsbygoogle" style="{style}" data-ad-client="ca-pub-6008420349068161" data-ad-slot="{slot}" '
      '{attrs}></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></aside>')
AD_TOP = AD.format(kind="top", style="display:block", slot="4644817436",
                   attrs='data-ad-format="horizontal" data-full-width-responsive="true"')
AD_BOX = AD.format(kind="box", style="display:block", slot="6569903387",
                   attrs='data-ad-format="auto" data-full-width-responsive="true"')


def targets_for(slugs):
    """Páginas de cada obra: la ficha (book_route), /leer/<slug>/ con capítulos y resumen."""
    pages = []
    for slug in slugs:
        meta_file = PROJECT / "textos" / f"{slug}.json"
        if not meta_file.is_file():
            raise SystemExit(f"No existe textos/{slug}.json")
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        if meta.get("book_route"):
            pages.append(PUBLIC / meta["book_route"].strip("/") / "index.html")
        pages += sorted((PUBLIC / "leer" / slug).rglob("index.html"))
    return [p for p in pages if p.is_file()]


def new_slugs():
    """Obras de textos/ cuyo JSON aún no está en git."""
    out = subprocess.run(["git", "-C", str(PROJECT), "ls-files", "--others", "--exclude-standard", "textos/*.json"],
                         capture_output=True, text=True).stdout.split()
    return [Path(p).stem for p in out if "/" not in p.replace("textos/", "", 1)]


def sepia(document):
    """El lector arranca en sepia, como el resto del sitio (lectura_completa.py aún marca «Oscuro»)."""
    if 'data-paper="sepia" aria-pressed="true"' in document:
        return document
    document = document.replace('data-paper="noir" aria-pressed="true"', 'data-paper="noir" aria-pressed="false"')
    return document.replace('data-paper="sepia" aria-pressed="false"', 'data-paper="sepia" aria-pressed="true"')


def ads(document, resumen):
    """Dos bloques de AdSense, en los mismos sitios que en las fichas y resúmenes publicados:
    uno justo antes del texto (<div class="entry">) y otro tras el recuadro de papel o al final del artículo."""
    if 'class="adsbygoogle"' in document.split("<main", 1)[-1]:
        return document
    document = document.replace('<div class="entry"', (AD_TOP if resumen else AD_BOX) + '<div class="entry"', 1)
    closing = AD_BOX if resumen else AD.format(kind="article", style="display:block;text-align:center", slot="7374922556",
                                               attrs='data-ad-layout="in-article" data-ad-format="fluid"')
    if '<section class="related">' in document:
        return document.replace('<section class="related">', closing + '<section class="related">', 1)
    return document.replace("</article></main>", closing + "</article></main>", 1)


def guide_callout(document, route, guides):
    """Ficha con guía de lectura: enlace «Resumen ampliado →» tras los botones y recuadro de la guía tras el
    primer anuncio, como en las fichas publicadas (pulir.add_guide_link solo sabe hacerlo en fichas antiguas)."""
    if route not in guides or 'class="guide-callout"' in document:
        return document
    meta = guides[route]
    href = f'/leer/{meta["slug"]}/resumen/'
    parts = len(meta.get("chapters") or [])
    if "data-guide-link" not in document:
        document = re.sub(r'(<div class="save-controls">.*?</div>)',
                          lambda m: m.group(1) + f'<a class="text-link" href="{href}" data-guide-link>Resumen ampliado →</a>',
                          document, count=1, flags=re.S)
    callout = ('<aside class="guide-callout" aria-label="Resumen ampliado"><div class="guide-callout-body">'
               '<p class="guide-callout-kicker">Guía de lectura ampliada</p>'
               f'<p class="guide-callout-title">¿Buscas el resumen completo y análisis de «{meta["title"]}»?</p>'
               '<ul class="guide-callout-list">'
               + (f"<li>Resumen capítulo a capítulo ({parts} partes)</li>" if parts > 1 else "")
               + '<li>Ideas clave y esquema de la obra</li><li>Citas destacadas y preguntas frecuentes</li></ul></div>'
               f'<a class="guide-callout-cta" href="{href}">Ver resumen ampliado ↗</a></aside>')
    return document.replace(AD_BOX + '<div class="entry"', AD_BOX + callout + '<div class="entry"', 1)


NUMBERS = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete "
           "dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete "
           "veintiocho veintinueve treinta").split()


def published_resumen(meta):
    """Los resúmenes publicados usan una plantilla más completa que la de lectura_completa.py (descargas, recuadro
    de papel, análisis, guía de estudio, «Sigue explorando»). Si la obra ya tenía uno en git, se conserva y solo se
    rehacen la sección «Resumen por capítulos» y los recuentos de partes. Devuelve None si no había resumen publicado."""
    route = f'public/leer/{meta["slug"]}/resumen/index.html'
    old = subprocess.run(["git", "-C", str(PROJECT), "show", f"HEAD:{route}"], capture_output=True)
    if old.returncode:
        return None
    document = old.stdout.decode("utf-8").replace("\r\n", "\n")
    found = re.search(r'<h2 id="resumen">Resumen por capítulos \((\d+) partes\)</h2>', document)
    if not found:
        return document
    before, after = int(found.group(1)), len(meta["chapters"])
    start = found.start()
    end = document.index("<h2", found.end())
    base = f'/leer/{meta["slug"]}/'
    items = "".join(
        f'<h3 id="cap-{c["slug"]}">{i}. {c["title"]}</h3><p>{c.get("summary", "")}</p>'
        f'<p class="guide-read"><a href="{base}{c["slug"]}/">Leer «{c["title"]}» completo ↗</a></p>'
        for i, c in enumerate(meta["chapters"], 1))
    document = document[:start] + f'<h2 id="resumen">Resumen por capítulos ({after} partes)</h2>' + items + document[end:]
    if before != after:
        for pattern in ("({n} partes)", "{n} partes", "Resumen por capítulos ({n})", "{n} secciones"):
            document = document.replace(pattern.format(n=before), pattern.format(n=after))
        if before < len(NUMBERS) and after < len(NUMBERS):
            document = document.replace(NUMBERS[before].capitalize() + " ", NUMBERS[after].capitalize() + " ")
    return document


def epub_button(document, meta):
    """Botón «Descargar EPUB» en la ficha si existe el archivo (lectura_completa.py solo pone el del PDF)."""
    epub = f'/leer/{meta["slug"]}/{meta["slug"]}.epub'
    if '.epub" download' in document or not (PUBLIC / epub.strip("/")).is_file():
        return document
    pdf = f'<a class="button secondary" href="/leer/{meta["slug"]}/{meta["slug"]}.pdf" download>Descargar PDF ↓</a>'
    return document.replace(pdf, pdf + f'<a class="button secondary" href="{epub}" download>Descargar EPUB ↓</a>', 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("slugs", nargs="*", help="slugs de textos/ (sin .json)")
    parser.add_argument("--todas-las-nuevas", action="store_true", help="obras de textos/ que aún no están en git")
    args = parser.parse_args()
    slugs = args.slugs + (new_slugs() if args.todas_las_nuevas else [])
    if not slugs:
        raise SystemExit("Indica al menos un slug o --todas-las-nuevas")
    targets = set(targets_for(slugs))

    # Mismo proceso que pulir.main(), pero solo se escriben las páginas de destino.
    swaps, _ = pulir.collection_covers()
    originals, pages = {}, {}
    readings, manual, rewrites = pulir.online_readings(), pulir.descriptions(), pulir.seo_rewrites()
    for page in sorted(pulir.OUTPUT.rglob("index.html")):
        original = page.read_text(encoding="utf-8")
        result = original
        if page.resolve() in {t.resolve() for t in targets}:
            route = pulir.route_of(page)
            if not route.startswith("/leer/"):
                result = pulir.honest_pdf(pulir.replace_downloads(pulir.replace_download_paragraphs(result, readings), readings))
            if route in rewrites:
                result = pulir.apply_rewrite(result, rewrites[route])
            if route in manual:
                result = pulir.apply_description(result, manual[route])
            result = pulir.strip_pdf_label(pulir.swap_covers(pulir.polish(result), swaps))
            for _ in range(3):
                again = pulir.polish(result)
                if again == result:
                    break
                result = again
        originals[page], pages[page] = original, result
    entries, frequency = pulir.related_index(pages)
    guides = pulir.guide_links()
    menu, reading = pulir.navigation(), pulir.reading_links()
    categories = pulir.category_data()
    author_routes = {data["author"]: route for route, data in categories.items()
                     if route.startswith(pulir.AUTHORS_INDEX) and data.get("author")}
    book_guides = {}
    for config in (PROJECT / "textos").glob("*.json"):
        meta = json.loads(config.read_text(encoding="utf-8"))
        if meta.get("guide") and meta.get("book_route"):
            book_guides[meta["book_route"]] = meta
    changed = 0
    for page in sorted(targets):
        page = next(p for p in pages if p.resolve() == page.resolve())
        route = pulir.route_of(page)
        document = pages[page]
        if route in entries:
            document = pulir.render_related(document, pulir.suggestions(route, entries, frequency), entries)
        document = pulir.add_guide_link(pulir.add_paper_box(pulir.add_affiliate(pulir.seo_head(pulir.tag_amazon(document), route))), route, guides)
        document = pulir.add_pinterest_verification(pulir.add_rich_pin_meta(pulir.add_site_verification(
            pulir.add_icons(pulir.add_google_tags(pulir.add_ezoic_tags(document))))))
        document = pulir.add_reading_links(pulir.replace_nav(document, menu), route, reading)
        document = pulir.link_author(document, author_routes)
        document = pulir.external_links(pulir.drop_competitor_links(pulir.cover_alts(
            pulir.fix_description(pulir.short_title(document), route, manual))))
        document = sepia(pulir.default_image(document))
        if not route.startswith("/leer/") or route.endswith("/resumen/"):
            document = ads(document, route.endswith("/resumen/"))
        if not route.startswith("/leer/"):
            document = guide_callout(document, route, book_guides)
            if route in book_guides:
                document = epub_button(document, book_guides[route])
        if route.endswith("/resumen/"):
            slug = route.split("/")[2]
            meta = json.loads((PROJECT / "textos" / f"{slug}.json").read_text(encoding="utf-8"))
            document = published_resumen(meta) or document
        if document != originals[page]:
            page.write_text(document, encoding="utf-8", newline="")
            changed += 1
    print(f"{len(targets)} páginas de {len(slugs)} obras ({', '.join(slugs)}), {changed} completadas.")


if __name__ == "__main__":
    main()
