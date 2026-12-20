"""Títulos, descripciones y h1 reescritos a mano para páginas con muchas impresiones y pocos clics
(Search Console, sep-dic 2026). Sustituyen los textos heredados de WordPress, que eran genéricos
(«La Fascinante Biografía de…») o eran el primer párrafo cortado («Introducción ¿Quién fue…»).

Toca solo <title>, og/twitter:title, las tres descripciones, el h1 y el texto del título en las migas
y en el JSON-LD. No toca anuncios ni cuerpo. Idempotente. También vuelca los textos en correcciones.json
(«seo») para que migrate.py los respete si se regenera desde WordPress.

Uso: python titulos_seo.py
"""
import html
import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
PUBLIC = PROJECT / "public"
BRAND = "La Biblioteca Filosófica"

REWRITES = {
    "/biografia-de-william-shakespeare-vida-obra-y-legado/": {
        "title": "William Shakespeare: biografía, obras principales y frases",
        "heading": "Biografía de William Shakespeare: vida, obras y legado",
        "description": "Quién fue William Shakespeare (1564-1616): su vida entre Stratford y Londres, sus tragedias y "
                       "comedias, el teatro Globe, sus sonetos y las dudas sobre su autoría.",
    },
    "/cat-person-pdf-kristen-roupenian/": {
        "title": "Cat Person, de Kristen Roupenian: resumen en español y final",
        "description": "Resumen en español de Cat Person, el relato de Kristen Roupenian publicado en The New Yorker "
                       "en 2017: qué pasa entre Margot y Robert, cómo termina y por qué se hizo viral.",
    },
    "/libro-1984-resumen-por-capitulos-personajes-y-analisis/": {
        "title": "1984 de George Orwell: resumen por capítulos y personajes",
        "heading": "1984 de George Orwell: resumen por capítulos, personajes y análisis",
        "description": "Resumen de 1984 de George Orwell capítulo a capítulo: Winston, Julia, O'Brien y el Gran Hermano, "
                       "el diario secreto, la habitación 101 y el sentido del final.",
    },
    "/biografia-albert-camus/": {
        "title": "Albert Camus: biografía, obras y filosofía del absurdo",
        "heading": "Biografía de Albert Camus: vida, obras y filosofía del absurdo",
        "description": "Vida de Albert Camus (1913-1960): su infancia en Argelia, la Resistencia, la ruptura con Sartre, "
                       "la filosofía del absurdo, sus obras principales y el Nobel de 1957.",
    },
    "/los-filosofos-mas-importantes-de-la-historia/": {
        "title": "Los 10 filósofos más importantes de la historia y sus ideas",
        "heading": "Los 10 filósofos más importantes de la historia",
        "description": "De Tales de Mileto a Sartre: los 10 filósofos más importantes de la historia, con sus fechas, "
                       "sus ideas principales y lo que aportó cada uno al pensamiento occidental.",
    },
    "/biografia-de-platon-el-filosofo-de-las-ideas-eternas/": {
        "title": "Biografía de Platón: vida, obras y la Academia de Atenas",
        "heading": "Biografía de Platón: vida, obras y la Academia de Atenas",
        "description": "Vida de Platón, cuyo nombre real era Aristocles: su familia, su maestro Sócrates, los viajes a "
                       "Egipto y Sicilia, la fundación de la Academia y obras como La República o El banquete.",
    },
    "/historia-filosofia-platon-mundos-de-las-ideas/": {
        "title": "El mundo de las ideas de Platón: la teoría de las formas",
        "heading": "El mundo de las ideas de Platón: la teoría de las formas",
        "description": "Qué es el mundo de las ideas de Platón: la teoría de las formas, la relación entre el mundo "
                       "sensible y el inteligible, los grados de conocimiento y sus principales críticas.",
    },
    "/el-shinigami-ryuk-un-companero-siniestro/": {
        "title": "Ryuk, el shinigami de Death Note: quién es y qué papel tiene",
        "heading": "Ryuk, el shinigami de Death Note: quién es y qué papel tiene",
        "description": "Quién es Ryuk en Death Note: el origen de los shinigamis, su apariencia y personalidad, por qué "
                       "deja caer la libreta y su papel en el duelo entre Light y L.",
    },
    "/biografia-antoine-de-saint-exupery-el-principito/": {
        "title": "Antoine de Saint-Exupéry: biografía del autor de El principito",
        "heading": "Biografía de Antoine de Saint-Exupéry, el autor de El principito",
        "description": "Vida de Antoine de Saint-Exupéry (1900-1944): su infancia en Lyon, la aviación y la Aéropostale, "
                       "sus libros, la escritura de El principito y su desaparición en vuelo.",
    },
    "/husserl-la-fenomenologia-y-la-filosofia-de-la-conciencia/": {
        "title": "Husserl y la fenomenología: la filosofía de la conciencia",
        "heading": "Husserl y la fenomenología: la filosofía de la conciencia",
        "description": "Qué es la fenomenología de Husserl: la conciencia y la intencionalidad, la reducción "
                       "fenomenológica, su influencia en Heidegger y en la psicología, explicadas con claridad.",
    },
    "/libros-de-filosofia-sobre-etica-gratis-pdf/": {
        "title": "Libros de ética: 20 clásicos de filosofía moral recomendados",
        "description": "Los mejores libros de ética y filosofía moral, de la Ética a Nicómaco a Rawls: Kant, Spinoza, "
                       "Mill, Schopenhauer, Bauman o Levinas, con lo que plantea cada uno.",
    },
    "/libro-padre-rico-padre-pobre-resumen-por-capitulos-personajes-y-analisis/": {
        "title": "Padre rico, padre pobre: resumen por capítulos y personajes",
        "heading": "Padre rico, padre pobre: resumen por capítulos, personajes y análisis",
        "description": "Resumen de Padre rico, padre pobre, de Robert Kiyosaki, capítulo a capítulo: las lecciones del "
                       "padre rico, la diferencia entre activos y pasivos, los personajes y las críticas al libro.",
    },
    "/libros-filosofia-politica-gratis-pdf-biblioteca-virtual-filosofica/": {
        "title": "Libros de filosofía política: 20 clásicos imprescindibles",
        "description": "Los libros esenciales de filosofía política: la Política de Aristóteles, La República, El príncipe, "
                       "Leviatán, Rousseau, Marx, Foucault o Bakunin, con la idea central de cada uno.",
    },
    "/historia-filosofia-guillermo-de-ockham-la-navaja-de-ockham/": {
        "title": "La navaja de Ockham: qué es, origen y ejemplos",
        "heading": "Guillermo de Ockham y la navaja de Ockham: qué es y ejemplos",
        "description": "Qué es la navaja de Ockham: el principio de simplicidad de Guillermo de Ockham, su origen, "
                       "ejemplos en la ciencia y otras disciplinas, sus críticas y su influencia.",
    },
    "/libros-filosofia-logica-gratis-pdf/": {
        "title": "Libros de lógica: 20 clásicos, de Aristóteles a Gödel",
        "description": "Los mejores libros de lógica para estudiar filosofía: los tratados de Aristóteles, Boole, "
                       "Carnap, Kant, Hegel, Gödel y manuales para principiantes, con lo que aporta cada uno.",
    },
    "/historia-filosofia-socrates-el-metodo-socratico/": {
        "title": "El método socrático: qué es, etapas y ejemplos",
        "heading": "El método socrático: qué es, etapas y para qué sirve",
        "description": "Qué es el método socrático: su origen, sus etapas (la ironía y la mayéutica), el papel de las "
                       "preguntas, sus críticas y cómo se usa hoy en la educación.",
    },
    "/los-filosofos-presocraticos/": {
        "title": "Filósofos presocráticos: quiénes fueron, lista y su arjé",
        "heading": "Los filósofos presocráticos: quiénes fueron y su arjé",
        "description": "Lista de los filósofos presocráticos y su arjé: Tales, Anaximandro, Anaxímenes, Heráclito, "
                       "Pitágoras, Parménides, Empédocles, Anaxágoras y Demócrito, por escuelas.",
    },
}

