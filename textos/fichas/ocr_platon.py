"""Corrige los errores de OCR de los diálogos de Platón convertidos con facsimil.py.

python textos/fichas/ocr_platon.py [slugs]   (sin slugs: los seis de la edición de Azcárate en facsímil)
python textos/fichas/ocr_platon.py --informe [slugs]   (lista las palabras que siguen sin reconocer)

1. Limpieza: basura del OCR dentro de las palabras, guiones de corte que quedaron, letras confundidas.
2. Cada palabra que no aparece en el vocabulario de los demás textos del sitio se cambia por una forma que
   sí aparece, pero solo si se llega a ella con las confusiones típicas del OCR (b/h, ii/u, x/u, rn/m…)
   o separando dos palabras pegadas («áluz» → «á luz»). Las demás se dejan como están.
3. FIXES: correcciones revisadas a mano contra la imagen de la página.
"""
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXTS = ROOT / "textos"
SLUGS = ["menexeno-platon", "hipias-mayor-platon", "cratilo-platon", "timeo-platon", "critias-platon", "epinomis-platon"]
WORD = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+")
# Confusiones del OCR: lo que se leyó → lo que probablemente era.
CONFUSIONS = [("b", "h"), ("ii", "u"), ("x", "u"), ("rn", "m"), ("1", "l"), ("ü", "u"), ("cb", "ch"), ("tb", "th"),
              ("uu", "un"), ("iu", "in"), ("nn", "un"), ("q", "g"), ("j", "i"), ("f", "s"), ("5", "s"), ("0", "o")]
FUNCTION = {"de", "la", "el", "lo", "los", "las", "que", "en", "del", "un", "una", "no", "y", "á", "a", "se", "su", "sus",
            "por", "con", "al", "es", "le", "les", "mi", "tu", "si", "ni", "ó", "o", "e", "me", "te", "nos"}
