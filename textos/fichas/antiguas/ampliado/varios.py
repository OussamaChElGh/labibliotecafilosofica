"""Ampliación de las fichas de Platón, Kant y otras obras (ampliar_fichas.py)."""

CONTEXTO_PLATON = ("Platón (c. 427-347 a. C.) escribió casi toda su obra en forma de diálogo, con Sócrates como protagonista "
                   "de la mayoría. Los estudiosos dividen los diálogos en tres etapas: los de juventud, que discuten una virtud "
                   "sin llegar a una definición; los de madurez, donde aparece la teoría de las Ideas; y los de vejez, más "
                   "técnicos, en los que Sócrates pierde protagonismo.")

AMPLIA = {
    "/timeo-platon/": dict(
        contexto=[CONTEXTO_PLATON + " El Timeo pertenece a la última etapa."],
        claves=["El Timeo es el único gran diálogo de Platón dedicado a la naturaleza. El astrónomo Timeo explica cómo un artesano divino, el demiurgo, ordenó el caos mirando a las Ideas eternas, y cómo hizo el alma del mundo, los astros, los cuatro elementos y el cuerpo humano.",
                "Platón presenta su explicación como un «relato verosímil», no como ciencia segura. Fue el diálogo platónico más leído en la Edad Media, a través de la traducción latina de Calcidio, y marcó la cosmología hasta el Renacimiento."],
        faq=[("¿Qué es el demiurgo?", "El artesano divino del Timeo que da forma al universo tomando como modelo las Ideas. No crea de la nada, sino que ordena una materia caótica."),
             ("¿Qué son los sólidos platónicos?", "Los cinco poliedros regulares. En el Timeo, cuatro de ellos forman los elementos: el cubo la tierra, el tetraedro el fuego, el octaedro el aire y el icosaedro el agua.")]),
    "/critias-platon/": dict(
        claves=["El Critias continúa el Timeo y debía contar la guerra entre la Atenas primitiva, una ciudad ideal parecida a la de La República, y la Atlántida, un imperio rico y poderoso más allá de las columnas de Hércules.",
                "Platón describe con detalle la isla, sus anillos de agua y tierra, sus templos y su organización política, y cuenta cómo sus habitantes se volvieron soberbios. El texto se interrumpe justo cuando Zeus reúne a los dioses para castigarlos."],
        faq=[("¿Qué otro diálogo menciona la Atlántida?", "El Timeo, donde Critias cuenta por primera vez la historia, que Solón habría oído a unos sacerdotes egipcios.")]),
    "/cratilo-platon/": dict(
        contexto=[CONTEXTO_PLATON + " El Crátilo suele situarse al comienzo de la madurez."],
        claves=["El diálogo enfrenta dos posiciones sobre los nombres: Crátilo cree que cada cosa tiene un nombre correcto por naturaleza; Hermógenes, que los nombres son pura convención. Sócrates examina ambas con una larga serie de etimologías, a veces serias y a veces cómicas.",
                "La conclusión es que no se puede conocer la realidad a través de las palabras, sino estudiando las cosas mismas. Es el primer texto de filosofía del lenguaje de Occidente."],
        faq=[("¿Por qué se considera el Crátilo el origen de la filosofía del lenguaje?", "Porque es el primer texto que se pregunta de forma sistemática si las palabras tienen una relación natural con lo que nombran o si son convenciones.")]),
    "/hipias-mayor-platon/": dict(
        contexto=[CONTEXTO_PLATON + " El Hipias mayor es un diálogo de juventud."],
        claves=["Sócrates pregunta al sofista Hipias, vanidoso y seguro de sí, qué es lo bello. Hipias responde con ejemplos, una joven hermosa, el oro, una vida próspera, y Sócrates muestra que ninguno sirve como definición.",
                "El diálogo termina sin respuesta, con la frase «lo bello es difícil». Es un ejemplo perfecto del método socrático y una de las primeras reflexiones sobre estética."],
        faq=[("¿Quién era Hipias de Élide?", "Un sofista famoso por su memoria y sus conocimientos enciclopédicos, que cobraba por enseñar y se presentaba como experto en todo.")]),
    "/menexeno-platon/": dict(
        contexto=[CONTEXTO_PLATON + " El Menéxeno es de juventud y uno de los más breves."],
        claves=["Sócrates recita un discurso fúnebre en honor de los atenienses muertos en la guerra que dice haber aprendido de Aspasia, la compañera de Pericles. El discurso elogia a Atenas según las reglas del género y repasa su historia de forma muy favorable.",
                "Muchos lectores ven en el Menéxeno una parodia: Platón se burla de la retórica patriótica, que adorna los hechos y halaga al público. Incluye además un anacronismo, ya que menciona hechos posteriores a la muerte de Sócrates."],
        faq=[("¿Quién era Aspasia?", "Una mujer de Mileto, culta e influyente, compañera de Pericles. Platón la presenta, quizá con ironía, como maestra de retórica de Sócrates.")]),
    "/epinomis-platon/": dict(
        contexto=[CONTEXTO_PLATON + " El Epínomis se presenta como continuación de Las leyes, el último diálogo de Platón."],
        claves=["Los personajes de Las leyes, un ateniense, un cretense y un espartano, se preguntan qué conocimiento hace sabio al hombre. La respuesta es la astronomía, unida a las matemáticas, porque el orden de los astros revela la inteligencia divina.",
                "El diálogo propone una religión astral, en la que los astros son dioses visibles. Por su estilo, muchos estudiosos lo atribuyen a Filipo de Opunte, discípulo de Platón."],
        faq=[("¿Qué ciencia es la más alta según el Epínomis?", "La astronomía, que estudia el movimiento ordenado de los astros y conduce a la piedad y a la sabiduría.")]),
    "/critica-de-la-razon-pura-immanuel-kant-pdf/": dict(
        contexto=["Kant publicó la Crítica de la razón pura en 1781, con 57 años, tras más de diez de trabajo. Se propuso responder al escepticismo de Hume, que le había despertado de su «sueño dogmático», y resolver la disputa entre racionalistas y empiristas."],
        claves=["La obra se divide en una Estética trascendental, que estudia el espacio y el tiempo como formas de la sensibilidad; una Analítica, que expone las categorías del entendimiento; y una Dialéctica, que muestra las ilusiones de la razón cuando quiere conocer el alma, el mundo como totalidad o Dios.",
                "La conclusión es que solo conocemos los fenómenos, las cosas tal como se nos aparecen, y no las cosas en sí. La metafísica tradicional no puede ser ciencia, pero sus preguntas tienen sentido en el terreno práctico, el de la moral."],
        faq=[("¿Qué diferencia hay entre fenómeno y cosa en sí?", "El fenómeno es la cosa tal como la conocemos, a través de nuestra sensibilidad y nuestro entendimiento. La cosa en sí es lo que sería con independencia de nosotros, y no podemos conocerla.")]),
    "/kant-respuesta-a-que-es-la-ilustracion/": dict(
        contexto=["Kant publicó el artículo en diciembre de 1784 en la revista Berlinische Monatsschrift, en respuesta a la pregunta que había lanzado un pastor en esa misma revista. Era la época de Federico II de Prusia, al que Kant elogia por permitir la libertad de pensamiento."],
        claves=["El texto empieza con una definición famosa: la Ilustración es la salida del hombre de su minoría de edad, de la que él mismo es culpable. No se trata de falta de inteligencia, sino de pereza y cobardía para pensar sin la guía de otros.",
                "Kant distingue entre vivir en una época ilustrada, que aún no ha llegado, y en una época de Ilustración, en camino. La condición es la libertad de hacer un uso público de la razón."],
        faq=[("¿Por qué Kant habla de «minoría de edad»?", "Porque describe la situación de quien deja que otros, el libro, el confesor o el médico, piensen por él, como un niño bajo tutela.")]),
    "/cantar-de-mio-cid-pdf/": dict(
        contexto=["El Cantar se conserva en un único manuscrito copiado en el siglo XIV a partir de un texto fechado en 1207 por un tal Per Abbat. Narra hechos de Rodrigo Díaz de Vivar, que vivió en el siglo XI, y es el primer gran poema de la literatura española."],
        claves=["El poema tiene dos movimientos: el destierro del Cid y la recuperación de su honra con sus victorias, y la afrenta de Corpes, cuando los infantes de Carrión maltratan a sus hijas, que termina en un juicio ante el rey y en el triunfo final.",
                "A diferencia de otras epopeyas, el héroe es realista y humano: llora al dejar a su familia, es astuto, generoso y respetuoso con el rey. Los versos irregulares y la rima asonante muestran su origen oral, pensado para ser recitado por juglares."],
        faq=[("¿Dónde se conserva el manuscrito del Cantar de mio Cid?", "En la Biblioteca Nacional de España, en Madrid."),
             ("¿Qué es la afrenta de Corpes?", "El episodio en el que los infantes de Carrión, casados con las hijas del Cid, las azotan y las abandonan en el robledal de Corpes para vengarse de las burlas sufridas.")]),
    "/la-historia-de-genji-pdf-murasaki-shikibu/": dict(
        contexto=["Murasaki Shikibu era una dama de la corte imperial de Heian, la actual Kioto, al servicio de la emperatriz Shōshi. Escribió la obra a principios del siglo XI, en una época en que las mujeres de la corte escribían en japonés y los hombres en chino."],
        claves=["La novela sigue la vida del príncipe Genji, hijo de un emperador apartado de la sucesión, sus amores, su exilio y su regreso, y continúa con sus descendientes después de su muerte. Retrata con detalle la vida de la corte, sus ritos, sus poemas y sus jerarquías.",
                "Su tema de fondo es la fugacidad de las cosas, lo que los japoneses llaman mono no aware: la emoción ante la belleza que pasa. Es una novela psicológica escrita mil años antes que la novela europea moderna."],
        faq=[("¿Qué significa mono no aware?", "La sensibilidad ante lo efímero: la tristeza y la belleza de saber que todo pasa. Es una idea central de La historia de Genji y de la estética japonesa.")]),
    "/santo-tomas-de-aquino-el-credo/": dict(
        contexto=["Tomás de Aquino predicó estos sermones en Nápoles en la Cuaresma de 1273, pocos meses antes de dejar de escribir. Los pronunció en dialecto napolitano ante el pueblo, y sus oyentes los pusieron por escrito en latín."],
        claves=["Tomás comenta uno por uno los artículos del Credo de los apóstoles, de la creación a la vida eterna. Explica cada verdad de fe con argumentos sencillos y la aplica a la vida diaria.",
                "Frente a la Suma teológica, pensada para estudiantes de teología, El Credo muestra al Tomás predicador, que adapta su pensamiento a un público sin formación."],
        faq=[("¿Cuántos artículos tiene el Credo según Tomás de Aquino?", "Los divide en doce, según la tradición de que cada uno de los doce apóstoles aportó uno.")]),
    "/karl-marx-friederich-engels-cartas-sobre-las-ciencias-de-la-naturaleza-y-las-matematicas/": dict(
        contexto=["Marx y Engels se escribieron durante casi cuarenta años, sobre todo cuando Marx vivía en Londres y Engels en Mánchester. En sus cartas aparece todo: política, economía, enfermedades, dinero y también las ciencias de su tiempo."],
        claves=["La selección reúne cartas sobre química, física, biología y matemáticas. Comentan con entusiasmo El origen de las especies de Darwin, discuten la termodinámica y la teoría celular y buscan en las ciencias una confirmación de la dialéctica.",
                "Engels desarrolló estas ideas en la Dialéctica de la naturaleza y el Anti-Dühring. Marx, por su parte, dedicó sus últimos años a estudiar el cálculo diferencial, en unos manuscritos matemáticos publicados en el siglo XX."],
        faq=[("¿Qué pensaban Marx y Engels de Darwin?", "Lo admiraban. Marx escribió que El origen de las especies daba una base en las ciencias naturales a su concepción de la lucha de clases en la historia.")]),
    "/cien-anos-de-soledad-pdf-gabriel-garcia-marquez/": dict(
        contexto=["García Márquez escribió la novela en México, entre 1965 y 1966, tras años de intentar contar la historia del pueblo de su infancia, Aracataca. Se publicó en Buenos Aires en 1967 y fue el gran éxito del boom latinoamericano. El autor recibió el premio Nobel en 1982."],
        claves=["La novela cuenta siete generaciones de los Buendía en Macondo, desde su fundación hasta su desaparición. Los nombres se repiten, José Arcadio y Aureliano, y con ellos los rasgos y los errores, como si el tiempo diera vueltas en círculo.",
                "Detrás de lo maravilloso hay historia real de Colombia: las guerras civiles entre liberales y conservadores, la llegada de la compañía bananera y la matanza de los trabajadores en 1928."],
        faq=[("¿Por qué la ficha no ofrece Cien años de soledad completo?", "Porque es una obra protegida por derechos de autor. La biblioteca ofrece un resumen, el análisis y enlaces a ediciones en papel."),
             ("¿Cuál es la primera frase de Cien años de soledad?", "Empieza con el coronel Aureliano Buendía frente al pelotón de fusilamiento, recordando la tarde en que su padre lo llevó a conocer el hielo.")]),
    "/fervor-de-buenos-aires-pdf-jorge-luis-borges/": dict(
        contexto=["Borges volvió a Buenos Aires en 1921 tras siete años en Europa y publicó Fervor de Buenos Aires en 1923, en una edición de unos trescientos ejemplares pagada por su padre. Lo corrigió muchas veces en ediciones posteriores."],
        claves=["Los poemas recorren los barrios, los patios, las calles del sur y los atardeceres de una ciudad todavía de casas bajas. Borges busca en esos lugares un pasado criollo y una forma de pertenencia.",
                "Aparecen ya temas de toda su obra: el tiempo, la memoria, la muerte y la identidad. Borges dijo que nunca había dejado de escribir ese primer libro."],
        faq=[("¿Por qué la ficha no ofrece el libro completo?", "Fervor de Buenos Aires sigue protegido por derechos de autor. Aquí encontrarás su resumen, el contexto y enlaces a ediciones en papel.")]),
    "/the-ones-who-walk-away-from-omelas-pdf-ursula-k-le-guin/": dict(
        contexto=["Ursula K. Le Guin publicó el relato en 1973. Dijo haberse inspirado en una idea de William James, que planteaba si aceptaríamos la felicidad de millones a cambio del sufrimiento de un solo ser, y tomó el nombre de Omelas de una señal de tráfico de Salem, Oregón, leída al revés."],
        claves=["La narradora describe una ciudad perfecta e invita al lector a imaginarla a su gusto. Después revela su secreto: la felicidad de todos depende de un niño encerrado en un sótano, en la miseria. Todos lo saben, y casi todos lo aceptan.",
                "El relato no da respuestas: termina con quienes se marchan de Omelas hacia un lugar que no sabemos describir. Se usa a menudo en clases de ética para discutir el utilitarismo y la responsabilidad colectiva."],
        faq=[("¿Qué relación tiene Omelas con el utilitarismo?", "Plantea su problema más incómodo: si se puede justificar el sufrimiento de un inocente cuando produce la mayor felicidad para el mayor número.")]),
    "/the-secret-life-of-walter-mitty-pdf-james-thurber/": dict(
        contexto=["James Thurber publicó el relato en la revista The New Yorker en 1939. Tuvo tanto éxito que «Walter Mitty» se usa en inglés para nombrar a alguien que vive en sus fantasías."],
        claves=["Walter Mitty acompaña a su mujer a hacer recados y, a cada paso, se evade en ensoñaciones heroicas: es piloto de hidroavión, cirujano, acusado en un juicio, capitán de bombardero. La vuelta a la realidad es siempre una pequeña humillación.",
                "El humor esconde una reflexión sobre la frustración de la vida cotidiana y el refugio de la imaginación. El final, frente a un pelotón imaginario, mezcla la ironía con cierta dignidad."],
        faq=[("¿Cuántas fantasías tiene Walter Mitty en el relato?", "Cinco: el piloto, el cirujano, el acusado en el juicio, el capitán de aviación y, al final, el hombre ante el pelotón de fusilamiento.")]),
    "/the-yellow-wallpaper-pdf-charlotte-perkins-gilman/": dict(
        contexto=["Charlotte Perkins Gilman publicó el relato en 1892. Ella misma había sufrido una depresión tras el parto y recibió la «cura de reposo» del doctor Silas Weir Mitchell, que le prohibió escribir. El relato fue su respuesta."],
        claves=["La narradora, encerrada por su marido médico en una habitación con un papel pintado amarillo, escribe a escondidas un diario. Poco a poco ve en el papel una mujer atrapada detrás de los dibujos y acaba identificándose con ella.",
                "Es un clásico del relato de terror psicológico y de la literatura feminista: muestra cómo la medicina y el matrimonio de su época podían convertir el cuidado en encierro."],
        faq=[("¿Por qué El papel pintado amarillo es un texto feminista?", "Porque denuncia el trato médico de las mujeres, el paternalismo del marido y la prohibición de escribir, que conducen a la protagonista a la locura.")]),
    "/cat-person-pdf-kristen-roupenian/": dict(
        contexto=["Kristen Roupenian publicó el relato en The New Yorker en diciembre de 2017, en pleno movimiento #MeToo. Se convirtió en uno de los textos más leídos de la historia de la revista y la autora firmó después un contrato millonario para un libro de cuentos, You Know You Want This (2019)."],
        claves=["Margot, una estudiante de veinte años, empieza una relación con Robert, un hombre mayor que conoce en el cine donde trabaja. Casi todo ocurre por mensajes de texto, y el relato muestra cómo Margot construye una imagen de él que no coincide con la realidad.",
                "La escena central, una relación sexual que Margot no desea pero no se atreve a detener, abrió un debate enorme sobre el consentimiento, la incomodidad y las citas en la era digital."],
        faq=[("¿Por qué la ficha no ofrece el relato completo?", "Cat Person está protegido por derechos de autor. Aquí encontrarás su resumen, los personajes y el contexto del debate que provocó.")]),
}
