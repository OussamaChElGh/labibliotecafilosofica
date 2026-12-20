# La Biblioteca Filosófica

Versión estática de revisión. Vercel puede servir `public/` directamente con la configuración incluida.

## Vista local

```text
python -m http.server 8765 --bind 127.0.0.1 --directory public
```

Abrir http://127.0.0.1:8765/.

## Regeneración

Instala Python y lxml. Ejecuta `python migrate.py exportacion.xml uploads.zip --crawl inventario-web.csv` desde una copia limpia del proyecto. El CSV opcional añade las redirecciones verificadas durante el rastreo. El generador añade los resultados a `public/`, así que para una nueva exportación usa una carpeta de salida vacía. Guarda el WXR y el ZIP fuera del proyecto y del repositorio.

Después ejecuta `python lectura_completa.py`. Genera en `public/leer/` la lectura online, dividida en capítulos, de las obras de dominio público que hay en `textos/` (un `.txt` con el texto y un `.json` con los capítulos), y las añade al sitemap.

Después ejecuta `python pulir.py`. Quita de las páginas generadas los restos del WordPress: el bloque de donación, el widget «¿quieres conocer más libros…?», el botón de descarga repetido de Elementor, los shortcodes `[caption]`, los párrafos vacíos y los títulos sin texto. También elige las tres sugerencias de «Sigue explorando» de cada página por autor, etiquetas y palabras de la URL, y pone primero la lectura online del mismo autor si existe. Por último corrige títulos de Google repetidos y añade imagen para compartir (og:image) a las páginas que no la tienen. En las fichas de libro pone el título y el autor reales en los datos estructurados (`Book`) y, si la ficha no tiene enlace de compra, añade «Ver edición en papel» con la búsqueda del libro en Amazon y la etiqueta de afiliado (`AFFILIATE_TAG`). Se puede ejecutar varias veces sin efectos.

Por último ejecuta `node portadas.mjs`. Convierte la portada de cada obra en dos imágenes: `portada.png` (1000×1500, descargable desde el índice) y `social.png` (1200×630, la que se ve al compartir un enlace en redes o WhatsApp). El color y el número de cada portada se fijan en el campo `cover` del `.json`. Con `cover.art` (archivo en `textos/ilustraciones/`, punto de interés `focus`, `url` publicada y `credit`) la portada lleva una pintura de dominio público dentro del marco. También genera `<slug>.pdf`, la edición en PDF (A5) con portada, índice, notas y atribución, a partir de `build/impresion/` (lo escribe `lectura_completa.py`) y `impresion.css`. `vercel.json` sirve esos PDF con `X-Robots-Tag: noindex`, para que en Google posicione la ficha y no el PDF.

`revision-migracion.json` lista los recursos, enlaces y bloques pendientes. La vista de revisión deshabilita la indexación. Antes del lanzamiento deben resolverse esas incidencias, validar el contenido renderizado, revisar los enlaces a descargas e integrar y comprobar la configuración de AdSense y consentimiento. El argumento `--production` habilita el rastreo al regenerar. Conecta el dominio solo después de validar el entorno de Vercel.

Los datos privados y la configuración original se conservan en el WXR de origen. La versión estática muestra los comentarios aprobados que figuran como comentarios normales en WordPress. Los comentarios pendientes y los avisos automáticos de enlaces se conservan en el WXR. El sitio estático carece de formulario de comentarios y panel de edición.

## Vista previa en Vercel

Desde esta carpeta, inicia sesión con `npx vercel login` y ejecuta `npx vercel deploy`. Elige el equipo y el proyecto que correspondan. El despliegue de prueba usa `public/` y sirve `ads.txt` con el registro original. La configuración de revisión envía la cabecera `X-Robots-Tag: noindex`. Si el equipo ofrece protección de despliegue, actívala para limitar el acceso a la vista previa.

AdSense y la plataforma de consentimiento requieren configuración y prueba en el entorno de destino antes de conectar el dominio. El sitio incluye el archivo de autorización publicitaria. La carga de anuncios está pendiente.

## SEO técnico (pulir.py)

