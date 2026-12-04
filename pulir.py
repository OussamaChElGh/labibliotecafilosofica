"""Limpieza editorial de las páginas ya generadas en public/.

Se ejecuta después de migrate.py y lectura_completa.py:  python pulir.py
Es idempotente: se puede ejecutar varias veces sin cambiar el resultado.

Quita los restos del WordPress que el exportador arrastra dentro del texto:
- el bloque de donación («Ayuda a nuestra Biblioteca… Donar»),
- el widget «¿quieres conocer más libros de…?» con fichas copiadas,
- el bloque de descarga de Elementor repetido al final de las fichas,
- párrafos vacíos y títulos sin texto debajo.

Además, en las obras con lectura completa pone la portada de la colección y,
en todo el sitio, quita «[PDF]» del texto visible (no del <title>).

En las fichas de libro corrige el autor y el título de los datos estructurados
(Book) y añade un enlace de afiliado «Ver edición en papel» si no tienen uno.
"""
import json
import re
from pathlib import Path
from html import unescape
from urllib.parse import quote_plus

from lxml import html as dom

from migrate import navigation

OUTPUT = Path("public")
TEXTS = Path("textos")
# Mismos colores que COVER_COLORS en lectura_completa.py.
SPINES = {"verde": "#143a2c", "burdeos": "#4a1820", "azul": "#16233b", "ocre": "#4f3615", "negro": "#161015"}
START = '<div class="entry" id="texto-obra">'
END_MARKERS = ('<div class="terms">', '<section class="related">', '<a class="button secondary" href="#lectura">')
LEGACY_HEADING = re.compile(r"quieres conocer más (libros|colecciones)", re.I)
DONATION = re.compile(r"ayuda a nuestra biblioteca de filosof|ayúdanos a seguir con una donación", re.I)
HEADINGS = ("h2", "h3", "h4")


def text(node):
    return " ".join(node.text_content().split())


def is_empty(node):
    if node.tag != "p":
        return False
    if node.xpath(".//img|.//a|.//iframe|.//video"):
        return False
    return not text(node)


def drop(node):
    """Quita el nodo conservando el texto que le sigue (tail)."""
    parent = node.getparent()
    if parent is not None:
        node.drop_tree()


def truncate_legacy(root):
    """Desde el widget de «más libros» o la donación hasta el final, todo es plantilla."""
    for node in list(root):
        legacy = node.tag in HEADINGS and LEGACY_HEADING.search(text(node))
        if legacy or (node.tag in HEADINGS + ("p", "div") and DONATION.search(text(node))):
            following = list(node.itersiblings())
            for item in following:
                item.drop_tree()
            node.drop_tree()
            # El texto suelto «Donar» queda como tail del último nodo.
            last = root[-1] if len(root) else None
            if last is not None:
                last.tail = None
            else:
                root.text = None
            return True
    return False


def clean_downloads(root, header):
    """El bloque de descarga de Elementor: imagen decorativa, saltos de línea y «Descargar»."""
    for link in root.xpath('.//a[contains(concat(" ", normalize-space(@class), " "), " download-action ")]'):
        block = link
        while block.getparent() is not None and block.getparent() is not root:
            block = block.getparent()
        href = link.get("href", "")
        if href and f'href="{href}"' in header:
            for img in block.xpath('preceding-sibling::*[1][self::img][contains(@src, "left-side-figs")]'):
                img.drop_tree()
            block.drop_tree()
            continue
        for img in link.xpath('preceding-sibling::img[contains(@src, "left-side-figs")]|ancestor::p//img[contains(@src, "left-side-figs")]'):
            img.drop_tree()
        if "button" not in (link.get("class") or "").split() and text(link).lower() == "descargar":
            for br in link.xpath(".//br"):
                br.drop_tree()
            label = text(link) or "Descargar"
            for child in list(link):
                child.drop_tree()
            link.text = "Descargar PDF ↗" if label.lower() == "descargar" else label
            link.set("class", "button download-action")
            if block.tag == "p":
                for br in block.xpath("./br"):
                    br.drop_tree()
                block.text = None
                block.set("class", "download-cta")


def drop_empty(root):
    for node in list(root):
        if is_empty(node):
            node.drop_tree()


def drop_empty_headings(root):
    """Un título seguido directamente de otro del mismo nivel o superior no tiene texto."""
    removed = []
    changed = True
    while changed:
        changed = False
        nodes = list(root)
        for index, node in enumerate(nodes):
            if node.tag not in HEADINGS:
                continue
            following = nodes[index + 1] if index + 1 < len(nodes) else None
            empty = following is None or (following.tag in HEADINGS and following.tag <= node.tag)
            if empty:
                if node.get("id"):
                    removed.append(node.get("id"))
                node.drop_tree()
                changed = True
                break
    return removed


def fix_toc(document, remaining):
    match = re.search(r'<details class="toc"><summary>En esta lectura <span>\d+ secciones</span></summary><ol>(.*?)</ol></details>', document, flags=re.S)
    if not match:
        return document
    items = re.findall(r'<li><a href="#([^"]+)">.*?</a></li>', match.group(1), flags=re.S)
    kept = [li for li in re.findall(r'<li><a href="#[^"]+">.*?</a></li>', match.group(1), flags=re.S)
            if re.search(r'href="#([^"]+)"', li).group(1) in remaining]
    if len(kept) == len(items):
        return document
    toc = "" if len(kept) < 3 else (f'<details class="toc"><summary>En esta lectura <span>{len(kept)} secciones</span></summary>'
                                   f'<ol>{"".join(kept)}</ol></details>')
    return document[:match.start()] + toc + document[match.end():]


def polish(document):
    start = document.find(START)
    if start < 0:
        return document
    body_start = start + len(START)
    ends = [document.find(marker, body_start) for marker in END_MARKERS]
    ends = [e for e in ends if e >= 0]
    if not ends:
        return document
    close = document.rfind("</div>", body_start, min(ends))
    markup = document[body_start:close]
    # Shortcodes [caption] que el exportador dejó como texto.
    markup = re.sub(r"\[caption[^\]]*\]\s*(<img[^>]*>)\s*(.*?)\s*\[/caption\]",
                    lambda m: f'<figure class="wp-caption">{m[1]}<figcaption>{m[2].strip()}</figcaption></figure>' if m[2].strip() else f"<figure>{m[1]}</figure>",
                    markup, flags=re.S)
    markup = re.sub(r"\[/?caption[^\]]*\]", "", markup)
    root = dom.fragment_fromstring(markup, create_parent="div")
    truncate_legacy(root)
    clean_downloads(root, document[:start])
    # Imagen decorativa de Elementor que acompañaba a los botones de descarga.
    for img in root.xpath('.//img[contains(@src, "/elementor/thumbs/left-side-figs")]'):
        holder = img.getparent()
        if holder is not root and holder.tag in ("figure", "p") and len(holder) == 1 and not text(holder):
            holder.drop_tree()
        else:
            img.drop_tree()
    drop_empty(root)
    drop_empty_headings(root)
    lead = root.text or ""
    cleaned = lead + "".join(dom.tostring(node, encoding="unicode") for node in root)
    remaining = set(root.xpath(".//@id"))
    document = document[:body_start] + cleaned + document[close:]
    return fix_toc(document, remaining)


def strip_pdf_label(document):
    """«[PDF]» se queda en el título de Google (<title>), pero no en el texto visible."""
    head_end = document.find("</head>")
    if head_end < 0:
        return document
    body = re.sub(r"\s*\[PDF\]", "", document[head_end:])
    body = re.sub(r"<h1>(.*?)</h1>", lambda m: "<h1>" + " ".join(m[1].split()) + "</h1>", body, flags=re.S)
    return document[:head_end] + body


STOP = {"pdf", "libros", "libro", "gratis", "de", "la", "el", "los", "las", "y", "en", "del", "a", "o", "un", "una",
        "para", "que", "por", "con", "online", "epub", "filosofia", "sobre", "al", "es", "lo", "se", "mas", "leer"}
