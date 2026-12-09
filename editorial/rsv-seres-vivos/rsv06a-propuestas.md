# RSV-06a — Cotejo individual y propuestas de homogeneización

Estado: pendiente de aprobación explícita. No se modifican las fichas, datos, generadores, escenas ni publicación.

Base editorial: RSV-05 cerrado, candidato certificado bc775cf4b728b07070e973f73fd05aa5845e5324. Inventario rsv06-inventario.json (blob b909fef19c41a03becd917f3ba8e9c97355b026c); cotejo contra docs/assets/entries.json (blob bcfffb53827bec6cd629150cf26542e8803d10fc) y las 46 fichas HTML de la rama. Los 46 cuerpos coinciden exactamente con el inventario; 30 introducciones coinciden tras normalizar asteriscos y espacios, 16 difieren (7 principales, 9 remisiones). Los 36 modales principales incluyen encabezados Markdown históricos; las diez remisiones son textos «Ver». El renderizador genérico de app.js utiliza textContent, no interpreta Markdown.

## Propuestas para aprobación

- RSV-06a.1: modelo living_modal estructurado, nombre, transliteración en segunda línea sin paréntesis ni asteriscos, calificador cuando proceda, párrafos de introducción aprobados, canonical propio y remisión opcional con destino explícito. Reutilizar patrón de Objetos y Materiales. Sin apartados históricos en modal, preservar ficha completa y acceso a ella. Texto plano seguro; párrafos independientes.
- RSV-06a.2: sincronizar títulos aprobados Árbol del Conocimiento del Bien y del Mal, Espino, Pichón, Arbustos y Serpiente (natural); en este último conservar título visible Serpiente y nāḥāš; el sobrenatural conserva calificador (ser sobrenatural), sin nueva transliteración. Conservar IDs, rutas y nombres históricos como alias de búsqueda donde corresponda. En RSV-06b corregir las cinco discrepancias fuente/maestro, sin renombrar rutas.
- RSV-06a.3: copiar transliteraciones de títulos HTML aprobados, incluidas Almendra šāqēḏ, Carnero ʾayil, Espino qôṣ, Matorral səḇaḵ, Pichón gôzāl, ben-yônāh, Arbustos səḇaḵ, śîaḥ. Añadir śîaḥ al índice/búsqueda en RSV-06c. No introducir lemas nuevos. Homogeneizar title HTML (nombre visible y marca BIBLILU, sin Markdown), conservando el calificador sobrenatural.
- RSV-06a.4: sincronizar exactamente las introducciones de las 36 fichas principales; siete diferencias: Árbol de la Vida, Espino, Ganado Bovino, Nefilim, Olivo, Trigo (punto duplicado), Arbustos. Retirar del modal cuerpos históricos extensos, mantener intactos los apartados de ficha completa y reservas documentales. No reabrir RSV-03/05.
- RSV-06a.5: conservar las diez remisiones, con definición propia aprobada, vínculo «Ver [destino]» y acceso a ficha completa de la entrada de origen (canonical propio), sin saltar retornos propios. Cordero conserva los tres párrafos léxicos. Burro: propuesta nueva de frase «Otro nombre del asno doméstico.» para modal y ficha breve. Ajustar puntuación de citas en Carnero, Cordero y Vaca sin alterar contenido. Matorral debe mostrar «Ver Arbustos» aunque el ID zarzal permanezca.
- RSV-06a.6: preservar todos los enlaces BES, retornos, recursos, fuentes, reservas, 46 entradas y categorías ajenas; implementación y paridad fuente/publicado en RSV-06b–c; verificación de clics, teclado, foco, móvil/escritorio y no regresión en RSV-06d. No certificar aún renderizado visual.

## Matriz de los 46 modales