Al final, `pulir.py` rehace `public/sitemap.xml` desde las páginas que existen: solo las indexables (sin `noindex`), que son su propia canónica y que no redirigen en `vercel.json`, cada una con `<lastmod>`. La fecha cambia solo cuando cambia el texto de `<main>`; la huella y la fecha de cada URL se guardan en `sitemap-fechas.json` (no lo borres). También: quita « · La Biblioteca Filosófica» de los `<title>` de más de 60 caracteres, rehace las meta descriptions cortadas a media palabra o con etiquetas de la ficha (con el `abstract` del libro o el primer párrafo; las de `descripciones.json` no se tocan), pone texto alternativo a las portadas de las tarjetas, añade `WebSite` (con buscador) y `Organization` a la portada y usa `social-portada.jpg` como imagen para compartir en las páginas que no tienen ninguna.

Las páginas de categoría y de autor toman de `categorias.json` (en la raíz, no en `textos/`) su título, descripción e introducción; con `author`, `pulir.py` añade «Más obras de X en la biblioteca» con todas las fichas de ese autor (y quita el `noindex` si tiene 3 o más). Con `"create": true` crea la página de autor si no existe (plantilla: la de Jane Austen), la añade al índice de autores, que reordena con el número real de obras, y las fichas de ese autor enlazan a ella desde «Ficha de libro · Autor». Las meta descriptions solo largas se recortan; las cortadas a media palabra se cierran en la última palabra entera.

## Anuncios, títulos e IndexNow (diciembre de 2026)

- `limpiar_anuncios.py` quita los bloques manuales de AdSense que apenas se veían: el in-article (slot 7374922556, 21 % de visibilidad) y el 6569903387 cuando va al final de la página (18 %, 0 clics). Quedan el bloque de arriba y los anuncios automáticos. `lectura_completa.py`, `completar.py`, `pulir.py`, `series.py` y `ampliar_fichas.py` ya no los añaden. Es idempotente; `--informe` solo cuenta.
- Anuncios manuales (desde el 20 de diciembre de 2026): en AdSense los automáticos in-page están apagados; siguen el ancla y la viñeta, que son la mitad de los ingresos y no existen en manual. `public/biblioteca.js` («Bloques manuales de AdSense») coloca los bloques al cargar: en los capítulos de `/leer/`, uno al acabar el texto, bajo los controles del libro (lector-bottom, 6569903387), nunca entre párrafos; en modo libro, «Capítulo siguiente/anterior» es un enlace real (`lector-libro.js`) para que AdSense pueda mostrar la viñeta entre capítulos; en guías, fichas y artículos, «contenido-medio» (1887934644) antes de un h2 o h3: uno cada ~2.500 px de artículo (máximo 8), repartidos y a 1.100 px como mínimo entre sí y de otros anuncios o del boletín, y nunca en la primera pantalla. Cada bloque se pide al acercarse el lector (IntersectionObserver). El bloque de arriba (lector-top / ficha-top) sigue en el HTML. Los cambios de reglas se hacen ahí, no en los generadores.
- `titulos_seo.py` aplica títulos, descripciones y h1 escritos a mano en páginas con muchas impresiones y pocos clics, y los copia a `correcciones.json` («seo») para que `migrate.py` los respete. Para añadir otra página, añádela a `REWRITES` y vuelve a ejecutarlo.
- `indexnow.py` avisa a Bing (IndexNow) de las URL cambiadas desde el deploy anterior: `python indexnow.py --desde <commit>` lista y `--enviar` envía. Ejecútalo después de cada deploy, cuando las páginas ya estén en producción.