# Etiquetas y secciones que comparten casi todas las páginas: no dicen nada del tema.
GENERIC = re.compile(r"^/(tag/libros-pdf[^/]*|libros-pdf-gratis|articulos|historia|biografias|libros-gratis-en-online)/$")
RELATED = re.compile(r'<section class="related"><h2>Sigue explorando</h2><ul class="cards">.*?</ul></section>', re.S)


def route_of(page):
    parts = page.parent.relative_to(OUTPUT).parts
    return "/" + "/".join(parts) + "/" if parts else "/"


def tokens(route):
    return {t for t in re.split(r"[-/]", route.lower()) if len(t) > 2 and t not in STOP and not t.isdigit()}


def related_index(pages):
    """Páginas candidatas a «Sigue explorando», con sus etiquetas y palabras clave."""
    entries = {}
    for page, document in pages.items():
        if not RELATED.search(document):
            continue
        route = route_of(page)
        h1 = re.search(r"<h1>(.*?)</h1>", document, re.S)
        terms = re.search(r'<div class="terms">(.*?)</div>', document, re.S)
        entries[route] = {
            "title": " ".join(re.sub(r"<[^>]+>", "", h1[1]).split()) if h1 else route,
            "book": "reader-book" in document,
            "terms": {t for t in re.findall(r'href="([^"]+)"', terms[1]) if not GENERIC.search(t)} if terms else set(),
            "tokens": tokens(route),
            "length": len(document),
        }
    # Las lecturas completas también son candidatas, ligadas a su ficha.
    for config in sorted(TEXTS.glob("*.json")):
        meta = json.loads(config.read_text(encoding="utf-8"))
        ficha = entries.get(meta["book_route"])
        if ficha:
            entries[f'/leer/{meta["slug"]}/'] = {
                "title": f'Leer online gratis: {meta["title"]}, de {meta["author"]}', "book": True, "online": True,
                "terms": set(ficha["terms"]), "tokens": tokens(meta["book_route"]) | tokens(meta["slug"]),
                "ficha": meta["book_route"], "length": ficha["length"]}
    # Autores: una ficha enlazada desde la página de un autor comparte ese autor.
    for page, document in pages.items():
        route = route_of(page)
        if re.fullmatch(r"/libros-pdf-gratis/autores/[^/]+/", route):
            for link in set(re.findall(r'href="(/[^"#]+/)"', document)):
                if link in entries:
                    entries[link]["terms"].add(route)
    frequency = {}
    for entry in entries.values():
        for key in entry["terms"] | {"t:" + t for t in entry["tokens"]}:
            frequency[key] = frequency.get(key, 0) + 1
    return entries, frequency


def suggestions(route, entries, frequency, size=3):
    import math
    me = entries[route]
    total = len(entries)
    weight = lambda key: math.log(total / frequency.get(key, total)) if frequency.get(key) else 0
    mine = me["terms"] | {"t:" + t for t in me["tokens"]}
    scored = []
    for other, entry in entries.items():
        if other == route or entry.get("ficha") == route or me.get("ficha") == other:
            continue
        shared = mine & (entry["terms"] | {"t:" + t for t in entry["tokens"]})
        score = sum(weight(key) * (2 if "/autores/" in key else 1) for key in shared)
        if score <= 0.5:
            continue
        if entry["book"] == me["book"]:
            score += 0.5
        if entry.get("online"):
            score += 1.5
        scored.append((round(score, 3), entry["length"], other))
    # A igual parecido, primero las páginas con más contenido.
    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    picks = [other for _, _, other in scored]
    # Si hay una lectura completa del mismo autor, ocupa siempre el primer hueco.
    online = [other for score, _, other in scored if entries[other].get("online") and score >= 2.5]
    if online:
        picks = online[:1] + [other for other in picks if other != online[0]]
    return picks[:size]


def render_related(document, picks, entries):
    if len(picks) < 2:
        return document
    items = "".join(f'<li><a href="{other}">{entries[other]["title"]}</a></li>' for other in picks)
    return RELATED.sub(lambda _: f'<section class="related"><h2>Sigue explorando</h2><ul class="cards">{items}</ul></section>', document, count=1)


# Títulos de Google que se repetían entre dos páginas distintas.
TITLES = {
    "/libros-pdf-gratis/colecciones/": ("Colecciones de libros de filosofía en PDF · La Biblioteca Filosófica",
                                        "Colecciones completas de introducción e historia de la filosofía: Filosofía en 90 minutos, Descubrir la filosofía, Copleston y más, con ficha de cada libro."),
}
BASE = "https://labibliotecafilosofica.com"


def seo_head(document, route):
    """Títulos únicos y una imagen para compartir en las páginas que no la tienen."""
    if route in TITLES:
        title, description = TITLES[route]
        document = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", document, count=1)
        document = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', document, count=1)
        document = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{description}">', document, count=1)
        document = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{description}">', document, count=1)
    if 'property="og:image"' not in document:
        image = re.search(r'<figure class="featured"><img[^>]*?src="(/[^"]+)"', document)
        if image and image[1].endswith("/portada-ficha.jpg"):
            # Obra de la colección: la tarjeta horizontal hecha para redes.
            social = image[1].replace("/portada-ficha.jpg", "/social.jpg")
            document = document.replace("</head>", f'<meta property="og:image" content="{BASE}{social}"><meta property="og:image:width" content="1200">'
                                        f'<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
                                        f'<meta name="twitter:image" content="{BASE}{social}"></head>', 1)
        elif image:
            document = document.replace("</head>", f'<meta property="og:image" content="{BASE}{image[1]}"><meta name="twitter:card" content="summary">'
                                        f'<meta name="twitter:image" content="{BASE}{image[1]}"></head>', 1)
    return document


def collection_covers():
    """Obras con lectura completa: su portada de la colección sustituye a la imagen antigua.

    Devuelve {imagen antigua: (portada nueva, texto alternativo)} y {portada nueva: color del lomo}.
    """
    swaps, spines = {}, {}
    for config in sorted(TEXTS.glob("*.json")):
        meta = json.loads(config.read_text(encoding="utf-8"))
        ficha = OUTPUT / meta["book_route"].strip("/") / "index.html"
        if not ficha.exists():
            continue
        found = re.search(r'<div class="book-detail"><figure class="featured"><img[^>]*?src="([^"]+)"', ficha.read_text(encoding="utf-8"))
        new = f'/leer/{meta["slug"]}/portada-ficha.jpg'
        spines[new] = SPINES.get(meta.get("cover", {}).get("color", "verde"))
        if found and found[1] != new:
            swaps[found[1]] = (new, f'Portada de {meta["title"]}, de {meta["author"]}')
    return swaps, spines


def swap_covers(document, swaps):
    for old, (new, alt) in swaps.items():
        def replace(match):
            tag = re.sub(r'\s(srcset|sizes)="[^"]*"', "", match[0]).replace(f'src="{old}"', f'src="{new}"')
            tag = re.sub(r'\swidth="\d+"\s+height="\d+"', ' width="400" height="600"', tag)
            return re.sub(r'alt="[^"]*"', f'alt="{alt}"', tag)
        document = re.sub(r'<img[^>]*?src="' + re.escape(old) + r'"[^>]*>', replace, document)
    return document


# Fichas de libro: autor real en el JSON-LD y enlace de afiliado.
AFFILIATE_TAG = "labibliote044-21"
# Autores que el WordPress ponía delante del título («Voltaire - Zadig»).
LEADING_AUTHORS = ("Albert Camus", "Descartes", "Hannah Arendt", "Marques de Sade", "Voltaire",
                   "Karl Marx, Friederich Engels", "Platón")
AUTHOR_FIX = {"Marques de Sade": "Marqués de Sade", "Descartes": "René Descartes",
              "Gabriel García Marquez": "Gabriel García Márquez"}
KNOWN = {"El Castillo de Otranto": "Horace Walpole", "Cantar de Mio Cid": "Anónimo", "Las Mil y Una Noches": "Anónimo"}
BOOK_LD = re.compile(r'(\{"@type": "Book", "name": ")([^"]*)(", "url": "[^"]*", "inLanguage": "es", "isAccessibleForFree": )(true|false)(, "author": \{"@type": "Person", "name": ")Labibliotecafilosofica(")')


