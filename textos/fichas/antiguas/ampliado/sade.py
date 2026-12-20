"""Ampliación de las fichas del marqués de Sade (ampliar_fichas.py)."""

CONTEXTO_SADE = ("Donatien Alphonse François, marqués de Sade (1740-1814), pasó cerca de treinta años de su vida encerrado: "
                 "en Vincennes, en la Bastilla, en prisiones de la Revolución y, al final, en el asilo de Charenton. Allí escribió "
                 "la mayor parte de su obra, que fue prohibida durante más de un siglo y recuperada en el XX por Apollinaire, "
                 "los surrealistas y pensadores como Simone de Beauvoir o Roland Barthes.")

AMPLIA = {
    "/marques-de-sade-justine-o-los-infortunios-de-la-virtud/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Justine es una inversión del relato moral: cuanto más virtuosa es la protagonista, más castigos recibe, y los malvados prosperan. Sade lleva al extremo la pregunta de Cándido sobre el mal en el mundo, pero sin Providencia ni jardín que cultivar.",
                "Los verdugos de Justine no solo actúan: discuten. Cada uno expone una filosofía materialista que niega a Dios, la virtud y la piedad. Esos discursos son la parte que más interesó a los filósofos del siglo XX."],
        faq=[("¿Es Justine una novela recomendable para empezar con Sade?", "Es su obra más conocida, pero contiene escenas de violencia sexual muy explícitas. Para una primera aproximación son más accesibles el Diálogo entre un sacerdote y un moribundo o Los crímenes del amor.")]),
    "/marques-de-sade-juliette-o-las-prosperidades-del-vicio/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Juliette es el reverso de Justine: la hermana que elige el vicio y triunfa en todo. Recorre Francia e Italia, se codea con ministros, papas y reyes, y aprende de cada libertino una lección de crimen y de filosofía.",
                "Es la obra más larga y extrema de Sade, más un tratado de ideas en forma de novela que una historia. Su publicación anónima contribuyó a que Napoleón ordenara su internamiento."],
        faq=[("¿Por qué detuvieron a Sade por Juliette?", "En 1801 la policía lo arrestó por ser el autor de Justine y Juliette. Sin juicio, lo encerraron y acabó sus días en el asilo de Charenton.")]),
    "/marques-de-sade-la-filosofia-en-el-tocador/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["La obra está escrita como teatro: siete diálogos en los que madame de Saint-Ange y Dolmancé educan a la joven Eugénie en el libertinaje. La forma imita la educación ilustrada, pero el contenido la lleva al extremo.",
                "El panfleto «Franceses, un esfuerzo más si queréis ser republicanos», que Dolmancé lee en el quinto diálogo, exige que la Revolución llegue hasta el final y suprima la religión y la moral tradicional. Es el texto político más comentado de Sade."],
        faq=[("¿Cuándo se publicó La filosofía en el tocador?", "En 1795, durante el Directorio, de forma anónima y con la falsa indicación de ser una obra póstuma del autor de Justine.")]),
    "/marques-de-sade-los-120-dias-de-sodoma/": dict(
        claves=["La obra está construida como un catálogo: cuatro libertinos se encierran en el castillo de Silling con víctimas y narradoras, y cada día se cuentan y se ejecutan pasiones cada vez más extremas. Solo la primera parte está redactada; las otras tres son notas.",
                "Se ha leído como una anatomía del poder absoluto: un pequeño grupo que dicta reglas, horarios y castigos sobre cuerpos sin derechos. Por eso Pasolini la trasladó a la república fascista de Saló."],
        faq=[("¿Por qué Los 120 días de Sodoma está inacabada?", "Sade perdió el manuscrito al ser trasladado de la Bastilla días antes del 14 de julio de 1789 y creyó que se había destruido. No volvió a escribirlo.")]),
    "/marques-de-sade-dialogo-entre-un-sacerdote-y-un-moribundo/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Un sacerdote acude a confesar a un moribundo y es él quien acaba convencido. El moribundo defiende que la naturaleza basta para explicarlo todo, que Dios es una invención y que la única moral razonable es buscar la felicidad sin dañar a otros.",
                "Es un texto breve, sin escenas eróticas, y muestra al Sade filósofo de la Ilustración más radical. Es la mejor puerta de entrada a su pensamiento."],
        faq=[("¿Cómo termina el Diálogo entre un sacerdote y un moribundo?", "El moribundo llama a seis mujeres para pasar sus últimas horas con ellas, y el sacerdote, convencido, se une a la fiesta y se hace libertino.")]),
    "/marques-de-sade-los-crimenes-del-amor/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Las novelas cortas de Los crímenes del amor son trágicas y heroicas, no eróticas. Sade las firmó con su nombre en 1800 para mostrarse como un autor respetable, a la manera de las novelas sentimentales y góticas de la época.",
                "Los personajes caen víctimas de pasiones excesivas, incestos, venganzas y crímenes, en historias situadas en distintos países y épocas. Incluye el ensayo Ideas sobre las novelas como prólogo."],
        faq=[("¿Qué relatos incluye Los crímenes del amor?", "Entre otros, Juliette y Raunai, La doble prueba, Florville y Courval, Eugenia de Franval, Ernestine y Miss Henriette Stralson.")]),
    "/marques-de-sade-eugenia-de-franval/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Franval, un libertino seductor, educa a su hija Eugenia fuera de toda moral para convertirla en su amante y aliada contra su propia madre. La historia avanza como una tragedia hacia la catástrofe final.",
                "A diferencia de otras obras de Sade, aquí el crimen se castiga y los personajes se arrepienten, como en las novelas morales de su tiempo. Es una de sus narraciones mejor construidas."],
        faq=[("¿Eugenia de Franval es explícita?", "No: el incesto está en el centro de la historia, pero Sade lo cuenta sin escenas explícitas, con el tono de una novela trágica.")]),
    "/marques-de-sade-oxtiern-o-las-desdichas-del-libertinaje/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["El conde Oxtiern seduce y engaña a Ernestine, encarcela a su prometido y provoca, con su intriga, que el padre de la joven la mate por error en un duelo nocturno. El drama sigue el modelo del teatro sentimental de la época.",
                "La obra muestra la ambición teatral de Sade, que escribió más de veinte piezas y dirigió representaciones con los internos del asilo de Charenton."],
        faq=[("¿De qué relato procede Oxtiern?", "De Ernestine, novela corta incluida en Los crímenes del amor, que cuenta la misma historia en prosa.")]),
    "/marques-de-sade-la-marquesa-de-gange/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Sade recrea un crimen real del siglo XVII: la marquesa de Gange, joven y virtuosa, fue asesinada por sus cuñados, que querían quedarse con su fortuna. La novela insiste en la inocencia de la víctima y la crueldad de sus verdugos.",
                "Es la última novela de Sade, escrita en Charenton y publicada de forma anónima en 1813, y se acerca más a la novela histórica y moral que a su obra libertina."],
        faq=[("¿Quién mató a la marquesa de Gange?", "Sus cuñados, el abate y el caballero de Gange, en 1667. Tras obligarla a beber veneno la hirieron a espadazos y murió días después.")]),
    "/marques-de-sade-historia-de-aline-y-valcour/": dict(
        claves=["Aline y Valcour cruza dos líneas: los amores contrariados de los protagonistas en Francia y los viajes de Sainville y Léonore, que recorren África y Europa. Dentro hay dos utopías opuestas: el reino cruel de Butua y la isla igualitaria de Tamoé.",
                "Sade la escribió en la Bastilla y la firmó con su nombre en 1795. Es su novela más ilustrada, cerca de Voltaire y de Rousseau, y una de sus obras políticas más interesantes."],
        faq=[("¿Qué es Tamoé en Aline y Valcour?", "Una isla utópica gobernada por el sabio Zamé, sin propiedad privada ni pena de muerte, que Sade opone al despotismo de Butua.")]),
    "/marques-de-sade-ideas-sobre-las-novelas/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Sade repasa la historia de la novela desde la Antigüedad y elogia a Richardson, Fielding, Prévost y Rousseau. Defiende que el novelista debe conocer el corazón humano en todos sus pliegues, también los más oscuros.",
                "El texto contiene una frase célebre sobre la novela gótica: el auge del terror en la literatura sería fruto de las sacudidas revolucionarias que vivía Europa. Es un documento valioso sobre cómo entendía la ficción un autor de su época."],
        faq=[("¿Dónde se publicó Ideas sobre las novelas?", "Como prólogo de Los crímenes del amor, en 1800.")]),
    "/marques-de-sade-cuentos-historietas-y-fabulas/": dict(
        contexto=[CONTEXTO_SADE],
        claves=["Son relatos breves, muchos en el tono de los cuentos licenciosos franceses del siglo XVIII: maridos engañados, frailes hipócritas y burlas de la credulidad. Están más cerca de Boccaccio que de Justine.",
                "Permiten descubrir a un Sade humorista, que escribe con ligereza y mala intención. Se publicaron por primera vez en 1926 a partir de los manuscritos conservados."],
        faq=[("¿Son los Cuentos, historietas y fábulas obras eróticas?", "Algunos tienen un tono picante, pero la mayoría son cuentos satíricos sin escenas explícitas.")]),
}