- `afiliacion_compra.py` pone enlaces de Amazon donde hay intención de compra: recuadro de manuales en `/aprender-japones-guia/`, búsquedas afinadas (Genki I, Minna no Nihongo) en `/libros-pdf-gratis-aprender-japones/` y «En papel» con la edición escolar (Cátedra, Austral, Gredos, Alianza) en cada lectura de `/rutas/lecturas-ebau-selectividad/`. Idempotente.
- `resumen_capitulos.py` muestra arriba de cada capítulo de `/leer/` su resumen (desplegable) y lo usa en la meta description, tomándolo de `guide.chapters` del JSON. También pone ese resumen en la guía `/leer/<obra>/resumen/` en lugar de «Empieza: «…»». Solo si es un resumen de verdad: en muchas obras `guide.chapters` es el arranque del capítulo copiado del texto o «Texto completo de…», y esos capítulos quedan con una descripción neutra. En diciembre de 2026 se escribieron a mano los resúmenes de las lecturas escolares (El principito, Marianela, Niebla, La Celestina, El Buscón, María, Doña Perfecta, La Regenta, Romeo y Julieta, Fuenteovejuna, El burlador de Sevilla, La casa de Bernarda Alba, Luces de bohemia). Un resumen que repita al principio o al final una frase del capítulo se descarta: hay que redactarlo con otras palabras. Ejecútalo tras escribir resúmenes nuevos o tras `completar.py`; si un resumen cambia, actualiza el recuadro.

## Caché de CSS y JS

`vercel.json` sirve los CSS y JS con un día de caché, así que tras cambiar `biblioteca.js`, `marcapaginas.js`, `lector-libro.js`, `sync-biblioteca.js`, `folio-reference.css` o `lector-libro.css` hay que ejecutar `python version_assets.py` antes del deploy: pone `?v=<huella>` en todas las páginas para que los navegadores descarguen la versión nueva. Los generadores escriben las rutas sin versión; ejecútalo también después de generar páginas.

## Cuenta e inicio de sesión

- `public/biblioteca.js` pone en la cabecera de todas las páginas un botón dorado «Entrar», o «Mi biblioteca · N» si ya hay sesión. Sustituye al enlace `.personal-link`, que el CSS ocultaba por debajo de 1100 px. El botón abre una ventana con las ventajas de la cuenta y el botón real de Google. Cualquier elemento con `data-account-open="<lugar>"` abre la misma ventana; el lugar llega a GA4 como `location` de `login_prompt_view`.
- Google One Tap aparece desde la tercera página vista, fuera de los capítulos y de `/mi-biblioteca/`, 6 segundos después de cargar. Google limita por su cuenta cuántas veces sale. Solo funciona en dominios autorizados del Client ID; en `localhost` da 403.
- `sync-biblioteca.js` (Supabase) se carga solo cuando hace falta: `window.bibliotecaLoadAuth()`. Expone `bibliotecaAuth.renderGoogle(slot, lugar)` y `bibliotecaAuth.oneTap(lugar)`.
- En los capítulos, `marcapaginas.js` muestra «No pierdas por dónde vas» al terminar un capítulo o, desde el segundo capítulo abierto, tras 40 segundos de lectura con la pestaña visible.
- La tarjeta de la portada (`.hero-desk-card` en `public/index.html`, editada a mano) lleva «Continuar con Google» y el enlace al boletín; con sesión iniciada cambia a «Abrir mi biblioteca».

## Boletín por correo (Brevo)

- `api/suscribir.js` (función de Vercel) da de alta el correo en Brevo con doble confirmación. Necesita tres variables de entorno en Vercel: `BREVO_API_KEY`, `BREVO_LIST_ID` (id numérico de la lista) y `BREVO_DOI_TEMPLATE_ID` (plantilla de confirmación de Brevo con la etiqueta `{{ doubleoptin }}`). Sin ellas responde 503 y el formulario muestra un error. Guarda en el atributo `ORIGEN` del contacto la página desde la que se suscribió (créalo en Brevo como texto).
- `public/biblioteca.js` añade el recuadro de suscripción en un punto visible de cada página: en la portada tras el buscador, en los capítulos tras la paginación, en guías y artículos tras el resumen rápido, en las fichas tras el aviso de la guía y, si no hay ninguno de esos, antes del pie. No aparece en `/boletin/` ni en `/politica-de-privacidad/`, y lo oculta a quien ya se ha suscrito en ese navegador. Envía el evento `newsletter_signup` a GA4. Los estilos están en `folio-reference.css`.
- `python boletin.py` (idempotente) crea `/boletin/` y `/boletin/confirmado/` (noindex, destino del enlace de confirmación), reescribe la política de privacidad y añade `/boletin/` a `sitemap-fichas.xml`.
- En local, `dev-server.mjs` simula `/api/suscribir/`; con `BOLETIN=error` simula un fallo.