| ID | Título actual | Nombre propuesto | Transliteración/calificador | Introducción coincide* | Apartados históricos | Acción | Remisión |
|---|---|---|---|---|---:|---|---|
| animales/alamo | Álamo (liḇneh) | Álamo | liḇneh | Sí | 4 | Introducción coincidente; retirar cuerpo histórico del modal con identificación de Zohary invertida | — |
| animales/almendra | Almendra | Almendra | šāqēḏ | No | 0 | Restituir transliteración y definición propia | Almendro |
| animales/almendro | Almendro (lûz, šāqēḏ) | Almendro | lûz, šāqēḏ | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/angel-de-jehova | Ángel de Jehová (\*malʾaḵ YHWH\*) | Ángel de Jehová | malʾaḵ YHWH | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/angeles | Ángeles (\*malʾāḵîm\*) | Ángeles | malʾāḵîm | Sí | 4 | Conservar introducción aprobada; normalizar presentación | — |
| animales/arbol-de-la-vida | Árbol de la Vida (\*ʿēṣ haḥayyîm\*) | Árbol de la Vida | ʿēṣ haḥayyîm | No | 5 | Nombre aprobado del árbol del conocimiento en introducción | — |
| animales/arbol-de-la-ciencia-del-bien-y-del-mal | Árbol de la Ciencia del Bien y del Mal (\*ʿēṣ haddaʿaṯ ṭôḇ wārāʿ\*) | Árbol del Conocimiento del Bien y del Mal | ʿēṣ haddaʿaṯ ṭôḇ wārāʿ | Sí | 5 | Nombre aprobado: Árbol del Conocimiento del Bien y del Mal | — |
| animales/zarzal | Zarzal (\*səḇāḵ\*) | Arbustos | səḇaḵ, śîaḥ | No | 5 | Arbustos, səḇaḵ y śîaḥ; definición aprobada | — |
| animales/asno | Asno (\*ḥămôr\*) | Asno | ḥămôr | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/asno-montes | Asno montés (\*pereʾ\*) | Asno montés | pereʾ | No | 0 | Recuperar introducción aprobada y conservar destino | Onagro |
| animales/aves-de-rapina | Aves de rapiña (\*ʿayiṭ\*) | Aves de rapiña | ʿayiṭ | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/becerro | Becerro (\*ʿēḡel\*) | Becerro | ʿēḡel | No | 0 | Recuperar introducción aprobada y conservar destino | Ganado Bovino |
| animales/burro | Burro (\*ḥămôr\*) | Burro | ḥămôr | Sí | 0 | Proponer breve definición de sinonimia (nueva); conservar remisión | Asno |
| animales/caballo | Caballo (sûs) | Caballo | sûs | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/cabra | Cabra (\*ʿēz\*) | Cabra | ʿēz | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/camello | Camello (\*gāmāl\*) | Camello | gāmāl | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/cardo | Cardo (\*dardar\*) | Cardo | dardar | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/carnero | Carnero (ayil) | Carnero | ʾayil | No | 0 | Restituir ʾayil, definición y cita; ajustar puntuación | Oveja |
| animales/ciervo | Ciervo (ʾayyāl, ʾayyālāh) | Ciervo | ʾayyāl, ʾayyālāh | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/cordero | Cordero (\*śeh\*) | Cordero | śeh | No | 0 | Recuperar tres párrafos y distinciones léxicas; ajustar puntuación | Oveja |
| animales/cuervo | Cuervo (\*ʿōrēḇ\*) | Cuervo | ʿōrēḇ | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/encina | Encina (ʾallôn, ʾēlôn) | Encina | ʾallôn, ʾēlôn | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/centaurea | Centáurea (\*qôts\*) | Espino | qôṣ | No | 5 | Nombre, transliteración qôṣ y definición genérica aprobada; no identificación con Centaurea | — |
| animales/ganado-bovino | Ganado Bovino (\*bāqār\*) | Ganado Bovino | bāqār | No | 5 | Definición aprobada restringida a bovinos domésticos del género Bos | — |
| animales/higuera | Higuera (\*təʾēnāh\*) | Higuera | təʾēnāh | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/lentejas | Lentejas (\*ʿădāšîm\*) | Lentejas | ʿădāšîm | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/leon | León (ʾaryēh, ʾărî) | León | ʾaryēh, ʾărî | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/lobo | Lobo (zəʾēḇ) | Lobo | zəʾēḇ | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/mandragora | Mandrágora (dûḏāʾîm) | Mandrágora | dûḏāʾîm | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/matorral | Matorral (sebak) | Matorral | səḇaḵ | No | 0 | Restituir səḇaḵ, definición y destino Arbustos | Arbustos |
| animales/nefilim | Nefilim (\*nəfîlîm\*) | Nefilim | nəfîlîm | No | 5 | Introducción BES 2026; mantener interpretaciones y reservas en ficha | — |
| animales/olivo | Olivo (\*zayiṯ\*) | Olivo | zayiṯ | No | 5 | Aceitunas consumidas tras su preparación | — |
| animales/onagro | Onagro (\*pereʾ\*) | Onagro | pereʾ | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/oveja | Oveja (\*ṣōʾn\*) | Oveja | ṣōʾn | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/paloma | Paloma (\*yônāh\*) | Paloma | yônāh | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/palomino | Palomino (ben yonah) | Pichón | gôzāl, ben-yônāh | No | 0 | Pichón, gôzāl, ben-yônāh; definición aprobada | Paloma |
| animales/platano-oriental | Plátano oriental (ʿarmôn) | Plátano oriental | ʿarmôn | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/querubin | Querubín (\*kərûḇ\*) | Querubín | kərûḇ | Sí | 4 | Conservar introducción aprobada; normalizar presentación | — |
| animales/serpiente | Serpiente (ser sobrenatural) | Serpiente | (ser sobrenatural) | Sí | 4 | Mantener calificador (ser sobrenatural) separado de transliteración | — |
| animales/serpiente-natural | Serpiente (\*nāḥāš\*) | Serpiente | nāḥāš | Sí | 4 | Mantener título visible Serpiente; corregir nombre fuente/maestro en RSV-06b | — |
| animales/tamarisco | Tamarisco (\*ʾēšel\*) | Tamarisco | ʾēšel | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/tortola | Tórtola (\*tôr\*) | Tórtola | tôr | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/trigo | Trigo (ḥiṭṭāh) | Trigo | ḥiṭṭāh | No | 5 | Eliminar punto duplicado al final | — |
| animales/vaca | Vaca (\*pārāh\*) | Vaca | pārāh | No | 0 | Recuperar definición y cita; ajustar puntuación | Ganado Bovino |
| animales/vid | Vid (\*gefen\*) | Vid | gefen | Sí | 5 | Conservar introducción aprobada; normalizar presentación | — |
| animales/vina | Viña (\*kerem\*) | Viña | kerem | No | 0 | Recuperar introducción aprobada y conservar destino | Vid |

