"""Series de lectura: listas numeradas de libros de la biblioteca con un plan por semanas.

    python series.py            # escribe en public/
    python series.py --fecha 2026-11-29

Cada serie se define en series-datos.json:
- título, descripción, palabras clave, entradilla, respuesta rápida e introducción;
- semanas, cada una con su texto y las rutas de sus libros;
- "books": por cada libro, por qué está en la lista ("why"), para quién es ideal ("ideal")
  y la búsqueda de su edición en papel en Amazon ("query");
- secciones extra ("sections"): HTML propio o tablas automáticas ("auto": "tiempo");
- preguntas frecuentes, recuadro de edición en papel ("paper") y lecturas relacionadas.

El resto de cada ficha sale solo del catálogo (catalogo-datos.json) y de textos/<slug>.json:
autor (con enlace a su página), portada, tiempo de lectura (palabras / 230), tema, ideas
principales y enlaces a resumen, lectura online, PDF, EPUB y edición en papel (afiliado).

El lector puede marcar cada libro como leído; biblioteca.js guarda el progreso en el navegador
(localStorage) y señala la semana en curso, para que la serie invite a volver.

Usa la página /rutas/estoicismo-para-empezar/ como plantilla de cabecera, menú y pie, y añade
cada serie al sitemap y a catalogo-datos.json. Ejecútalo antes de catalogo.py. Es idempotente.
"""
import argparse
import datetime
import hashlib
import json
import math
import re
import urllib.parse
from pathlib import Path

from catalogo import BRAND, SITE, esc, update_sitemap

PROJECT = Path(__file__).resolve().parent
TEMPLATE = "rutas/estoicismo-para-empezar/index.html"
WORDS_PER_MINUTE = 230
AFFILIATE_TAG = "labibliote044-21"  # el mismo que pulir.py; biblioteca.js lo cambia según el país
# Los mismos bloques de AdSense que las rutas de lectura.
AD = ('<aside class="ad-slot ad-slot--{kind}" aria-label="Publicidad"><p class="ad-slot-label">Publicidad</p>'
      '<ins class="adsbygoogle" style="{style}" data-ad-client="ca-pub-6008420349068161" data-ad-slot="{slot}" '
      '{attrs}></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></aside>')
AD_TOP = AD.format(kind="top", style="display:block", slot="4644817436",
                   attrs='data-ad-format="horizontal" data-full-width-responsive="true"')
AD_MIDDLE = AD.format(kind="article", style="display:block;text-align:center", slot="7374922556",
                      attrs='data-ad-layout="in-article" data-ad-format="fluid"')
AD_BOX = AD.format(kind="box", style="display:block", slot="6569903387",
                   attrs='data-ad-format="auto" data-full-width-responsive="true"')
GENRE_LABEL = {"filosofia": "Filosofía", "novela": "Novela", "ensayo": "Ensayo", "teatro": "Teatro",
               "poesia": "Poesía", "cuentos": "Relato", "fantasia": "Fantasía", "romance": "Romance",
               "ciencia-ficcion": "Ciencia ficción", "policiaca": "Policiaca"}


def strip_tags(text):
    return re.sub(r"<[^>]+>", "", text)


def minutes(words):
    """Minutos de lectura redondeados a 5 (mínimo 5)."""
    return max(5, int(5 * round(words / WORDS_PER_MINUTE / 5)))


def amazon(query):
    q = urllib.parse.quote_plus(query)
    return f"https://www.amazon.es/s?k={q}&amp;i=stripbooks&amp;tag={AFFILIATE_TAG}", q