## Afiliados de Amazon por país

Los enlaces de compra (`a[data-query]`, los añade `pulir.py`) apuntan a amazon.es. `public/biblioteca.js` consulta `/api/pais` (función de Vercel que lee la cabecera `x-vercel-ip-country`, sin cookies) y lleva a los lectores de América (México incluido, mientras no haya etiqueta de amazon.com.mx) a amazon.com con la etiqueta de EE. UU., con la búsqueda del libro por título y autor. España y el resto siguen en amazon.es.

## Guía de lectura (resumen) de cada obra

Si `textos/<slug>.json` tiene la clave `guide`, `lectura_completa.py` genera `/leer/<slug>/resumen/`: resumen breve, de qué trata, resumen por capítulos (`guide.chapters`, con enlace a cada capítulo), personajes, ideas principales, frases destacadas y preguntas frecuentes (con datos estructurados `FAQPage`). Cada frase de `guide.quotes` debe aparecer literalmente en el capítulo que indica; si no, el script se detiene. `pulir.py` añade el enlace «Resumen y personajes» en la ficha del libro.

`rediseno_resumenes.py` reordena el cuerpo de esas páginas desde el JSON: resumen rápido, índice, de qué trata, personajes, ideas, resumen por capítulos, citas, análisis, cómo leer y preguntas. Solo toca lo que hay entre `<div class="entry">` y el recuadro de papel (la cabecera, los anuncios y el pie no cambian). Estilos en `public/resumen-ampliado.css`. Es idempotente; `--informe` no escribe. Los resúmenes por capítulo siguen siendo, en muchos casos, un fragmento del inicio: ver `PENDIENTES-resumenes-y-portadas.md`.

## Páginas de frases

`textos/frases/paginas.json` define las páginas `/frases/<slug>/` (por personaje con `by` o por autor de la obra con `author`). `lectura_completa.py` las genera con las citas comprobadas de las guías (`guide.quotes`, cada una con `by`, quién la dice) y escribe `build/frases.json`. Después, `node frases.mjs` crea una imagen 1080×1080 por frase en `public/frases/img/` para compartir en redes y borra las que ya no se usan.

## Menú e índices

El menú principal se define en `navigation()` de `migrate.py` y `pulir.py` lo aplica a todas las páginas ya generadas, así que para cambiarlo basta con editar esa función y volver a ejecutar `pulir.py`. El menú enlaza solo a índices, nunca a libros sueltos: Leer gratis (`/leer/`, `/resumenes/`, `/frases/`), Libros PDF, Autores, Historia y Artículos. `lectura_completa.py` regenera esos tres índices con todas las obras que tengan lectura, guía o página de frases, de modo que crecen solos al añadir libros. `pulir.py` también enlaza la lectura online, el resumen y las frases desde la ficha de cada libro, desde la página de su autor y desde los artículos que indica `link_from` en `textos/frases/paginas.json`.

Orden completo: `python lectura_completa.py && python pulir.py && node portadas.mjs && python comprimir.py && node frases.mjs && python fichas_antiguas.py` (comprimir.py necesita `pip install pikepdf`).

Obras divididas en subpáginas en Wikisource (novelas, por ejemplo): `python wikisource.py "Marianela" marianela-benito-perez-galdos --autor "Benito Pérez Galdós" --capitulos`, que crea un capítulo por subpágina. Los textos de las fichas de los clásicos en español están en `textos/fichas/clasicos.py`.

`fichas_antiguas.py` pasa las fichas heredadas de WordPress al formato de ficha única (resumen, personajes, ideas, preguntas frecuentes con FAQPage, título y h1 nuevos) con los textos de `textos/fichas/antiguas/*.py`, una entrada por ruta. Reescribe todo el cuerpo con la estructura nueva (resumen, cita, personajes, ideas, contexto, datos del libro, Amazon, preguntas y lecturas relacionadas). De WordPress solo aprovecha la cita (si está en `CITAS_VERIFICADAS`), la ficha técnica, el contexto, los recuadros de Amazon y los enlaces internos, que la primera vez guarda en `textos/fichas/antiguas/extraido.json`; así es idempotente. No borres ese archivo: el texto antiguo ya no está en `public/`.