* Comparación de texto de la introducción antes del primer encabezado ###, normalizando espacios y asteriscos. Para remisiones se compara con el texto introductorio y «Ver». El punto duplicado de Trigo cuenta como diferencia textual. El modal de Serpiente natural ya muestra el título correcto; la discrepancia está en fuente/registro. No equivale a certificar paridad visual.

## Texto propuesto individual

### Álamo — animales/alamo

*liḇneh*

Árbol caducifolio de la familia de las salicáceas (Salicaceae), de crecimiento rápido y frecuente en las proximidades de ríos y terrenos húmedos.

El álamo blanco (Populus alba) puede alcanzar los 30 metros de altura. Se caracteriza por su corteza blanquecina, su amplia copa y sus hojas de color verde oscuro en la cara superior y blanquecino en la inferior.

[Abrir la ficha completa](../../docs/apendices/animales/alamo/index.html).

### Almendra — animales/almendra

*šāqēḏ*

Semilla del fruto del almendro, apreciada como alimento. El término hebreo šāqēḏ (שָׁקֵד) puede designar al árbol o su semilla; en Génesis 43:11 aparece en plural, šəqēḏîm, entre los productos que Jacob envió a Egipto (Brown et al., 1906).

Ver [Almendro](../../docs/apendices/animales/almendro/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/almendra/index.html).

### Almendro — animales/almendro

*lûz, šāqēḏ*

Árbol caducifolio de la familia de las rosáceas (Rosaceae), caracterizado por sus hojas alargadas y sus flores blancas o rosadas, que aparecen antes que las hojas, generalmente a finales del invierno.

El almendro (Prunus amygdalus) es originario de Asia occidental y se cultiva desde la Antigüedad en la región mediterránea. Sus frutos contienen una semilla, la almendra, apreciada por su valor alimenticio y su elevado contenido en aceites.

[Abrir la ficha completa](../../docs/apendices/animales/almendro/index.html).

### Ángel de Jehová — animales/angel-de-jehova

*malʾaḵ YHWH*