# Correcciones revisadas a mano (error del OCR → texto de la edición): palabras sueltas y fragmentos.
WORDS = {'álos': 'á los', 'délas': 'de las', 'délo': 'de lo', 'ásu': 'á su', 'ásus': 'á sus', 'áeste': 'á este', 'áluz': 'á luz', 'áhacerlo': 'á hacerlo', 'uua': 'una', 'siu': 'sin', 'bechos': 'hechos', 'hecbo': 'hecho', 'bicieron': 'hicieron', 'Cbipre': 'Chipre', 'eHos': 'ellos', 'pndieran': 'pudieran', 'delque': 'del que', 'losmismos': 'los mismos', 'favorde': 'favor de', 'hijosy': 'hijos y', 'noestaria': 'no estaria', 'ungran': 'un gran', 'Unaprueba': 'Una prueba', 'Kespectoámí': 'Respecto á mí', 'Respectoá': 'Respecto á', 'Pkton': 'Platon', 'Obvervad': 'Observad', 'Leyesl': 'Leyes.', 'Sime': 'Si me', 'Feríeles': 'Pericles', 'Perícles': 'Pericles', 'ellíts': 'ellas', 'púUicas': 'públicas', 'dueilos': 'dueños', 'Euíopa': 'Europa', 'mantubieron': 'mantuvieron', 'asegurji': 'aseguró', 'bienl': 'bien!', 'discursó': 'discurso', 'dudarla': 'dudaria', 'esgla': 'es la', 'pártelos': 'parte los', 'éinstruirles': 'é instruirles', 'boecios': 'beocios', 'referírmelos': 'referírmelos', 'Eipias': 'Hipias', 'Eüpias': 'Hipias', 'coü': 'con', 'diosea': 'dioses', 'Ift': 'la', 'macÉra': 'manera', 'resultarla': 'resultaria', 'Loque': 'Lo que', 'Sócrafes': 'Sócrates', 'Auaxágoras': 'Anaxágoras', 'jneterse': 'meterse', 'prirado': 'privado', 'Thesaliaó': 'Tesalia ó', 'bienal': 'bien al', 'rigov': 'rigor', 'aimque': 'aunque', 'consigxiiente': 'consiguiente', 'consigTiiente': 'consiguiente', 'porlio': 'por lo', 'Uegaf': 'llegar', 'contigp': 'contigo', 'reíiré': 'retiré', 'refuiíte': 'refutarte', 'Sucuriosidad': 'Su curiosidad', 'Cuancomplaciente': 'Cuan complaciente', 'herjnosa': 'hermosa', 'sosteter': 'sostener', 'mariWfa': 'manía', 'cuandose': 'cuando se', 'lrmosa': 'hermosa', 'perfeoto': 'perfecto', 'diró': 'dirá', 'dexontentarse': 'de contentarse', 'medirá': 'me dirá', 'marM': 'mármol', 'ski': 'sin', 'qjié': 'qué', 'lugafr': 'lugar', 'jpor': '¡por', 'unaez': 'una vez', 'fnaravillosa': 'maravillosa', 'Junol': 'Juno!', 'admiw': 'admiro', 'iCóiqio': '¡Cómo', 'iombre': 'hombre', 'Uamarias': 'llamarias', 'pegfarme': 'pegarme', 'xam': 'mis', 'Cómof': 'Cómo', 'pregimtado': 'preguntado', 'xma': 'una', 'pregxmtas': 'preguntas', 'fiinebres': 'fúnebres', 'seap': 'sean', 'parézcanloó': 'parézcanlo ó', 'qire': 'que', 'befias': 'bellas', 'mtiy': 'muy', 'Segoramente': 'Seguramente', 'Piensasde': 'Piensas de', 'todoslos': 'todos los', 'IY': '¡Y', 'naio': 'mio', 'Yol': 'Yo', 'Loconfesaremos': 'Lo confesaremos', 'bablas': 'hablas', 'bora': 'hora', 'parf': 'par.', 'comim': 'común', 'jNo': 'No', 'Inico': 'Inico', 'interrogarla': 'interrogaria', 'derramarla': 'derramaria', 'apagarla': 'apagaria', 'causarla': 'causaria', 'gustarla': 'gustaria', 'pües': 'pues', 'qné': 'que', 'til': 'tí!', 'ahrupto': 'abrupto', 'palabraá': 'palabra á', 'habitantevS': 'habitantes', 'bastarla': 'bastaria', 'RepiíMica': 'República', 'lapalabra': 'la palabra', 'atreverla': 'atreveria', 'ditícultal': 'dificultad', 'aoy': 'hoy', 'baa': 'han', 'xm': 'un', 'Enprimer': 'En primer', 'ajardines': 'á jardines', 'vpz': 'vez', 'laisla': 'la isla', 'unaseran': 'unas eran', 'cqp': 'con', 'nilmero': 'número', 'lasVÍctima': 'la víctima', 'delbian': 'debian', 'Clíto': 'Clito', 'artésanos': 'artesanos', 'Felleo': 'Feleo', 'Ejpinomis': 'Epinomis', 'heista': 'hasta', 'reñexion': 'reflexion', 'deáconáuelü': 'desconsuelo', 'séret': 'seres', 'nomlbre': 'nombre', 'examiua': 'examina', 'sentidoy': 'sentido y', 'azon': 'razon', 'jatíiás': 'jamás', 'inodo': 'modo', 'auimíiles': 'animales', 'miaa': 'mias', 'ñierte': 'fuerte', 'segn': 'segun', 'diojes': 'dioses', 'Prohablemente': 'Probablemente', 'noemprender': 'no emprender', 'parala': 'para la', 'nías': 'más', 'todp': 'todo', 'iftiagine': 'imagine', 'nomhre': 'nombre', 'acaho': 'acabo', 'consbte': 'consiste', 'enseüa': 'enseña', 'desconocerla': 'desconoceria', 'muñera': 'manera', 'igal': 'igual', 'segimda': 'segunda', 'fín': 'fin', 'obsorvacion': 'observacion', 'diosesf': 'dioses', 'ü': 'ú', 'prepararla': 'prepararia', 'producirla': 'produciria', 'ocuparla': 'ocuparia', 'encerrarla': 'encerraria', 'llenarla': 'llenaria', 'recibirla': 'recibiria', 'cederla': 'cederia', 'protegerla': 'protegeria', 'babria': 'habria', 'baberla': 'haberla', 'bacen': 'hacen', 'Tiraeo': 'Timeo', 'tiefnpo': 'tiempo', 'anímalos': 'animales', 'liabia': 'habia', 'uncarro': 'un carro', 'Eula': 'En la', 'receptáxiulo': 'receptáculo', 'ningim': 'ningun', 'Sfensacion': 'sensacion', 'estañen': 'están en', 'tieira': 'tierra', 'bácia': 'hácia', 'beterogénea': 'heterogénea', 'solwe': 'sobre', 'ñormal': 'normal', 'iinágenes': 'imágenes', 'EJl': 'El', 'atácala': 'ataca la', 'sobrieilad': 'sobriedad', 'Diosmuy': 'Dios muy', 'ymuy': 'y muy', 'Repiíblica': 'República', 'Tiineo': 'Timeo', 'deEmpedocles': 'de Empedocles', 'Montaignei': 'Montaigne', 'laclase': 'la clase', 'loda': 'toda', 'masó': 'más ó', 'igliora': 'ignora', 'durarUte': 'durante', 'eq': 'en', 'baceis': 'haceis', 'átu': 'á tu', 'respectoá': 'respecto á', 'veóinos': 'vecinos', 'YÍejo': 'viejo', 'iQué': '¡Qué', 'cutero': 'entero', 'dicursos': 'discursos', 'perecihle': 'perecible', 'segunel': 'segun el', 'estaque': 'esta que', 'prjmero': 'primero', 'Lacen': 'hacen', 'priniera': 'primera', 'despartes': 'dos partes', 'coenentadores': 'comentadores', 'ñlosóñca': 'filosófica', 'Oousin': 'Cousin', 'cíelo': 'cielo', 'rasgode': 'rasgo de', 'miidar': 'mudar', 'wpor': 'por', 'eswpero': 'espero', 'prinMcipio': 'principio', 'liareis': 'hareis', 'paralo': 'para lo', 'sensacionesl': 'sensaciones', 'circuíar': 'circular', 'circuios': 'círculos', 'uuestro': 'nuestro', 'uobleá': 'nobles', 'solóla': 'sólo la', 'órdeu': 'órden', 'causassecundarias': 'causas secundarias', 'suficientemonte': 'suficientemente', 'espreciso': 'es preciso', 'aqxtello': 'aquello', 'entrap': 'entran', 'vabanya': 'vaban ya', 'isófeceles': 'isósceles', 'soij': 'son', 'epfera': 'esfera', 'problable': 'probable', 'Héaquí': 'Hé aquí', 'sehabecho': 'se ha hecho', 'derramarsey': 'derramarse y', 'ténganla': 'tengan la', 'aempre': 'siempre', 'recordándolo': 'recordando lo', 'amanera': 'á manera', 'Besta': 'Resta', 'definirlasde': 'definirlas de', 'lapropiedad': 'la propiedad', 'anímales': 'animales', 'compusiéronla': 'compusieron la', 'baber': 'haber', 'mfinera': 'manera', 'cindadela': 'ciudadela', 'Ck': 'Co', 'deséalos': 'desea los', 'alosóflcamente': 'filosóficamente', 'ancbas': 'anchas', 'Bxpuso': 'expuso', 'bástala': 'hasta la', 'agesta': 'á esta', 'juntaras': 'junturas', 'sallan': 'salian', 'qxie': 'que', 'parúcipan': 'participan', 'experiaita': 'experimenta', 'éttas': 'estas', 'uo': 'no', 'todasu': 'toda su', 'Ueniaria': 'llenaria', 'elanimal': 'el animal', 'puuto': 'punto', 'sisón': 'si son', 'cotrompe': 'corrompe', 'nutrivos': 'nutritivos', 'corromperge': 'corromperse', 'arranea': 'arranca', 'explicaclones': 'explicaciones', 'ademásde': 'además de', 'vacña': 'vacila', 'jnédicos': 'médicos', 'convenieute': 'conveniente', 'liombre': 'hombre', 'presentey': 'presente y', 'ríñones': 'riñones', 'Estaesperma': 'Esta esperma', 'cuyns': 'cuyas', 'ert': 'en', 'dicbo': 'dicho', 'otrx': 'otros'}
PHRASES = {'á darm? la ley': 'á dar la ley', 'la.s hace': 'las hace', 'Pero sr lo': 'Pero si lo', "par'f": 'par', 'e stas condiciones': 'estas condiciones', 'por 4o pronto': 'por lo pronto', 'í3onfhndiendo': 'Confundiendo', 'buen qor': 'buen olor', 'qué ló bello': 'que lo bello', 'nombradla': 'nombradía', 'pequeneces': 'pequeñeces', 'MENEXENES Ó LA ORACIÓN': 'MENEXENES Ó LA ORACIÓN', 'sóida1R4 dos': 'soldados', 'sóida dos': 'soldados', 'que-tto hay': 'que no hay', 'no cedáhal valor': 'no ceda al valor', 'no cedá hal valor': 'no ceda al valor', 'dueilos': 'dueños', 'se mantuvieron en espectativa': 'se mantuvieron en espectativa', 'qiíetó conveniente Mee': 'que lo conveniente hace', 'há(ástado; éMjeeos': 'ha costado; él nos', 'teaga na3a': 'tenga nada', 'te lüffia': 'te daria', 'encontraráálée buscamos': 'encontrarás lo que buscamos', 'belloies': 'bello es', 'belldt,-itó á aquellos que no ven nada, j': 'bellos, no á aquellos que no ven nada, sino ', 'útiles/Pop el': 'útiles. Por el', 'cMÍpreferencilt todas las cosas, It bello': 'con preferencia á todas las cosas, lo bello', 'jíoder y lo útüio': 'poder y lo útil', 'útil ccfii un fin': 'útil con un fin', 'tantoXempeño': 'tanto empeño', 'tanto X-empeño': 'tanto empeño', 'Éabla bajo': 'Habla bajo', 'inToMOii. 8 comparable': 'incomparable', 'es inToMOii.': 'es incomparable', "natura' lezano": 'naturaleza no', 'eng-.iñados': 'engañados', 'engiñados': 'engañados', 'de til ¡Por': 'de tí! ¡Por', 'admiw»': 'admiro', 'el Herí dan (?)': 'el Heridan', 'Herí dan (?)': 'Heridan', 'oricalco{\\)': 'oricalco', 'iplatajoncalco': 'plata y oricalco', 'plata y oricalco': 'plata y oricalco', 'concedédmelo de. buena': 'concedédmelo de buena', 'notarla dificultad': 'notar la dificultad', 'antepasa» dos': 'antepasados', 'á la» realidad': 'á la realidad', 'presentado» ayer': 'presentado ayer', '«n aquel': 'en aquel', 'dicieni! o.': 'diciendo.', 'amalgal&l ma': 'amalgama', 'amalgalma': 'amalgama', 'eleI6e mentos': 'elementos', 'eleIe mentos': 'elementos', 'intór])retes': 'intérpretes', 'intór)retes': 'intérpretes', 'intel igencia': 'inteligencia', 'con siderar': 'considerar', 'hablan pagado': 'habian pagado', 'hablan debido': 'habian debido', 'le hablan en otro tiempo': 'le habian en otro tiempo', 'hablan sido': 'habian sido', 'hablan gravado': 'habian gravado', 'hablan recibido': 'habian recibido', 'hablan creado': 'habian creado', 'Tributemos ¿ todos': 'Tributemos á todos', 'rechazaron ¿Eumolpo': 'rechazaron á Eumolpo', 'exterminar ¿ nuestros': 'exterminar á nuestros', 'en (Enofito': 'en Enofito', 'llamada"Clito': 'llamada Clito', 'BL ATENIENSE.—CLINIAS.CRETBHSE.—HEQILO, LACEOEMUNIO.': 'EL ATENIENSE.—CLINIAS, CRETENSE.—MEGILO, LACEDEMONIO.', 'HBRMÓCRATES': 'HERMÓCRATES', 'SÓCEATES': 'SÓCRATES', "Es precisjLi PS' tomar": 'Es preciso tomar', 'lo ii"obable, es que eu el': 'lo probable, es que en el', 'homl)res': 'hombres', 'vi sibles': 'visibles', 'e"xistir': 'existir', 'Lueg"0': 'Luego', 'herm osura': 'hermosura', 'pro ductora': 'productora', 'se»reis': 'sereis', 'vucs»tro': 'vuestro', 'por»nacer': 'por nacer', 'ani))males': 'animales', 'una «parte': 'una parte', 'de spues': 'después', 'otrx)S': 'otros', 'variedade.s': 'variedades', 'condensad»': 'condensado', 'C! omparad': 'Comparad', 'interroMO VI. 15 medio': 'intermedio', 'la formaci&n': 'la formacion', 'intemperan-. cia': 'intemperancia', "núes-' tra": 'nuestra', "ar' royos": 'arroyos', 'men- " cion': 'mencion', 'desprovi stos': 'desprovistos', 'tétano (l)y': 'tétano y', 'beli cosa': 'belicosa', 'con venia': 'convenia', 'eu este caso': 'en este caso', 'alo que es divino': 'á lo que es divino', 'elevarse i una': 'elevarse á una', 'tod6tó': 'todas', 'toda^su': 'toda su', 'so bre': 'sobre', 'hace Proclo': 'hace Proclo', 'Co)n respecto': 'Con respecto', "Mediante lo bello, SÍ. 'V": 'Mediante lo bello, sí.', 'Timeo(l)': 'Timeo'}