class Libros:
    """Datos de cada libro: catálogo + textos/<slug>.json + archivos publicados."""

    def __init__(self, public):
        self.public = public
        self.catalog = {r["route"]: r for r in json.loads((PROJECT / "catalogo-datos.json").read_text(encoding="utf-8"))}
        self.texts = {}
        for path in (PROJECT / "textos").glob("*.json"):
            meta = json.loads(path.read_text(encoding="utf-8"))
            if meta.get("book_route"):
                self.texts[meta["book_route"]] = (meta, path.with_suffix(".txt"))

    def get(self, route, notes):
        if route not in self.catalog:
            raise SystemExit(f"{route} no está en catalogo-datos.json")
        record = self.catalog[route]
        meta, text_file = self.texts.get(route, ({}, None))
        ficha = meta.get("ficha") or {}
        slug = meta.get("slug", "")
        words = 0
        if text_file and text_file.is_file():
            words = len(re.sub(r"^[A-Z]\|", "", text_file.read_text(encoding="utf-8"), flags=re.M).split())
        folder = self.public / "leer" / slug if slug else None

        def published(name):
            return f"/leer/{slug}/{name}" if folder and (folder / name).exists() else ""

        author_page = f'/libros-pdf-gratis/autores/{record.get("authorSlug", "")}/'
        if not (self.public / author_page.strip("/") / "index.html").is_file():
            author_page = ""
        return {
            "route": route, "title": record["title"], "author": record["author"], "cover": record["cover"],
            "author_page": author_page, "genre": GENRE_LABEL.get((record.get("genres") or [""])[0], ""),
            "words": words, "minutes": minutes(words) if words else None,
            "theme": ficha.get("tema", ""), "ideas": (ficha.get("ideas") or [])[:3],
            "summary": record.get("resumen", ""), "online": record["online"],
            "pdf": published(f"{slug}.pdf"), "epub": published(f"{slug}.epub"),
            "image": published("ilustracion.jpg") or published("social.jpg"),
            "why": notes.get("why", ""), "ideal": notes.get("ideal", ""),
            "query": notes.get("query") or f'{record["title"]} {record["author"]}',
        }


CART_ICON = ('<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" '
             'stroke-linecap="round" stroke-linejoin="round"><path d="M3 4h2l2.4 11.2a2 2 0 0 0 2 1.6h7.7a2 2 0 0 0 2-1.5L21 8H6.2"/>'
             '<circle cx="10" cy="20" r="1.3"/><circle cx="17" cy="20" r="1.3"/></svg>')


def buy_strip(book):
    """Franja de compra de la edición en papel (enlace de afiliado de Amazon)."""
    href, query = amazon(book["query"])
    return ('<div class="series-book-buy"><div class="series-book-buy-text">'
            f'<p class="series-book-buy-title">¿Prefieres <em>{esc(book["title"])}</em> en papel?</p>'
            '<p>Compara ediciones y precios en Amazon y tenlo a mano para subrayar y releer.</p></div>'
            f'<a class="series-book-buy-cta" href="{href}" rel="sponsored nofollow" data-affiliate data-query="{query}">'
            f'{CART_ICON}<span>Ver precio en Amazon</span></a>'
            '<p class="series-book-buy-note">Enlace de afiliado: si compras, la biblioteca recibe una pequeña comisión sin coste extra para ti.</p>'
            '</div>')


def book_item(number, book):
    """Ficha de un libro: cabecera con portada grande, título y acciones; debajo, texto, ideas y compra."""
    author = esc(book["author"])
    if book["author_page"]:
        author = f'<a href="{book["author_page"]}">{author}</a>'
    # Sin aria-hidden: el alt describe la portada (búsqueda de imágenes); tabindex=-1 evita un tabulador repetido.
    cover = (f'<a class="series-book-cover" href="{book["route"]}" tabindex="-1">'
             f'<img src="{esc(book["cover"])}" alt="Portada de {esc(book["title"])}, de {esc(book["author"])}" '
             'width="200" height="300" loading="lazy" decoding="async"></a>'
             if book["cover"] else '<span class="series-book-cover series-book-cover--empty"></span>')
    facts = [x for x in (book["genre"], f'≈ {book["minutes"]} min de lectura' if book["minutes"] else "",
                         ("PDF y EPUB gratis" if book["pdf"] and book["epub"] else "PDF gratis" if book["pdf"] else "EPUB gratis" if book["epub"] else "")) if x]
    ideas = "".join(f"<li>{esc(i)}</li>" for i in book["ideas"])
    actions = [f'<a class="button" href="{book["route"]}">{"Leer online gratis" if book["online"] else "Ver ficha"}</a>']
    if book["summary"]:
        actions.append(f'<a class="button secondary" href="{book["summary"]}">Resumen y análisis</a>')
    downloads = []
    if book["pdf"]:
        downloads.append(f'<a href="{book["pdf"]}" download>Descargar PDF ↓</a>')
    if book["epub"]:
        downloads.append(f'<a href="{book["epub"]}" download>Descargar EPUB ↓</a>')
    return (
        f'<li class="series-book" id="libro-{number}" data-series-step="{book["route"]}">'
        f'<div class="series-book-side"><span class="series-book-number" aria-hidden="true">{number:02d}</span>{cover}</div>'
        f'<div class="series-book-head"><p class="series-book-meta">{author}</p>'
        f'<h3><a href="{book["route"]}">{esc(book["title"])}</a></h3>'
        + (f'<p class="series-book-theme">Sobre {esc(book["theme"])}</p>' if book["theme"] else "")
        + f'<ul class="series-book-facts">{"".join(f"<li>{f}</li>" for f in facts)}</ul></div>'
        f'<div class="series-book-actions">{"".join(actions)}'
        '<button type="button" class="series-check" data-series-toggle aria-pressed="false">Marcar como leído</button>'
        + (f'<p class="series-book-downloads">{" ".join(downloads)}</p>' if downloads else "")
        + '</div><div class="series-book-body">'
        + (f'<p>{book["why"]}</p>' if book["why"] else "")
        + (f'<p class="series-book-ideas-title">Ideas clave</p><ul class="series-book-ideas">{ideas}</ul>' if ideas else "")
        + (f'<p class="series-book-ideal"><strong>Ideal si</strong> {book["ideal"]}</p>' if book["ideal"] else "")
        + f'</div>{buy_strip(book)}</li>')