Figura celestial mencionada en numerosos pasajes del Antiguo Testamento, que interviene como mensajero o representante de Dios.

Su identidad es objeto de debate debido a que, en algunas de sus apariciones, habla en primera persona con la autoridad de Jehová y el relato parece identificarlo con Dios mismo. En otros pasajes actúa claramente como un enviado que transmite la voluntad divina.

[Abrir la ficha completa](../../docs/apendices/animales/angel-de-jehova/index.html).

### Ángeles — animales/angeles

*malʾāḵîm*

Seres celestiales creados por Dios que actúan como mensajeros, servidores y ejecutores de su voluntad.

La Biblia los presenta como criaturas dotadas de inteligencia y poder, capaces de comunicarse con los seres humanos e intervenir en determinados acontecimientos por mandato divino. Hebreos 1:14 los describe como espíritus ministradores enviados para servir a quienes heredarán la salvación.

Aunque su naturaleza es espiritual, en algunos relatos adoptan una apariencia humana, de manera que quienes los reciben no siempre reconocen inmediatamente su identidad.

[Abrir la ficha completa](../../docs/apendices/animales/angeles/index.html).

### Árbol de la Vida — animales/arbol-de-la-vida

*ʿēṣ haḥayyîm*

Árbol plantado por Dios en el huerto de Edén, mencionado por primera vez en Génesis 2:9 junto al Árbol del Conocimiento del Bien y del Mal. Su especie y apariencia física no se describen en el texto bíblico.

[Abrir la ficha completa](../../docs/apendices/animales/arbol-de-la-vida/index.html).

### Árbol del Conocimiento del Bien y del Mal — animales/arbol-de-la-ciencia-del-bien-y-del-mal

*ʿēṣ haddaʿaṯ ṭôḇ wārāʿ*

Árbol situado por Dios en medio del huerto de Edén, cuyo fruto estaba prohibido al ser humano. Aparece junto al Árbol de la Vida en Génesis 2:9.

Su especie, aspecto físico y naturaleza botánica no se describen en el relato bíblico.

[Abrir la ficha completa](../../docs/apendices/animales/arbol-de-la-ciencia-del-bien-y-del-mal/index.html).

### Arbustos — animales/zarzal

*səḇaḵ, śîaḥ*

Denominación de plantas leñosas generalmente ramificadas desde la base, así como de conjuntos densos de arbustos, ramas o vegetación leñosa entrelazada. Los términos bíblicos no identifican una especie vegetal concreta.

[Abrir la ficha completa](../../docs/apendices/animales/zarzal/index.html).

### Asno — animales/asno

*ḥămôr*

Animal doméstico de la familia de los équidos (Equidae), también conocido como burro (Equus africanus asinus). Desciende del asno salvaje africano y fue domesticado hace varios milenios. Su resistencia, capacidad para transportar cargas y adaptación a ambientes áridos lo convirtieron en un animal fundamental para el transporte y la agricultura del antiguo Oriente Próximo.

[Abrir la ficha completa](../../docs/apendices/animales/asno/index.html).

### Asno montés — animales/asno-montes

*pereʾ*

Denominación genérica del asno salvaje. El término hebreo pereʾ (פֶּרֶא) significa «asno salvaje» (Brown et al., 1906). En el contexto bíblico se relaciona habitualmente con el onagro asiático, aunque el término no determina por sí solo la especie.

Ver [Onagro](../../docs/apendices/animales/onagro/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/asno-montes/index.html).

### Aves de rapiña — animales/aves-de-rapina

*ʿayiṭ*

Grupo de aves carnívoras adaptadas para capturar presas o alimentarse de carroña. Muchas poseen picos curvados y garras poderosas.

Entre ellas se encuentran águilas, halcones, buitres y búhos, aunque estos animales pertenecen a diferentes grupos zoológicos.

Las aves de rapiña habitan una gran variedad de ambientes, desde regiones montañosas y boscosas hasta llanuras y desiertos.

[Abrir la ficha completa](../../docs/apendices/animales/aves-de-rapina/index.html).

### Becerro — animales/becerro

*ʿēḡel*

Cría del ganado bovino, también llamada ternero. El hebreo ʿēḡel (עֵגֶל) designa al becerro, mientras que su forma femenina, ʿeḡlāh (עֶגְלָה), designa a la novilla, como la mencionada en Génesis 15:9 (Brown et al., 1906).