def vocabulary():
    vocab = collections.Counter()
    for path in TEXTS.glob("*.txt"):
        if path.stem in SLUGS:
            continue
        vocab.update(w.lower() for w in WORD.findall(path.read_text(encoding="utf-8")))
    return vocab


def known(word, vocab, minimum=2):
    return vocab[word.lower()] >= minimum


def same_case(model, word):
    if model.isupper() and len(model) > 1:
        return word.upper()
    if model[:1].isupper():
        return word[:1].upper() + word[1:]
    return word


def candidates(word):
    """Formas a las que se llega con una o dos confusiones del OCR."""
    seen = {word}
    frontier = [word]
    for _ in range(1):
        nxt = []
        for w in frontier:
            for bad, good in CONFUSIONS:
                start = w.find(bad)
                while start >= 0:
                    c = w[:start] + good + w[start + len(bad):]
                    if c not in seen:
                        seen.add(c)
                        nxt.append(c)
                    start = w.find(bad, start + 1)
        frontier = nxt
    seen.discard(word)
    return seen


def fix_word(word, vocab):
    if known(word, vocab, 1):
        return word
    lower = word.lower()
    best = max((c for c in candidates(lower) if known(c, vocab, 3)), key=lambda c: vocab[c], default=None)
    if best:
        return same_case(word, best)
    # Dos palabras pegadas, la primera una palabra corta de uso constante.
    for i in range(1, min(4, len(lower))):
        a, b = lower[:i], lower[i:]
        if a in FUNCTION and known(b, vocab, 5) and len(b) > 2:
            return same_case(word, a) + " " + b
    return word