def split_book_name(name):
    """«Voltaire - Zadig» o «Zadig [PDF] - Voltaire» → («Zadig», «Voltaire»)."""
    clean = re.sub(r"\s*\[PDF\]\s*", " ", name).strip()
    parts = [part.strip() for part in re.split(r"\s*-\s+|\s+[-–]\s*", clean, maxsplit=1)]
    if len(parts) == 1:
        title, author = parts[0], KNOWN.get(parts[0], "")
    elif parts[0] in LEADING_AUTHORS:
        author, title = parts
    else:
        title, author = parts
    return title, AUTHOR_FIX.get(author, author)


def book_details(document):
    """Corrige el Book del JSON-LD y devuelve (documento, título, autor) o None si no es ficha."""
    match = BOOK_LD.search(document)
    if match:
        title, author = split_book_name(match.group(2))
        free = "true" if "data-read-online" in document else match.group(4)
        if author:
            document = BOOK_LD.sub(lambda m: f"{m.group(1)}{title}{m.group(3)}{free}{m.group(5)}{author}{m.group(6)}", document, count=1)
        return document, title, author
    match = re.search(r'\{"@type": "Book", "name": "([^"]*)".*?"author": \{"@type": "Person", "name": "([^"]*)"', document)
    return (document, match.group(1), match.group(2)) if match else None


def add_affiliate(document):
    details = book_details(document)
    if not details:
        return document
    document, title, author = details
    query = quote_plus(f"{title} {author}".strip())
    # data-query permite a biblioteca.js llevar el enlace a la tienda de Amazon del país del lector.
    document = document.replace('data-query="{query}"', f'data-query="{query}"')  # arreglo de una versión anterior
    document = re.sub(r'(<a [^>]*href="https://www\.amazon\.es/[^"]*"[^>]*rel="sponsored[^"]*")(?![^>]*data-query)',
                      lambda m: f'{m.group(1)} data-query="{query}"', document)
    head = document.split(START, 1)[0]
    if 'rel="sponsored' in head or '<div class="actions">' not in head:
        return document
    link = (f'<a class="button secondary" href="https://www.amazon.es/s?k={query}&amp;i=stripbooks&amp;tag={AFFILIATE_TAG}" '
            f'rel="sponsored nofollow" data-affiliate data-query="{query}">Ver edición en papel ↗</a>')
    start = document.index('<div class="actions">')
    end = document.index("</div>", start)
    return document[:end] + link + document[end:]


# Descargas heredadas del WordPress: enlaces a PDF alojados en webs ajenas y a Drive/Mega/Dropbox, en su
# mayoría de libros con derechos vigentes (riesgo para AdSense y de reclamaciones). Se sustituyen por la
# lectura online de la biblioteca si la obra la tiene, o por la búsqueda del libro en Amazon; si no se
# identifica el título, el enlace se quita. Se conservan los botones «Consultar fuente enlazada» de las
# fichas de clásicos y las fuentes de dominio público (Wikisource, Gutenberg, Cervantes Virtual).
DOWNLOAD_LINK = re.compile(r'<a\s[^>]*href="#?(https?://[^"]+)"[^>]*>(.*?)</a>', re.S | re.I)
DOWNLOAD_HOST = re.compile(r"drive\.google\.|docs\.google\.|mega\.nz|mediafire\.|dropbox\.", re.I)
KEEP_HOST = re.compile(r"wikisource\.org|gutenberg\.org|cervantesvirtual\.com", re.I)


def plain(fragment):
    return " ".join(re.sub(r"<[^>]+>", " ", fragment).replace("&nbsp;", " ").split())


def online_readings():
    """Título normalizado → (título, ruta de lectura online) de las obras de textos/*.json."""
    index = {}
    for config in TEXTS.glob("*.json"):
        meta = json.loads(config.read_text(encoding="utf-8"))
        if meta.get("title"):
            index[normalize_title(meta["title"])] = (meta["title"], f'/leer/{meta["slug"]}/')
    return index


def normalize_title(text):
    text = text.lower()
    for a, b in zip("áéíóúüñ", "aeiouun"):
        text = text.replace(a, b)
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def download_title(document, start, inner):
    """Título del libro de un enlace de descarga: «…» del enlace, celda de la tabla o encabezado previo."""
    quoted = re.search(r"«([^»]{2,120})»", plain(inner))
    if quoted:
        return quoted.group(1).strip()
    before = document[max(0, start - 2500):start]
    row = before.rsplit("<tr>", 1)
    if len(row) == 2 and "</tr>" not in row[1]:
        cell = re.search(r"<td>(.*?)</td>", row[1], re.S)
        if cell and plain(cell.group(1)):
            return re.split(r"\s+[–-]\s+", plain(cell.group(1)))[0].strip()
    # Encabezado previo, saltando los genéricos («📄 Descargar PDF», «Libro y Autor (pdf)», «Enlaces para…»).
    for heading in reversed(re.findall(r"<h[2-4][^>]*>(.*?)</h[2-4]>", before, re.S)[-3:]):
        text = plain(heading)
        quoted = re.search(r'["“]([^"”]{2,120})["”]', text)
        if quoted:
            return quoted.group(1).strip()
        title = re.sub(r"\(?\bpdf\b\)?", "", text, flags=re.I)
        title = re.sub(r"^\d+\.\s*", "", title)
        title = re.sub(r"\s*-\s*", " ", title).strip(" -–:")
        if title and not GENERIC_HEADING.search(title):
            return title
    return None


GENERIC_HEADING = re.compile(r"^\W*(descarg|libro y autor|enlaces?\b|leer\b|consigue|gratis|online|comprar)", re.I)
DOWNLOAD_PARAGRAPH = re.compile(r"<p\b[^>]*>(?:(?!</p>).)*?</p>", re.S)


def is_download_url(url):
    return (bool(DOWNLOAD_HOST.search(url) or re.search(r"\.pdf($|[?#])", url, re.I))
            and not KEEP_HOST.search(url))


def download_link(title, readings):
    if title and normalize_title(title) in readings:
        name, route = readings[normalize_title(title)]
        return f'<a href="{route}">Leer «{name}» online gratis</a>'
    if title:
        query = quote_plus(title)
        return (f'<a class="button secondary" href="https://www.amazon.es/s?k={query}&amp;i=stripbooks&amp;tag={AFFILIATE_TAG}" '
                f'rel="sponsored nofollow" data-query="{query}">Ver «{title}» en Amazon ↗</a>')
    return ""


def replace_download_paragraphs(document, readings):
    """Párrafos-botón del WordPress («Leer «X» en PDF.», a veces con enlaces anidados): uno nuevo por párrafo."""
    def replace(match):
        paragraph = match.group(0)
        urls = re.findall(r'href="#?(https?://[^"]+)"', paragraph)
        marked = 'download-action' in paragraph and any(not KEEP_HOST.search(u) for u in urls)
        if not (marked or any(is_download_url(u) for u in urls)) or "Consultar fuente enlazada" in paragraph:
            return paragraph
        if len(plain(paragraph)) > 200:  # párrafo de texto con un enlace dentro: lo trata el paso por enlace
            return paragraph
        title = download_title(document, match.start(), paragraph)
        opening = re.match(r"<p\b[^>]*>", paragraph).group(0)
        link = download_link(title, readings)
        return opening + link + "</p>" if link else ""
    return DOWNLOAD_PARAGRAPH.sub(replace, document)


def replace_downloads(document, readings):
    if 'href="' not in document:
        return document
    out, last = [], 0
    for match in DOWNLOAD_LINK.finditer(document):
        url, inner = match.group(1), match.group(2)
        marked = "download-action" in match.group(0) and not KEEP_HOST.search(url)
        if not (marked or is_download_url(url)) or "Consultar fuente enlazada" in inner:
            continue
        link = download_link(download_title(document, match.start(), inner), readings)
        out.append(document[last:match.start()] + link)
        last = match.end()
    return "".join(out) + document[last:] if out else document