Ver [Ganado Bovino](../../docs/apendices/animales/ganado-bovino/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/becerro/index.html).

### Burro — animales/burro

*ḥămôr*

Otro nombre del asno doméstico.

Ver [Asno](../../docs/apendices/animales/asno/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/burro/index.html).

### Caballo — animales/caballo

*sûs*

Mamífero herbívoro de la familia de los équidos (Equidae), caracterizado por sus largas extremidades, su crin y su capacidad para desplazarse a gran velocidad.

El caballo doméstico (Equus ferus caballus) ha sido utilizado desde la Antigüedad como medio de transporte y animal de tiro, adquiriendo especial importancia en las actividades militares del antiguo Oriente Próximo.

[Abrir la ficha completa](../../docs/apendices/animales/caballo/index.html).

### Cabra — animales/cabra

*ʿēz*

Mamífero doméstico del género Capra, común en el antiguo Oriente Próximo y especialmente adaptado a terrenos secos, montañosos y escarpados.

Su leche, carne, pieles y pelo fueron recursos importantes para la economía y la vida cotidiana de las poblaciones pastoriles.

[Abrir la ficha completa](../../docs/apendices/animales/cabra/index.html).

### Camello — animales/camello

*gāmāl*

Mamífero de la familia de los camélidos (Camelidae), adaptado a vivir en regiones áridas y desérticas. Se caracteriza por su resistencia, su capacidad para transportar cargas pesadas y sus adaptaciones fisiológicas para soportar largos periodos con disponibilidad limitada de agua.

Ha desempeñado un papel importante en el comercio y el transporte del antiguo Oriente Próximo, especialmente en las rutas que comunicaban Arabia, Mesopotamia, Egipto y el Mediterráneo.

[Abrir la ficha completa](../../docs/apendices/animales/camello/index.html).

### Cardo — animales/cardo

*dardar*

Planta herbácea espinosa de la familia de las asteráceas (Asteraceae). Los cardos suelen presentar tallos y hojas provistos de espinas y flores agrupadas en capítulos.

Se desarrollan en terrenos abiertos, caminos, cultivos abandonados y otros ambientes mediterráneos y áridos.

[Abrir la ficha completa](../../docs/apendices/animales/cardo/index.html).

### Carnero — animales/carnero

*ʾayil*

Macho adulto de la oveja. El hebreo ʾayil (אַיִל) designa al carnero, por ejemplo el ofrecido en lugar de Isaac (Gn 22:13) (Brown et al., 1906).

Ver [Oveja](../../docs/apendices/animales/oveja/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/carnero/index.html).

### Ciervo — animales/ciervo

*ʾayyāl, ʾayyālāh*

Mamífero herbívoro rumiante de la familia de los cérvidos (Cervidae), caracterizado por sus extremidades largas, su agilidad y la presencia de astas en los machos, que se renuevan periódicamente.

En el antiguo Oriente Próximo habitaban diversas especies de cérvidos, principalmente en regiones boscosas y montañosas. Constituían una fuente de alimento y eran objeto de caza.

[Abrir la ficha completa](../../docs/apendices/animales/ciervo/index.html).

### Cordero — animales/cordero

*śeh*

Cría de la oveja. El hebreo śeh (שֶׂה) puede designar un individuo del rebaño de ovejas o cabras, no necesariamente un cordero (Brown et al., 1906).

En Génesis 21:28–30 se utiliza la forma femenina kiḇśāh (כִּבְשָׂה), que designa a una cordera (Brown et al., 1906).

La forma keśeḇ (כֶּשֶׂב), variante de keḇeś, designa un cordero. Su plural kəśāḇîm aparece en Génesis 30:32–35 y 30:40; en este último versículo BES lo traduce como «crías» (Brown et al., 1906).

Ver [Oveja](../../docs/apendices/animales/oveja/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/cordero/index.html).

### Cuervo — animales/cuervo

*ʿōrēḇ*

Ave de la familia de los córvidos (Corvidae), caracterizada por su plumaje generalmente negro, su inteligencia y su capacidad de adaptarse a hábitats muy diversos.