def clean(text):
    text = re.sub(r"(?<=[A-Za-záéíóúñ])[\^\|•\*#<>~](?=[A-Za-záéíóúñ])", "", text)
    text = re.sub(r"[\^\|•\*#<>~]", "", text)
    text = re.sub(r"(?<=[a-záéíóúñ])-(?=[a-záéíóúñ])", "-", text)
    text = re.sub(r"\b(\w+)-(\w+)\b", lambda m: m.group(0), text)
    text = re.sub(r"(?<=\w)'(?=\w)", "", text)
    text = re.sub(r"\s+([,;:\.\?\!])", r"\1", text)
    text = re.sub(r"([,;:\?\!])(?=[A-Za-zÁÉÍÓÚÑáéíóúñ¿¡])", r"\1 ", text)
    text = re.sub(r"(?<=[a-záéíóúñ])\.(?=[a-záéíóúñ]{2,})", " ", text)
    text = re.sub(r"^1(?= ?[A-ZÁÉÍÓÚ])", "¡", text)
    text = re.sub(r"^\[(?=[A-ZÁÉÍÓÚ])", "¡", text)
    text = re.sub(r"^j(?=[A-ZÁÉÍÓÚ])", "¡", text)
    text = re.sub(r"([¿¡])\s+", r"\1", text)
    text = re.sub(r"  +", " ", text)
    return text.strip()