def offers_text(document):
    """¿La página ofrece el texto? Lectura online propia, PDF propio o fuente de dominio público enlazada."""
    match = re.search(r"<main.*?</main>", document, re.S)
    body = match.group(0) if match else document
    # Los enlaces «Leer «X» online gratis» que pone replace_downloads en las listas no cuentan.
    body = re.sub(r'<a href="/leer/[^"]*">Leer «[^»]*» online gratis</a>', "", body)
    return bool(re.search(r'data-read-online|href="/leer/[^"/]+/[^"]*"|Consultar fuente enlazada|'
                          r'wikisource\.org|gutenberg\.org|cervantesvirtual', body))


def honest_pdf_title(title):
    """Quita la promesa de PDF de un título cuando la página no ofrece el texto."""
    new = re.sub(r"\s*\[PDF\]", "", title)
    new = re.sub(r"\s+gratis$", " recomendados", new) if new != title and new.startswith("+20 libros de filosofía") else new
    new = re.sub(r"^(Colección .+?) en PDF$", r"\1 (libros)", new)
    return new


def honest_pdf_wording(document):
    """Encabezados de descarga que ya no llevan a ningún PDF."""
    document = re.sub(r'<h[2-4][^>]*>\s*📄\s*Descargar PDF\s*</h[2-4]>\s*', "", document)
    document = re.sub(r'<p[^>]*>\s*consigue el libro en pdf gratis!?\s*</p>\s*', "", document, flags=re.I)
    document = re.sub(r"(<h[2-4][^>]*>)(?:<[^>]+>)*\s*Leer\s+«([^»]+)»\s+en\s+PDF\.?\s*((?:</[^>]+>)*</h[2-4]>)",
                      r"\1«\2»\3", document)
    return re.sub(r"(<h[2-4][^>]*>(?:(?!</h[2-4]>).)*?)\s*\(pdf\)", r"\1", document, flags=re.S | re.I)


def honest_pdf(document):
    if offers_text(document):
        return document
    match = re.search(r"<title>(.*?) · La Biblioteca Filosófica</title>", document)
    if match:
        old = match.group(1)
        new = honest_pdf_title(old)
        if new != old:
            document = document.replace(old, new)
    return honest_pdf_wording(document)


