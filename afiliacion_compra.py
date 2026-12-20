"""Enlaces de afiliado de Amazon en las páginas donde el lector sí compra (diciembre de 2026).

Los clics de afiliado salían de fichas de obras de dominio público, que el lector lee gratis aquí mismo: no
generaban comisiones. Este script los pone donde hay intención de compra y afina las búsquedas genéricas:

- /aprender-japones-guia/ (más de 1.000 impresiones al mes): recuadro «Manuales en papel» con los cuatro
  libros que usan academias y autodidactas, al final de la sección de recursos; la búsqueda genérica
  «Aprender japones desde cero libro» del recuadro final pasa a Genki I.
- /libros-pdf-gratis-aprender-japones/: «Genki» y «Minna no Nihongo» buscaban demasiado amplio.
- /rutas/lecturas-ebau-selectividad/: cada lectura obligatoria enlaza a su edición escolar en papel
  (Cátedra, Austral o Gredos/Alianza, las que piden los institutos), con el aviso de afiliado.

Idempotente (marcas <!--compra-…-->). biblioteca.js cambia amazon.es por amazon.com en América.
Uso: python afiliacion_compra.py
"""
from pathlib import Path
from urllib.parse import quote_plus

PUBLIC = Path(__file__).resolve().parent / "public"
TAG = "labibliote044-21"


def link(query, text, cls=""):
    q = quote_plus(query)
    klass = f' class="{cls}"' if cls else ""
    return (f'<a{klass} href="https://www.amazon.es/s?k={q}&amp;i=stripbooks&amp;tag={TAG}" '
            f'rel="sponsored nofollow" data-affiliate data-query="{q}">{text}</a>')


NOTE = ('<p class="buy-guide-note">Enlaces de afiliado: si compras, la biblioteca recibe una pequeña comisión '
        'sin coste extra para ti.</p>')

JAPONES_LIBROS = [
    ("Genki I (3.ª edición)", "Genki I third edition textbook",
     "El manual más usado para empezar desde cero: gramática clara, diálogos y audio. Conviene con su cuaderno (Workbook)."),
    ("Minna no Nihongo Principiantes I", "Minna no Nihongo principiante 1 español",
     "El de muchas academias y de la Fundación Japón; tiene volumen de traducción y notas gramaticales en español."),
    ("Kanji para recordar I (Heisig)", "Kanji para recordar Heisig Herder",
     "Método en español para memorizar el significado y la escritura de los 2.200 kanji de uso común."),
    ("Cuaderno de caligrafía japonesa", "cuaderno genkouyoushi japones",
     "Papel con cuadrícula (genkō yōshi) para practicar hiragana, katakana y kanji a mano."),
]

JAPONES_BOX = (
    '<!--compra-japones--><aside class="buy-guide" aria-label="Manuales de japonés en papel">'
    '<p class="buy-guide-kicker">Para estudiar en papel</p>'
    '<h3>Los manuales que usan las academias</h3>'
    '<p>Los recursos gratuitos bastan para empezar; si prefieres un curso completo con ejercicios, estos son los '
    'libros de referencia, de más a menos usados:</p><ul>'
    + "".join(f'<li><strong>{name}</strong>. {why} {link(query, "Ver precio ↗")}</li>'
              for name, query, why in JAPONES_LIBROS)
    + "</ul>" + NOTE + "</aside><!--/compra-japones-->"
)

# Edición escolar de cada lectura de la EBAU: la editorial que suelen pedir los institutos.
EBAU = {
    "La República": "La República Platón Alianza",
    "Apología de Sócrates": "Apología de Sócrates Platón Gredos",
    "Fedón": "Fedón Platón Gredos",
    "Ética a Nicómaco": "Ética a Nicómaco Aristóteles Gredos",
    "Fundamentación de la metafísica de las costumbres": "Fundamentación de la metafísica de las costumbres Kant Alianza",
    "Así habló Zaratustra": "Así habló Zaratustra Nietzsche Alianza",
    "El contrato social": "El contrato social Rousseau Alianza",
    "La Celestina": "La Celestina Fernando de Rojas Cátedra",
    "Lazarillo de Tormes": "Lazarillo de Tormes Cátedra",
    "La vida es sueño": "La vida es sueño Calderón Cátedra",
    "Fuenteovejuna": "Fuenteovejuna Lope de Vega Cátedra",
    "El burlador de Sevilla": "El burlador de Sevilla Tirso de Molina Cátedra",
    "La Regenta": "La Regenta Clarín Cátedra",
    "Niebla": "Niebla Unamuno Cátedra",
    "San Manuel Bueno, mártir": "San Manuel Bueno mártir Unamuno Cátedra",
    "Luces de bohemia": "Luces de bohemia Valle-Inclán Austral",
    "La casa de Bernarda Alba": "La casa de Bernarda Alba Lorca Cátedra",
    "Bodas de sangre": "Bodas de sangre Lorca Cátedra",
}

