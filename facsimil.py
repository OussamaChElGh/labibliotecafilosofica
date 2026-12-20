"""Convierte el texto OCR de un facsímil en PDF de la edición de Azcárate (1871-72) al formato de textos/.

python facsimil.py <pdf> <slug> --titulo "Crátilo" --cabecera "CRATILO Ó DE LA PROPIEDAD DE LOS NOMBRES."
                   --interlocutores "Sócrates,Hermógenes,Cratilo" --edicion "…" [--autor Platón]

Para los diálogos de Platón que Wikisource no tiene transcritos. El PDF trae una capa de texto OCR:
se quitan pies y números de página, se unen las palabras cortadas, se reconstruyen los párrafos
(una línea corta terminada en puntuación cierra párrafo) y las líneas en mayúsculas con el nombre de
quien habla se convierten en «speakers» (con corrección aproximada de los errores de OCR).
Después: textos/fichas/ocr_platon.py (correcciones de palabras) y lectura_antiguas.py.
"""
import argparse
import difflib
import json
import logging
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEXTS = ROOT / "textos"
FOOTER = re.compile(r"^Plat[oó]n, Obras completas, edici[oó]n de Patricio")
# Notas sueltas que no se detectan por la maquetación (se quita la línea que las contiene).
NOTE_LINES = ("Véase la descripción que de esta ceremonia",)
# Notas que ocupan el resto de la página sin separación visible: desde la línea que empieza así hasta el final.
NOTE_STARTS = ("este favor álos hombres menos",)
# Nombres que el OCR destrozó demasiado para reconocerlos por parecido.
ALIASES = {"MBfiBXKNBS": "Menexenes", "BP*US": "Hipias", "cimiAS": "Clinias", "Bíms": "Hipias", "Hrpus": "Hipias", "niPiAs": "Hipias"}
CAPS_LINE = re.compile(r"^[A-ZÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ0-9 ,—\.\-]{2,}[\.,]?[\s\.,]*$")


def page_rows(page):
    """Líneas de la página en orden visual (de arriba abajo), con su altura, sin el pie de la página."""
    chunks = {}
    def visit(text, cm, tm, fd, fs):
        if tm and text.strip():
            y = round(tm[5])
            key = next((k for k in chunks if abs(k - y) <= 2), y)
            chunks.setdefault(key, []).append((tm[4], text.replace("\n", "")))
    page.extract_text(visitor_text=visit)
    rows = [(y, "".join(t for _, t in parts).rstrip()) for y, parts in chunks.items() if y > 20]
    return sorted(rows, reverse=True)


def drop_notes(rows):
    """Quita las notas al pie: tras un salto mayor que el interlineado, líneas más juntas que las del texto."""
    import statistics
    gaps = [rows[i][0] - rows[i + 1][0] for i in range(len(rows) - 1)]
    for i, gap in enumerate(gaps):
        rest = gaps[i + 1:]
        if gap >= 15 and i >= 1 and (not rest or statistics.median(rest[:4]) <= 11.5):
            return rows[:i + 1]
    # Notas que siguen de la página anterior, sin raya: letra menor, así que más letras por línea.
    k = len(rows)
    while k > 1 and (len(rows[k - 1][1]) >= 60 or (k == len(rows) and len(rows[k - 1][1]) < 40)):
        k -= 1
    if len(rows) - k >= 3 and k > 3:
        return rows[:k]
    return rows


def pdf_lines(path):
    import pypdf
    logging.disable(logging.CRITICAL)
    lines = []
    for page in pypdf.PdfReader(path).pages:
        rows = [t for _, t in drop_notes(page_rows(page)) if t.strip() and not FOOTER.match(t.strip())
                and not any(n in t for n in NOTE_LINES)]
        cut = next((i for i, t in enumerate(rows) if t.strip().startswith(NOTE_STARTS)), None)
        rows = rows[:cut] if cut is not None else rows
        # Número de página (a veces con basura del OCR) en la primera línea.
        if rows and re.fullmatch(r"[\W\dIilS]{1,6}", rows[0].strip().replace(" ", "")) and re.search(r"\d", rows[0]):
            rows = rows[1:]
        lines += rows
    return lines


def speaker_of(line, names):
    text = re.sub(r"^[\W_]+|[\W_\d]+$", "", line.strip())
    if "—" in text or " " in text.strip():
        return None
    if text in ALIASES and ALIASES[text] in names:
        return ALIASES[text]
    letters = re.sub(r"[^A-Za-zÁÉÍÓÚÑáéíóúñ]", "", text)
    if not letters or len(text) > 16 or sum(c.isupper() for c in letters) / len(letters) < 0.35:
        return None
    match = difflib.get_close_matches(text.upper(), [n.upper() for n in names], n=1, cutoff=0.45)
    if not match:
        return None
    return next(n for n in names if n.upper() == match[0])


