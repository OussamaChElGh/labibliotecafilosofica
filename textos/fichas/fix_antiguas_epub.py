"""Limpia los textos de las fichas antiguas que ahora tienen lectura (tanda de 2026-12): quita la promoción de la
edición digital de origen, rehace los capítulos a partir de los encabezados y fija rutas y títulos.

python textos/fichas/fix_antiguas_epub.py   (después de epub.py; desde la raíz del repositorio)

La edición publicada es la de La Biblioteca Filosófica: no se enlaza ni se cita la web de donde se tomó el texto;
sí se mantiene el traductor y la edición impresa original.
"""
import json
import re
import unicodedata
from pathlib import Path

TEXTS = Path("textos")
PROMO = re.compile(r"(?i)elejandr[ií]a|gracias por leer este libro|descubre nuestra colecci[oó]n|esperamos que lo disfrut")

# slug → ruta de la ficha, ruta del autor, título del primer capítulo y retoques de títulos.
BOOKS = {
    "discurso-del-metodo-descartes": dict(route="/descartes-discurso-del-metodo-pdf/", author="/libros-pdf-gratis/autores/descartes/",
                                          first="Prólogo"),
    "voltaire-el-ingenuo": dict(route="/voltaire-el-ingenuo/", author="/libros-pdf-gratis/autores/voltaire/", first=None, split=True),
    "voltaire-el-hombre-de-los-cuarenta-escudos": dict(route="/voltaire-el-hombre-de-los-cuarenta-escudos/",
                                                       author="/libros-pdf-gratis/autores/voltaire/", first="El hombre de los cuarenta escudos"),
    "voltaire-la-princesa-de-babilonia": dict(route="/voltaire-la-princesa-de-babilonia/", author="/libros-pdf-gratis/autores/voltaire/",
                                              first=None, rename={"§ III": "§ III y IV"}),
    "robinson-crusoe-defoe": dict(route="/robinson-crusoe-pdf-daniel-defoe/", author="/libros-pdf-gratis/autores/daniel-defoe/",
                                  first="1. Primeras aventuras de Robinson"),
}


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:60].strip("-")


def nice(title):
    """«CAPÍTULO PRIMERO» → «Capítulo primero»; «el diario de robinson» → «El diario de Robinson»."""
    title = title.strip().rstrip(".")
    if title.isupper():
        title = title.lower()
    title = re.sub(r"\brobinson\b", "Robinson", title)
    title = re.sub(r"\bm\. (\w)", lambda m: "M. " + m.group(1).upper(), title)  # «m. andrés» → «M. Andrés»
    title = re.sub(r"\bministerio de hacienda\b", "Ministerio de Hacienda", title)
    title = re.sub(r"\b([ivxlc]+)\b", lambda m: m.group(1).upper(), title)  # «capítulo ii» → «capítulo II»
    title = re.sub(r"\. (\w)", lambda m: ". " + m.group(1).upper(), title)
    return title[:1].upper() + title[1:]


PROPER = ["Ingenuo", "Nuestra Señora de la Montaña", "Saint-Yves", "Versalles", "Gordon", "Bastilla", "Kerkabon",
          "Saint-Pouange", "Inglaterra", "Francia", "París", "Bretaña", "Hortensia", "Babilonia", "Formosina", "Amazan"]


def split_chapter(title):
    """«Capítulo II. Cómo fue conocido…» → («Capítulo II», «Cómo fue conocido…»), con los nombres propios en mayúscula."""
    m = re.match(r"(?i)(?:el ingenuo\. )?cap[ií]tulo (primero|[ivxlc]+)\.? ?(.*)", title)
    if not m:
        return title, ""
    number = "I" if m.group(1).lower() == "primero" else m.group(1).upper()
    rest = m.group(2).strip().rstrip(".").lower()
    for name in PROPER:
        rest = re.sub(rf"(?i)\b{re.escape(name)}\b", name, rest)
    rest = re.sub(r"(?i)\bel hurón\b", "el hurón", rest)
    return f"Capítulo {number}", rest[:1].upper() + rest[1:] + "." if rest else ""


