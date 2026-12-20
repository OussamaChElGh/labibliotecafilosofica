"""Amplía las fichas heredadas de WordPress ya publicadas, sin regenerarlas.

python ampliar_fichas.py            (aplica)
python ampliar_fichas.py --informe  (solo cuenta palabras y enlaces, no escribe)

fichas_antiguas.py ya no puede volver a ejecutarse sobre public/: las fichas publicadas tienen
bloques de AdSense y retoques que ese script no conoce y que borraría. Este script trabaja
sobre el HTML publicado y solo toca lo que está entre sus propias marcas, así que es idempotente:

- «Contexto» (si la ficha no lo tiene) y «Claves de lectura», con los textos de
  textos/fichas/antiguas/ampliado/*.py, antes de «Datos del libro».
- Preguntas frecuentes añadidas al final de las existentes y al FAQPage.
- «Sigue leyendo»: más obras del autor, lecturas online del mismo género y artículos o rutas
  relacionados, a partir de catalogo-datos.json.
- El índice de la ficha (toc-inline) y el <lastmod> del sitemap de las páginas que cambian.
- Repara las fichas que una versión anterior de fichas_antiguas.py dejó cortadas tras el bloque
  ficha-v2 (sin pie ni cierre del HTML).
"""
import datetime
import hashlib
import html
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
DATA = ROOT / "textos" / "fichas" / "antiguas"
EXTRA = DATA / "ampliado"
TODAY = datetime.date.today().isoformat()
BASE = "https://labibliotecafilosofica.com"


def esc(text):
    return html.escape(text, quote=True)