def descriptions():
    """Descripciones escritas a mano (descripciones.json) para páginas cuya descripción heredada
    prometía una descarga que la página no ofrece."""
    path = Path("descripciones.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def apply_description(document, text):
    value = text.replace("&", "&amp;").replace('"', "&quot;")
    for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        document = re.sub(rf'(<meta {attr} content=")[^"]*(")', lambda m: m.group(1) + value + m.group(2), document)
    return document


def seo_rewrites():
    """Páginas reescritas a mano en correcciones.json («seo» con «body»). migrate.py las aplica al regenerar desde
    WordPress; pulir.py también, para que valgan sin el XML."""
    path = Path("correcciones.json")
    seo = json.loads(path.read_text(encoding="utf-8")).get("seo", {}) if path.exists() else {}
    return {route: data for route, data in seo.items() if data.get("body")}


def apply_rewrite(document, data):
    """Sustituye título, descripción, h1 y cuerpo del artículo; conserva las etiquetas y «Sigue explorando»."""
    if "<!--seo-body-->" in document:
        return document
    start = document.find('<div class="entry" id="texto-obra">')
    end = document.find('<section class="related">', start)
    h1 = re.search(r"<h1>(.*?)</h1>", document)
    if start < 0 or end < 0 or not h1:
        return document
    terms = re.findall(r'<div class="terms">.*?</div>', document[start:end], flags=re.S)
    body = data.get("quick_answer", "") + data["body"]  # como en migrate.py: la respuesta breve va delante
    document = (document[:start] + '<div class="entry" id="texto-obra"><!--seo-body-->' + body + "</div>"
                + (terms[-1] if terms else "") + document[end:])
    if data.get("heading"):
        document = document.replace(h1.group(1), escape_html(data["heading"]))
    if data.get("title"):
        document = re.sub(r"<title>.*?</title>", f"<title>{escape_html(data['title'])}</title>", document, count=1)
    if data.get("description"):
        document = apply_description(document, data["description"])
    return document


def escape_html(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def tag_amazon(document):
    """Enlaces de producto de amazon.es heredados del WordPress sin etiqueta de afiliado: se la añade."""
    return re.sub(r'href="(https://www\.amazon\.es/dp/[0-9A-Z]{10})/?"', rf'href="\1?tag={AFFILIATE_TAG}"', document)


# Google, igual que en el WordPress: AdSense (anuncios automáticos; su script también muestra el
# mensaje de consentimiento configurado en AdSense > Privacidad y mensajes) y la etiqueta de Google
# (Site Kit). Modo de consentimiento: denegado por defecto en el EEE, Reino Unido y Suiza hasta que
# el lector responda al mensaje; fuera de esa zona Google no muestra mensaje.
ADSENSE_CLIENT = "ca-pub-6008420349068161"
GOOGLE_TAG = "GT-TQTF54L"

AD_TEMPLATE = (
    '<aside class="ad-slot ad-slot--{kind}" aria-label="Publicidad"><p class="ad-slot-label">Publicidad</p>'
    f'<ins class="adsbygoogle" style="{{style}}" data-ad-client="{ADSENSE_CLIENT}" data-ad-slot="{{slot}}" '
    '{attrs}></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></aside>'
)
AD_TOP = AD_TEMPLATE.format(kind="top", style="display:block", slot="4644817436",
                            attrs='data-ad-format="horizontal" data-full-width-responsive="true"')
AD_MIDDLE = AD_TEMPLATE.format(kind="article", style="display:block;text-align:center", slot="7374922556",
                               attrs='data-ad-layout="in-article" data-ad-format="fluid"')
AD_BOX = AD_TEMPLATE.format(kind="box", style="display:block", slot="6569903387",
                            attrs='data-ad-format="auto" data-full-width-responsive="true"')

NO_ADS_ROUTES = {
    "/", "/404/", "/biblioteca/", "/mi-biblioteca/", "/acerca-de-labibliotecafilosofica/",
    "/politica-de-privacidad/", "/aviso-legal/", "/leer/", "/resumenes/", "/frases/",
    "/colecciones/", "/articulos/", "/biografias/", "/estoicismo/", "/historia/",
    "/obras-completas/", "/libros-pdf-gratis/", "/descargar-online-pdf/", "/libros-gratis-en-online/",
}
NO_ADS_PREFIXES = ("/leer/", "/diseno-v0/", "/tag/", "/categoria/", "/libros-pdf-gratis/", "/rutas/", "/frases/")


def add_ad_slots(document, route):
    """Completa los bloques manuales de AdSense en artículos y fichas (máx. 3 bloques por página)."""
    if (route in NO_ADS_ROUTES or any(route.startswith(p) for p in NO_ADS_PREFIXES)
            or '<div class="entry"' not in document or "<article" not in document
            or re.search(r'<meta name="robots" content="[^"]*noindex', document)):
        return document
    entry_at = document.index('<div class="entry"')
    if 'class="ad-slot' not in document[:entry_at] and 'data-ad-slot=' not in document[:entry_at]:
        document = document[:entry_at] + AD_TOP + document[entry_at:]
    if 'data-ad-slot="7374922556"' not in document:
        entry_at = document.index('<div class="entry"')
        body_end = min([i for i in (document.find(m, entry_at) for m in END_MARKERS) if i > 0]
                       or [document.find("</article>", entry_at)])
        paragraphs = [m.end() for m in re.finditer(r"</p>", document[entry_at:body_end])]
        if len(paragraphs) >= 4:
            at = entry_at + paragraphs[2]
            document = document[:at] + AD_MIDDLE + document[at:]
    slots = len(re.findall(r'data-ad-slot="', document))
    if 'data-ad-slot="6569903387"' not in document and slots < 3:
        for marker in ('<div class="terms">', '<section class="related">', '</article></main>'):
            if marker in document:
                document = document.replace(marker, AD_BOX + marker, 1)
                break
    return document
CONSENT_REGIONS = ("AT BE BG HR CY CZ DK EE FI FR DE GR HU IS IE IT LV LI LT LU MT NL NO PL PT RO SK SI ES SE "
                   "GB CH").split()
GOOGLE_HEAD = (
    '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
    'gtag("consent","default",{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",'
    f'analytics_storage:"denied",region:{json.dumps(list(CONSENT_REGIONS))},wait_for_update:500}});'
    f'gtag("js",new Date());gtag("config","{GOOGLE_TAG}");</script>'
    f'<script async src="https://www.googletagmanager.com/gtag/js?id={GOOGLE_TAG}"></script>'
    f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" '
    'crossorigin="anonymous"></script>')


# Iconos del sitio, los mismos que usaba el WordPress (Google los muestra junto al nombre en los resultados).
ICON_DIR = "/wp-content/uploads/2020/08/cropped-cropped-logonew-2-"
ICONS_HEAD = (f'<link rel="icon" href="{ICON_DIR}32x32.jpg" sizes="32x32">'
              f'<link rel="icon" href="{ICON_DIR}192x192.jpg" sizes="192x192">'
              f'<link rel="apple-touch-icon" href="{ICON_DIR}180x180.jpg">')


def add_icons(document):
    if 'rel="icon"' in document or "</head>" not in document:
        return document
    return document.replace("</head>", ICONS_HEAD + "</head>", 1)


# Verificación de la propiedad en Google Search Console (la que ponía Site Kit en el WordPress).
SITE_VERIFICATION = '<meta name="google-site-verification" content="9Pr25-3zQJ3DDZqOf3zBHWL3_m26MDGwgUiUcFUhpbs">'


# Verificación del dominio en Pinterest (Ajustes → Cuentas reclamadas → Sitios web → etiqueta HTML).
PINTEREST_VERIFY = "2b21d43f1b66cd9c381c2a99b7771a21"


def add_pinterest_verification(document):
    if not PINTEREST_VERIFY or 'name="p:domain_verify"' in document or "</head>" not in document:
        return document
    return document.replace("</head>", f'<meta name="p:domain_verify" content="{PINTEREST_VERIFY}"></head>', 1)


def add_rich_pin_meta(document):
    """Rich Pins de Pinterest (tipo artículo): necesitan og:type «article» y el nombre del sitio."""
    if "<head>" not in document or 'property="og:title"' not in document:
        return document
    extra = ""
    if 'property="og:type"' not in document:
        extra += '<meta property="og:type" content="article">'
    if 'property="og:site_name"' not in document:
        extra += '<meta property="og:site_name" content="La Biblioteca Filosófica">'
    return document.replace("</head>", extra + "</head>", 1) if extra else document


def add_site_verification(document):
    if "google-site-verification" in document or "</head>" not in document:
        return document
    return document.replace("</head>", SITE_VERIFICATION + "</head>", 1)


EZOIC_HEAD = (
    '<script data-cfasync="false" src="https://cmp.gatekeeperconsent.com/min.js"></script>'
    '<script data-cfasync="false" src="https://the.gatekeeperconsent.com/cmp.min.js"></script>'
    '<script async src="//www.ezojs.com/ezoic/sa.min.js"></script>'
    '<script>window.ezstandalone=window.ezstandalone||{};ezstandalone.cmd=ezstandalone.cmd||[];</script>'
    '<script src="//ezoicanalytics.com/analytics.js"></script>'
)


def add_ezoic_tags(document):
    if "ezojs.com/ezoic/sa.min.js" in document or "<head>" not in document:
        return document
    return document.replace("<head>", "<head>" + EZOIC_HEAD, 1)


def add_google_tags(document):
    if "pagead/js/adsbygoogle.js" in document or "</head>" not in document:
        return document
    return document.replace("</head>", GOOGLE_HEAD + "</head>", 1)


def add_paper_box(document):
    """Recuadro «Léelo en papel» en las fichas de libro: portada, ventajas y botón grande a Amazon."""
    if "data-paper-box" in document or "data-affiliate" not in document or START not in document:
        return document
    link = re.search(r'<a class="button secondary" href="(https://www\.amazon\.es/[^"]*)"[^>]*data-query="([^"]*)"', document)
    title = re.search(r"<h1>(.*?)</h1>", document, re.S)
    cover = re.search(r'<figure class="featured"><img src="([^"]+)"', document)
    if not link or not title:
        return document
    name = re.sub(r"<[^>]+>", "", title.group(1)).strip()
    image = (f'<img src="{cover.group(1)}" alt="" width="120" height="180" loading="lazy">' if cover else "")
    box = (f'<aside class="paper-box" data-paper-box aria-label="Edición en papel">'
           f'<div class="paper-box-cover">{image}</div><div class="paper-box-body">'
           f'<p class="paper-box-kicker">Edición en papel</p>'
           f'<p class="paper-box-title">¿Prefieres leer «{name}» en papel?</p>'
           '<ul><li>Subraya y anota sin pantallas</li><li>Ediciones con introducción y notas</li><li>Un buen regalo para lectores</li></ul>'
           f'<a class="paper-box-cta" href="{link.group(1)}" rel="sponsored nofollow" data-affiliate data-query="{link.group(2)}">'
           'Ver ediciones y precios en Amazon <span aria-hidden="true">↗</span></a>'
           '<p class="paper-box-note">Enlace de afiliado: si compras, la biblioteca recibe una pequeña comisión sin coste extra para ti.</p>'
           '</div></aside>')
    if '<h2 id="personajes">' in document:
        return document.replace('<h2 id="personajes">', box + '<h2 id="personajes">', 1)
    start = document.index(START) + len(START)
    body_end = min([i for i in (document.find(m, start) for m in END_MARKERS) if i > 0] or [document.find("</article>", start)])
    paragraphs = [m.end() for m in re.finditer(r"</p>", document[start:body_end])]
    at = start + paragraphs[1] if len(paragraphs) >= 3 else body_end
    return document[:at] + box + document[at:]


def guide_links():
    """Rutas de ficha → guía de lectura (resumen) de las obras que la tienen."""
    links = {}
    for config in sorted(TEXTS.glob("*.json")):
        meta = json.loads(config.read_text(encoding="utf-8"))
        if meta.get("guide"):
            links[meta["book_route"]] = (f'/leer/{meta["slug"]}/resumen/', meta["title"])
    return links


def add_guide_link(document, route, links):
    if route not in links or "data-guide-link" in document:
        return document
    href, title = links[route]
    link = f'<a class="text-link" href="{href}" data-guide-link>Resumen y personajes →</a>'
    marker = '<a class="text-link" href="#texto-obra">Leer el análisis ↓</a>'
    return document.replace(marker, marker + link, 1) if marker in document else document


NAV = re.compile(r'(<nav class="main-nav" id="primary-navigation" aria-label="Navegación principal">).*?(<a class="mobile-library-link")', re.S)


def replace_nav(document, menu):
    """El menú vive en migrate.navigation(); aquí se aplica a todas las páginas ya generadas."""
    return NAV.sub(lambda m: m.group(1) + menu + m.group(2), document, count=1)


def reading_links():
    """Enlaces a lectura online, resúmenes y frases para fichas, páginas de autor y artículos."""
    pages = json.loads((TEXTS / "frases" / "paginas.json").read_text(encoding="utf-8")) if (TEXTS / "frases" / "paginas.json").exists() else []
    by_route = {}
    for config in sorted(TEXTS.glob("*.json")):
        meta = json.loads(config.read_text(encoding="utf-8"))
        quotes = next((f'/frases/{p["slug"]}/#{meta["slug"]}' for p in pages if p.get("author") == meta["author"]), None)
        entry = by_route.setdefault(meta.get("author_route"), [])
        entry.append(meta)
        if quotes:
            by_route.setdefault(("frases", meta["book_route"]), quotes)
    for page in pages:
        for route in page.get("link_from", []):
            by_route.setdefault(("article", route), []).append(page)
    return by_route, pages


def add_reading_links(document, route, links):
    by_route, pages = links
    if "data-reading-link" in document:
        return document
    quotes = by_route.get(("frases", route))
    marker = '<a class="text-link" href="#texto-obra">Leer el análisis ↓</a>'
    if quotes and marker in document:
        link = f'<a class="text-link" href="{quotes}" data-reading-link>Frases de la obra →</a>'
        guide = re.search(r'<a class="text-link" href="[^"]*" data-guide-link>[^<]*</a>', document)
        anchor = guide.group(0) if guide else marker
        return document.replace(anchor, anchor + link, 1)
    metas = by_route.get(route)
    if metas and '<ul class="subsections">' in document:
        author = metas[0]["author"]
        items = "".join(f'<li><a href="/leer/{m["slug"]}/" data-reading-link>Leer {m["title"]} online →</a></li>' for m in metas)
        items += "".join(f'<li><a href="/leer/{m["slug"]}/resumen/">Resumen de {m["title"]} →</a></li>' for m in metas if m.get("guide"))
        items += "".join(f'<li><a href="/frases/{p["slug"]}/">{p["title"]} →</a></li>' for p in pages if p.get("author") == author)
        return document.replace('<ul class="subsections">', '<ul class="subsections">' + items, 1)
    related = by_route.get(("article", route))
    if related and '<div class="entry" id="texto-obra">' in document:
        links_html = " · ".join(f'<a href="/frases/{p["slug"]}/">{p["title"]}</a>' for p in related)
        extra = "".join(f' · <a href="{href}">{label}</a>' for p in related for href, label in p.get("link_from_extra", []))
        note = f'<p class="guide-link" data-reading-link>Lee también: {links_html}{extra}.</p>'
        return document.replace('<div class="entry" id="texto-obra">', '<div class="entry" id="texto-obra">' + note, 1)
    return document


SPINE_COLORS = {"verde": "#143a2c", "burdeos": "#4a1820", "azul": "#16233b", "ocre": "#4f3615", "negro": "#161015"}


def book_catalog(pages):
    """catalogo-libros.json: todas las fichas de libro para la estantería de «Mi biblioteca».

    Ruta, título, autor y portada de cada ficha (datos estructurados Book y su imagen destacada); si la obra
    tiene lectura online, también la primera página, el número de capítulos y el color de su portada.
    """
    readings = {}
    for config in TEXTS.glob("*.json"):
        meta = json.loads(config.read_text(encoding="utf-8"))
        if meta.get("chapters") and meta.get("book_route"):
            readings[meta["book_route"]] = meta
    catalog = []
    for page, document in pages.items():
        route = route_of(page)
        if route.startswith("/leer/"):
            continue
        book = re.search(r'"@type": "Book", "name": "((?:[^"\\]|\\.)*)"(.*?)"author": \{"@type": "Person", "name": "((?:[^"\\]|\\.)*)"',
                         document)
        if not book:
            continue
        cover = re.search(r'<figure class="featured"><img src="([^"]+)"', document)
        item = {"route": route, "title": json.loads(f'"{book.group(1)}"'), "author": json.loads(f'"{book.group(3)}"'),
                "cover": cover.group(1) if cover else ""}
        meta = readings.get(route)
        if meta:
            item.update({"read": f'/leer/{meta["slug"]}/{meta["chapters"][0]["slug"]}/', "slug": meta["slug"],
                         "chapters": len(meta["chapters"]),
                         "color": SPINE_COLORS.get(meta.get("cover", {}).get("color", ""), "")})
        catalog.append(item)
    catalog.sort(key=lambda item: normalize_title(item["title"]))
    (OUTPUT / "catalogo-libros.json").write_text(json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + "\n",
                                                 encoding="utf-8")
    return len(catalog)


# --- SEO técnico ------------------------------------------------------------
BRAND = " · La Biblioteca Filosófica"
HOME_IMAGE = "/social-portada.jpg"
SITEMAP_DATES = Path("sitemap-fechas.json")
END_PUNCTUATION = re.compile(r"[.!?»…)\"”]$")
FIELD_LABEL = re.compile(r"(Género|Autor|Título|Ficha|Cita destacada)\b")


def short_title(document):
    """Google y Bing cortan hacia los 60 caracteres y ya añaden el nombre del sitio:
    en títulos largos sobra « · La Biblioteca Filosófica» (solo en <title>, no en og:title)."""
    match = re.search(r"<title>(.*?)</title>", document, re.S)
    if not match or not match[1].endswith(BRAND) or len(unescape(match[1])) <= 60:
        return document
    return document.replace(match[0], f"<title>{match[1][:-len(BRAND)]}</title>", 1)


def clip(text, limit=158):
    """Recorta en el último final de frase o, si no hay, en la última palabra, con «…»."""
    text = re.sub(r"[\U0001F300-\U0001FAFF☀-➿️]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    if end >= 90:
        return cut[:end + 1]
    return cut[:cut.rfind(" ")].rstrip(" ,;:—-(«\"") + "…"


def broken_description(text):
    """Descripción heredada de WordPress: cortada a media palabra o con etiquetas de la ficha."""
    text = text.strip()
    return not text or len(text) > 200 or not END_PUNCTUATION.search(text) or FIELD_LABEL.match(text) is not None


def description_source(document):
    abstract = re.search(r'"abstract": "((?:[^"\\]|\\.)*)"', document)
    if abstract:
        return json.loads(f'"{abstract[1]}"')
    marker = '<div class="entry"' if '<div class="entry"' in document else "<main"
    body = document.split(marker, 1)[-1]
    for paragraph in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S):
        value = unescape(re.sub(r"<[^>]+>", "", paragraph)).strip()
        if len(value) >= 80 and not FIELD_LABEL.match(value):
            return value
    return None


def repair_description(current, document):
    """Larga pero bien cerrada: se recorta. Cortada a media palabra: se cierra en la última palabra entera.
    Solo etiquetas de la ficha o casi vacía: se rehace con el resumen del libro o el primer párrafo."""
    if FIELD_LABEL.match(current) or len(current) < 80:
        return clip(description_source(document) or current)
    if END_PUNCTUATION.search(current):
        return clip(current)
    current = clip(current)
    if current.endswith("…"):
        return current
    return current.rsplit(" ", 1)[0].rstrip(" ,;:—-(«\"") + "…"


def fix_description(document, route, manual):
    if route in manual or re.search(r'<meta name="robots" content="[^"]*noindex', document):
        return document
    match = re.search(r'<meta name="description" content="([^"]*)">', document)
    if not match or not broken_description(unescape(match[1])):
        return document
    text = repair_description(unescape(match[1]).strip(), document)
    if not END_PUNCTUATION.search(text):
        text += "."
    return apply_description(document, text)


def cover_alts(document):
    """Portadas de las tarjetas con texto alternativo (búsqueda de imágenes de Bing y Google)."""
    def card(match):
        return match[0].replace('alt=""', f'alt="Portada de {match[2]}, de {match[1]}"', 1)

    def paper(match):
        return match[0].replace('alt=""', f'alt="Portada de {match[1]}"', 1)

    document = re.sub(r'<img src="[^"]+" alt=""[^>]*><span><span class="hub-kicker">([^<]+)</span><strong>([^<]+)</strong>', card, document)
    return re.sub(r'<div class="paper-box-cover"><img [^>]*alt=""[^>]*></div><div class="paper-box-body"><p class="paper-box-kicker">[^<]*</p>'
                  r'<p class="paper-box-title">¿Prefieres leer «([^»]+)»', paper, document)


def home_schema(document):
    """Portada: WebSite con buscador y Organization, og:type website y una imagen para compartir."""
    if "</head>" not in document or '"@type": "WebSite"' in document:
        return document
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": f"{BASE}/#website", "url": f"{BASE}/", "name": "La Biblioteca Filosófica", "inLanguage": "es",
         "publisher": {"@id": f"{BASE}/#organization"},
         "potentialAction": {"@type": "SearchAction", "target": f"{BASE}/biblioteca/?q={{search_term_string}}",
                             "query-input": "required name=search_term_string"}},
        {"@type": "Organization", "@id": f"{BASE}/#organization", "name": "La Biblioteca Filosófica", "url": f"{BASE}/",
         "logo": f"{BASE}/wp-content/uploads/2020/08/cropped-cropped-logonew-2-270x270.jpg",
         "sameAs": ["https://www.pinterest.com/LaBibliotecaFilosofica/", "https://www.facebook.com/LabibliotecafilosoficaX/"]}]}
    head = f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
    document = document.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">', 1)
    if 'property="og:image"' not in document:
        head += (f'<meta property="og:image" content="{BASE}{HOME_IMAGE}"><meta property="og:image:width" content="1200">'
                 f'<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
                 f'<meta name="twitter:image" content="{BASE}{HOME_IMAGE}">')
    return document.replace("</head>", head + "</head>", 1)


