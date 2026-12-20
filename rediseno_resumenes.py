"""Reordena y rediseña el cuerpo de los resúmenes ampliados (/leer/<slug>/resumen/).

python rediseno_resumenes.py [slugs]        (aplica; sin slugs, todos los que tienen guía)
python rediseno_resumenes.py --informe      (solo cuenta; no escribe)

Lo que cambia: el contenido de <div class="entry"> se rehace desde textos/<slug>.json (guía, ficha y capítulos)
con este orden: resumen rápido, índice, de qué trata, personajes, ideas, resumen por capítulos, citas,
análisis, cómo leer, preguntas frecuentes y acciones. Se quitan las secciones duplicadas y las vacías.

Lo que no cambia: la cabecera de la ficha (portada, datos, botones), los anuncios, el recuadro de edición
en papel, «Sigue explorando» y el pie. El script solo toca lo que está entre <div class="entry"> y
<aside class="paper-box">, así que se puede volver a ejecutar.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
TEXTS = ROOT / "textos"
CSS = '<link rel="stylesheet" href="/resumen-ampliado.css">'
ANALYSIS_PREFIXES = ("Claves de lectura", "Para leerla hoy", "Contexto de")

STEPS = [
    ("Contextualiza el propósito de la obra:", "antes de entrar en los detalles de cada parte, ten presente el problema central que mueve al autor y el momento histórico en que se escribió."),
    ("Sigue la progresión de la obra:", "usa el índice de arriba para saltar entre partes, o activa el modo libro dentro del lector para guardar tu marcapáginas."),
    ("Contrasta las citas originales:", "anota los fragmentos clave y compáralos con las ideas de esta guía para preparar comentarios, exámenes o trabajos."),
]


def esc(text):
    return html.escape(text, quote=False)


def between(doc, start, end):
    i = doc.index(start)
    return doc[i:doc.index(end, i)]


def first(pattern, text):
    m = re.search(pattern, text, re.S)
    return m.group(0) if m else ""


def intro_paragraphs(intro, short):
    paras = re.findall(r"<p>(.*?)</p>", intro, re.S)
    return [p for p in paras if p.strip() and p.strip() != short.strip()]


def body(meta, original):
    g = meta["guide"]
    title, slug = meta["title"], meta["slug"]
    chapters = meta["chapters"]
    gc = g.get("chapters", {})
    ficha = meta.get("ficha") or {}
    unit = re.split(r"[:\s(]", ficha.get("unidad") or "partes")[0] or "partes"
    titles = {c["slug"]: c["title"] for c in chapters}

    quick_links = first(r'<div class="quick-links">.*?</div>', original)
    article_ad = first(r'<aside class="ad-slot ad-slot--article".*?</aside>', original)
    box_ad = first(r'<aside class="ad-slot ad-slot--box".*?</aside>', original)
    actions = first(r'<p class="actions">.*?</p>', original)

    parts = []
    # Resumen rápido
    parts.append(f'<aside class="quick-answer"><p class="eyebrow">Resumen rápido</p><p>{esc(g["short"])}</p>{quick_links}</aside>')

    # Índice
    toc = [("de-que-trata", "De qué trata"), ("personajes", "Personajes"), ("ideas", "Ideas principales"),
           ]
    toc += [("citas", "Citas destacadas")]
    analysis = [i for i in g.get("ideas", []) if i["title"].startswith(ANALYSIS_PREFIXES)]
    if analysis:
        toc += [("analisis", "Análisis y contexto")]
    toc += [("estudio", "Cómo leer la obra"), ("resumen", f"Resumen por {unit}"), ("preguntas", "Preguntas frecuentes")]
    parts.append('<details class="toc" open><summary>Índice de esta guía</summary><ol>'
                 + "".join(f'<li><a href="#{a}">{esc(b)}</a></li>' for a, b in toc) + "</ol></details>")

    # De qué trata
    paras = intro_paragraphs(g.get("intro", ""), g["short"])
    parts.append(f'<section class="gr-section" id="de-que-trata"><h2>De qué trata {esc(title)}</h2>'
                 + "".join(f"<p>{p}</p>" for p in paras) + "</section>")

    # Personajes
    people = [{"name": n, "text": t} for n, t in ficha.get("personajes", []) if n and t] or g.get("characters", [])
    if people:
        parts.append('<section class="gr-section" id="personajes"><h2>Personajes</h2><dl class="guide-characters gr-people">'
                     + "".join(f'<div class="gr-person"><dt>{esc(p["name"])}</dt><dd>{esc(p["text"])}</dd></div>' for p in people)
                     + "</dl></section>")

    # Ideas principales
    ideas = ficha.get("ideas") or [i["text"] for i in g.get("ideas", []) if not i["title"].startswith(ANALYSIS_PREFIXES)
                                                                         and i["title"] != "Ideas principales"]
    if ideas:
        parts.append('<section class="gr-section" id="ideas"><h2>Ideas principales</h2><ol class="gr-ideas">'
                     + "".join(f"<li>{esc(t)}</li>" for t in ideas) + "</ol></section>")

    # Resumen por capítulos
    items = []
    for i, c in enumerate(chapters, 1):
        summary = gc.get(c["slug"]) or c.get("summary", "")
        items.append(f'<li class="gr-chapter"><span class="gr-num">{i}</span><div><h3>{esc(c["title"])}</h3>'
                     f'<p>{esc(summary)}</p><a class="gr-read" href="/leer/{slug}/{c["slug"]}/">Leer completo ↗</a></div></li>')
    summary_parts = []  # se colocan justo antes de las preguntas
    summary_parts.append(f'<section class="gr-section" id="resumen"><h2>Resumen por {esc(unit)}</h2>'
                 f'<ol class="gr-chapters">' + "".join(items) + "</ol></section>")
    if article_ad:
        summary_parts.append(article_ad)

    # Citas
    quotes = g.get("quotes", [])
    if quotes:
        cards = "".join(
            f'<figure class="quote-card"><blockquote>«{esc(q["text"])}»</blockquote>'
            f'<figcaption class="quote-card-meta"><span>{esc(q.get("by", meta["author"]))} · <strong>{esc(titles.get(q["chapter"], ""))}</strong></span>'
            f'<a href="/leer/{slug}/{q["chapter"]}/">Leer en {esc(titles.get(q["chapter"], ""))} ↗</a></figcaption></figure>'
            for q in quotes)
        parts.append(f'<section class="gr-section" id="citas"><h2>Citas destacadas</h2><div class="quote-cards">{cards}</div></section>')

    # Análisis
    if analysis:
        parts.append('<section class="gr-section" id="analisis"><h2>Análisis y contexto</h2>'
                     + "".join(f'<div class="gr-analysis"><h3>{esc(i["title"])}</h3><p>{esc(i["text"])}</p></div>' for i in analysis)
                     + "</section>")

    # Cómo leer
    parts.append(f'<section class="gr-section" id="estudio"><h2>Cómo leer {esc(title)}</h2><ol class="gr-steps">'
                 + "".join(f"<li><strong>{esc(a)}</strong> {esc(b)}</li>" for a, b in STEPS) + "</ol></section>")

    # Preguntas
    parts.extend(summary_parts)
    faq = g.get("faq", [])
    if faq:
        parts.append('<section class="gr-section" id="preguntas"><h2>Preguntas frecuentes</h2><div class="gr-faq">'
                     + "".join(f'<div class="gr-qa"><h3>{esc(q["q"])}</h3><p>{esc(q["a"])}</p></div>' for q in faq)
                     + "</div></section>")
    if actions:
        parts.append(actions)
    if box_ad:
        parts.append(box_ad)
    return '<div class="entry" id="texto-obra">' + "".join(parts) + "</div>"


def drop_stray_divs(doc):
    """Quita los </div> que no cierran nada dentro de <main> (las páginas antiguas traían uno de más)."""
    a, b = doc.index("<main"), doc.index("</main>")
    main = doc[a:b]
    depth, drop = 0, []
    for m in re.finditer(r"<(/?)div\b[^>]*>", main):
        if not m.group(1):
            depth += 1
        elif depth:
            depth -= 1
        else:
            drop.append((m.start(), m.end()))
    for start, end in reversed(drop):
        main = main[:start] + main[end:]
    return doc[:a] + main + doc[b:]


def process(slug, apply):
    meta = json.loads((TEXTS / f"{slug}.json").read_text(encoding="utf-8"))
    if not meta.get("guide"):
        return None
    page = PUBLIC / "leer" / slug / "resumen" / "index.html"
    if not page.exists():
        return None
    doc = page.read_text(encoding="utf-8")
    start = doc.index('<div class="entry"')
    ends = [i for i in (doc.find(m, start) for m in ('<aside class="paper-box"', '<section class="related"',
                                                     '<p class="reading-credit">', '</article>')) if i > 0]
    end = min(ends)
    original = doc[start:end]
    new = doc[:start] + body(meta, original) + doc[end:]
    new = drop_stray_divs(new)
    if CSS not in new:
        new = new.replace("</head>", CSS + "\n</head>", 1)
    if apply and new != doc:
        page.write_text(new, encoding="utf-8", newline="")
    return new != doc


def main():
    args = sys.argv[1:]
    apply = "--informe" not in args
    slugs = [a for a in args if not a.startswith("--")]
    if not slugs:
        slugs = sorted(p.stem for p in TEXTS.glob("*.json")
                       if json.loads(p.read_text(encoding="utf-8")).get("guide"))
    changed = 0
    for slug in slugs:
        result = process(slug, apply)
        if result:
            changed += 1
    print(f"{changed} resúmenes {'reescritos' if apply else 'pendientes (informe)'} de {len(slugs)}")


if __name__ == "__main__":
    main()