# Preguntas que faltaban en la ficha de Cat Person: quien busca el relato quiere saber cómo acaba y dónde leerlo.
EXTRA_FAQ = {
    "/cat-person-pdf-kristen-roupenian/": [
        ("¿Cómo termina Cat Person?",
         "Margot deja a Robert con un mensaje de texto. Él responde con educación, pero semanas después la ve en un bar "
         "y le escribe una serie de mensajes cada vez más insistentes que terminan con un insulto: «Whore» («puta»). "
         "Ese final muestra al Robert real, distinto del que Margot se había imaginado."),
        ("¿Dónde leer Cat Person en inglés?",
         'El relato original se publicó en <a href="https://www.newyorker.com/magazine/2017/12/11/cat-person" '
         'rel="noopener">la web de The New Yorker</a> en diciembre de 2017 y después se incluyó en el libro de '
         "cuentos <em>You Know You Want This</em> (2019)."),
    ],
}


def attr(text):
    return text.replace("&", "&amp;").replace('"', "&quot;")


def set_meta(doc, selector, value):
    return re.sub(rf'(<meta {selector} content=")[^"]*(")', lambda m: m.group(1) + attr(value) + m.group(2), doc)


def apply(doc, data):
    title, description = data["title"], data["description"]
    doc = re.sub(r"<title>.*?</title>", lambda m: f"<title>{html.escape(title, quote=False)}</title>", doc, count=1)
    for sel in ('property="og:title"', 'name="twitter:title"'):
        doc = set_meta(doc, sel, f"{title} · {BRAND}")
    for sel in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        doc = set_meta(doc, sel, description)
    old_desc = re.search(r'"description": ?"([^"]*)"', doc)
    if old_desc and "Organization" not in doc[old_desc.start() - 200:old_desc.start()]:
        doc = doc[:old_desc.start(1)] + json.dumps(description, ensure_ascii=False)[1:-1] + doc[old_desc.end(1):]
    heading = data.get("heading")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", doc, re.S)
    if heading and h1 and h1.group(1) != html.escape(heading, quote=False):
        old = h1.group(1)
        new = html.escape(heading, quote=False)
        head, body = doc.split("</head>", 1)
        body = body.replace(f">{old}<", f">{new}<")  # h1, miga y cabecera; no el texto corrido
        old_plain = html.unescape(old)
        for raw in {json.dumps(old_plain, ensure_ascii=False)[1:-1], old_plain, old}:
            head = head.replace(f'"{raw}"', f'"{json.dumps(heading, ensure_ascii=False)[1:-1]}"')
        doc = head + "</head>" + body
    return doc