def default_image(document):
    """Imagen para compartir de la portada en las páginas que no tienen ninguna (índices, artículos sin foto)."""
    if 'property="og:image"' in document or "</head>" not in document:
        return document
    return document.replace("</head>", f'<meta property="og:image" content="{BASE}{HOME_IMAGE}"><meta property="og:image:width" content="1200">'
                            f'<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
                            f'<meta name="twitter:image" content="{BASE}{HOME_IMAGE}"></head>', 1)


def category_data():
    """Textos de las páginas de categoría y de autor (categorias.json, en la raíz): título, descripción, introducción
    y, con «author», la lista completa de fichas de ese autor que hay en la biblioteca."""
    path = Path("categorias.json")  # en la raíz: los .json de textos/ son libros
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def books_by_author(pages):
    books = {}
    for page, document in pages.items():
        route = route_of(page)
        if route.startswith("/leer/"):
            continue
        book = re.search(r'"@type": "Book", "name": "((?:[^"\\]|\\.)*)"(.*?)"author": \{"@type": "Person", "name": "((?:[^"\\]|\\.)*)"',
                         document)
        if book:
            books.setdefault(json.loads(f'"{book[3]}"'), []).append((normalize_title(json.loads(f'"{book[1]}"')), json.loads(f'"{book[1]}"'), route))
    return {author: sorted(items) for author, items in books.items()}