def time_table(books, numbers):
    rows = "".join(
        f'<tr><td><a href="#libro-{numbers[b["route"]]}">{esc(b["title"])}</a></td><td>{esc(b["author"])}</td>'
        f'<td>{b["genre"]}</td><td>≈ {b["minutes"]} min</td></tr>'
        for b in sorted(books, key=lambda b: (b["words"], b["title"])) if b["minutes"])
    return ('<div class="series-table-wrap"><table class="series-table"><caption class="sr">Libros cortos ordenados por tiempo de lectura</caption>'
            '<thead><tr><th scope="col">Libro</th><th scope="col">Autor</th><th scope="col">Género</th><th scope="col">Tiempo</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def paper_box(paper):
    href, query = amazon(paper["query"])
    bullets = "".join(f"<li>{esc(b)}</li>" for b in paper.get("bullets", []))
    return ('<aside class="paper-box" data-paper-box aria-label="Edición recomendada en papel">'
            f'<div class="paper-box-cover"><img src="{paper["cover"]}" alt="" width="120" height="180" loading="lazy"></div>'
            '<div class="paper-box-body"><p class="paper-box-kicker">Edición recomendada en papel</p>'
            f'<p class="paper-box-title">{esc(paper["title"])}</p><ul>{bullets}</ul>'
            f'<a class="paper-box-cta" href="{href}" rel="sponsored nofollow" data-affiliate data-query="{query}">'
            'Ver ediciones y precios en Amazon <span aria-hidden="true">↗</span></a>'
            '<p class="paper-box-note">Enlace de afiliado: si compras, la biblioteca recibe una pequeña comisión sin coste extra para ti.</p>'
            '</div></aside>')


def build(serie, libros, template_main_start, fecha):
    notes = serie.get("books", {})
    weeks = [[libros.get(route, notes.get(route, {})) for route in week["books"]] for week in serie["weeks"]]
    books = [book for week in weeks for book in week]
    numbers = {b["route"]: i for i, b in enumerate(books, 1)}
    total_minutes = sum(book["minutes"] or 0 for book in books)
    hours = f"{total_minutes / 60:.0f} h" if total_minutes >= 90 else f"{total_minutes} min"
    crumbs = [("Inicio", "/"), ("Rutas de lectura", "/rutas/introduccion-a-la-filosofia/"), (serie["h1"], serie["route"])]

    covers = "\n".join(f'<img src="{esc(b["cover"])}" alt="" width="116" height="174">' for b in books if b["cover"][:1])
    covers = "\n".join(covers.split("\n")[:3])
    extra = serie.get("sections", [])
    toc = "".join(f'<li><a href="#semana-{i}">Semana {i} · {esc(w["title"])}</a></li>' for i, w in enumerate(serie["weeks"], 1))
    toc += "".join(f'<li><a href="#{s["id"]}">{esc(s["title"])}</a></li>' for s in extra)
    toc += '<li><a href="#preguntas">Preguntas frecuentes</a></li>'

    sections = []
    for i, (week, week_books) in enumerate(zip(serie["weeks"], weeks), 1):
        items = "".join(book_item(numbers[b["route"]], b) for b in week_books)
        week_minutes = sum(b["minutes"] or 0 for b in week_books)
        week_time = f"{week_minutes} min" if week_minutes < 90 else f"{week_minutes / 60:.1f} h".replace(".0 h", " h").replace(".", ",")
        # El H2 lleva solo el título de la semana; etiqueta y tiempo van fuera para no ensuciar el encabezado.
        sections.append(
            f'<section class="series-week" id="semana-{i}" data-series-week>'
            f'<p class="series-week-label">Semana {i}</p><h2>{esc(week["title"])}</h2>'
            f'<p class="series-week-time">{len(week_books)} libros · ≈ {week_time} de lectura</p>'
            f'<p>{week["intro"]}</p><ol class="series-books" start="{numbers[week_books[0]["route"]]}">{items}</ol></section>')
        if i in (2, 4):
            pass  # in-article retirado (limpiar_anuncios.py)
    for section in extra:
        body = time_table(books, numbers) if section.get("auto") == "tiempo" else section.get("html", "")
        intro = f'<p>{section["intro"]}</p>' if section.get("intro") else ""
        sections.append(f'<section class="series-extra" id="{section["id"]}"><h2>{esc(section["title"])}</h2>{intro}{body}</section>')

    faq = "".join(f"<h3>{esc(q)}</h3><p>{a}</p>" for q, a in serie["faq"])
    related = "".join(f'<li><a href="{href}">{esc(text)}</a></li>' for text, href in serie["related"])
    intro = "".join(f"<p>{p}</p>" for p in serie["intro"])
    paper = paper_box(serie["paper"]) if serie.get("paper") else ""
    # Fecha de actualización fija en los datos ("updated"): volver a ejecutar otro día no cambia la página.
    fecha = serie.get("updated") or serie.get("published") or fecha
    updated = datetime.date.fromisoformat(fecha)
    months = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    updated_text = f"{updated.day} de {months[updated.month - 1]} de {updated.year}"
    main = (
        f'{template_main_start}<article class="reading reader-v2 reader-article guide route-page series-page" id="lectura" '
        f'data-series="{serie["id"]}" data-series-total="{len(books)}">'
        '<nav class="crumbs" aria-label="Ruta de navegación"><ol>'
        + "".join(f'<li><a href="{r}">{esc(n)}</a></li>' for n, r in crumbs[:-1])
        + f'<li aria-current="page">{esc(crumbs[-1][0])}</li></ol></nav><header class="route-hero">\n'
        f'<div><p class="eyebrow">{esc(serie["eyebrow"])}</p>\n<h1>{esc(serie["h1"])}</h1>\n<p>{esc(serie["lead"])}</p>\n'
        f'<div class="route-meta"><span class="route-pill">{len(books)} libros completos</span>'
        f'<span class="route-pill">{len(weeks)} semanas</span><span class="route-pill">≈ {hours} de lectura</span>'
        '<span class="route-pill">PDF y EPUB gratis</span></div>\n'
        f'<p class="series-progress" data-series-progress role="status">0 de {len(books)} libros leídos</p>\n'
        '<div class="actions"><a class="button" href="#semana-1" data-series-next>Empezar la semana 1 ↓</a></div></div>\n'
        f'<div class="route-fan" aria-hidden="true">\n{covers}\n</div></header>{AD_TOP}'
        f'<div class="entry" id="texto-obra"><p class="series-updated">Actualizado el <time datetime="{fecha}">{updated_text}</time> · '
        f'{len(books)} libros revisados por {BRAND}</p>'
        f'<aside class="quick-answer"><p class="eyebrow">Respuesta rápida</p><p>{serie["quick"]}</p></aside>'
        f'{intro}<details class="toc" open><summary>Índice de la serie</summary><ol>{toc}</ol></details>\n'
        + "\n".join(sections)
        + f'\n<h2 id="preguntas">Preguntas frecuentes sobre libros cortos</h2>{faq}{paper}'
        f'<section class="related"><h2>Sigue explorando</h2><ul class="cards">{related}</ul></section>'
        f'<p class="reading-credit">Serie de lectura de {BRAND}.</p></div></article></main>')

    url = SITE + serie["route"]
    image = next((b["image"] for b in books if b["image"]), "/social-portada.jpg")
    organization = {"@type": "Organization", "name": BRAND, "url": SITE + "/"}
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": SITE + r} for i, (n, r) in enumerate(crumbs, 1)]},
        {"@type": "Article", "headline": serie["title"][:110], "description": serie["description"], "image": SITE + image,
         "datePublished": serie.get("published", fecha), "dateModified": fecha, "inLanguage": "es",
         "keywords": ", ".join(serie.get("keywords", [])), "author": organization, "publisher": organization,
         "mainEntityOfPage": url},
        {"@type": "ItemList", "name": serie["h1"], "numberOfItems": len(books), "itemListOrder": "https://schema.org/ItemListOrderAscending",
         "itemListElement": [
             {"@type": "ListItem", "position": i, "item": {
                 "@type": "Book", "name": b["title"], "url": SITE + b["route"], "inLanguage": "es",
                 "author": {"@type": "Person", "name": b["author"]},
                 **({"image": SITE + b["cover"]} if b["cover"].startswith("/") else {}),
                 **({"timeRequired": f'PT{b["minutes"]}M'} if b["minutes"] else {})}}
             for i, b in enumerate(books, 1)]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in serie["faq"]]},
    ]}
    # Como pulir.py: la marca solo se añade si el título sigue cabiendo en 60 caracteres.
    branded = f'{serie["title"]} · {BRAND}'
    title = branded if len(branded) <= 60 else serie["title"]
    keywords = f'<meta name="keywords" content="{esc(", ".join(serie["keywords"]))}">' if serie.get("keywords") else ""
    head = (f'<meta name="robots" content="max-image-preview:large">\n'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(serie["description"])}">{keywords}\n'
            f'<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="article"><meta property="og:locale" content="es_ES">'
            f'<meta property="og:title" content="{esc(serie["title"])}"><meta property="og:description" content="{esc(serie["description"])}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}{image}">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="article:published_time" content="{serie.get("published", fecha)}"><meta property="article:modified_time" content="{fecha}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}{image}">'
            f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":"))}</script>')
    return head, main, books