def add_faq(doc, items):
    for question, answer in items:
        if f"<h3>{html.escape(question, quote=False)}</h3>" in doc:
            continue
        block = f"<h3>{html.escape(question, quote=False)}</h3><p>{answer}</p>"
        start = doc.index('<h2 id="preguntas"')
        end = doc.index('<p class="guide-link">', start)
        doc = doc[:end] + block + doc[end:]
        plain = re.sub(r"<[^>]+>", "", answer)
        entry = json.dumps({"@type": "Question", "name": question,
                            "acceptedAnswer": {"@type": "Answer", "text": plain}}, ensure_ascii=False)
        doc = re.sub(r'("@type": ?"FAQPage", ?"mainEntity": ?\[.*?)(\]\})', lambda m: m.group(1) + ", " + entry + m.group(2),
                     doc, count=1, flags=re.S)
    return doc


def save_corrections():
    path = PROJECT / "correcciones.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    seo = data.setdefault("seo", {})
    for route, item in REWRITES.items():
        entry = seo.setdefault(route, {})
        entry["title"] = f"{item['title']} · {BRAND}"
        entry["description"] = item["description"]
        if item.get("heading"):
            entry["heading"] = item["heading"]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    changed = 0
    for route, item in REWRITES.items():
        path = PUBLIC / route.strip("/") / "index.html"
        with path.open(encoding="utf-8", newline="") as fh:
            doc = fh.read()
        new = add_faq(apply(doc, item), EXTRA_FAQ.get(route, []))
        if new != doc:
            path.write_text(new, encoding="utf-8", newline="")
            changed += 1
    save_corrections()
    print(f"{changed} páginas actualizadas de {len(REWRITES)}")


if __name__ == "__main__":
    main()
