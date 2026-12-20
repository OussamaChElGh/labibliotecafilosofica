"""Catálogo editorial: buscador de /biblioteca/, géneros, idiomas y autores.

Se ejecuta después de migrate.py, lectura_completa.py y pulir.py:

    python catalogo.py                 # escribe en public/
    python catalogo.py --fecha 2026-11-28 --public otra/carpeta

La fuente es catalogo-datos.json (una ficha por publicación: tipo, ruta, título,
autor, géneros, idioma, origen, portada y si tiene lectura online, PDF y EPUB).
Las obras nuevas de textos/*.json se añaden solas (género y origen deducidos de las ya
clasificadas, con aviso cuando no se puede); el resto se añade a mano en ese archivo.

Genera, a partir de esos datos:
- /biblioteca/ (buscador con pestañas, género, idioma y orden),
- /libros-pdf-gratis/ y las páginas de cada género, idioma y autor,
- public/catalogo.json (los mismos datos, para el navegador),
- las URLs nuevas en public/sitemap-core.xml.

Conserva la cabecera, el menú y el pie de cada página: solo sustituye el título,
la descripción, la canonical, los metadatos sociales y el <main>.
Es idempotente: ejecutarlo dos veces deja el mismo resultado.
"""
import argparse
import datetime
import html
import json
import unicodedata
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
SITE = "https://labibliotecafilosofica.com"
BRAND = "La Biblioteca Filosófica"
BASE = "/libros-pdf-gratis/"
ROBOTS = '<meta name="robots" content="max-image-preview:large">'

# Géneros: clave, ruta, nombre, título de la página, h1 y descripción.
GENEROS = [
    ("filosofia", "filosofia-pdf/", "Filosofía", "Filosofía en PDF y online",
     "Obras esenciales de Platón, Aristóteles, Descartes, Kant, Nietzsche, Séneca, Marco Aurelio, Camus y Voltaire."),
    ("novela", "novela/", "Novela", "Novela",
     "Grandes novelas clásicas, psicológicas, filosóficas, picarescas y de aventuras en dominio público y fichas editoriales."),
    ("ensayo", "ensayo/", "Ensayo", "Ensayo",
     "Ensayos filosóficos, políticos, históricos y tratados morales para pensar el mundo con rigor."),
    ("teatro", "teatro/", "Teatro y tragedia", "Teatro y tragedia",
     "Tragedias griegas, Siglo de Oro español, teatro de Shakespeare, Lorca, Valle-Inclán y Albert Camus."),
    ("poesia", "poesia/", "Poesía y épica", "Poesía y épica",
     "Grandes poemas épicos clásicos, lírica española e hispanoamericana y romancero."),
    ("cuentos", "cuentos/", "Cuentos y relatos", "Cuentos y relatos",
     "Cuentos filosóficos, relatos breves, leyendas, fábulas y antologías para leer de una sentada."),
    ("fantasia", "fantasia/", "Fantasía y gótico", "Fantasía y gótico",
     "Clásicos fantásticos, góticos y alegóricos: Shelley, Stoker, Stevenson, Wilde, Kafka y Las mil y una noches."),
    ("romance", "romance-libros-pdf-gratis/", "Romance", "Romance",
     "Grandes historias de amor y pasiones humanas en la literatura clásica universal e hispánica."),
    ("ciencia-ficcion", "generos-literarios/ciencia-ficcion/", "Ciencia ficción", "Ciencia ficción",
     "Obras pioneras sobre ciencia, mundos imposibles, viajes extraordinarios y distopías."),
    ("policiaca", "generos-literarios/policiaca/", "Policiaca y misterio", "Policiaca y misterio",
     "Intriga psicológica, crimen, misterio victoriano y detectives clásicos."),
]
GENERO_NOMBRE = {g[0]: g[2] for g in GENEROS}
# Filtros rápidos del catálogo completo (con nombres cortos).
PILDORAS_CATALOGO = [("filosofia", "Filosofía"), ("novela", "Novela"), ("ensayo", "Ensayo"),
                     ("teatro", "Teatro"), ("cuentos", "Cuentos")]

