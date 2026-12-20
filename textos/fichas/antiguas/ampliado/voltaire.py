"""Ampliación de las fichas de Voltaire (ampliar_fichas.py)."""

CONTEXTO_CUENTOS = ("Voltaire (1694-1778) escribió sus cuentos filosóficos como armas ligeras de la Ilustración: historias breves, "
                    "llenas de viajes, exotismo y humor, que le permitían atacar el fanatismo, la intolerancia y los abusos del "
                    "poder sin escribir un tratado. Muchos se publicaron de forma anónima para esquivar la censura.")

AMPLIA = {
    "/voltaire-el-ingenuo/": dict(
        contexto=[CONTEXTO_CUENTOS],
        claves=["El ingenuo usa el recurso de la mirada extranjera: un joven criado lejos de Europa ve con ojos nuevos lo que los franceses consideran normal. Lo que resulta ridículo no es él, sino las costumbres, los trámites y los dogmas que se encuentra.",
                "A diferencia de Cándido, el cuento se vuelve trágico al final. La muerte de la señorita de Saint-Yves muestra que la crítica de Voltaire no es solo un juego: el poder arbitrario destruye vidas reales."],
        faq=[("¿Por qué el protagonista se llama el Ingenuo?", "Porque siempre dice lo que piensa y hace lo que cree justo, sin conocer las convenciones de la sociedad francesa.")]),
    "/voltaire-la-princesa-de-babilonia/": dict(
        contexto=[CONTEXTO_CUENTOS],
        claves=["El viaje de Formosante sirve a Voltaire para pasar revista a Europa: elogia la tolerancia de Inglaterra y las reformas de Rusia, y se burla de la Inquisición española y de la corte de Roma.",
                "Es uno de sus cuentos más fantásticos, con un ave fénix que habla y un pueblo utópico de pastores vegetarianos, los gangáridas, que respetan a los animales."],
        faq=[("¿Quiénes son los gangáridas?", "El pueblo utópico de Amazán, a orillas del Ganges, que vive en paz, no come carne y considera a los animales como hermanos.")]),
    "/voltaire-el-hombre-de-los-cuarenta-escudos/": dict(
        contexto=[CONTEXTO_CUENTOS],
        claves=["El protagonista es un hombre corriente que vive con una renta de cuarenta escudos al año, la media de lo que producía Francia por habitante. A través de sus preguntas Voltaire discute los impuestos, la población, la agricultura y la riqueza de las naciones.",
                "Es el cuento más económico de Voltaire, una sátira de los fisiócratas, que querían un impuesto único sobre la tierra, y una reflexión sobre la desigualdad."],
        faq=[("¿Por qué es interesante El hombre de los cuarenta escudos hoy?", "Porque discute con humor problemas que siguen vivos: quién paga los impuestos, cómo se reparte la riqueza y qué hace un gobierno con lo que recauda.")]),
    "/voltaire-el-toro-blanco/": dict(
        contexto=[CONTEXTO_CUENTOS],
        claves=["La princesa Amasidia, hija del faraón, se enamora de un toro blanco que resulta ser Nabucodonosor, el rey de Babilonia transformado en animal como castigo. Voltaire mezcla episodios de la Biblia con animales que hablan, como la serpiente del Paraíso o la burra de Balaam.",
                "El cuento es una burla de la lectura literal de la Biblia y una de las últimas obras de Voltaire, escrita con más de ochenta años."],
        faq=[("¿Quién es el toro blanco?", "Nabucodonosor, rey de Babilonia, convertido en toro como castigo divino, según una lectura burlesca del libro de Daniel.")]),
    "/voltaire-historia-de-jenni-o-el-sabio-y-el-ateo/": dict(
        contexto=[CONTEXTO_CUENTOS],
        claves=["Jenni, un joven inglés, cae en el libertinaje y el ateísmo y huye a América. Su padre, el sabio Freind, lo sigue y discute con un grupo de ateos para demostrarles que existe un Dios remunerador y vengador, necesario para la moral.",
                "El cuento muestra la posición de Voltaire en sus últimos años: tan enemigo del fanatismo religioso como del ateísmo de Holbach y Diderot. Su Dios es el del deísmo, sin iglesias ni dogmas."],
        faq=[("¿Qué es el deísmo de Voltaire?", "La creencia en un Dios creador y garante de la moral, al que se llega por la razón, sin revelación, milagros ni iglesias.")]),
    "/voltaire-tratado-sobre-la-intolerancia/": dict(
        contexto=["En 1762 el comerciante protestante Jean Calas fue torturado y ejecutado en Toulouse, acusado sin pruebas de matar a su hijo para impedir que se hiciera católico. Voltaire hizo campaña durante tres años hasta conseguir su rehabilitación en 1765, y el Tratado fue su principal arma."],
        claves=["Voltaire parte de un caso concreto para defender un principio general: nadie debe ser perseguido por sus creencias. Repasa la historia de las persecuciones religiosas y muestra que la intolerancia no tiene fundamento ni en la razón ni en el Evangelio.",
                "El libro termina con una oración a Dios para que los hombres se vean como hermanos. Tras los atentados de París de 2015 volvió a venderse en Francia como símbolo de la libertad de conciencia."],
        faq=[("¿Por qué el Tratado sobre la tolerancia sigue siendo actual?", "Porque su defensa de la libertad de conciencia frente al fanatismo religioso sigue siendo necesaria. Volvió a ser un éxito de ventas en Francia tras los atentados de 2015.")]),
    "/voltaire-el-siglo-de-luis-xiv/": dict(
        contexto=["Voltaire trabajó durante años en el libro y lo publicó en Berlín en 1751, cuando vivía en la corte de Federico II de Prusia. Para escribirlo consultó memorias, documentos y testimonios de quienes habían conocido el reinado."],
        claves=["Voltaire no hace una crónica de batallas ni de la vida del rey, sino la historia de una época: el gobierno, el comercio, las finanzas, las artes, las ciencias y la religión. Para él, el reinado de Luis XIV fue uno de los cuatro grandes siglos de la humanidad.",
                "El libro inaugura la historia de la civilización y de las costumbres. Su modelo influyó en historiadores posteriores y en la idea de que el progreso de un pueblo se mide por su cultura."],
        faq=[("¿Cuáles son los cuatro grandes siglos para Voltaire?", "El de Pericles en Grecia, el de Augusto en Roma, el de los Médici en Florencia y el de Luis XIV en Francia.")]),
    "/voltaire-historia-del-imperio-ruso-bajo-pedro-el-grande/": dict(
        contexto=["La emperatriz Isabel de Rusia, hija de Pedro el Grande, encargó a Voltaire la obra y le envió documentos de los archivos rusos. Se publicó en dos volúmenes, en 1759 y 1763."],
        claves=["Voltaire presenta a Pedro el Grande como un reformador ilustrado que sacó a Rusia del aislamiento: fundó San Petersburgo, modernizó el ejército y la administración y abrió el país a Europa.",
                "El libro es también un retrato de los límites del despotismo ilustrado. Voltaire trata con cautela episodios incómodos, como el juicio y la muerte del hijo de Pedro, Alexis."],
        faq=[("¿Qué otras obras escribió Voltaire sobre historia?", "El siglo de Luis XIV, la Historia de Carlos XII y el Ensayo sobre las costumbres y el espíritu de las naciones.")]),
    "/voltaire-la-henriada/": dict(
        contexto=["Voltaire empezó el poema con poco más de veinte años, en parte durante su encierro en la Bastilla. La primera versión apareció en 1723 con el título de La Liga, y la versión definitiva, dedicada a la reina de Inglaterra, en 1728."],
        claves=["La Henriada canta el asedio de París por Enrique III y Enrique de Navarra durante las guerras de religión, la matanza de San Bartolomé y la conversión de Enrique IV. Su tema es la tolerancia frente a la violencia religiosa.",
                "En su tiempo se consideró la gran epopeya francesa y dio a Voltaire una fama enorme. Hoy se lee menos, pero muestra que la defensa de la tolerancia está en su obra desde el principio."],
        faq=[("¿Quién es el héroe de La Henriada?", "Enrique IV de Francia, que puso fin a las guerras de religión y promulgó el Edicto de Nantes.")]),
}