**No vuelvas a ejecutar `fichas_antiguas.py` sobre `public/`**: las fichas publicadas tienen bloques de AdSense y otros retoques que el script no conoce y que borraría (comprobado el 2026-12-04). Para mejorar esas fichas usa `python ampliar_fichas.py`: añade «Contexto», «Claves de lectura», preguntas frecuentes (también al FAQPage) y «Sigue leyendo» (más obras del autor, lecturas online del mismo género y artículos relacionados, desde `catalogo-datos.json`) con los textos de `textos/fichas/antiguas/ampliado/*.py`, trabajando sobre el HTML publicado y solo entre sus marcas `<!--amp-…-->`. Es idempotente; `--informe` muestra las palabras antes y después sin escribir.

`textos/fichas/lectura_antiguas.py` da lectura online a libros que ya tenían ficha antigua (Cándido, Zadig, la Fundamentación de Kant, Así va el mundo…): tras descargar el texto con `wikisource.py`, copia a su JSON los datos de `textos/fichas/antiguas/*.py` y numera los capítulos. Desde entonces la ficha de esa URL la genera `lectura_completa.py` y `fichas_antiguas.py` la salta. Con slugs como argumentos solo procesa esas obras.

Textos sacados de un ePub (Discurso del método, El ingenuo, El hombre de los cuarenta escudos, La princesa de Babilonia, Robinson Crusoe): `epub.py` y después `python textos/fichas/fix_antiguas_epub.py`, que quita la promoción de la edición digital de origen, rehace los capítulos a partir de los encabezados y deja `source_url` vacío. La edición publicada es la de La Biblioteca Filosófica: no se cita ni se enlaza la web de origen, pero sí el traductor y la edición impresa. Solo traducciones de dominio público y verificables (traductor fallecido antes de 1946): la ¿Qué es la Ilustración? de Kant se descartó porque el texto atribuido a García Morente (1920) coincide con una traducción moderna. Orden para una obra con ficha antigua: `fix_antiguas_epub.py` → `lectura_antiguas.py <slugs>` → `textos/fichas/guias_antiguas.py <slugs>` (guía /resumen/ a partir de la ficha, las claves de `ampliado/` y frases literales; las elegidas a mano van en `QUOTES`) → `lectura_completa.py --solo <slugs>` → `PORTADAS=… node portadas.mjs` → `epub_libro.py <slug>` → `completar.py <slugs>` (después del EPUB: es quien añade el botón «Descargar EPUB») → `catalogo.py`.

Diálogos de Platón que Wikisource no tiene (Menéxeno, Hipias mayor, Timeo, Critias, Epínomis): se sacan del facsímil en PDF de la traducción de Patricio de Azcárate (1871-72, dominio público) con `python facsimil.py <pdf> <slug> --titulo … --cabecera … --inicio … --interlocutores "Sócrates,…" --edicion "…" --ficha /<slug>/`. Usa la capa OCR del PDF: quita pies, números de página y notas, rehace los párrafos y convierte en intervenciones los nombres en mayúsculas (`ALIASES` y `SPEAKER_FIXES` para los que el OCR destrozó). Después `python textos/fichas/ocr_platon.py <slugs>` corrige palabras con los diccionarios `WORDS` y `PHRASES` (`--informe` lista las palabras desconocidas; no hay corrección automática porque hacía sustituciones erróneas), y se sigue el orden de arriba desde `lectura_antiguas.py`. En Git Bash, exporta `MSYS_NO_PATHCONV=1` antes de pasar `--ficha /<slug>/`: si no, la ruta se convierte en una ruta de Windows. Crátilo queda pendiente porque el OCR estropea sus etimologías griegas.