def category_extra(document, data, books):
    """Introducción y, en las páginas de autor, todas sus obras: las páginas de categoría heredadas solo tenían el título."""
    document = re.sub(r"<!--cat-(extra|intro)-->.*?<!--/cat-\1-->", "", document, flags=re.S)
    end = document.find("</section></main>")
    layout = document.find('<div class="category-layout">')
    if end < 0 or layout < 0:
        return document
    listed = set(re.findall(r'href="(/[^"]*)"', document))
    extra = ""
    missing = [(title, route) for _, title, route in books.get(data.get("author"), []) if route not in listed]
    if missing:
        cards = "".join(f'<li><a href="{route}">{escape_html(title)}</a></li>' for title, route in missing)
        extra += (f'<div class="category-listing"><h2>Más obras de {escape_html(data["author"])} en la biblioteca '
                  f'<span class="count">{len(missing)}</span></h2><ul class="cards">{cards}</ul></div>')
    document = document[:end] + "<!--cat-extra-->" + extra + "<!--/cat-extra-->" + document[end:]
    if data.get("intro"):
        intro = f'<!--cat-intro--><div class="category-intro">{data["intro"]}</div><!--/cat-intro-->'
        document = document[:layout] + intro + document[layout:]
    if data.get("author"):
        name = escape_html(data["author"])
        document = re.sub(r'(<div class="category-hero"><div><p class="eyebrow">[^<]*</p><h1>)[^<]*(</h1><p>)[^<]*(</p>)',
                          lambda m: f"{m[1]}{name}{m[2]}Obras, resúmenes y lecturas online de {name}.{m[3]}", document, count=1)
    if data.get("title"):
        document = re.sub(r"<title>.*?</title>", f"<title>{escape_html(data['title'])}</title>", document, count=1)
        document = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{escape_html(data["title"])}">', document, count=1)
    if data.get("description"):
        document = apply_description(document, data["description"])
    if len(books.get(data.get("author"), [])) >= 3:
        document = re.sub(r'<meta name="robots" content="noindex[^"]*">', '<meta name="robots" content="index,follow">', document)
    return document


AUTHOR_TEMPLATE = "/libros-pdf-gratis/autores/jane-austen/"
AUTHORS_INDEX = "/libros-pdf-gratis/autores/"


def book_covers(pages):
    covers = {}
    for page, document in pages.items():
        cover = re.search(r'<figure class="featured"><img src="([^"]+)"', document)
        if cover and '"@type": "Book"' in document:
            covers[route_of(page)] = cover[1]
    return covers


def create_author_pages(pages, originals, categories, books):
    """Páginas de autor nuevas (categorias.json con «create»), hechas con la de Jane Austen como plantilla."""
    template = next((d for p, d in pages.items() if route_of(p) == AUTHOR_TEMPLATE), None)
    if template is None:
        return
    covers = book_covers(pages)
    existing = {route_of(p) for p in pages}
    for route, data in categories.items():
        if not data.get("create") or route in existing:
            continue
        slug, name = route.rstrip("/").rsplit("/", 1)[1], escape_html(data["author"])
        cards = "".join(
            f'<li><a href="{r}"><div class="book-cover"><img src="{covers.get(r, "")}" alt="Portada de {escape_html(t)}" loading="lazy" decoding="async"></div>'
            f'<div class="book-info"><p class="eyebrow">Ficha de libro</p><h2>{escape_html(t)}</h2><span class="text-action">Abrir ficha →</span></div></a></li>'
            for _, t, r in books.get(data["author"], []))
        document = template.replace("jane-austen", slug).replace("Jane Austen", name)
        document = re.sub(r'<div class="category-listing">.*?</ul></div>',
                          lambda _: f'<div class="category-listing"><h2>Lecturas <span class="count">{len(books.get(data["author"], []))}</span></h2>'
                                    f'<ul class="book-grid">{cards}</ul></div>', document, count=1, flags=re.S)
        document = re.sub(r'<aside class="category-navigation">.*?</aside>', '<aside class="category-navigation"></aside>', document, count=1, flags=re.S)
        page = OUTPUT / route.strip("/") / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        pages[page], originals[page] = document, ""


def link_author(document, author_routes):
    """En la ficha, el nombre del autor enlaza a su página («Ficha de libro · René Descartes»)."""
    def link(match):
        route = author_routes.get(unescape(match[2]))
        return f'{match[1]}<a href="{route}">{match[2]}</a>{match[3]}' if route else match[0]
    return re.sub(r'(<p class="eyebrow">Ficha de libro · )([^<]+)(</p>)', link, document, count=1)


def authors_index(document, categories, books):
    """Índice de autores: nombres con tilde, número real de obras y las páginas de autor nuevas, por orden alfabético."""
    item = re.compile(r'<li><a href="(/libros-pdf-gratis/autores/[^/"]+/)">([^<]*)<span aria-label="\d+ publicaciones">\d+ →</span></a></li>')
    found = list(item.finditer(document))
    if not found:
        return document
    start, end = found[0].start(), found[-1].end()
    if len(item.sub("", document[start:end])) != 0:
        return document
    rows = {m[1]: [m[2], None] for m in found}
    for route, data in categories.items():
        if route.startswith(AUTHORS_INDEX) and data.get("author") and (route in rows or data.get("create")):
            rows[route] = [data["author"], len(books.get(data["author"], []))]
    for route, row in rows.items():
        if row[1] is None:
            count = re.search(rf'href="{re.escape(route)}">[^<]*<span aria-label="(\d+)', document)
            row[1] = int(count[1]) if count else 0
    ordered = sorted(rows.items(), key=lambda r: normalize_title(r[1][0]))
    html = "".join(f'<li><a href="{r}">{escape_html(n)}<span aria-label="{c} publicaciones">{c} →</span></a></li>' for r, (n, c) in ordered)
    return document[:start] + html + document[end:]