def main():
    for slug, conf in BOOKS.items():
        txt, cfg = TEXTS / f"{slug}.txt", TEXTS / f"{slug}.json"
        meta = json.loads(cfg.read_text(encoding="utf-8"))
        lines = txt.read_text(encoding="utf-8").split("\n")
        out, chapters = [], []
        # Dos encabezados seguidos («Capítulo primero» + «Que cuenta…») forman un solo título.
        previous = {c["title"]: c.get("summary", "") for c in meta.get("chapters", [])}
        merged = []
        for line in lines:
            if re.match(r"(?i)H\|fin\b", line):
                continue  # «FIN DE LA PRINCESA DE BABILONIA»
            if line in conf.get("drop", ()) or line[2:] in conf.get("drop", ()):
                continue
            if line.startswith("H|") and merged and merged[-1].startswith("H|") and not PROMO.search(merged[-1]):
                if line[2:].strip().lower() != merged[-1][2:].strip().lower():
                    merged[-1] = merged[-1].rstrip(".") + ". " + line[2:]
                continue
            merged.append(line)
        for line in merged:
            kind, text = line[:1], line[2:]
            if PROMO.search(text):
                if re.search(r"(?i)gracias por leer", text):
                    break
                if kind == "H" and conf["first"] and not chapters:
                    line = "H|" + conf["first"]
                else:
                    continue
            if line.startswith("H|") and line[2:] in ("Inicio",) and conf["first"]:
                line = "H|" + conf["first"]
            if line.startswith("H|"):
                summary = ""
                if conf.get("split"):
                    title, summary = split_chapter(line[2:])
                else:
                    title = nice(line[2:])
                title = conf.get("rename", {}).get(title, title)
                if chapters and chapters[-1]["start"] == len(out) - 1:  # capítulo vacío: lo sustituye el nuevo
                    out.pop()
                    chapters.pop()
                if chapters:
                    chapters[-1]["end"] = len(out) - 1
                summary = summary or previous.get(title, "")  # idempotente: no pierde los resúmenes ya puestos
                chapters.append({"slug": "", "title": title, "summary": summary, "start": len(out), "end": len(out)})
                line = "H|" + title
            elif not chapters:
                continue  # texto anterior al primer capítulo
            out.append(line)
        chapters[-1]["end"] = len(out) - 1
        seen = set()
        for i, chapter in enumerate(chapters, start=1):
            base = slugify(chapter["title"]) or f"parte-{i}"
            chapter["slug"] = base if base not in seen else f"{base}-{i}"
            seen.add(chapter["slug"])
        txt.write_text("\n".join(out), encoding="utf-8")
        meta.update(book_route=conf["route"], author_route=conf["author"], source_url="", license="Dominio público",
                    license_url="", chapters=chapters)
        meta.pop("inner_titles", None)
        cfg.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(slug, len(chapters), "capítulos:", " | ".join(c["title"][:28] for c in chapters[:6]))


def henriada():
    """La Henriada (Wikisource, trad. de Bazán de Mendoza, 1816): quita la numeración de versos cada cinco líneas
    y usa el «Argumento» de cada canto como resumen del capítulo."""
    txt, cfg = TEXTS / "voltaire-la-henriada.txt", TEXTS / "voltaire-la-henriada.json"
    if not txt.exists():
        return
    lines = txt.read_text(encoding="utf-8").split("\n")
    lines = [re.sub(r"(\D)\s+\d{1,4}$", r"\1", l) if l.startswith("V|") else l for l in lines]
    txt.write_text("\n".join(lines), encoding="utf-8")
    meta = json.loads(cfg.read_text(encoding="utf-8"))
    for chapter in meta["chapters"]:
        arg = next((l[2:] for l in lines[chapter["start"]:chapter["end"] + 1] if l.startswith("P|Argumento")), "")
        if arg:
            chapter["summary"] = re.sub(r"^Argumento:\s*", "", arg)
    meta.update(book_route="/voltaire-la-henriada/", author_route="/libros-pdf-gratis/autores/voltaire/")
    cfg.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("voltaire-la-henriada", len(meta["chapters"]), "cantos")


if __name__ == "__main__":
    main()
    henriada()