def convert(lines, names, heading, start_marker):
    width = statistics.median(len(l) for l in lines if len(l) > 20)
    blocks, speakers, buf, pending = [], {}, "", None

    def flush():
        nonlocal buf, pending
        text = re.sub(r"\s+", " ", buf).strip()
        text = re.sub(r"\s*[\(\[]\s*[\d]\s*[\)\]]", "", text)
        text = re.sub(r"TOMO [IVXLH1]+\.?\s*\d+\s*", "", text)
        text = re.sub(r"\s+([,;:\.\?\!»\)])", r"\1", text)
        if text:
            if pending:
                speakers[len(blocks)] = pending
                pending = None
            blocks.append("P|" + text)
        buf = ""

    stage = "titulo"
    for line in lines:
        s = line.strip()
        if stage == "titulo":
            if s.startswith("ARGUMENTO"):
                blocks.append("H|ARGUMENTO.")
                stage = "argumento"
            continue
        if stage == "argumento" and s.startswith(start_marker) and CAPS_LINE.match(s):
            flush()
            blocks.append("H|" + heading)
            stage = "cabecera"
            continue
        if stage == "cabecera":
            # Subtítulo y lista de personajes hasta el primer nombre que habla.
            if s.upper() == s and ("—" in s or "-" in s) and not speaker_of(s, names):
                blocks.append("S|Interlocutores: " + re.sub(r"\s*[-—]\s*", "—", s.rstrip(".")) + ".")
                stage = "dialogo"
                continue
            if (s.upper() == s or len(s) <= 3 or re.match(r"[óÓ] [A-ZÁÉÍÓÚ]", s)) and not speaker_of(s, names):
                continue
            stage = "dialogo"
        if re.fullmatch(r"T[oO][mM][oO][\w\.]*\s*\d+", s):
            continue
        if re.fullmatch(r"TOMO [IÍVXLH1]+\.?\s*\"?\d*", s):
            continue
        if stage == "dialogo" and (s.startswith("FIN D") or s == "ÍNDICE"):
            break
        if stage == "dialogo":
            name = speaker_of(s, names)
            if name:
                flush()
                pending = name
                continue
        soft = s.endswith("\xad") or (s.endswith("-") and not s.endswith("—"))
        piece = s.rstrip("\xad-") if soft else s + " "
        buf += piece
        if not soft and len(s) < width * 0.82 and re.search(r"[\.\?\!:»;]\s*$", s):
            flush()
    flush()
    return join_broken(blocks, speakers)


def join_broken(blocks, speakers):
    """Une al anterior un párrafo que empieza en minúscula sin cambio de interlocutor (corte de página)."""
    out, found = [], {}
    for i, block in enumerate(blocks):
        if (out and block.startswith("P|") and re.match(r"[a-záéíóúñ]", block[2:]) and i not in speakers
                and out[-1].startswith("P|")):
            sep = "" if out[-1].endswith("-") else " "
            out[-1] = out[-1].rstrip("-") + sep + block[2:]
            continue
        if i in speakers:
            found[len(out)] = speakers[i]
        out.append(block)
    return out, found


# Intervenciones cuyo nombre se perdió en el OCR: principio del párrafo → quién habla.
SPEAKER_FIXES = {"Mediante lo bello, SÍ.": "Hipias"}


def split_inline(blocks, speakers, names):
    """Separa el nombre en mayúsculas que quedó dentro de un párrafo («… ¿es algo en sí? HIPIAS. Seguramente.»)."""
    pattern = re.compile(r"\s+(" + "|".join(re.escape(n.upper()) for n in names) + r")\.[\s'`;:p\.]*(?=[¿¡A-ZÁÉÍÓÚ])")
    out, found = [], {}
    for i, block in enumerate(blocks):
        who = speakers.get(i) or next((v for k, v in SPEAKER_FIXES.items() if block[2:].startswith(k)), None)
        pieces = pattern.split(block[2:]) if block.startswith("P|") else [block[2:]]
        if who:
            found[len(out)] = who
        out.append(block[:2] + pieces[0].strip())
        for name, text in zip(pieces[1::2], pieces[2::2]):
            found[len(out)] = next(n for n in names if n.upper() == name)
            out.append("P|" + text.strip())
    return out, found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    parser.add_argument("slug")
    parser.add_argument("--titulo", required=True)
    parser.add_argument("--cabecera", required=True, help="título del diálogo tal como abre el texto")
    parser.add_argument("--inicio", required=True, help="primeras letras (mayúsculas) de la línea de título tras el argumento")
    parser.add_argument("--interlocutores", required=True)
    parser.add_argument("--autor", default="Platón")
    parser.add_argument("--ficha", default="")
    parser.add_argument("--traductor", default="Patricio de Azcárate")
    parser.add_argument("--edicion", required=True)
    args = parser.parse_args()
    names = [n.strip() for n in args.interlocutores.split(",")]
    blocks, speakers = convert(pdf_lines(args.pdf), names, args.cabecera, args.inicio.upper())
    blocks, speakers = split_inline(blocks, speakers, names)
    (TEXTS / f"{args.slug}.txt").write_text("\n".join(blocks), encoding="utf-8")
    import wikisource
    config = TEXTS / f"{args.slug}.json"
    meta = json.loads(config.read_text(encoding="utf-8")) if config.exists() else {}
    meta.update({
        "slug": args.slug, "title": args.titulo, "author": args.autor,
        "author_route": meta.get("author_route", "/libros-pdf-gratis/autores/platon/"),
        "book_route": args.ficha or meta.get("book_route") or f"/{args.slug}/",
        "translator": args.traductor, "edition": args.edicion, "source_url": "", "license": "Dominio público",
        "license_url": "", "speakers": {str(k): v for k, v in speakers.items()},
    })
    old = {c["slug"]: c for c in meta.get("chapters", [])}
    meta["chapters"] = wikisource.provisional_chapters(blocks, speakers)
    for chapter in meta["chapters"]:  # conserva títulos y resúmenes ya escritos
        if chapter["slug"] in old:
            chapter["title"], chapter["summary"] = old[chapter["slug"]]["title"], old[chapter["slug"]]["summary"]
    config.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    words = sum(len(b.split()) for b in blocks if b[:2] in ("P|", "V|"))
    print(f"{args.slug}: {len(blocks)} bloques, {words:,} palabras, {len(meta['chapters'])} partes, {len(speakers)} intervenciones")


if __name__ == "__main__":
    main()