`teatro.py` descarga obras de teatro de Wikisource con un acto por subpágina (las traducciones en prosa de Menéndez y Pelayo: Macbeth, Romeo y Julieta): cada intervención queda como P| con su personaje en `speakers` y las escenas y acotaciones como S|. Después se registra en `textos/fichas/lectura_antiguas.py` con `unidad="actos"`.

Los libros con `ficha` en su JSON tienen una sola página principal, la ficha (`book_route`): `/leer/<slug>/` redirige a ella (lo escribe `lectura_completa.py` en vercel.json) y «Leer online» lleva a la primera parte. `wikisource.py` descarga una obra de Wikisource al formato de `textos/`; los textos editoriales de cada lote están en `textos/fichas/`.

## Catálogo, géneros, idiomas y autores (catalogo.py)

`python catalogo.py` se ejecuta al final y genera `/biblioteca/` (buscador con pestañas, género, idioma y orden), `/libros-pdf-gratis/`, las páginas de cada género, idioma y autor, `public/catalogo.json` y las URL nuevas de `public/sitemap-core.xml`. La fuente es `catalogo-datos.json`: una ficha por publicación (tipo, ruta, título, autor, géneros, idioma, origen, portada, lectura online, PDF y EPUB). Las obras nuevas de `textos/*.json` se añaden solas, con el género y el origen deducidos de las ya clasificadas; el script avisa de lo que conviene revisar. Las fichas sin lectura online se añaden a mano. Conserva la cabecera, el menú y el pie de cada página y solo sustituye título, descripción, canonical, metadatos sociales y `<main>`. Es idempotente.

Ver el sitio en local tal como lo sirve Vercel (redirecciones, cabeceras, 404): desde la carpeta superior, `node dev-server.mjs 4321`.

## Series de lectura (series.py)

`python series.py && python catalogo.py` genera las series definidas en `series-datos.json`: listas numeradas con un plan por semanas (por ejemplo `/rutas/libros-cortos-para-leer-en-una-tarde/`). Cada serie solo necesita datos: título, textos editoriales, semanas con las rutas de sus libros, preguntas frecuentes y lecturas relacionadas. Las tarjetas se montan con el catálogo y `textos/<slug>.json` (autor, portada, minutos de lectura a 230 palabras por minuto, tema, idea principal y enlaces a resumen, lectura online, PDF y EPUB). El lector marca cada libro como leído y `biblioteca.js` guarda el progreso en el navegador y destaca la semana en curso. La serie se añade al sitemap y, como ruta guiada, a `catalogo-datos.json` y al buscador.

## Completar obras nuevas (completar.py)

`lectura_completa.py` genera las páginas de una obra nueva sin el consentimiento de cookies, Google Analytics, el script de AdSense, los iconos ni las verificaciones de Search Console y Pinterest, y con el lector en modo oscuro. `pulir.py` lo añade, pero ejecutado entero reescribe miles de páginas publicadas. Por eso, tras `lectura_completa.py`, ejecuta `python completar.py --todas-las-nuevas` (o `python completar.py <slug> …`): aplica las mismas funciones de `pulir.py` solo a la ficha, la lectura y el resumen de esas obras, deja el lector en sepia, añade los bloques de AdSense de fichas y resúmenes y el recuadro «Resumen ampliado». Es idempotente. No genera el EPUB: ningún script del repo lo hace todavía.

## Añadir una obra sin tocar el resto (flujo actual)

1. `python lectura_completa.py --solo <slug>`: genera solo esa obra (lectura, ficha y resumen) y añade sus URL al sitemap dividido que les toca (`sitemap-lectura.xml`, `sitemap-resumenes.xml` o `sitemap-fichas.xml`). Sin `--solo` regenera todas las obras y estropea las publicadas.
2. `PORTADAS=<slug> node portadas.mjs`: portada, imagen social y PDF.
3. `python epub_libro.py <slug>`: EPUB con el mismo formato que los publicados.
4. `python completar.py <slug>`: consentimiento, Analytics, AdSense, afiliado, botón EPUB y, si la obra ya tenía resumen publicado, lo conserva y actualiza su lista de capítulos.
5. `python series.py && python catalogo.py`.