def fold(text):
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def load(folder, name):
    out = {}
    for path in sorted(folder.glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"{folder.name}_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        out.update(getattr(module, name))
    return out


def block(tag, content):
    return f"<!--{tag}-->{content}<!--/{tag}-->" if content else ""


def strip_blocks(doc):
    return re.sub(r"<!--(amp-[a-z]+)-->.*?<!--/\1-->", "", doc, flags=re.S)


def pick(items, key, n):
    """Orden estable pero distinto para cada ficha, para no enlazar siempre las mismas obras."""
    return sorted(items, key=lambda i: hashlib.md5((key + i["route"]).encode()).hexdigest())[:n]


def related(route, book, catalog, present):
    me = next((i for i in catalog if i["route"] == route), None)
    if not me:
        return ""
    books = [i for i in catalog if i["type"] == "libro" and i["route"] != route and i["route"] not in present]
    same = [i for i in books if i.get("authorSlug") == me.get("authorSlug")]
    same.sort(key=lambda i: (not i.get("online"), i["title"]))
    genres = set(me.get("genres", []))
    online = [i for i in books if i.get("online") and i.get("authorSlug") != me.get("authorSlug")
              and genres & set(i.get("genres", []))]
    best = max((len(genres & set(i["genres"])) for i in online), default=0)
    online = pick([i for i in online if len(genres & set(i["genres"])) == best] or online, route, 4)
    surname = fold(book["autor"].split()[-1])
    words = {fold(w) for w in re.findall(r"\w{5,}", book["titulo"])}
    reading = []
    for i in catalog:
        if i["type"] not in ("articulo", "historia", "ruta") or i["route"] in ("/", route) or i["route"] in present:
            continue
        title = set(re.findall(r"\w+", fold(i["title"])))
        score = 3 * (surname in title) + len(words & title)
        if score:
            reading.append((score, i))
    reading = [i for _, i in sorted(reading, key=lambda x: (-x[0], x[1]["title"]))[:3]]

    def cards(items, label=lambda i: f'{i["title"]}, de {i["author"]}'):
        return '<ul class="cards">' + "".join(
            f'<li><a href="{i["route"]}">{esc(label(i))}{" · leer online" if i["type"] == "libro" and i.get("online") else ""}</a></li>'
            for i in items) + "</ul>"
    parts = []
    if same:
        parts.append(f'<h3>Más obras de {esc(book["autor"])}</h3>' + cards(same[:6]))
    if online:
        parts.append("<h3>Para leer online gratis</h3>" + cards(online))
    if reading:
        parts.append("<h3>Artículos y rutas relacionados</h3>" + cards(reading, lambda i: i["title"]))
    if not parts:
        return ""
    return '<h2 id="sigue-leyendo">Sigue leyendo</h2>' + "".join(parts)


def add_toc(doc, anchor, label, before):
    if f'href="#{anchor}"' in doc.split('<nav class="toc-inline"', 1)[-1].split("</nav>", 1)[0]:
        return doc
    return re.sub(rf'(<nav class="toc-inline"[^>]*>.*?)( · <a href="#{before}">)',
                  rf'\1 · <a href="#{anchor}">{label}</a>\2', doc, count=1, flags=re.S)


def update_faq_schema(doc, extra):
    def fix(match):
        data = json.loads(match.group(1))
        nodes = data.get("@graph", [data])
        for node in nodes:
            if node.get("@type") == "FAQPage":
                names = {q["name"] for q in node["mainEntity"]}
                node["mainEntity"] += [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                                       for q, a in extra if q not in names]
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"
    return re.sub(r'<script type="application/ld\+json">(.*?FAQPage.*?)</script>', fix, doc, count=1, flags=re.S)


def words(doc):
    main = re.search(r"<main.*?(?:</main>|</body>)", doc, re.S)
    text = re.sub(r"<script.*?</script>|<[^>]+>", " ", main.group(0) if main else "", flags=re.S)
    return len(html.unescape(text).split())


def upgrade(route, book, extra, doc, catalog):
    doc = strip_blocks(doc)
    title = book["titulo"]
    v2 = doc[doc.index("<!--ficha-v2--><nav"):]
    v2 = v2[:v2.index("<!--/ficha-v2-->")]
    present = set(re.findall(r'href="(/[^"#]*)"', v2))
    insert = ""
    if extra.get("contexto") and 'id="contexto"' not in doc:
        insert += f'<h2 id="contexto">Contexto de {esc(title)}</h2>' + "".join(f"<p>{esc(p)}</p>" for p in extra["contexto"])
        doc = add_toc(doc, "contexto", "Contexto", "datos")
    if extra.get("claves"):
        insert += f'<h2 id="claves">Claves de lectura de {esc(title)}</h2>' + "".join(f"<p>{esc(p)}</p>" for p in extra["claves"])
        doc = add_toc(doc, "claves", "Claves de lectura", "datos")
    if insert:
        doc = doc.replace('<h2 id="datos">', block("amp-claves", insert) + '<h2 id="datos">', 1)

    faq = [(q, a) for q, a in extra.get("faq", []) if f"<h3>{esc(q)}</h3>" not in doc]
    if faq:
        start = doc.index('<h2 id="preguntas">')
        ends = [p for p in (doc.find('<h2 id="relacionados">', start), doc.find('<p class="guide-link">', start)) if p > 0]
        end = min(ends)
        doc = doc[:end] + block("amp-faq", "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faq)) + doc[end:]
        doc = update_faq_schema(doc, faq)

    links = related(route, book, catalog, present | {route})
    if links:
        pos = doc.index('<p class="guide-link">', doc.index("<!--ficha-v2--><nav"))
        doc = doc[:pos] + block("amp-sigue", links) + doc[pos:]
    return doc


FOOTER_FROM = PUBLIC / "la-gaya-ciencia-pdf-friedrich-nietzsche" / "index.html"
BOTTOM_AD = ('<aside class="ad-slot ad-slot--box" aria-label="Publicidad"><p class="ad-slot-label">Publicidad</p>'
             '<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-6008420349068161" data-ad-slot="6569903387" '
             'data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({});'
             '</script></aside>')


def repair(doc, book):
    """Cierra las fichas que una versión anterior de fichas_antiguas.py dejó cortadas tras el bloque
    ficha-v2 (sin pie, sin cierre de </article></main></body></html>)."""
    if doc.rstrip().endswith("</html>") or not doc.rstrip().endswith("<!--/ficha-v2-->>"):
        return doc
    source = FOOTER_FROM.read_text(encoding="utf-8")
    footer = source[source.index('<footer class="editorial-footer">'):].rstrip()
    terms = ""
    if book.get("ruta_autor"):
        terms = (f'<div class="terms"><a href="{book["ruta_autor"]}">{esc(book["autor"])}</a>'
                 '<a href="/libros-pdf-gratis/">Libros PDF Gratis</a></div>')
    return (doc.rstrip()[:-1] + "</div>" + terms +
            '<a class="button secondary" href="#lectura">Volver arriba ↑</a></article></main>\n' + footer + "\n")


def touch_sitemaps(routes):
    for path in PUBLIC.glob("sitemap*.xml"):
        text = path.read_text(encoding="utf-8")
        new = text
        for route in routes:
            new = re.sub(rf"(<loc>{re.escape(BASE + route)}</loc>\s*<lastmod>)[^<]*(</lastmod>)", rf"\g<1>{TODAY}\2", new)
        if new != text:
            path.write_text(new, encoding="utf-8")


def main():
    report = "--informe" in sys.argv
    books = load(DATA, "BOOKS")
    extras = load(EXTRA, "AMPLIA") if EXTRA.exists() else {}
    catalog = json.loads((ROOT / "catalogo-datos.json").read_text(encoding="utf-8"))
    online = {m["book_route"] for m in (json.loads(f.read_text(encoding="utf-8")) for f in (ROOT / "textos").glob("*.json"))
              if m.get("ficha")}
    changed = []
    for route, book in books.items():
        if route in online:
            continue
        target = PUBLIC / route.strip("/") / "index.html"
        doc = target.read_text(encoding="utf-8")
        if "<!--ficha-v2--><nav" not in doc:
            print("sin bloque ficha-v2:", route)
            continue
        new = upgrade(route, book, extras.get(route, {}), repair(doc, book), catalog)
        if report:
            print(f"{words(doc):5} -> {words(new):5}  {route}")
        elif new != doc:
            target.write_text(new, encoding="utf-8")
            changed.append(route)
    missing = [r for r in books if r not in online and r not in extras]
    if missing:
        print(f"{len(missing)} fichas sin textos de ampliación:", *missing[:5], "…" if len(missing) > 5 else "")
    if not report:
        touch_sitemaps(changed)
        print(f"{len(changed)} fichas ampliadas")


if __name__ == "__main__":
    main()