# Guías de idiomas que se listan junto a los libros: (idioma, ruta, título, etiqueta, portada).
GUIAS_IDIOMA = [
    ("en", "/aprender-ingles-desde-cero-guia-completa/", "Cómo aprender inglés desde cero: guía completa + libros PDF gratuitos",
     "Guía de idioma", "/wp-content/uploads/2025/08/Leonardo_Phoenix_10_A_clean_and_modern_educational_banner_feat_3.jpg"),
    ("en", "/cuentos-cortos-en-ingles/", "+50 Cuentos cortos en inglés gratis en PDF",
     "Selección PDF", "/wp-content/uploads/2025/04/Leonardo_Phoenix_10_rea_una_imagen_ilustrativa_para_un_artculo_2-compressed.jpg"),
    ("en", "/10-libros-gratis-en-pdf-y-epub-para-aprender-ingles-para-principiantes/",
     "+10 Libros gratis en PDF y EPUB para aprender inglés para principiantes",
     "Selección PDF/EPUB", "/wp-content/uploads/2023/09/10-Libros-en-PDF-Gratis-par-aprender-Japones-4.jpg"),
    ("ja", "/como-aprender-hiragana-rapido-y-facil/", "Cómo aprender Hiragana rápido y fácil", "Guía de japonés", ""),
    ("ja", "/aprender-japones-guia/", "Cómo aprender japonés desde cero: guía completa + libros PDF gratuitos",
     "Guía de idioma", "/wp-content/uploads/2025/08/Leonardo_Phoenix_10_An_elegant_and_clean_digital_illustration_1.jpg"),
    ("ja", "/libros-pdf-gratis-aprender-japones/", "+20 Libros en PDF gratis para aprender japonés",
     "Selección PDF", "/wp-content/uploads/2023/09/10-Libros-en-PDF-Gratis-par-aprender-Japones-3.jpg"),
]
IDIOMAS = [  # código, carpeta, nombre, resumen para la tarjeta, título, descripción
    ("es", "espanol", "Español", None, "Libros en Español (PDF, EPUB y lectura online)", None),
    ("en", "ingles", "Inglés", "Relatos en inglés y guías prácticas con libros gratuitos en PDF y EPUB para estudiantes.",
     "Libros y guías para aprender Inglés",
     "Relatos literarios en inglés (dominio público) y guías prácticas con recursos gratuitos en PDF y EPUB."),
    ("ja", "japones", "Japonés", "Guías para empezar desde cero con Hiragana, Katakana y lecturas gratuitas en PDF.",
     "Libros y guías para aprender Japonés",
     "Guías paso a paso para aprender japonés, silabario Hiragana y materiales PDF gratuitos."),
]
TIPOS = [("libro", "Libros"), ("ruta", "Rutas guiadas"), ("historia", "Historia"), ("articulo", "Artículos")]
ETIQUETA_TIPO = {"ruta": "Ruta de lectura", "historia": "Historia", "articulo": "Artículo"}
SUGERENCIAS = ["Platón", "Estoicismo", "Dostoyevski", "EBAU", "Kafka", "Shakespeare", "Nietzsche", "Camus"]
MONOGRAMA = '<span class="book-monogram" aria-hidden="true">Φ</span>'


