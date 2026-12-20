"""Ampliación de las fichas de literatura clásica (ampliar_fichas.py)."""

AMPLIA = {
    "/julio-cesar-pdf-william-shakespeare/": dict(
        contexto=["Shakespeare escribió Julio César hacia 1599, probablemente para la inauguración del teatro The Globe. Tomó la historia de las Vidas paralelas de Plutarco, que conocía en la traducción inglesa de Thomas North, y la escribió cuando en Inglaterra preocupaba quién sucedería a la anciana Isabel I."],
        claves=["Aunque lleva el nombre de César, el verdadero protagonista es Bruto, el idealista que participa en el asesinato por amor a la república y no por envidia. La tragedia está en que su honradez lo hace manipulable y lo lleva a cometer errores políticos.",
                "El centro de la obra son los discursos del funeral. Bruto habla a la razón del pueblo; Marco Antonio, con su repetido «Bruto es un hombre honrado», habla a sus emociones y lo vuelve contra los conspiradores. Es una lección sobre la retórica y la volubilidad de las masas."],
        faq=[("¿Qué significa «¿Tú también, Bruto?»?", "Son las palabras que, según la tradición, dijo César al ver a Bruto entre sus asesinos. Shakespeare las pone en latín: «Et tu, Brute?»."),
             ("¿Cómo termina Julio César?", "Bruto y Casio son derrotados en Filipos por Marco Antonio y Octavio y se suicidan. Marco Antonio reconoce que Bruto fue «el más noble de todos los romanos».")]),
    "/sueno-de-una-noche-de-verano-pdf/": dict(
        contexto=["Escrita hacia 1595, en la misma época que Romeo y Julieta, es una de las comedias más representadas de Shakespeare. Mezcla la mitología griega, el folclore inglés de hadas y duendes y la comedia popular de los artesanos de Atenas."],
        claves=["La obra entrelaza cuatro historias: la boda de Teseo e Hipólita, los enredos de dos parejas de jóvenes perdidas en el bosque, la pelea entre Oberón y Titania, y los artesanos que ensayan una tragedia para la boda. Puck, con su flor mágica, lo enreda todo.",
                "Debajo del humor hay una reflexión sobre el amor como locura que no obedece a la razón y sobre el propio teatro: la representación de Píramo y Tisbe es una parodia de las tragedias de amor, y el epílogo de Puck pide al público que lo tome todo como un sueño."],
        faq=[("¿Quién es Bottom?", "El tejedor que ensaya con los artesanos y al que Puck pone una cabeza de asno. Titania, hechizada, se enamora de él."),
             ("¿Qué obra representan los artesanos?", "La historia de Píramo y Tisbe, tomada de Ovidio, que resulta cómica por su torpeza y parodia a la vez la trama de Romeo y Julieta.")]),
    "/mujercitas-pdf-louisa-may-alcott/": dict(
        contexto=["Louisa May Alcott escribió Mujercitas por encargo de su editor, que quería una novela para chicas. Se basó en su familia: ella misma era Jo, y sus hermanas inspiraron a Meg, Beth y Amy. La primera parte se publicó en 1868 y la segunda, Aquellas mujercitas, en 1869."],
        claves=["La novela sigue a las cuatro hermanas March durante la guerra civil estadounidense, mientras su padre está en el frente. Cada una tiene un defecto que aprende a corregir y un deseo que choca con lo que se espera de una mujer de su tiempo.",
                "Jo March es el gran personaje: escritora, independiente, rebelde ante el matrimonio convencional. Por eso la novela se lee hoy como un clásico temprano sobre la vocación y la libertad femenina, además de una historia de familia."],
        faq=[("¿Qué le pasa a Beth en Mujercitas?", "Contrae la escarlatina, queda débil y muere en la segunda parte de la novela, uno de los momentos más recordados del libro."),
             ("¿Cuántas adaptaciones al cine tiene Mujercitas?", "Varias. Las más conocidas son las de 1933, 1949, 1994 y la de Greta Gerwig de 2019.")]),
    "/moby-dick-herman-melville-pdf-online/": dict(
        contexto=["Melville se embarcó en un ballenero en 1841 y conocía bien ese mundo. Publicó Moby Dick en 1851, dedicada a Nathaniel Hawthorne, pero fue un fracaso de ventas. Solo en el siglo XX se reconoció como una de las grandes novelas de la literatura estadounidense."],
        claves=["Moby Dick mezcla aventura, tratado de cetología, sermón, teatro y reflexión filosófica. La obsesión de Ahab por vengarse de la ballena que le arrancó la pierna arrastra a toda la tripulación del Pequod hacia la destrucción.",
                "Ismael, el narrador, es el único que sobrevive. Su mirada abierta y curiosa contrasta con la de Ahab, que quiere atravesar la «máscara» del mundo y encontrar un sentido o un enemigo detrás de ella."],
        faq=[("¿Cuál es la primera frase de Moby Dick?", "«Llamadme Ismael», una de las frases iniciales más famosas de la literatura."),
             ("¿Está basada Moby Dick en un hecho real?", "En parte: Melville se inspiró en el hundimiento del ballenero Essex, atacado por un cachalote en 1820, y en la leyenda de una ballena blanca llamada Mocha Dick.")]),
    "/robinson-crusoe-pdf-daniel-defoe/": dict(
        contexto=["Daniel Defoe publicó Robinson Crusoe en 1719, cuando tenía casi sesenta años, presentándolo como la autobiografía real de un marinero. Se considera una de las primeras novelas inglesas y tuvo un éxito inmediato."],
        claves=["Robinson naufraga y reconstruye la civilización él solo: rescata herramientas del barco, construye una casa, cultiva grano, domestica cabras y lleva un diario y un calendario. La novela es un elogio del trabajo, la paciencia y la razón práctica.",
                "También es un libro de su época. Robinson es un comerciante que había viajado para traficar con esclavos, y su relación con Viernes, al que bautiza y convierte en criado, se lee hoy como imagen del colonialismo europeo."],
        faq=[("¿Quién es Viernes en Robinson Crusoe?", "Un nativo al que Robinson salva de unos caníbales y que se convierte en su criado y compañero. Lo llama así por el día de la semana en que lo encontró."),
             ("¿Qué libros se han inspirado en Robinson Crusoe?", "Muchos, hasta el punto de dar nombre a un género, las robinsonadas: La familia suiza Robinson, La isla misteriosa de Verne, Viernes o los limbos del Pacífico de Tournier o Foe de Coetzee.")]),
    "/moll-flanders-pdf-daniel-defoe/": dict(
        contexto=["Defoe publicó Moll Flanders en 1722, tres años después de Robinson Crusoe. Conocía bien los bajos fondos de Londres y la cárcel de Newgate, donde él mismo estuvo preso por deudas y por un panfleto."],
        claves=["Moll nace en la cárcel, es abandonada y pasa la vida intentando no caer en la pobreza: se casa cinco veces, una de ellas sin saberlo con su propio hermano, y después se hace ladrona. Lo cuenta ella misma, en la vejez, con una mezcla de arrepentimiento y orgullo por su habilidad.",
                "La novela muestra con realismo la situación de una mujer sin dinero en el siglo XVIII: el matrimonio y el delito son sus únicas salidas. Es una de las primeras protagonistas femeninas complejas de la novela inglesa."],
        faq=[("¿Cómo termina Moll Flanders?", "Moll es detenida y condenada, pero se libra de la horca, es deportada a Virginia con uno de sus maridos y allí prospera hasta volver a Inglaterra rica y arrepentida.")]),
    "/el-castillo-de-otranto-pdf/": dict(
        claves=["La novela empieza con un golpe sobrenatural: un casco gigante cae del cielo y aplasta al heredero de Manfredo, señor de Otranto, el día de su boda. Desde ahí todo son pasadizos, profecías, retratos que suspiran y estatuas que sangran.",
                "Walpole fijó casi todos los elementos del género gótico: el castillo, el tirano, la doncella perseguida, el secreto de familia y lo sobrenatural. Lo publicó en 1764 como si fuera la traducción de un manuscrito italiano antiguo."],
        faq=[("¿Qué es la novela gótica?", "Un género que nace con El castillo de Otranto y mezcla terror, misterio y escenarios medievales. Sigue con Ann Radcliffe, Matthew Lewis, Frankenstein o Drácula.")]),
    "/la-princesa-de-cleves-pdf-madame-de-la-fayette/": dict(
        contexto=["La novela se publicó de forma anónima en 1678 y transcurre en la corte de Enrique II de Francia, un siglo antes. Madame de La Fayette pertenecía a los salones literarios de París y era amiga de La Rochefoucauld."],
        claves=["La señorita de Chartres se casa sin amor con el príncipe de Clèves y se enamora del duque de Nemours. En lugar de ceder o de callar, confiesa a su marido esa pasión, una escena que escandalizó a los lectores de la época.",
                "Se considera la primera novela psicológica francesa: lo importante no son los hechos, sino el análisis de los sentimientos, la lucha entre la pasión y la razón y la decisión final de la princesa de renunciar al amor."],
        faq=[("¿Por qué La princesa de Clèves volvió a ser famosa en el siglo XXI?", "En Francia se convirtió en símbolo de la defensa de la cultura cuando un presidente se burló de que se exigiera su lectura en unas oposiciones, y aumentaron sus ventas.")]),
    "/amor-excesivo-pdf-eliza-haywood/": dict(
        contexto=["Eliza Haywood publicó Amor excesivo (Love in Excess) en 1719-1720. Fue uno de los libros más vendidos de su tiempo en Inglaterra, junto a Robinson Crusoe y Los viajes de Gulliver."],
        claves=["La novela sigue al conde D'Elmont y a varias mujeres que se enamoran de él, en una sucesión de intrigas, cartas, celos y pasiones que terminan en tragedia o en matrimonio. El tono es intenso y sentimental.",
                "Haywood escribía sobre el deseo femenino con una franqueza poco común. Fue olvidada durante siglos y recuperada por la crítica feminista como una de las fundadoras de la novela inglesa."],
        faq=[("¿Qué otros libros escribió Eliza Haywood?", "Decenas de novelas, obras de teatro y la revista The Female Spectator, una de las primeras escritas por una mujer para mujeres.")]),
}
