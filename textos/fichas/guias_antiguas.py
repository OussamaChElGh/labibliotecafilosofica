"""Guía de lectura (/leer/<slug>/resumen/) para las fichas heredadas que ahora tienen lectura online.

python textos/fichas/guias_antiguas.py [slugs]   (después de lectura_antiguas.py; desde la raíz del repositorio)

Escribe la clave `guide` del JSON con lo que ya existe: el resumen, los personajes, las ideas y las preguntas de
la ficha; los «Claves de lectura» y el contexto de textos/fichas/antiguas/ampliado/*.py; el resumen de cada
capítulo y tres frases literales del texto, repartidas por la obra. No sobrescribe una guía hecha a mano
(sin la marca `auto`).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXTS = ROOT / "textos"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ampliar_fichas import EXTRA, load  # noqa: E402
from lectura_antiguas import BOOKS  # noqa: E402

SLUGS = ["discurso-del-metodo-descartes", "voltaire-el-ingenuo",
         "voltaire-el-hombre-de-los-cuarenta-escudos", "voltaire-la-princesa-de-babilonia", "robinson-crusoe-defoe",
         "voltaire-la-henriada"]
KEYWORDS = re.compile(r"(?i)\b(raz[oó]n|verdad|virtud|libertad|felicidad|feliz|naturaleza|hombres?|Dios|ley|"
                      r"juicio|pensar|pienso|entendimiento|amor|fortuna|esp[ií]ritu|alma|soledad|ilustraci[oó]n)\b")


# Frases elegidas a mano (literales de la traducción publicada); las automáticas solo completan hasta tres.
QUOTES = {
    "discurso-del-metodo-descartes": [
        "El buen sentido es lo que mejor repartido está entre todo el mundo, pues cada cual piensa que posee tan buena "
        "provisión de él, que aun los más descontentadizos respecto a cualquier otra cosa, no suelen apetecer más del que ya tienen.",
        "Mi tercera máxima fue procurar siempre vencerme a mí mismo antes que a la fortuna, y alterar mis deseos antes que el orden del mundo",
        "observando que esta verdad: «yo pienso, luego soy», era tan firme y segura que las más extravagantes suposiciones "
        "de los escépticos no son capaces de conmoverla",
    ],
    "voltaire-el-ingenuo": [
        "Era el señor Gordon un anciano robusto y sereno que sabía dos cosas muy arduas: llevar con paciencia la adversidad y consolar a los desgraciados.",
        "Luego leyó el primer tomo de la Investigación de la verdad, y esta nueva luz alumbró su inteligencia.",
        "Es un absurdo, y un agravio al linaje humano, es una injuria al Ser infinito y supremo decir que haya una sola "
        "verdad esencial para el hombre que Dios haya escondido.",
    ],
    "voltaire-el-hombre-de-los-cuarenta-escudos": [
        "Quiero que sepa el universo que tengo una tierra que me valdría cuarenta escudos limpios si no fuese por los tributos que paga.",
    ],
    "voltaire-la-princesa-de-babilonia": [
        "Toda la noche se le fue hablando de Amazan, a quien no llamaba más que \"su pastor\"; y desde entonces muchas "
        "naciones emplean promiscuamente los nombres de pastor y de amante para significar una misma cosa.",
    ],
    "robinson-crusoe-defoe": [
        "Ante todo le hice saber que su nombre sería Viernes, ya que en este día lo salvé de la muerte y me pareció adecuado nombrarlo así.",
    ],
    "voltaire-la-henriada": ["El héroe canto, que reinó en la Francia"],
}


def chosen_quotes(meta, blocks):
    out = []
    for text in QUOTES.get(meta["slug"], []):
        chapter = next((c for c in meta["chapters"] if text in " ".join(blocks[c["start"]:c["end"] + 1])), None)
        if not chapter:
            raise SystemExit(f"Frase no encontrada en {meta['slug']}: {text[:60]}…")
        out.append({"text": text, "chapter": chapter["slug"], "by": meta["author"]})
    return out


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.;!?])\s+(?=[A-ZÁÉÍÓÚÑ¡¿])", text)]


def pick_quotes(meta, blocks, n=3):
    """Una frase por tramo de la obra: completa, de 80 a 230 caracteres, sin diálogo y con alguna palabra de peso."""
    chapters = meta["chapters"]
    quotes = []
    for part in range(n):
        group = chapters[part * len(chapters) // n:(part + 1) * len(chapters) // n] or chapters[-1:]
        best = None
        for chapter in group:
            lines = blocks[chapter["start"]:chapter["end"] + 1]
            verse = [l[2:] for l in lines if l.startswith("V|")]
            if verse:  # poema: un verso completo y con sentido
                candidates = [v.strip() for v in verse if 40 <= len(v.strip()) <= 120 and v.strip()[-1:] in ".;!?"]
            else:
                candidates = [s for l in lines if l.startswith("P|") for s in sentences(l[2:])
                              if 80 <= len(s) <= 230 and s[-1:] in ".!?" and not s.startswith(("—", "-", "«"))
                              and not re.search(r"\d[.,]?$", s) and not re.match(r"[^,.]{0,40}:", s)]
            scored = [(len(KEYWORDS.findall(c)), -abs(len(c) - 150), c) for c in candidates if KEYWORDS.search(c)]
            if scored:
                top = max(scored)
                if not best or top[:2] > best[0][:2]:
                    best = (top, chapter["slug"])
        if best and all(q["text"] != best[0][2] for q in quotes):
            quotes.append({"text": best[0][2], "chapter": best[1], "by": meta["author"]})
    return quotes


def merge_quotes(chosen, auto, n=3):
    """Las elegidas primero; las automáticas, de capítulos distintos, hasta llegar a n."""
    used = {q["chapter"] for q in chosen}
    for quote in auto:
        if len(chosen) >= n:
            break
        if quote["chapter"] not in used:
            chosen.append(quote)
            used.add(quote["chapter"])
    return chosen


def guide_for(slug, conf, extra):
    meta = json.loads((TEXTS / f"{slug}.json").read_text(encoding="utf-8"))
    blocks = (TEXTS / f"{slug}.txt").read_text(encoding="utf-8").split("\n")
    ficha, title, author = meta["ficha"], meta["title"], meta["author"]
    count, unit = len(meta["chapters"]), conf["unidad"]
    characters = [{"name": name, "text": text} for name, text in ficha.get("personajes", [])]
    if not characters:  # ensayos: quien habla es el autor
        characters = [{"name": author, "text": f"Autor de {title} ({ficha['año']}); el texto está escrito en primera persona."},
                      {"name": meta.get("translator", ""), "text": f"Traductor de esta edición ({meta.get('edition', '')})."}]
        characters = [c for c in characters if c["name"]]
    ideas = [{"title": "Ideas principales", "text": " ".join(ficha["ideas"])}]
    ideas += [{"title": f"Contexto de {title}", "text": p} for p in extra.get("contexto", [])]
    ideas += [{"title": "Claves de lectura" if i == 0 else "Para leerla hoy", "text": p}
              for i, p in enumerate(extra.get("claves", []))]
    faq = [{"q": q, "a": a} for q, a in ficha["faq"]] + [{"q": q, "a": a} for q, a in extra.get("faq", [])]
    faq.append({"q": f"¿Cuántas {unit} tiene {title}?",
                "a": f"Nuestra edición digital de {title} tiene {count} {unit}, que pueden leerse online una a una o "
                     f"descargarse completas en PDF y EPUB, gratis y sin registro."})
    seen, unique = set(), []
    for item in faq:
        if item["q"] not in seen:
            seen.add(item["q"])
            unique.append(item)
    by_chapter = "por capítulos" if unit == "capítulos" else f"por {unit}"
    return meta, {
        "auto": True,
        "seo_title": f"{title} de {author}: resumen {by_chapter}, ideas y análisis",
        "description": (f"Resumen de {title} de {author} ({count} {unit}): de qué trata, recorrido {by_chapter}, "
                        f"ideas clave, frases destacadas y lectura completa gratis."),
        "short": ficha["resumen"][0],
        "intro": "".join(f"<p>{p}</p>" for p in ficha["resumen"]),
        "chapters": {c["slug"]: c["summary"] for c in meta["chapters"] if c.get("summary")},
        "characters": characters,
        "ideas": ideas,
        "quotes": merge_quotes(chosen_quotes(meta, blocks), pick_quotes(meta, blocks)),
        "faq": unique,
    }


def main():
    extras = load(EXTRA, "AMPLIA")
    for slug in sys.argv[1:] or SLUGS:
        conf = BOOKS[slug]
        meta, guide = guide_for(slug, conf, extras.get(conf["route"], {}))
        if meta.get("guide") and not meta["guide"].get("auto"):
            print("guía hecha a mano, no se toca:", slug)
            continue
        meta["guide"] = guide
        (TEXTS / f"{slug}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(slug, len(guide["quotes"]), "frases:", " | ".join(q["text"][:70] for q in guide["quotes"]))


if __name__ == "__main__":
    main()