def catalog_record(serie, books):
    return {"type": "ruta", "route": serie["route"], "title": serie["h1"], "author": "Ruta guiada", "genres": ["filosofia"],
            "lang": "es", "cover": books[0]["cover"], "online": True, "pdf": False, "epub": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--public", type=Path, default=PROJECT / "public")
    parser.add_argument("--fecha", default=datetime.date.today().isoformat(), help="fecha de actualización (dateModified)")
    args = parser.parse_args()
    public = args.public
    template = (public / TEMPLATE).read_text(encoding="utf-8")
    prefix = template[:template.index('<meta name="robots"')]
    shell = template[template.index('<link rel="stylesheet" href="/variables.css">'):template.index('<main id="contenido">')]
    tail = template[template.index("</main>") + len("</main>"):]
    main_start = template[template.index('<main id="contenido">'):template.index("<article")]
    # Vercel cachea JS y CSS un día: la versión en la URL obliga a usar el código de las series.
    for asset in ("biblioteca.js", "folio-reference.css"):
        version = hashlib.sha1((public / asset).read_bytes()).hexdigest()[:8]
        shell = re.sub(rf'"/{re.escape(asset)}(\?v=\w+)?"', f'"/{asset}?v={version}"', shell)
    libros = Libros(public)
    series = json.loads((PROJECT / "series-datos.json").read_text(encoding="utf-8"))
    routes, written = [], 0
    data_file = PROJECT / "catalogo-datos.json"
    records = json.loads(data_file.read_text(encoding="utf-8"))
    for serie in series:
        head, main_html, books = build(serie, libros, main_start, args.fecha)
        target = public / serie["route"].strip("/") / "index.html"
        content = f"{prefix}{head}\n{shell}{main_html}{tail}"
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8", newline="")
            written += 1
        routes.append(serie["route"])
        # La serie aparece en el buscador de /biblioteca/ como ruta guiada.
        record = catalog_record(serie, books)
        existing = next((i for i, r in enumerate(records) if r["route"] == serie["route"]), None)
        if existing is None:
            last_route = max((i for i, r in enumerate(records) if r["type"] == "ruta"), default=len(records) - 1)
            records.insert(last_route + 1, record)
        else:
            records[existing] = record
        text = re.sub(r"<script.*?</script>|<[^>]+>", " ", main_html[main_html.index("<article"):], flags=re.S)
        print(f'{serie["route"]}: {len(books)} libros, ≈ {math.ceil(sum(b["minutes"] or 0 for b in books) / 60)} h de lectura, '
              f'{len(text.split())} palabras en la página')
    data_file.write_text(json.dumps(records, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    added = update_sitemap(public, routes, args.fecha)
    print(f"{len(routes)} series ({written} actualizadas), {added} URLs nuevas en el sitemap. "
          "Ejecuta catalogo.py para que aparezcan en el buscador.")


if __name__ == "__main__":
    main()