def norm(text):
    """Minúsculas y sin tildes, igual que normalize() en biblioteca.js."""
    text = unicodedata.normalize("NFD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def esc(text):
    """Escapa &, <, > y comillas dobles (las simples se dejan tal cual)."""
    return html.escape(text or "", quote=False).replace('"', "&quot;")


def flag(value):
    return "true" if value else "false"


def obras(n):
    return f"{n} obra" if n == 1 else f"{n} obras"


def autor_meta(name, books):
    """Título y descripción de la página de un autor. Con una sola obra se nombra la obra y solo se promete
    lectura online, PDF y EPUB si existen (antes decía «Explora las 1 obras… PDF y EPUB» en todas)."""
    if len(books) == 1:
        book = books[0]
        if book["online"]:
            return (f"{name}: {book['title']}, leer online gratis, PDF y EPUB",
                    f"{book['title']}, de {name}: texto completo para leer online gratis, con resumen y descarga en PDF y EPUB.")
        return (f"{name}: {book['title']}, resumen y análisis",
                f"{book['title']}, de {name}: resumen, personajes, ideas principales y claves de lectura de la obra.")
    return (f"{name}: libros PDF, EPUB y lectura online gratis",
            f"Explora las {len(books)} obras de {name} en {BRAND}: lectura online completa, resúmenes, PDF y EPUB.")


# --- Piezas comunes ---------------------------------------------------------------

def breadcrumbs(trail):
    """trail: [(nombre, ruta)]; la última es la página actual."""
    items = "".join(f'<li><a href="{r}">{esc(n)}</a></li>' for n, r in trail[:-1])
    return (f'<nav class="crumbs" aria-label="Ruta de navegación"><ol>{items}'
            f'<li aria-current="page">{esc(trail[-1][0])}</li></ol></nav>')


def head_lines(title, description, route, trail):
    full = f"{title} · {BRAND}"
    crumbs = [{"@type": "ListItem", "position": i, "name": n, "item": SITE + r} for i, (n, r) in enumerate(trail, 1)]
    schema = json.dumps({"@context": "https://schema.org", "@graph": [{"@type": "BreadcrumbList", "itemListElement": crumbs}]},
                        ensure_ascii=False, separators=(",", ":"))
    return (f'<title>{esc(full)}</title><meta name="description" content="{esc(description)}">',
            f'<link rel="canonical" href="{SITE}{route}">',
            f'<meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(description)}">'
            f'<meta property="og:url" content="{SITE}{route}"><script type="application/ld+json">{schema}</script>')


def hero(eyebrow, h1, text, extra=""):
    return (f'<div class="category-hero"><div><p class="eyebrow">{eyebrow}</p><h1>{esc(h1)}</h1>'
            f'<p>{text}</p>{extra}</div></div>')


def sidebar(title, links, current=None):
    items = []
    for name, route, count, labelled in links:
        here = ' aria-current="page"' if route == current else ""
        label = f' aria-label="{obras(count)}"' if labelled else ""
        items.append(f'<li><a href="{route}"{here}>{esc(name)}<span{label}>{count} →</span></a></li>')
    return f'<aside class="category-navigation"><h2>{title}</h2><ul class="subsections">{"".join(items)}</ul></aside>'


def shelf_filters(pills):
    buttons = "".join(
        f'<button type="button" class="shelf-pill" data-shelf-filter="{key}" aria-pressed="{flag(i == 0)}">{label}</button>'
        for i, (key, label) in enumerate(pills))
    return ('<div class="shelf-filters" data-shelf-filters hidden><div class="shelf-pills" role="group" aria-label="Filtrar obras">'
            f'{buttons}</div><label class="shelf-inline-search"><span class="sr">Filtrar por título o autor</span>'
            '<input type="search" placeholder="Filtrar por título o autor…" data-shelf-query></label>'
            '<p class="shelf-count" role="status" data-shelf-status></p></div>')


def cover(src, alt, width=300, height=450):
    if not src:
        return MONOGRAMA
    return f'<img src="{esc(src)}" alt="{esc(alt)}" width="{width}" height="{height}" loading="lazy" decoding="async">'


def book_item(book):
    labels = " · ".join(GENERO_NOMBRE[g] for g in book["genres"])
    search = norm(f'{book["title"]} {book["author"]} {labels} {book.get("rawGenre", "")}')
    badges = "".join(b for ok, b in ((book["online"], '<span class="badge-chip badge-online">Leer online</span>'),
                                     (book["pdf"], '<span class="badge-chip badge-pdf">PDF</span>'),
                                     (book["epub"], '<span class="badge-chip badge-epub">EPUB</span>')) if ok)
    action = "Leer o descargar →" if book["online"] else "Abrir ficha →"
    return (f'<li data-search="{esc(search)}" data-genres="{" ".join(book["genres"])}" data-online="{flag(book["online"])}" '
            f'data-pdf="{flag(book["pdf"])}" data-epub="{flag(book["epub"])}" data-origin="{book["origin"]}" >'
            f'<a href="{book["route"]}"><div class="book-cover">{cover(book["cover"], "Portada de " + book["title"])}</div>'
            f'<div class="book-info"><p class="eyebrow">{esc(book["author"])}</p><h2>{esc(book["title"])}</h2>'
            f'<div class="catalog-badges">{badges}</div><span class="text-action">{action}</span></div></a></li>')


def guide_item(lang, route, title, label, image):
    return (f'<li data-search="{esc(norm(title))}" data-genres="" data-online="true" data-pdf="true" data-epub="false" data-origin="{lang}">'
            f'<a href="{route}"><div class="book-cover">{cover(image, "Portada de " + title)}</div>'
            f'<div class="book-info"><p class="eyebrow">{label}</p><h2>{esc(title)}</h2>'
            '<div class="catalog-badges"><span class="badge-chip badge-pdf">Guía + PDF</span></div>'
            '<span class="text-action">Abrir recurso →</span></div></a></li>')


def listing(heading, count, items, filters="", more=False):
    button = ('<button class="button secondary shelf-more" type="button" data-shelf-more hidden>Cargar más libros ↓</button>'
              if more else "")
    return (f'<div class="category-listing" data-shelf-listing><h2>{heading} <span class="count">{count}</span></h2>'
            f'{filters}<ul class="book-grid">{"".join(items)}</ul>{button}</div>')


def page_main(crumbs, hero_html, aside, body):
    return (f'<main id="contenido"><section class="shelf category-page pdf">{crumbs}{hero_html}'
            f'<div class="category-layout">{aside}{body}</div></section></main>')


# --- Catálogo -----------------------------------------------------------------------

class Catalogo:
    def __init__(self, records):
        self.records = records
        self.books = [r for r in records if r["type"] == "libro"]
        self.by_genre = {g[0]: [b for b in self.books if g[0] in b["genres"]] for g in GENEROS}
        authors = {}
        for book in self.books:
            authors.setdefault(book["authorSlug"], {"name": book["author"], "books": []})["books"].append(book)
        self.authors = sorted(authors.items(), key=lambda item: norm(item[1]["name"]))

    def catalog_sidebar(self, current=None):
        links = [("Autores", BASE + "autores/", len(self.authors), False),
                 ("Todos los géneros", BASE + "generos-literarios/", len(GENEROS), False)]
        links += [(name, BASE + path, len(self.by_genre[key]), True) for key, path, name, _, _ in GENEROS]
        links += [("Idiomas (ES · EN · JA)", BASE + "idiomas/", len(IDIOMAS), False),
                  ("Ramas de la filosofía", BASE + "ramasdelafilosofia/", 9, False),
                  ("Colecciones", BASE + "colecciones/", 4, False)]
        return sidebar("Explorar el catálogo", links, current)

    def language_items(self, lang):
        books = [b for b in self.books if b["lang"] == lang]
        guides = [g for g in GUIAS_IDIOMA if g[0] == lang]
        return books, guides

    def language_sidebar(self):
        links = []
        for code, folder, name, *_ in IDIOMAS:
            books, guides = self.language_items(code)
            links.append((name, f"{BASE}idiomas/{folder}/", len(books) + len(guides), False))
        links.append(("Todo el catálogo", BASE, len(self.books), False))
        return sidebar("Idiomas disponibles", links)

    def authors_sidebar(self):
        links = [(a["name"], f"{BASE}autores/{slug}/", len(a["books"]), False) for slug, a in self.authors]
        return sidebar(f"Autores ({len(self.authors)})", links)

    # Páginas: cada una devuelve (ruta, título, descripción, migas, main)

    def pages(self, public):
        yield self.biblioteca()
        yield self.todos()
        yield self.generos()
        for genre in GENEROS:
            yield self.genero(*genre)
        yield self.idiomas()
        for language in IDIOMAS:
            yield self.idioma(*language)
        yield self.autores()
        for slug, author in self.authors:
            yield self.autor(slug, author, public)

    def todos(self):
        books = self.books
        online = sum(b["online"] for b in books)
        trail = [("Inicio", "/"), ("Libros PDF Gratis", BASE)]
        description = (f"Explora las {len(books)} obras de filosofía y literatura organizadas por autor, género e idioma: "
                       "lectura online completa, PDF y EPUB sin registro.")
        search = ('<form class="pdf-search" action="/biblioteca/" method="get" role="search"><input type="hidden" name="scope" value="pdf">'
                  '<label class="visually-hidden" for="pdf-query">Buscar un libro</label>'
                  f'<input type="search" id="pdf-query" name="q" placeholder="Busca en los {len(books)} libros por título, autor o género…">'
                  '<button class="button" type="submit">Buscar en la biblioteca</button></form>')
        intro = (f"Las {len(books)} obras completas y fichas editoriales de la biblioteca organizadas por género, autor e idioma: "
                 f"{online} disponibles para leer online y descargar en PDF y EPUB sin registro.")
        pills = [("all", f"Todas ({len(books)})"), ("online", f"Leer online + EPUB/PDF ({online})")]
        pills += [(key, f"{label} ({len(self.by_genre[key])})") for key, label in PILDORAS_CATALOGO]
        body = listing("Todas las obras", len(books), [book_item(b) for b in books], shelf_filters(pills), more=True)
        main = page_main(breadcrumbs(trail), hero(f"Catálogo completo · {len(books)} obras", "Catálogo de Libros PDF y Lectura Online", intro, search),
                         self.catalog_sidebar(), body)
        return BASE, "Catálogo de Libros PDF Gratis y Lectura Online", description, trail, main

    def generos(self):
        route = BASE + "generos-literarios/"
        trail = [("Inicio", "/"), ("Libros PDF Gratis", BASE), ("Géneros literarios", route)]
        description = (f"Explora las {len(self.books)} obras de La Biblioteca Filosófica clasificadas en {len(GENEROS)} géneros: "
                       "filosofía, novela, ensayo, teatro, poesía, cuentos y más.")
        cards = "".join(
            f'<a class="collection-card genre-hub-card" href="{BASE}{path}"><span>{i:02d} · {obras(len(self.by_genre[key]))}</span>'
            f'<strong>{name}</strong><small>{text}</small><b>Explorar {obras(len(self.by_genre[key]))} ↗</b></a>'
            for i, (key, path, name, _, text) in enumerate(GENEROS, 1))
        body = (f'<div class="category-listing"><h2>Explorar por género <span class="count">{len(GENEROS)}</span></h2>'
                f'<div class="genre-hub-grid">{cards}</div></div>')
        main = page_main(breadcrumbs(trail),
                         hero(f"Taxonomía completa · {len(GENEROS)} géneros", "Géneros literarios y filosóficos",
                              f"Explora todas las obras clasificadas en {len(GENEROS)} secciones temáticas sin categorías vacías ni obras olvidadas."),
                         self.catalog_sidebar(), body)
        return route, "Géneros literarios y filosóficos", description, trail, main

    def genero(self, key, path, name, h1, text):
        route = BASE + path
        books = self.by_genre[key]
        trail = [("Inicio", "/"), ("Libros PDF Gratis", BASE), ("Géneros", BASE + "generos-literarios/"), (name, route)]
        description = f"{text} {obras(len(books))} catalogadas en {BRAND}."
        online, pdf, epub = (sum(b[k] for b in books) for k in ("online", "pdf", "epub"))
        pills = [("all", f"Todas ({len(books)})"), ("online", f"Leer online + PDF/EPUB ({online})"),
                 ("pdf", f"Con PDF ({pdf})"), ("epub", f"Con EPUB ({epub})")]
        body = listing(f"Obras de {esc(name)}", len(books), [book_item(b) for b in books], shelf_filters(pills), more=True)
        main = page_main(breadcrumbs(trail), hero(f"Género · {obras(len(books))}", h1, text), self.catalog_sidebar(route), body)
        # El JSON-LD se salta el escalón «Géneros» de las migas.
        return route, f"{name} en PDF y lectura online", description, [trail[0], trail[1], trail[3]], main

    def idiomas(self):
        route = BASE + "idiomas/"
        trail = [("Inicio", "/"), ("Libros PDF Gratis", BASE), ("Idiomas", route)]
        cards = []
        for i, (code, folder, name, summary, *_ ) in enumerate(IDIOMAS, 1):
            books, guides = self.language_items(code)
            total = len(books) + len(guides)
            if summary is None:
                original = sum(b["origin"] == "original" for b in books)
                summary = f"{original} obras originales en español y {len(books) - original} traducciones clásicas en dominio público."
            cards.append(f'<a class="collection-card genre-hub-card" href="{BASE}idiomas/{folder}/"><span>{i:02d} · {obras(total)}</span>'
                         f'<strong>{name}</strong><small>{summary}</small><b>Ver obras en {name} ↗</b></a>')
        body = (f'<div class="category-listing"><h2>Explorar por idioma <span class="count">{len(IDIOMAS)}</span></h2>'
                f'<div class="genre-hub-grid">{"".join(cards)}</div></div>')
        main = page_main(breadcrumbs(trail),
                         hero("Catálogo por idioma", "Libros por idioma",
                              "Ediciones en español (originales y traducciones clásicas), lecturas en inglés y guías de japonés."),
                         self.language_sidebar(), body)
        return (route, "Libros por idioma (Español, Inglés y Japonés)",
                "Explora las obras del catálogo ordenadas por idioma: ediciones completas en español, relatos en inglés y guías para aprender japonés.",
                trail, main)

    def idioma(self, code, folder, name, summary, title, description):
        route = f"{BASE}idiomas/{folder}/"
        trail = [("Inicio", "/"), ("Libros PDF Gratis", BASE), ("Idiomas", BASE + "idiomas/"), (name, route)]
        books, guides = self.language_items(code)
        items = [book_item(b) for b in books] + [guide_item(*g) for g in guides]
        if code == "es":
            original = sum(b["origin"] == "original" for b in books)
            translated = sum(b["origin"] == "traducido" for b in books)
            online = sum(b["online"] for b in books)
            description = (f"Catálogo completo de {len(books)} obras de filosofía y literatura en español: "
                           "clásicos hispánicos y traducciones de referencia.")
            pills = [("all", f"Todas ({len(books)})"), ("original", f"Originales en español ({original})"),
                     ("traducido", f"Traducciones al español ({translated})"), ("online", f"Leer online + EPUB/PDF ({online})")]
            body = listing("Obras en español", len(books), items, shelf_filters(pills), more=True)
            intro = hero(f"Idioma · {obras(len(books))}", f"Libros en {name}",
                         f"{original} obras escritas originalmente en español y {translated} traducciones clásicas al español.")
        else:
            body = listing(f"Lecturas y guías en {name.lower()}", len(items), items)
            intro = hero(f"Idioma · {len(items)} lecturas", name, description)
        main = page_main(breadcrumbs(trail), intro, self.language_sidebar(), body)
        return route, title, description, trail, main

    def autores(self):
        route = BASE + "autores/"
        trail = [("Inicio", "/"), ("Libros PDF Gratis", BASE), ("Autores", route)]
        n = len(self.authors)
        items, online_authors = [], 0
        for slug, author in self.authors:
            books = author["books"]
            online = any(b["online"] for b in books)
            online_authors += online
            image = next((b["cover"] for b in books if b["cover"]), "")
            items.append(
                f'<li data-search="{esc(norm(author["name"]))}" data-online="{flag(online)}" '
                f'data-pdf="{flag(any(b["pdf"] for b in books))}" data-epub="{flag(any(b["epub"] for b in books))}" data-origin="es">'
                f'<a href="{route}{slug}/"><div class="book-cover">{cover(image, "Obras de " + author["name"])}</div>'
                f'<div class="book-info"><p class="eyebrow">{obras(len(books))}</p><h2>{esc(author["name"])}</h2>'
                '<span class="text-action">Ver obras del autor →</span></div></a></li>')
        pills = [("all", f"Todos ({n})"), ("online", f"Con lectura online ({online_authors})")]
        body = (f'<div class="category-listing" data-shelf-listing><h2>Todos los autores <span class="count">{n}</span></h2>'
                f'{shelf_filters(pills)}<ul class="book-grid">{"".join(items)}</ul></div>')
        main = page_main(breadcrumbs(trail),
                         hero(f"Índice alfabético · {n} autores", "Autores",
                              "Cada autor reunido con todas sus obras completas online, fichas editoriales, PDF y EPUB."),
                         self.authors_sidebar(), body)
        return (route, "Autores de filosofía y literatura clásica",
                f"Explora los {n} autores disponibles en {BRAND} con sus obras online, resúmenes, PDF y EPUB.", trail, main)

    def autor(self, slug, author, public):
        route = f"{BASE}autores/{slug}/"
        name, books = author["name"], author["books"]
        trail = [("Inicio", "/"), ("Libros PDF Gratis", BASE), ("Autores", BASE + "autores/"), (name, route)]
        quotes = ""
        if (public / "frases" / slug / "index.html").is_file():
            quotes = f'<p><a class="folio-head-link" href="/frases/{slug}/">Ver frases célebres de {esc(name)} ↗</a></p>'
        main = page_main(breadcrumbs(trail),
                         hero(f"Autor · {obras(len(books))}", name,
                              f"Todas las obras y guías disponibles de {esc(name)} en nuestra biblioteca.", quotes),
                         self.authors_sidebar(), listing(f"Obras de {esc(name)}", len(books), [book_item(b) for b in books]))
        return (route, *autor_meta(name, books), trail, main)

    def biblioteca(self):
        records = self.records
        total = len(records)
        books = self.books
        online = sum(b["online"] for b in books)
        counts = {t: sum(r["type"] == t for r in records) for t, _ in TIPOS}
        tabs = [("all", f"Todo ({total})"), ("online", f"Leer online + EPUB/PDF ({online})")]
        tabs += [(t, f"{label} ({counts[t]})") for t, label in TIPOS]
        tab_html = "".join(f'<button type="button" class="facet-tab" data-type-tab="{k}" aria-pressed="{flag(i == 0)}">{label}</button>'
                           for i, (k, label) in enumerate(tabs))
        genre_options = "".join(f'<option value="{key}">{name} ({len(self.by_genre[key])})</option>' for key, _, name, _, _ in GENEROS)
        pills = "".join(f'<button type="button" class="quick-pill" data-quick-query="{q}">{q}</button>' for q in SUGERENCIAS)
        cards = []
        for i, r in enumerate(records):
            labels = " ".join(GENERO_NOMBRE[g] for g in r["genres"])
            search = norm(f'{r["title"]} {r["author"]} {labels} {r.get("rawGenre", "")} {r["type"]}')
            badges = "".join(b for ok, b in ((r["online"] and r["type"] == "libro", '<span class="badge-chip badge-online">Online</span>'),
                                             (r["pdf"], '<span class="badge-chip badge-pdf">PDF</span>'),
                                             (r["epub"], '<span class="badge-chip badge-epub">EPUB</span>')) if ok)
            badges = f'<div class="catalog-badges">{badges}</div>' if badges else ""
            eyebrow = esc(r["author"]) if r["type"] == "libro" else ETIQUETA_TIPO[r["type"]]
            cards.append(
                f'<li class="catalog-card" data-idx="{i}" data-type="{r["type"]}" data-genres="{" ".join(r["genres"])}" '
                f'data-lang="{r["lang"]}" data-online="{flag(r["online"])}" data-pdf="{flag(r["pdf"])}" data-epub="{flag(r["epub"])}" '
                f'data-title="{esc(norm(r["title"]))}" data-author="{esc(norm(r["author"]))}" data-search="{esc(search)}">'
                f'<a href="{r["route"]}"><div class="catalog-card-cover">{cover(r["cover"], "", 180, 270)}</div>'
                f'<div class="catalog-card-body"><span class="eyebrow">{eyebrow}</span><h2>{esc(r["title"])}</h2>{badges}'
                '<span class="text-action">Abrir ↗</span></div></a></li>')
        main = f"""<main id="contenido"><section class="shelf catalog" data-catalog>
<header class="search-hero">
  <div class="search-hero-inner">
    <p class="eyebrow">Buscador editorial · {total} publicaciones</p>
    <h1>Explora toda la biblioteca</h1>
    <p>Busca obras completas para leer online, descargas en PDF y EPUB, rutas de estudio, historia de la filosofía y ensayos.</p>
    <form class="search-spotlight" role="search" hidden>
      <label class="sr" for="buscar">Buscar en La Biblioteca Filosófica</label>
      <span class="search-field">
        <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/></svg>
        <input id="buscar" name="q" type="search" placeholder="Título, autor, filósofo o tema (ej. Platón, estoicismo, novela)…">
        <button type="button" class="search-clear" data-clear-search aria-label="Limpiar búsqueda" hidden>×</button>
      </span>
      <button class="button search-submit" type="submit">Buscar</button>
    </form>
    <div class="search-quick-pills" aria-label="Búsquedas frecuentes"><span>Sugerencias:</span>{pills}</div>
  </div>
</header>
<div class="catalog-facets" hidden>
  <div class="facet-tabs" role="group" aria-label="Tipo de contenido">{tab_html}</div>
  <div class="facet-selects">
    <label><span>Género</span><select id="tema" name="genero"><option value="">Todos los géneros</option>{genre_options}</select></label>
    <label><span>Idioma</span><select id="idioma" name="idioma"><option value="">Todos los idiomas</option><option value="es">Español</option><option value="en">Inglés</option><option value="ja">Japonés</option></select></label>
    <label><span>Ordenar</span><select id="orden" name="orden"><option value="destacados">Destacados primero</option><option value="titulo">Título (A–Z)</option><option value="autor">Autor (A–Z)</option></select></label>
    <button class="button secondary facet-reset" type="button" data-reset-filters>Limpiar</button>
  </div>
</div>
<div class="catalog-meta-bar">
  <div class="active-filters" data-active-filters hidden></div>
  <p class="catalog-status" role="status" data-status>{total} publicaciones</p>
</div>
<ul class="catalog-grid catalog-grid--covers">{"".join(cards)}</ul>
<button class="button secondary catalog-more" type="button" data-more hidden>Cargar más resultados ↓</button>
</section></main>"""
        description = (f"Explora y busca entre {total} publicaciones: {len(books)} libros en PDF, EPUB y lectura online, "
                       "rutas guiadas, historia de la filosofía y artículos.")
        trail = [("Inicio", "/"), ("Biblioteca", "/biblioteca/")]
        return "/biblioteca/", "Buscador de libros PDF, EPUB y lectura online", description, trail, main


# --- Libros nuevos ------------------------------------------------------------------

def sort_key(title):
    """Orden alfabético español: sin tildes, pero con la ñ después de la n."""
    return norm(title.lower().replace("ñ", "n~"))


def slugify(text):
    return "-".join("".join(c if c.isalnum() else " " for c in norm(text)).split())


def sincronizar(records, public, textos):
    """Añade al catálogo las obras con lectura online (textos/*.json) que aún no tienen ficha.

    El género y el origen se deducen de las obras ya clasificadas (mismo género original,
    mismo autor); lo que no se puede deducir se avisa para revisarlo en catalogo-datos.json.
    """
    known = {r["route"] for r in records}
    books = [r for r in records if r["type"] == "libro"]
    # Fichas que ya estaban en el catálogo y ahora tienen lectura (las heredadas de WordPress): se marcan
    # como online con su PDF, EPUB, portada y guía. Solo se añade, nunca se quita.
    by_route = {r["route"]: r for r in books}
    for path in sorted(textos.glob("*.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))
        record = by_route.get(meta.get("book_route", ""))
        folder = public / "leer" / meta["slug"]
        if not record or not meta.get("ficha") or not folder.is_dir():
            continue
        files = {f.name for f in folder.iterdir()}
        record["online"] = True
        record["pdf"] = record.get("pdf") or any(f.endswith(".pdf") for f in files)
        record["epub"] = record.get("epub") or any(f.endswith(".epub") for f in files)
        if "portada-ficha.jpg" in files:
            record["cover"] = f"/leer/{meta['slug']}/portada-ficha.jpg"
        if (folder / "resumen" / "index.html").is_file():
            record["resumen"] = f"/leer/{meta['slug']}/resumen/"
    genre_votes, origin_votes, author_slugs = {}, {}, {}
    for b in books:
        genre_votes.setdefault(b["rawGenre"], []).append(tuple(b["genres"]))
        origin_votes.setdefault(b["authorSlug"], []).append(b["origin"])
        author_slugs[b["author"]] = b["authorSlug"]
    added, warnings = [], []
    for path in sorted(textos.glob("*.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))
        route = meta.get("book_route", "")
        if not route or route in known or not (public / route.strip("/") / "index.html").is_file():
            continue
        slug = meta["slug"]
        folder = public / "leer" / slug
        files = [f.name for f in folder.iterdir()] if folder.is_dir() else []
        raw = (meta.get("ficha") or {}).get("genero", "")
        votes = genre_votes.get(raw)
        genres = list(max(set(votes), key=votes.count)) if votes else []
        author_slug = author_slugs.get(meta["author"]) or slugify(meta["author"])
        origins = origin_votes.get(author_slug)
        origin = max(set(origins), key=origins.count) if origins else "traducido"
        record = {
            "type": "libro", "slug": route.strip("/"), "route": route, "title": meta["title"], "author": meta["author"],
            "authorSlug": author_slug, "rawGenre": raw, "genres": genres, "lang": "es", "origin": origin,
            "cover": f"/leer/{slug}/portada-ficha.jpg" if "portada-ficha.jpg" in files else "",
            "online": True, "pdf": any(f.endswith(".pdf") for f in files), "epub": any(f.endswith(".epub") for f in files),
        }
        if (folder / "resumen" / "index.html").is_file():
            record["resumen"] = f"/leer/{slug}/resumen/"
        record["excerpt"] = meta.get("description", "")[:160]
        if not genres:
            warnings.append(f"{meta['title']}: género «{raw}» sin clasificar; añade sus géneros en catalogo-datos.json")
        if not origins:
            warnings.append(f"{meta['title']}: autor nuevo, se ha supuesto origen «traducido»; corrígelo si escribió en español")
        # Las obras online van primero y en orden alfabético.
        position = next((i for i, r in enumerate(records)
                         if r["type"] != "libro" or not r["online"] or sort_key(r["title"]) > sort_key(record["title"])), len(records))
        records.insert(position, record)
        known.add(route)
        added.append(meta["title"])
    return added, warnings


# --- Escritura ----------------------------------------------------------------------

def render(page_file, template_file, title, description, route, trail, main):
    """Sustituye en la página (o en la plantilla, si aún no existe) la cabecera propia y el <main>."""
    source = (page_file if page_file.is_file() else template_file).read_text(encoding="utf-8")
    prefix = source[:source.index("<title>")]
    shell_start = source.index('<link rel="stylesheet" href="/variables.css">')
    shell = source[shell_start:source.index('<main id="contenido">')]
    tail = source[source.index("</main>") + len("</main>"):]
    title_line, canonical, social = head_lines(title, description, route, trail)
    return f"{prefix}{title_line}\n{ROBOTS}\n{canonical}\n{social}\n{shell}{main}{tail}"


def update_sitemap(public, routes, fecha):
    sitemap = public / "sitemap-core.xml"
    known = "".join(p.read_text(encoding="utf-8") for p in public.glob("sitemap*.xml"))
    new = [f"<url><loc>{SITE}{r}</loc><lastmod>{fecha}</lastmod></url>" for r in routes if f"<loc>{SITE}{r}</loc>" not in known]
    if new:
        text = sitemap.read_text(encoding="utf-8")
        sitemap.write_text(text.replace("</urlset>", "\n".join(new) + "\n</urlset>"), encoding="utf-8", newline="")
    return len(new)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--public", type=Path, default=PROJECT / "public")
    parser.add_argument("--datos", type=Path, default=PROJECT / "catalogo-datos.json")
    parser.add_argument("--fecha", default=datetime.date.today().isoformat(), help="lastmod de las URLs nuevas del sitemap")
    args = parser.parse_args()
    public = args.public
    records = json.loads(args.datos.read_text(encoding="utf-8"))
    before = json.dumps(records, ensure_ascii=False)
    added, warnings = sincronizar(records, public, PROJECT / "textos")
    if added or json.dumps(records, ensure_ascii=False) != before:
        args.datos.write_text(json.dumps(records, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"Añadidas al catálogo: {', '.join(added)}")
    for warning in warnings:
        print(f"  Revisa: {warning}")
    catalogo = Catalogo(records)
    template = public / "libros-pdf-gratis" / "index.html"
    written, routes = 0, []
    for route, title, description, trail, main_html in catalogo.pages(public):
        target = public / route.strip("/") / "index.html"
        content = render(target, template, title, description, route, trail, main_html)
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8", newline="")
            written += 1
        routes.append(route)
    (public / "catalogo.json").write_text(json.dumps(records, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="")
    added = update_sitemap(public, routes, args.fecha)
    print(f"{len(routes)} páginas de catálogo ({written} actualizadas), {len(records)} publicaciones, {added} URLs nuevas en el sitemap.")


if __name__ == "__main__":
    main()