Los cuervos están ampliamente distribuidos por el mundo, incluidas las regiones áridas del Oriente Próximo. Algunas especies anidan en acantilados y riscos, y poseen una alimentación oportunista que puede incluir carroña.

[Abrir la ficha completa](../../docs/apendices/animales/cuervo/index.html).

### Encina — animales/encina

*ʾallôn, ʾēlôn*

Árbol de la familia de las fagáceas (Fagaceae), perteneciente al género Quercus, caracterizado por su madera resistente, su copa frondosa y sus frutos, las bellotas.

En el antiguo Oriente Próximo existían diversas especies de este género, tanto de hoja perenne como caducifolias. Eran especialmente abundantes en las regiones montañosas y proporcionaban madera, combustible y sombra.

[Abrir la ficha completa](../../docs/apendices/animales/encina/index.html).

### Espino — animales/centaurea

*qôṣ*

Denominación general de plantas provistas de espinas, pertenecientes a distintos grupos botánicos. Algunas crecen espontáneamente en campos y terrenos alterados.

[Abrir la ficha completa](../../docs/apendices/animales/centaurea/index.html).

### Ganado Bovino — animales/ganado-bovino

*bāqār*

Conjunto de bovinos domésticos del género Bos, que incluye vacas, toros, bueyes y terneros.

El ganado bovino fue fundamental para la vida económica y agrícola del antiguo Oriente Próximo. Proporcionaba leche, carne y cuero, además de utilizarse para transportar cargas y realizar trabajos agrícolas.

La posesión de grandes rebaños constituía una importante fuente de riqueza y estabilidad para las familias y comunidades.

[Abrir la ficha completa](../../docs/apendices/animales/ganado-bovino/index.html).

### Higuera — animales/higuera

*təʾēnāh*

Árbol frutal de la familia de las moráceas (Moraceae), conocido por sus hojas grandes, lobuladas y caducas, y por sus frutos comestibles, los higos.

La higuera común (Ficus carica) se cultiva desde la Antigüedad en el Mediterráneo y en el antiguo Oriente Próximo.

[Abrir la ficha completa](../../docs/apendices/animales/higuera/index.html).

### Lentejas — animales/lentejas

*ʿădāšîm*

Semillas comestibles de una planta leguminosa anual, cultivada desde la Antigüedad en el Oriente Próximo. Su riqueza alimentaria, facilidad de almacenamiento y preparación las convirtieron en un alimento habitual de las comunidades agrícolas y pastoriles.

[Abrir la ficha completa](../../docs/apendices/animales/lentejas/index.html).

### León — animales/leon

*ʾaryēh, ʾărî*

Mamífero carnívoro de la familia de los félidos (Felidae), caracterizado por su constitución robusta, sus poderosas mandíbulas y la melena que presentan los machos adultos.

El león (Panthera leo) habitaba antiguamente amplias regiones de África y Asia occidental, incluido el territorio de Israel. A diferencia de otros grandes felinos, suele vivir en grupos sociales y se alimenta principalmente de grandes mamíferos herbívoros.

[Abrir la ficha completa](../../docs/apendices/animales/leon/index.html).

### Lobo — animales/lobo

*zəʾēḇ*

Mamífero carnívoro de la familia de los cánidos (Canidae), caracterizado por su hocico alargado, sus orejas erguidas y su desarrollado sentido del olfato.

El lobo (Canis lupus) habitaba amplias regiones de Eurasia, incluido el antiguo Oriente Próximo. Generalmente vive en grupos familiares y se alimenta de otros mamíferos. Su proximidad a los asentamientos humanos y sus ataques al ganado le hicieron ser percibido como una amenaza para las comunidades dedicadas al pastoreo.

[Abrir la ficha completa](../../docs/apendices/animales/lobo/index.html).

### Mandrágora — animales/mandragora

*dûḏāʾîm*

Planta herbácea perenne de la familia de las solanáceas (Solanaceae), caracterizada por sus grandes hojas dispuestas en roseta, sus flores acampanadas, sus frutos redondeados y su gruesa raíz, que en ocasiones presenta una forma semejante a la figura humana.

La mandrágora (Mandragora officinarum) crece en la región mediterránea y Asia occidental. Desde la Antigüedad se le atribuyeron propiedades medicinales, afrodisíacas y favorecedoras de la fertilidad. Sin embargo, contiene alcaloides tóxicos que pueden provocar graves intoxicaciones.

