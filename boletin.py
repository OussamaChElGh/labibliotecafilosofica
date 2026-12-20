"""Páginas del boletín por correo (Brevo) y política de privacidad.

Crea /boletin/ y /boletin/confirmado/ con la misma plantilla que /politica-de-privacidad/
y reescribe el texto de esa política, que era una plantilla copiada de otro sitio.
El formulario lo añade biblioteca.js a todas las páginas y lo envía a /api/suscribir/.
Idempotente: python boletin.py
"""
import html
import re
from pathlib import Path

PUB = Path(__file__).parent / "public"
PRIV = PUB / "politica-de-privacidad" / "index.html"
SITE = "https://labibliotecafilosofica.com"

FORM = """<form class="boletin-form" data-boletin data-origen="pagina-boletin" novalidate>
<label for="boletin-email-pagina">Tu correo electrónico</label>
<div class="boletin-fila"><input id="boletin-email-pagina" type="email" name="email" autocomplete="email" required placeholder="nombre@correo.com"><button type="submit">Suscribirme</button></div>
<input class="boletin-trampa" type="text" name="web" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="boletin-acepto"><input type="checkbox" name="acepto" required> Acepto recibir el boletín y la <a href="/politica-de-privacidad/">política de privacidad</a>.</label>
<p class="boletin-estado" role="status"></p>
</form>"""

PAGES = {
    "boletin": {
        "title": "Boletín de La Biblioteca Filosófica: una lectura por semana",
        "h1": "Boletín: una lectura por semana",
        "desc": "Suscríbete gratis y recibe cada semana una obra clásica para leer online, con su resumen, una idea para pensar y las novedades de la biblioteca.",
        "body": f"""<p>Cada semana, un correo breve con una obra clásica para leer gratis, su resumen por capítulos, una idea filosófica para pensar y las lecturas que acabamos de añadir a la biblioteca.</p>
<ul><li>Una lectura recomendada, con enlace al texto completo y al PDF.</li><li>Una idea o cita comentada de un filósofo.</li><li>Novedades: obras, guías de lectura y rutas nuevas.</li></ul>
{FORM}
<p>Te enviaremos un correo para confirmar la suscripción. Sin publicidad de terceros, y puedes darte de baja con un clic en cualquier correo.</p>""",
    },
    "boletin/confirmado": {
        "title": "Suscripción confirmada · La Biblioteca Filosófica",
        "h1": "Suscripción confirmada",
        "desc": "Tu suscripción al boletín de La Biblioteca Filosófica está confirmada.",
        "body": """<p>Gracias: ya estás en la lista. El próximo boletín llegará a tu correo con la lectura de la semana.</p>
<p>Mientras tanto, puedes <a href="/leer/">empezar a leer una obra completa</a> o explorar <a href="/biblioteca/">toda la biblioteca</a>.</p>""",
        "noindex": True,
    },
}

PRIVACY = """<h2 id="responsable">Quién es el responsable</h2>
<p>Este sitio, labibliotecafilosofica.com («La Biblioteca Filosófica»), es responsable de los datos personales que se recogen en él. Puedes ejercer tus derechos o hacer cualquier consulta respondiendo a cualquier correo del boletín o desde la página de contacto del sitio.</p>
<h2 id="datos">Qué datos recogemos y para qué</h2>
<ul>
<li><strong>Boletín por correo.</strong> Si te suscribes, guardamos tu dirección de correo, la fecha y la página desde la que te suscribiste, para enviarte el boletín. La base legal es tu consentimiento, que confirmas con un doble paso: marcas la casilla y pulsas el enlace del correo de confirmación. Puedes darte de baja en cualquier momento con el enlace que lleva cada correo; tus datos se borran o se bloquean al darte de baja.</li>
<li><strong>Cuenta de lectura.</strong> Si inicias sesión con Google para guardar tu biblioteca y tus marcapáginas, guardamos tu identificador de cuenta, tu correo y tus lecturas guardadas, solo para sincronizarlas entre dispositivos. Puedes cerrar sesión y pedir que se borre la cuenta.</li>
<li><strong>Estadísticas.</strong> Con tu consentimiento usamos Google Analytics 4 para saber qué páginas se leen y mejorar el sitio, con datos agregados.</li>
<li><strong>Publicidad.</strong> Google AdSense muestra anuncios y, si lo aceptas en el aviso de cookies, puede personalizarlos con cookies.</li>
</ul>
<h2 id="encargados">Quién trata los datos por nosotros</h2>
<ul>
<li>Brevo (Sendinblue SAS, Francia, Unión Europea): envío del boletín y gestión de suscriptores.</li>
<li>Supabase y Google: inicio de sesión y almacenamiento de la cuenta de lectura.</li>
<li>Google (Analytics y AdSense): estadísticas y publicidad, según tu elección en el aviso de cookies.</li>
<li>Vercel: alojamiento del sitio.</li>
</ul>
<p>No vendemos ni cedemos tus datos a terceros para sus propios fines.</p>
<h2 id="cookies">Cookies</h2>
<p>Al entrar por primera vez puedes aceptar o rechazar las cookies de estadísticas y publicidad. Sin tu consentimiento, solo se usan las estrictamente necesarias, como las que recuerdan tu elección o tus preferencias de lectura (tema, tamaño de letra) en el propio navegador.</p>
<h2 id="afiliados">Enlaces de afiliado</h2>
<p>La Biblioteca Filosófica participa en el Programa de Afiliados de Amazon. Si compras un libro desde uno de nuestros enlaces, Amazon nos paga una pequeña comisión sin coste para ti. Amazon puede usar cookies propias al visitar su tienda; consulta su política de privacidad.</p>
<h2 id="derechos">Tus derechos</h2>
<p>Puedes acceder a tus datos, rectificarlos, suprimirlos, oponerte a su tratamiento, limitarlo, pedir su portabilidad y retirar tu consentimiento en cualquier momento. Si crees que no hemos atendido bien tu solicitud, puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).</p>
<h2 id="cambios">Cambios</h2>
<p>Si cambiamos esta política, publicaremos la nueva versión en esta página con su fecha. Última actualización: diciembre de 2026.</p>"""