CSS = ("\n/* Recuadro de manuales en papel (afiliacion_compra.py) */\n"
       ".buy-guide{margin:32px 0;padding:20px 22px;border-radius:16px;border:1px solid var(--rule,#d8d3ca);"
       "background:color-mix(in srgb,var(--forest,#064c37) 5%,var(--paper,#f7f4ee))}"
       ".buy-guide-kicker{margin:0 0 4px;font:600 11px/1.2 Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;"
       "color:var(--forest,#064c37)}.buy-guide h3{margin:0 0 8px}.buy-guide ul{margin:12px 0;padding-left:1.1em}"
       ".buy-guide li{margin:0 0 10px}.buy-guide li a{white-space:nowrap;font-weight:600}"
       ".buy-guide-note,.pillar-affiliate-note{font-size:13px;color:var(--muted,#6b6360);margin:8px 0 0}\n")


def edit(route, fn):
    path = PUBLIC / route.strip("/") / "index.html"
    with path.open(encoding="utf-8", newline="") as fh:
        doc = fh.read()
    new = fn(doc)
    if new != doc:
        path.write_text(new, encoding="utf-8", newline="")
        print("actualizada", route)


def japones_guia(doc):
    if "<!--compra-japones-->" not in doc:
        anchor = '<h2 class="wp-block-heading" id="24893729-2bd3-80ee-a6fd-ffb7dba25969">7. Gramática'
        assert doc.count(anchor) == 1
        doc = doc.replace(anchor, JAPONES_BOX + anchor)
    old_q = "Aprender+japones+desde+cero+libro"
    new_q = quote_plus("Genki I third edition textbook")
    return doc.replace(old_q, new_q)


def japones_pdf(doc):
    for old, new in (("Genki", "Genki I third edition textbook"), ("Minna+no+Nihongo", "Minna no Nihongo principiante 1 español")):
        doc = doc.replace(f"s?k={old}&amp;", f"s?k={quote_plus(new)}&amp;").replace(f'data-query="{old}"', f'data-query="{quote_plus(new)}"')
    return doc


def ebau(doc):
    if "<!--compra-ebau-->" in doc:
        return doc
    for title, query in EBAU.items():
        head = f"<h3>{title}</h3>"
        assert doc.count(head) == 1, title
        start = doc.index(head)
        end = doc.index("</div>", doc.index('<div class="pillar-card-links">', start))
        doc = doc[:end] + link(query, "En papel ↗") + doc[end:]
    # Aviso de afiliado una vez, al final de la introducción.
    first_grid = doc.index('<div class="pillar-grid">')
    at = doc.rindex("</p>", 0, first_grid) + len("</p>")
    note = ('<!--compra-ebau--><p class="pillar-affiliate-note">«En papel» lleva a la edición escolar habitual '
            '(Cátedra, Austral, Gredos o Alianza) en Amazon. Son enlaces de afiliado: si compras, la biblioteca '
            'recibe una pequeña comisión sin coste extra para ti.</p>')
    return doc[:at] + note + doc[at:]


def css():
    path = PUBLIC / "folio-reference.css"
    text = path.read_text(encoding="utf-8")
    if ".buy-guide{" not in text:
        path.write_text(text.rstrip("\n") + "\n" + CSS, encoding="utf-8", newline="")
        print("estilos añadidos")


if __name__ == "__main__":
    edit("/aprender-japones-guia/", japones_guia)
    edit("/libros-pdf-gratis-aprender-japones/", japones_pdf)
    edit("/rutas/lecturas-ebau-selectividad/", ebau)
    css()