[Abrir la ficha completa](../../docs/apendices/animales/mandragora/index.html).

### Matorral — animales/matorral

*səḇaḵ*

Formación de vegetación arbustiva que puede presentar ramas densamente entrelazadas. El término hebreo empleado en Génesis 22:13 describe una espesura, sin identificar una especie botánica concreta (Brown et al., 1906).

Ver [Arbustos](../../docs/apendices/animales/zarzal/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/matorral/index.html).

### Nefilim — animales/nefilim

*nəfîlîm*

Denominación hebrea de los personajes mencionados en Génesis 6:4, descritos en BES 2026 como hombres de gran fuerza y tamaño, en el contexto de los acontecimientos anteriores al Diluvio. Su naturaleza y su relación con los llamados «hijos de Dios» son objeto de diversas interpretaciones.

[Abrir la ficha completa](../../docs/apendices/animales/nefilim/index.html).

### Olivo — animales/olivo

*zayiṯ*

Árbol perenne de la familia de las oleáceas (Oleaceae), conocido por su tronco retorcido y sus hojas alargadas de color verde grisáceo. Sus frutos, las aceitunas, se consumen tras su preparación o se utilizan para obtener aceite de oliva.

El olivo (Olea europaea) es uno de los cultivos más antiguos e importantes de la región mediterránea. Su aceite ha desempeñado un papel fundamental en la alimentación, la economía y las prácticas religiosas de los pueblos del antiguo Oriente Próximo.

[Abrir la ficha completa](../../docs/apendices/animales/olivo/index.html).

### Onagro — animales/onagro

*pereʾ*

Équido salvaje de las regiones áridas y esteparias del antiguo Oriente Próximo, semejante al asno doméstico, pero de comportamiento y origen zoológico distintos.

Se caracteriza por su resistencia a ambientes secos, su rapidez y su vida en espacios abiertos.

[Abrir la ficha completa](../../docs/apendices/animales/onagro/index.html).

### Oveja — animales/oveja

*ṣōʾn*

Mamífero doméstico de la familia de los bóvidos (Bovidae), criado principalmente por su lana, carne y leche.

La oveja doméstica (Ovis aries) es un animal gregario que vive en rebaños, lo que facilita su manejo y pastoreo. Su cría constituyó una actividad esencial para las comunidades pastoriles del antiguo Oriente Próximo.

[Abrir la ficha completa](../../docs/apendices/animales/oveja/index.html).

### Paloma — animales/paloma

*yônāh*

Ave de la familia de los colúmbidos (Columbidae), caracterizada por su cuerpo robusto, cabeza pequeña y plumaje suave, de tonalidades que pueden variar desde el blanco y el gris hasta colores más oscuros.

Las palomas están ampliamente distribuidas por el antiguo Oriente Próximo, donde han convivido durante milenios con las poblaciones humanas.

[Abrir la ficha completa](../../docs/apendices/animales/paloma/index.html).

### Pichón — animales/palomino

*gôzāl, ben-yônāh*

Cría de ave; en Génesis 15:9 se traduce como pichón el hebreo gôzāl (גּוֹזָל), voz que no designa exclusivamente a las crías de paloma. En las ofrendas levíticas aparece la expresión ben-yônāh (בֶּן־יוֹנָה), literalmente «hijo de paloma», habitualmente en plural (Brown et al., 1906).

Ver [Paloma](../../docs/apendices/animales/paloma/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/palomino/index.html).

### Plátano oriental — animales/platano-oriental

*ʿarmôn*

Árbol caducifolio de la familia de las platanáceas (Platanaceae), caracterizado por su amplia copa, sus grandes hojas palmeadas y su corteza, que se desprende en placas irregulares, dejando al descubierto zonas de color blanquecino.

El plátano oriental (Platanus orientalis) es originario del sudeste de Europa y Asia occidental. Puede superar los 30 metros de altura y alcanzar una notable longevidad. Crece principalmente junto a cursos de agua y ha sido apreciado desde la Antigüedad por la sombra que proporciona.

[Abrir la ficha completa](../../docs/apendices/animales/platano-oriental/index.html).