COMPETITORS = re.compile(r"elejandria\.com|infolibros\.org", re.I)


def drop_competitor_links(document):
    """Sin enlaces a webs de la competencia: el botón desaparece y un enlace en el texto queda como texto."""
    document = re.sub(r'<p class="rights-note">Acceso legal: consulta la edición o fuente enlazada\.[^<]*</p>(?=<a class="button" href="https?://(?:www\.)?(?:elejandria|infolibros))', "", document)
    document = re.sub(r'<a class="button[^"]*" href="https?://(?:www\.)?(?:elejandria\.com|infolibros\.org)[^"]*"[^>]*>.*?</a>', "", document)
    return re.sub(r'<a [^>]*href="https?://(?:www\.)?(?:elejandria\.com|infolibros\.org)[^"]*"[^>]*>(.*?)</a>', r"\1", document)


UNLINK_HOSTS = re.compile(r"^(?:www\.)?(?:elejandria\.com|infolibros\.org|pdfdrive\.to|dokumen\.pub|oiipdf\.com|anonfiles\.com|"
                          r"librosgratis\.com|somoslibros\.net|example\.com)$|^web\.https|%", re.I)
EXTERNAL_LINK = re.compile(r'<a\b([^>]*?)href="(https?://([^/"]+)[^"]*)"([^>]*)>(.*?)</a>', re.S)


def external_links(document):
    """Ningún enlace externo cede autoridad: todos llevan rel="nofollow" (los de afiliado ya son sponsored).
    Los de webs de descarga de dudosa legalidad, la competencia y los rotos se quedan como texto."""
    def fix(match):
        before, url, host, after, text = match.groups()
        host = host.lower()
        if "labibliotecafilosofica" in host:
            return match[0]
        if UNLINK_HOSTS.search(host):
            return text
        attrs = before + after
        rel = re.search(r'rel="([^"]*)"', attrs)
        if rel and re.search(r"nofollow|sponsored|ugc", rel[1]):
            return match[0]
        if rel:
            new = match[0].replace(rel[0], f'rel="{rel[1]} nofollow"', 1)
        else:
            new = match[0].replace("<a", '<a rel="nofollow"', 1)
        return new
    return EXTERNAL_LINK.sub(fix, document)


def redirected_routes():
    data = json.loads(Path("vercel.json").read_text(encoding="utf-8"))
    return {r["source"] for r in data.get("redirects", []) if ":" not in r["source"] and "(" not in r["source"]}


def rebuild_sitemap(pages):
    """sitemap.xml con las páginas que existen, se pueden indexar y son su propia canónica, con <lastmod>.
    La fecha cambia solo cuando cambia el texto de <main> (sitemap-fechas.json guarda la huella y la fecha)."""
    from datetime import date
    from hashlib import sha1
    today = date.today().isoformat()
    store = json.loads(SITEMAP_DATES.read_text(encoding="utf-8")) if SITEMAP_DATES.exists() else {}
    skip, entries, fresh = redirected_routes(), [], {}
    for page, document in pages.items():
        route = route_of(page)
        canonical = re.search(r'<link rel="canonical" href="([^"]+)"', document)
        if (route in skip or re.search(r'<meta name="robots" content="[^"]*noindex', document)
                or not canonical or canonical[1] != BASE + route):
            continue
        main = re.search(r"<main.*?</main>", document, re.S)
        content = re.sub(r"<script.*?</script>", "", main[0] if main else document, flags=re.S)
        content = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", content))
        digest = sha1(content.encode("utf-8")).hexdigest()[:16]
        old = store.get(route)
        fresh[route] = old if old and old[0] == digest else [digest, today]
        entries.append((route, fresh[route][1]))
    entries.sort(key=lambda e: (e[0] != "/", e[0]))
    body = "".join(f"<url><loc>{BASE}{route}</loc><lastmod>{day}</lastmod></url>\n" for route, day in entries)
    (OUTPUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n",
                                        encoding="utf-8")
    SITEMAP_DATES.write_text(json.dumps(fresh, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    return len(entries)


def main():
    swaps, spines = collection_covers()
    books = OUTPUT / "folio-books.json"
    if books.exists() and spines:
        catalog = json.loads(books.read_text(encoding="utf-8"))
        for item in catalog:
            if item.get("source") in swaps:
                item["cover"] = item["source"] = swaps[item["source"]][0]
            if item.get("source") in spines:
                item["spineColor"] = spines[item["source"]]
        books.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    changed = 0
    originals, pages = {}, {}
    readings, manual, rewrites = online_readings(), descriptions(), seo_rewrites()
    for page in sorted(OUTPUT.rglob("index.html")):
        original = page.read_text(encoding="utf-8")
        result = original
        if not route_of(page).startswith("/leer/"):
            result = honest_pdf(replace_downloads(replace_download_paragraphs(result, readings), readings))
        if route_of(page) in rewrites:
            result = apply_rewrite(result, rewrites[route_of(page)])
        if route_of(page) in manual:
            result = apply_description(result, manual[route_of(page)])
        result = strip_pdf_label(swap_covers(polish(result), swaps))
        for _ in range(3):  # Quitar un bloque puede dejar otro vacío: repetir hasta que no cambie.
            again = polish(result)
            if again == result:
                break
            result = again
        originals[page], pages[page] = original, result
    # «Sigue explorando»: obras del mismo autor o tema, no las tres primeras de la categoría.
    entries, frequency = related_index(pages)
    guides = guide_links()
    menu, reading = navigation(), reading_links()
    categories, authors = category_data(), books_by_author(pages)
    create_author_pages(pages, originals, categories, authors)
    author_routes = {data["author"]: route for route, data in categories.items() if route.startswith(AUTHORS_INDEX) and data.get("author")}
    for page, document in pages.items():
        route = route_of(page)
        if route in entries:
            document = render_related(document, suggestions(route, entries, frequency), entries)
        document = add_guide_link(add_paper_box(add_affiliate(seo_head(tag_amazon(document), route))), route, guides)
        # Mismo orden que en las páginas ya publicadas: Google, iconos y verificación de Search Console.
        document = add_ad_slots(add_pinterest_verification(add_rich_pin_meta(add_site_verification(add_icons(add_google_tags(add_ezoic_tags(document)))))), route)
        document = add_reading_links(replace_nav(document, menu), route, reading)
        if route in categories:
            document = category_extra(document, categories[route], authors)
        if route == AUTHORS_INDEX:
            document = authors_index(document, categories, authors)
        document = link_author(document, author_routes)
        document = external_links(drop_competitor_links(cover_alts(fix_description(short_title(document), route, manual))))
        pages[page] = default_image(home_schema(document) if route == "/" else document)
    for page, result in pages.items():
        if result != originals[page]:
            page.write_text(result, encoding="utf-8")
            changed += 1
    print(f"{changed} páginas pulidas · {book_catalog(pages)} libros en catalogo-libros.json · {rebuild_sitemap(pages)} URL en sitemap.xml")


def apply_ads_only():
    """Añade solo los bloques de AdSense que falten sin reescribir el resto del HTML."""
    changed = 0
    for page in sorted(OUTPUT.rglob("index.html")):
        original = page.read_text(encoding="utf-8")
        result = add_ad_slots(original, route_of(page))
        if result != original:
            page.write_text(result, encoding="utf-8")
            changed += 1
    print(f"{changed} páginas actualizadas con bloques de AdSense")


def apply_ezoic_only():
    """Añade solo los scripts de cabecera de Ezoic sin reescribir el resto del HTML."""
    changed = 0
    for page in sorted(OUTPUT.rglob("*.html")):
        original = page.read_text(encoding="utf-8")
        result = add_ezoic_tags(original)
        if result != original:
            page.write_text(result, encoding="utf-8")
            changed += 1
    print(f"{changed} páginas actualizadas con scripts de Ezoic")


if __name__ == "__main__":
    import sys
    if "--solo-anuncios" in sys.argv:
        apply_ads_only()
    elif "--solo-ezoic" in sys.argv:
        apply_ezoic_only()
    else:
        main()