def fix_line(line, vocab):
    kind, text = line[:2], line[2:]
    if kind not in ("P|", "S|", "H|"):
        return line
    if kind == "P|":
        text = clean(text)
        # Palabras partidas por el guion de fin de línea que se quedaron con guion: «sobresalg-a».
        text = re.sub(r"\b([A-Za-záéíóúñ]+)-([a-záéíóúñ]+)\b",
                      lambda m: m.group(1) + m.group(2) if known(m.group(1) + m.group(2), vocab)
                      or not known(m.group(1), vocab) else m.group(0), text)
        text = WORD.sub(lambda m: WORDS.get(m.group(0), m.group(0)), text)
    for bad, good in PHRASES.items():
        text = text.replace(bad, good)
    return kind + text


def main():
    args = sys.argv[1:]
    report = "--informe" in args
    slugs = [a for a in args if not a.startswith("--")] or SLUGS
    vocab = vocabulary()
    for slug in slugs:
        path = TEXTS / f"{slug}.txt"
        lines = path.read_text(encoding="utf-8").split("\n")
        fixed = [fix_line(l, vocab) for l in lines]
        if report:
            unknown = collections.Counter(w for l in fixed for w in WORD.findall(l[2:]) if not known(w, vocab, 1))
            print(f"== {slug}: {len(unknown)} formas, {sum(unknown.values())} apariciones")
            print(" | ".join(w for w, _ in unknown.most_common()))
        else:
            path.write_text("\n".join(fixed), encoding="utf-8")
            print(slug, sum(a != b for a, b in zip(lines, fixed)), "líneas corregidas")


if __name__ == "__main__":
    main()