### Querubín — animales/querubin

*kərûḇ*

Criatura celestial vinculada a la presencia y la gloria de Dios, mencionada en distintos pasajes del Antiguo Testamento.

Los querubines aparecen desempeñando funciones de protección y custodia de espacios sagrados, así como asociados al trono divino. Su naturaleza exacta y su apariencia física no pueden establecerse con certeza a partir de los textos bíblicos.

[Abrir la ficha completa](../../docs/apendices/animales/querubin/index.html).

### Serpiente (ser sobrenatural) — animales/serpiente

Personaje que interviene en el relato de la Caída de Adán y Eva, presentado en Génesis 3:1 como el más astuto de los animales del campo creados por Dios.

Aunque el texto lo denomina «serpiente», posee características extraordinarias, especialmente la capacidad de hablar, razonar y mantener una conversación con los seres humanos.

[Abrir la ficha completa](../../docs/apendices/animales/serpiente/index.html).

### Serpiente — animales/serpiente-natural

*nāḥāš*

Reptil del suborden Serpentes, caracterizado por su cuerpo alargado, ausencia de extremidades y desplazamiento mediante movimientos ondulatorios.

Las serpientes habitan numerosos ambientes, desde bosques y praderas hasta desiertos y regiones montañosas. En el antiguo Oriente Próximo existían distintas especies, tanto venenosas como inofensivas.

[Abrir la ficha completa](../../docs/apendices/animales/serpiente-natural/index.html).

### Tamarisco — animales/tamarisco

*ʾēšel*

Árbol del género Tamarix, común en regiones áridas y semidesérticas.

[Abrir la ficha completa](../../docs/apendices/animales/tamarisco/index.html).

### Tórtola — animales/tortola

*tôr*

Ave de tamaño pequeño a mediano de la familia de los colúmbidos (Columbidae), común en el antiguo Oriente Próximo y habitante de áreas boscosas y campos abiertos.

[Abrir la ficha completa](../../docs/apendices/animales/tortola/index.html).

### Trigo — animales/trigo

*ḥiṭṭāh*

Planta herbácea anual de la familia de las poáceas (Poaceae), caracterizada por sus tallos erectos, sus hojas alargadas y sus espigas, en las que se desarrollan los granos.

El trigo (Triticum spp.) fue uno de los primeros cereales domesticados en el Creciente Fértil y constituyó uno de los principales cultivos del antiguo Oriente Próximo. Sus granos se utilizaban fundamentalmente para elaborar harina y pan, alimentos básicos de las poblaciones de la región.

[Abrir la ficha completa](../../docs/apendices/animales/trigo/index.html).

### Vaca — animales/vaca

*pārāh*

Hembra adulta del ganado bovino. El hebreo pārāh (פָּרָה) designa a la vaca, como las del sueño del faraón (Gn 41:2–4) (Brown et al., 1906).

Ver [Ganado Bovino](../../docs/apendices/animales/ganado-bovino/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/vaca/index.html).

### Vid — animales/vid

*gefen*

Planta trepadora y leñosa del género Vitis, cultivada por sus frutos, las uvas, que se utilizan para el consumo fresco, la elaboración de vino y otros productos alimenticios.

La vid posee tallos leñosos, hojas grandes y lobuladas, y frutos agrupados en racimos. Junto con el olivo, constituye uno de los cultivos fundamentales de la cultura mediterránea.

La producción y comercialización del vino han tenido una enorme importancia económica y cultural desde la Antigüedad.

[Abrir la ficha completa](../../docs/apendices/animales/vid/index.html).

### Viña — animales/vina

*kerem*

Terreno dedicado al cultivo de vides. El término hebreo kerem (כֶּרֶם) designa habitualmente un viñedo (Brown et al., 1906). En Génesis 9:20 se emplea para describir la plantación realizada por Noé después del Diluvio.

Ver [Vid](../../docs/apendices/animales/vid/index.html).

[Abrir la ficha completa](../../docs/apendices/animales/vina/index.html).

## Control previo

46 entradas únicas, 36 principales, 10 remisiones a ocho fichas principales (Almendro, Onagro, Ganado Bovino, Asno, Oveja, Arbustos, Paloma, Vid); sin remisiones encadenadas. Las propuestas no autorizan la publicación.