PRIV_DESC = "Qué datos personales recoge La Biblioteca Filosófica (boletín, cuenta de lectura, estadísticas y publicidad), para qué los usa y cómo ejercer tus derechos."


def esc(s):
    return html.escape(s, quote=True)


def set_meta(d, title, desc, path):
    d = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", d, count=1)
    d = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), d, count=1)
    d = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title), d, count=1)
    d = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), d, count=1)
    d = d.replace(f"{SITE}/politica-de-privacidad/", f"{SITE}/{path}/")
    return d


def set_body(d, h1, crumb, body):
    i = d.index('<div class="entry" id="texto-obra">')
    j = d.index('</div><a class="button secondary" href="#lectura">', i)
    d = d[:i] + '<div class="entry" id="texto-obra">' + body + d[j:]
    d = re.sub(r'<details class="toc">.*?</details>', "", d, count=1, flags=re.S)
    d = re.sub(r"<h1>.*?</h1>", f"<h1>{esc(h1)}</h1>", d, count=1)
    d = re.sub(r'(<li aria-current="page">)[^<]*', lambda m: m.group(1) + esc(crumb), d, count=1)
    d = d.replace('"name": "Política de Privacidad"', f'"name": "{crumb}"')
    return d


def write(path, d):
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old != d:
        path.write_text(d, encoding="utf-8", newline="")
        return 1
    return 0


def main():
    base = PRIV.read_text(encoding="utf-8")
    n = 0
    # La política primero, para que las páginas nuevas partan de la plantilla ya limpia.
    priv = set_meta(base, "Política de privacidad · La Biblioteca Filosófica", PRIV_DESC, "politica-de-privacidad")
    priv = set_body(priv, "Política de privacidad", "Política de privacidad", PRIVACY)
    n += write(PRIV, priv)
    for path, p in PAGES.items():
        d = set_meta(priv, p["title"], p["desc"], path)
        d = d.replace('"item": "https://labibliotecafilosofica.com/politica-de-privacidad/"', f'"item": "{SITE}/{path}/"')
        d = set_body(d, p["h1"], p["h1"].split(":")[0], p["body"])
        if p.get("noindex"):
            d = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex">', d, count=1)
        n += write(PUB / path / "index.html", d)
    # /boletin/ en el sitemap (la de confirmación lleva noindex y no va).
    sm = PUB / "sitemap-fichas.xml"
    s = sm.read_text(encoding="utf-8")
    priv_url = f"<url><loc>{SITE}/politica-de-privacidad/</loc>"
    s2 = re.sub(re.escape(priv_url) + r"<lastmod>[^<]*</lastmod>", priv_url + "<lastmod>2026-12-19</lastmod>", s)
    if f"<loc>{SITE}/boletin/</loc>" not in s2:
        s2 = s2.replace("</urlset>", f"<url><loc>{SITE}/boletin/</loc><lastmod>2026-12-19</lastmod></url></urlset>")
    n += write(sm, s2) if s2 != s else 0
    print(f"{n} archivos escritos")


if __name__ == "__main__":
    main()
