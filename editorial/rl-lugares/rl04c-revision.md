# Lugares de Génesis · Revisión de la cartografía

**16 de diciembre de 2026 · Rama de revisión · Sin publicación**

RL-04b.2 queda cerrada. La copia oficial de los nueve maestros está en BIBLILU WEB, fuera de Git. La [comprobación del visor](https://github.com/alextorurdi/biblilu/actions/runs/49793642700) confirmó las 408 pruebas y los 117 recorridos aportados desde Windows. Además, se comprobaron 14 variantes de los fondos y se superaron 162 controles de ampliación. Los recortes de detalle de procedencia incompleta se mantienen excluidos.

**Decisión pendiente** sobre las doce familias de RL-04c.b a RL-04c.m y seis ajustes de navegación de RL-04c.N1 a N6. Cada propuesta se puede aceptar o exceptuar por código. La revisión de los mapas se desglosa en [RL-04d](rl04d-revision.md).

## Cómo representar los 20 puntos del visor de detalle

Se conserva el expediente completo de P5. Las propuestas cambian la forma de representar los lugares. Ninguna coordenada se ha desplazado.

| Propuesta | Cantidad | Lugares |
|---|---:|---|
| Conservar la ciudad o el yacimiento | 4 | Dotán, Belén (Efrata), Bosra, On |
| Señalar como hipótesis y explicar la alternativa | 3 | Adulam, Mahanaim, Peniel |
| Retirar el punto independiente y mantener el contexto | 13 | Padán-aram, Alón-bacut, Migdal-eder, Quezib, Timnat, Rehobot (pozo), Seba (pozo), Abel-mizraim (Atad), Galaad (región), Sucot (de Jacob), Rehobot junto al río, Gosén, Ramesés |

Los cuatro primeros lugares sirven para orientar al lector. La posición de Dotán, por ejemplo, no permite localizar la cisterna de José. Para Mahanaim y Peniel se distinguen los dos montículos propuestos y se indica la incertidumbre. La tierra de Ramesés se representa como una región. Se conserva en el expediente la referencia a la ciudad de Pi-Ramsés.

Los 17 puntos procedentes de P4 tienen coordenadas decimales sin datum declarado en el documento de origen. Se contrastaron los siete puntos que conservarían símbolo y la referencia urbana de Pi-Ramsés. Las diferencias de posición se detallan en la [matriz individual](rl04c-propuestas.json), con las fuentes consultadas. Las formas Belén y Efrata de P4 coinciden en la misma ubicación. El acta P5-AP-02 prevalece sobre tres indicadores de estado desactualizados en el GeoJSON de Bosra, Dotán y Ramesés.

## Ajustes de navegación

| Código | Propuesta | Efecto |
|---|---|---|
| RL-04c.N1 | Tigris | Conservar el rótulo y el destino único en `lugares/hidekel`. El enlace antiguo de Tigris sigue funcionando en el ensayo. |
| RL-04c.N2 | Save y Save Quiriataim | El rótulo de la campaña remite a la llanura de Gn 14,5. Retirar la vuelta indebida del valle del Rey de Gn 14,17. |
| RL-04c.N3 | Bosra | Vincular «Bosra / Busayra» en el mapa de Edom con la ficha. |
| RL-04c.N4 | Beerseba | Vincular la parada del viaje a Egipto de Gn 46,1–5 con la ficha. |
| RL-04c.N5 | Fichas y mapas | Recuperar 27 vueltas que faltan en 19 fichas y añadir las dos de N3 y N4. En Egipto, incorporar dos enlaces fuera del artículo. Mantener el acceso contextual de Encina de More en la ficha y en su ventana de consulta. |
| RL-04c.N6 | Índice | Mostrar el icono donde haya un rótulo asociado al lugar. Pasar de 56 iconos a 67 y conservar el contexto sin punto de Encina de More. |

Las altas de iconos corresponden a **Belén (Efrata), Bosra, Dotán, Edom (territorio), El-Parán, Galaad (región), Gosén, Jaboc, Mahanaim, Montes de Ararat, Peniel, Rehobot (pozo), Seba (pozo), Sucot (de Jacob)**. Se retiran los de Parán y Save y se suprime el icono de la fila duplicada de Tigris. El-Parán mantiene su identidad propia.

**Ensayo de navegación superado.** Los 98 enlaces conservados y los 29 nuevos forman 127 parejas de ficha y mapa en 68 fichas. Para cada pareja se leyó el enlace, se abrió el mapa y se activó la vuelta a la ficha en Chromium. Se probaron tres anchos, con [381 recorridos de ida y vuelta](https://github.com/alextorurdi/biblilu/actions/runs/49797338566), nueve pruebas de alias y exclusiones y tres de la ventana de Encina de More. El recuento incluye dos rótulos de Canaán en un mismo mapa con una sola vuelta y una relación exclusivamente contextual.

El ensayo usa una copia del catálogo en memoria. N6 se comprobó contra el índice actual sin modificar sus páginas. Las diez láminas ilustradas ofrecen enlaces de contexto, sin resaltar una posición dentro de la imagen. Las 379 menciones de partida se conservan para RL-05. Las 44 entidades del Atlas de Pueblos permanecen intactas.

## Decisiones individuales

Cada familia se despliega por separado. En las tablas, «sin mapa» conserva la ficha sin representación cartográfica propia y «contexto» evita señalar una localización independiente. La columna de mapas recoge el catálogo propuesto. Las líneas de ríos y el contorno del mar Muerto son referencias actuales. La referencia propuesta para el Jaboc se mantiene en una capa separada con atribución a [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

<details>
<summary><strong>RL-04c.b · Geografía primordial y diluvio</strong> (8)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.b.1 | Cus | Sin mapa | — | Distinguir el Cus de Gn 2,13 de Nubia histórica y de la propuesta casita. Mantenerlo sin punto. |
| RL-04c.b.2 | Edén | Sin mapa | — | Los ríos identificables del relato no fijan la posición del jardín. Reservar el estudio conjunto para Ríos del Edén. |
| RL-04c.b.3 | Enoc | Sin mapa | — | La ubicación de Nod y la identificación de la ciudad permanecen abiertas. |
| RL-04c.b.4 | Gihón | Sin mapa | — | Evitar la equivalencia del Gihón de Gn 2,13 con el Nilo o con la fuente de Jerusalén. |
| RL-04c.b.5 | Havila | Sin mapa | — | Conservar por separado los contextos de Gn 2 y 25. No se ha establecido la identidad territorial. |
| RL-04c.b.6 | Montes de Ararat | Región | ararat | Conservar Ararat y Urartu como referencia regional. Examinar la base de relieve en RL-04d sin identificar una cumbre para el arca. |
| RL-04c.b.7 | Nod | Sin mapa | — | La relación al oriente de Edén solo aporta orientación relativa. |
| RL-04c.b.8 | Pisón | Sin mapa | — | La hipótesis del Ganges y las demás propuestas no fijan una ubicación. Reservar su análisis para Ríos del Edén. |

</details>

<details>
<summary><strong>RL-04c.c · Mesopotamia meridional, Sinar y Elam</strong> (8)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.c.1 | Acad | Contexto | cam | Conservar «Acad?» como referencia de la lista de ciudades en Cam. La capital histórica tiene identidad propia, pero su emplazamiento sigue discutido. |
| RL-04c.c.2 | Babel | Yacimiento | cam | Usar Babilonia como referencia urbana. El rótulo de la ciudad no ubica la torre ni fecha el relato. |
| RL-04c.c.3 | Calne | Sin mapa | — | La lectura del topónimo y sus posibles identificaciones siguen abiertas. Mantener el tratamiento sin localizador. |
| RL-04c.c.4 | Elam | Región | sem, guerra-1 | Representar Susiana y su entorno montañoso sin encerrar Elam en un punto o una frontera única del tiempo de Gn 14. |
| RL-04c.c.5 | Elasar | Contexto | guerra-1 | Conservar el nombre en la coalición de Gn 14. Sustituir en guerra-1 el círculo de posición por una nota sin emplazamiento, sin decidir entre Larsa y otras lecturas. |
| RL-04c.c.6 | Erec | Yacimiento | cam | Rotular Erec en Uruk, al-Warka. El yacimiento sirve de referencia a la ciudad, sin precisar el núcleo de una época de Nimrod. |
| RL-04c.c.7 | Sinar | Región | cam, guerra-1 | Indicar el sur mesopotámico en Cam y en guerra-1. Evitar que una chincheta o una frontera fija equipare Sinar con toda Mesopotamia. |
| RL-04c.c.8 | Ur de los Caldeos | Sitio propuesto | ur-haran | Distinguir el yacimiento meridional de Tell al-Muqayyar de su identificación probable con la Ur bíblica. Mantener la alternativa septentrional en la ficha y el trayecto como esquema. |

</details>

<details>
<summary><strong>RL-04c.d · Alta Mesopotamia, Asiria e hidrografía mesopotámica</strong> (12)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.d.1 | Asiria | Región | sem | En Sem, Asur identifica una región histórica de alcance variable. Separar el referente territorial de la ciudad y del antropónimo. |
| RL-04c.d.2 | Cala | Yacimiento | cam | Usar el yacimiento de Kalhu o Nimrud. Conservar Cala como título, sin deducir un fundador del nombre moderno. |
| RL-04c.d.3 | Ciudad de Nacor | Contexto | familia | En familia, usar el entorno del alto Balij como orientación. Evitar un punto independiente o una equiparación automática con Harán. |
| RL-04c.d.4 | Éufrates | Curso actual | promesas, familia | En familia y promesas, identificar el curso contemporáneo a escala regional. Mantener los tramos auxiliares de embalses separados. No señalar el vado de Jacob. |
| RL-04c.d.5 | Goim | Contexto | guerra-1 | Dejar Goim con interrogación en la relación de aliados de guerra-1. Suprimir el punto de apariencia urbana, porque cabe una lectura colectiva. |
| RL-04c.d.6 | Harán | Yacimiento | ur-haran, viaje-1, familia, p6-19-1, p6-22-1 | Conservar Harrán como referencia urbana en los cinco mapas. El destino de un itinerario esquemático no individualiza la casa de Labán. |
| RL-04c.d.7 | Mesopotamia | Región | promesas, familia | En familia, priorizar Alta Mesopotamia por Aram-Naharaim de Gn 24. En promesas, explicar el alcance geográfico más amplio como contexto. |
| RL-04c.d.8 | Nínive | Yacimiento | cam | Representar Nínive en el ámbito urbano de Kuyunjik y Nebi Yunus, sin confundirlo con Cala ni con la cuestión de la gran ciudad de Gn 10. |
| RL-04c.d.9 | Padán-aram | Región | — | Convertir la referencia de la llanura de Harán en rótulo regional del alto Balij. Diferenciar su alcance del de Mesopotamia. |
| RL-04c.d.10 | Rehobot-ir | Sin mapa | — | Conservar la nota de «amplias calles» y la incertidumbre sobre una ciudad independiente. No trasladar el punto de Nínive ni los de otros Rehobot. |
| RL-04c.d.11 | Resen | Sin mapa | — | La relación entre Nínive y Cala permite describir una posición relativa, pero no determinar una localidad ni un punto medio. |
| RL-04c.d.12 | Tigris | Curso actual | familia | En familia, conservar el rótulo Tigris, el identificador hidekel y un único destino. Mantener Hidekel como variante. Eliminar el enlace redundante a tigris según RL-01. |

</details>

<details>
<summary><strong>RL-04c.e · Levante septentrional y costa fenicia</strong> (4)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.e.1 | Damasco | Ciudad | guerra-3 | Señalar la ciudad como referencia del rescate de Lot. La continuidad urbana no permite ubicar la persecución dentro de la ciudad. |
| RL-04c.e.2 | Dan | Sitio propuesto | guerra-3 | Asociar Tel Dan y Laís con la identificación probable de Gn 14. Mantener separados el asentamiento, el personaje y los dos referentes tribales. |
| RL-04c.e.3 | Hoba | Contexto | guerra-3 | La relación segura es «al norte de Damasco». Sustituir la terminal de guerra-3 por una dirección abierta y un rótulo incierto. |
| RL-04c.e.4 | Sidón | Ciudad | cam | Conservar Sidón como ciudad costera. El rótulo de Cam remite a la ciudad, sin absorber al personaje homónimo. |

</details>

<details>
<summary><strong>RL-04c.f · Canaán central y región montañosa</strong> (7)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.f.1 | Alón-bacut | Contexto | — | La referencia de Beitin orienta hacia Betel. No localizar el árbol ni la sepultura de Débora. Aprovechar la nota de p6-25-1. |
| RL-04c.f.2 | Betel | Yacimiento | viaje-1, viaje-2, viaje-3, p6-19-1, p6-25-1 | Conservar Betel y su relación con Beitin. La posición representa la localidad, sin asignar punto propio al santuario o al sueño. |
| RL-04c.f.3 | Canaán | Región | ur-haran, viaje-1, promesas, legado, perdicion, cumplimiento, familia, p6-30-7, p6-31-10 | Distinguir la región de su sector meridional en familia. Conservar ambos rótulos con una sola vuelta desde la ficha por mapa y mantener indeterminados los límites. |
| RL-04c.f.4 | Dotán | Yacimiento | p6-27-2 | Conservar el tell en el valle de Dotán y su mapa de la venta. No identificar una cisterna concreta con la del relato. |
| RL-04c.f.5 | Encina de More | Contexto | viaje-1 | Conservar el enlace contextual de viaje-1 en las inmediaciones de Siquem, sin punto para el árbol. |
| RL-04c.f.6 | Hai | Sin mapa | — | Et-Tell es un candidato. Conservarlo en el texto y no añadir un punto principal a la ruta de Betel mientras haya alternativas abiertas. |
| RL-04c.f.7 | Siquem | Yacimiento | viaje-1, viaje-2, p6-24-2, p6-25-1, p6-27-2 | Identificar Tell Balata y distinguir la ciudad antigua de Neápolis. La posición de la ciudad no señala el altar ni el campamento. |

</details>

<details>
<summary><strong>RL-04c.g · Judá, Hebrón, Belén y Jerusalén</strong> (15)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.g.1 | Adulam | Sitio propuesto | — | Conservar como aproximación el tell de Khirbet esh-Sheikh Madhkur. Diferenciarlo de las cuevas y de otros restos del entorno. |
| RL-04c.g.2 | Belén (Efrata) | Ciudad | p6-25-1 | Usar una referencia compartida de Belén y Efrata. Evitar un segundo punto para la sepultura de Raquel o el territorio de Efrata. |
| RL-04c.g.3 | Cueva de Macpela → Macpela | Remisión | cumplimiento | Conservar la referencia específica a la cueva mediante la ficha de Macpela y el mismo rótulo de cumplimiento, sin otra geometría. |
| RL-04c.g.4 | El Señor proveerá | Sin mapa | — | El nombre dado por Abraham se refiere a un lugar narrativo. Mantenerlo sin punto propio ni coordenadas transferidas de Jerusalén. |
| RL-04c.g.5 | Enaim | Sin mapa | — | El camino hacia Timnat no fija el emplazamiento de Enaim. Evitar adoptar automáticamente una de las Timnat propuestas. |
| RL-04c.g.6 | Hebrón | Yacimiento | viaje-3, guerra-3, promesas, legado, perdicion, cumplimiento, p6-25-1, p6-27-2 | Usar Tell Rumeida para la ciudad antigua. Distinguir Macpela y Mamre y conservar las remisiones de Quiriat-arba sin duplicar la ciudad. |
| RL-04c.g.7 | Macpela | Contexto | cumplimiento | En cumplimiento, distinguir el recinto tradicional de la propiedad y de la cueva. El emplazamiento subterráneo no está demostrado. |
| RL-04c.g.8 | Mamre | Contexto | perdicion | Sustituir el punto de apariencia segura de perdicion por una referencia del entorno de Hebrón. Separar la tradición de Ramat el-Khalil y el antropónimo. |
| RL-04c.g.9 | Migdal-eder | Contexto | — | Dejar la torre sin punto. La tradición próxima a Beit Sahour no resuelve la ubicación del hito de Gn 35 ni su relación con Jerusalén. |
| RL-04c.g.10 | Moria | Región | cumplimiento | Mantener Moria como región discutida en cumplimiento. Señalar aparte la tradición de Jerusalén y evitar individualizar la montaña. |
| RL-04c.g.11 | Quezib | Contexto | — | Conservar la hipótesis de Khirbet ʿEn el-Kizbe en el expediente. Usar contexto de Judá sin punto principal. |
| RL-04c.g.12 | Quiriat-arba → Hebrón | Remisión | viaje-3, guerra-3, promesas, legado, perdicion, cumplimiento | Compartir Hebrón en los mapas heredados. No duplicar el yacimiento ni producir una segunda ficha extensa. |
| RL-04c.g.13 | Salem | Sin mapa | — | La propuesta de Jerusalén y la alternativa samaritana no permiten imponer una localización independiente. No fusionar con Moria. |
| RL-04c.g.14 | Save | Sin mapa | — | Desvincular de guerra-2, índice 3. El valle del Rey de Gn 14,17 se distingue de la llanura donde fueron derrotados los emim en Gn 14,5. |
| RL-04c.g.15 | Timnat | Contexto | — | Las candidaturas de et-Tebbane, Ras et-Tawil y Tel Batash requieren mantener abierta la identificación. Evitar un punto principal cerca de Adulam. |

</details>

<details>
<summary><strong>RL-04c.h · Neguev, Gerar, frontera egipcia y desiertos</strong> (15)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.h.1 | Beer-lahai-roi | Sin mapa | — | El pozo entre Cades y Bered solo tiene referencia relativa. La nota de legado puede orientar al lector sin identificar el pozo. |
| RL-04c.h.2 | Beerseba | Yacimiento | cumplimiento, p6-17-3, p6-19-1, p6-31-10 | Usar el tell como referencia de la ciudad histórica. Separar la ciudad, la región y los pozos. Añadir la asociación de p6-31-10 por la parada de Gn 46,1–5. |
| RL-04c.h.3 | Bered | Sin mapa | — | El par Cades–Bered no basta para deducir una posición. Conservar Bered sin símbolo ni línea de frontera. |
| RL-04c.h.4 | Cades → En-Mispat | Remisión | guerra-2, legado | En guerra-2 y legado, compartir el contexto de En-Mispat. Restringir la equivalencia al uso de Génesis. |
| RL-04c.h.5 | El-Parán | Contexto | guerra-2 | Mostrar la dirección hacia el extremo meridional en guerra-2. No privilegiar con un punto la tradición de Elat frente a Arabá. |
| RL-04c.h.6 | En-Mispat | Contexto | guerra-2, legado | Referir los oasis de Ain el-Qudeirat y Ain Qudeis como entorno probable de Cades-Barnea. Evitar situar allí un campamento demostrado. |
| RL-04c.h.7 | Esec (pozo) | Sin mapa | — | Mantener la nota del valle de Gerar en p6-17-3 sin derivar la ubicación del pozo del orden de los episodios. |
| RL-04c.h.8 | Gaza | Ciudad | cam | En Cam, usar la referencia de la ciudad histórica en el corredor costero. Evitar límites administrativos contemporáneos y extensiones antiguas fijas. |
| RL-04c.h.9 | Gerar | Región | cam, cumplimiento, p6-17-3 | Conciliar Cam, cumplimiento y p6-17-3. Dar prioridad al valle y distinguir la candidatura de Tel Haror de la ubicación de los pozos. |
| RL-04c.h.10 | Neguev | Región | viaje-1, viaje-2, legado, cumplimiento | Usar el rótulo regional del sur de Canaán. Sustituir un punto de destino de los viajes por un trayecto abierto al área. |
| RL-04c.h.11 | Parán | Sin mapa | — | Mantener la descripción regional del desierto. Sus límites son inciertos y no debe heredar el marcador de El-Parán. |
| RL-04c.h.12 | Rehobot (pozo) | Contexto | p6-17-3 | Retirar del primer plano la localización Bīr Abū Juheidim en p6-17-3 y el visor hasta el cotejo de RL-05. Mantener la referencia regional y preservar el expediente. |
| RL-04c.h.13 | Seba (pozo) | Contexto | p6-17-3 | Compartir el entorno de Beerseba. El punto heredado es el del tell y no identifica el pozo, por lo que corresponde una nota contextual. |
| RL-04c.h.14 | Sitna (pozo) | Sin mapa | — | Conservar la nota de p6-17-3 sin señalar un segundo pozo deducido del valle de Gerar. |
| RL-04c.h.15 | Sur | Región | legado | Rotular el desierto de Sur en el noroeste del Sinaí, evitando que el nombre se interprete como indicación cardinal. Mantener orientativo el camino de Agar. |

</details>

<details>
<summary><strong>RL-04c.i · Mar Salado y ciudades de la llanura</strong> (11)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.i.1 | Abel-mizraim (Atad) | Contexto | — | Mantener la era de Atad y el duelo como referencia relativa al Jordán. Ain Hajlah pertenece a una tradición de localización y no permite identificar la era. |
| RL-04c.i.2 | Adma | Contexto | cam | Conservar el rótulo conjunto incierto con Zeboim en Cam. La asociación con las ciudades de la llanura no fija su sitio. |
| RL-04c.i.3 | Bela → Zoar | Remisión | perdicion | Usar la equivalencia explícita con Zoar en perdicion. Conservar la entrada de Bela diferenciada de los antropónimos, sin geometría duplicada. |
| RL-04c.i.4 | Gomorra | Región | cam, perdicion | Unificar la zona de incertidumbre de la llanura en Cam y perdicion. Mantener Numeira como candidatura meridional sin equipararla con la ciudad. |
| RL-04c.i.5 | Hazezon-tamar | Contexto | guerra-2 | Conservar la interrogación en guerra-2. La identificación posterior con En-gadi en 2 Cr 20,2 sirve de orientación, sin determinar la estación de Gn 14. |
| RL-04c.i.6 | Lasa | Contexto | cam | Conservar «Lasa?» en Cam como extremo textual de un límite. No prolongar una línea hasta un sitio supuesto. |
| RL-04c.i.7 | Mar Salado | Contorno moderno | promesas, perdicion | Usar el contorno moderno del mar Muerto para orientar. Distinguir las balsas industriales del sur. No trasladar la orilla actual a Sidim ni a las ciudades del relato. |
| RL-04c.i.8 | Sidim | Región | guerra-2 | En guerra-2, indicar la cuenca meridional como hipótesis de valle. Evitar el trazado de una paleocosta o la localización de los pozos de asfalto. |
| RL-04c.i.9 | Sodoma | Región | cam, viaje-3, perdicion | Sustituir el punto de viaje-3 por la advertencia regional de Cam y perdicion. Conservar abiertas la propuesta meridional de Bab edh-Dhra y la nororiental de Tall el-Hammam. |
| RL-04c.i.10 | Zeboim | Contexto | cam | Compartir el rótulo incierto de Adma en Cam. Evitar una segunda coordenada o el traslado de un topónimo homónimo. |
| RL-04c.i.11 | Zoar | Región | perdicion | Conservar el rótulo hipotético vinculado a Bela. Ghor as-Safi orienta sobre la Zoara de épocas posteriores, sin demostrar la situación de la ciudad del relato. |

</details>

<details>
<summary><strong>RL-04c.j · Transjordania, Galaad, Moab y cuenca del Jordán</strong> (11)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.j.1 | Astarot Karnaim | Contexto | guerra-2 | Usar Basán para orientar el episodio de guerra-2. La relación con Astarot y Carnaim no establece un solo emplazamiento. |
| RL-04c.j.2 | Galaad (región) | Región | p6-22-1 | En p6-22-1, mostrar la región montañosa de extensión variable. Khirbet Jel'ad aporta una referencia local, insuficiente para fijar el territorio o el pacto. |
| RL-04c.j.3 | Ham | Contexto | guerra-2 | Conservar «Ham (?)» en la campaña de guerra-2 y distinguirlo de Cam. No colocar la etapa en Tell Ham sobre la sola base del nombre. |
| RL-04c.j.4 | Jaboc | Curso actual | p6-23-1 | Representar el curso actual del Zarqa en capa diferenciada con atribución. No derivar un vado de la proximidad de Peniel y Mahanaim. |
| RL-04c.j.5 | Jordán | Curso actual | perdicion, familia | Conservar la línea moderna del Jordán entre los lagos y el mar Muerto en su función orientativa. Excluir segmentos espurios al sur, sin inferir pasos de los patriarcas. |
| RL-04c.j.6 | Lugar del pacto Jacob–Labán | Sin mapa | — | El entorno de Galaad proporciona contexto. El relato del pacto y sus dos denominaciones no determinan el lugar del majano. |
| RL-04c.j.7 | Mahanaim | Sitio propuesto | p6-23-1 | Señalar con interrogación el candidato occidental de Tulul adh-Dhahab. Evitar que la agrupación de p6-23-1 lo identifique con Peniel. |
| RL-04c.j.8 | Moab | Sin mapa | — | Conservar la descripción territorial al este del mar Muerto. Los límites cambiantes y la distinción de persona, pueblo y territorio desaconsejan importar un anclaje tribal. |
| RL-04c.j.9 | Peniel | Sitio propuesto | p6-23-1 | Distinguir el candidato oriental de Tulul adh-Dhahab de Mahanaim y de otras propuestas en el valle. No localizar allí el vado, la lucha ni una torre bíblica. |
| RL-04c.j.10 | Save Quiriataim | Contexto | guerra-2 | Reservar el índice 3 de guerra-2 para la llanura de Gn 14,5. Distinguirla del valle de Save de Gn 14,17 y de un emplazamiento urbano. |
| RL-04c.j.11 | Sucot (de Jacob) | Contexto | p6-23-1 | En p6-23-1, situar el contexto del valle sin decidir entre Tell Deir Alla y Tell al-Khsas. Mantener la distinción de Sucot de Egipto. |

</details>

<details>
<summary><strong>RL-04c.k · Edom, Seir y ciudades de sus reyes</strong> (8)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.k.1 | Avit | Sin mapa | — | El dato de la ciudad real de Hadad en Gn 36 no autoriza a ubicar Avit a partir del escenario de su victoria. |
| RL-04c.k.2 | Bosra | Yacimiento | p6-26-1 | Usar Busayra como referencia de Bosra de Edom. Proponer un enlace al rótulo visible de p6-26-1. Evitar confundirla con Bostra de Siria o la homónima de Moab. |
| RL-04c.k.3 | Dinaba | Sin mapa | — | La mención de la ciudad de Bela en Gn 36 no establece una ubicación. No heredar la geometría de la Bela identificada con Zoar. |
| RL-04c.k.4 | Edom (territorio) | Región | p6-26-1 | Conservar un rótulo territorial diferenciado de la persona y del pueblo. Mostrar el núcleo oriental sin proyectar las fronteras de la Idumea tardía. |
| RL-04c.k.5 | Masreca | Sin mapa | — | Mantener Jebel Mishraq como propuesta textual. No deducir de la procedencia de Samla ni su residencia ni el centro de un reino. |
| RL-04c.k.6 | Pau | Sin mapa | — | Mantener la ciudad del último rey de la lista sin coordenadas. Las variantes del nombre no acreditan un lugar del mapa de Edom. |
| RL-04c.k.7 | Rehobot junto al río | Contexto | — | Retirar el punto de Ras er-Rihab como opción única. Mantener en la ficha el Wadi Ghuwayr y la hipótesis del Éufrates, sin mapa narrativo propio ni confusión con el pozo o Rehobot-ir. |
| RL-04c.k.8 | Seir | Región | guerra-2, p6-23-1, p6-26-1 | Conservar el núcleo montañoso al este de la Arabá en los tres mapas. No fijar el alcance occidental discutido ni confundir la región con el personaje. |

</details>

<details>
<summary><strong>RL-04c.l · Egipto y valle del Nilo</strong> (5)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.l.1 | Egipto | Región | cam, viaje-2, promesas, legado, cumplimiento, p6-27-2, p6-30-7 | Control exclusivamente técnico de siete asociaciones. Preparar las dos vueltas P6 fuera del cuerpo y conservar íntegro el HTML hasta la revisión de Éxodo. |
| RL-04c.l.2 | Gosén | Región | p6-31-10 | En p6-31-10, usar una franja difusa del delta oriental en torno al Wadi Tumilat. Evitar límites cerrados o una equivalencia completa con Ramesés. |
| RL-04c.l.3 | Nilo | Curso actual | — | Ofrecer la línea moderna del Nilo con sus dos brazos principales actuales como orientación. Evitar reconstruir el delta antiguo o resolver mediante ella la expresión «río de Egipto». |
| RL-04c.l.4 | On | Yacimiento | — | Usar el ámbito urbano de Heliópolis, Iunu, en El-Matariya. Evitar señalar la vivienda de un sacerdote o un templo concreto de la época de José. |
| RL-04c.l.5 | Ramesés | Región | — | Distinguir la tierra de Ramesés de Gn 47,11 del sitio urbano de Pi-Ramsés en Qantir. Conservar la referencia urbana documentada sin usarla para fijar el territorio o fechar el relato. |

</details>

<details>
<summary><strong>RL-04c.m · Arabia meridional y límites de Joctán</strong> (2)</summary>

| Código | Ficha | Representación | Mapas | Criterio |
|---|---|---|---|---|
| RL-04c.m.1 | Mesa | Sin mapa | — | La referencia limítrofe de los descendientes de Joctán no resuelve el tipo o el emplazamiento de Mesa. No trazar una ruta desde un punto supuesto. |
| RL-04c.m.2 | Sefar | Contexto | sem | Conservar «Séfar?» en Sem y Sefar como título de la ficha. Mantener abiertas Ẓafār y la alternativa costera, sin identificar un punto ni fijar el límite de Joctán. |

</details>

## Expediente

- [Cierre técnico y custodia de RL-04b.2](rl04b2-cierre.json)
- [Propuestas y referencias de las 106 fichas](rl04c-propuestas.json)
- [Plan de iconos por ficha](rl04c-indice-candidato.json)
- [Control de geometrías, mapas y vueltas](cartografia/rl04c/control.json)
- [Catálogo para el ensayo aislado](cartografia/rl04c/catalogo-candidato.json)
- [Registro de avance y reservas](rl04a4-protocolo-revision-individual.json)

La verificación local de datos requiere Python y Pillow. La vista del ensayo se sirve únicamente en la máquina que lo ejecuta. La opción de prueba necesita Playwright y Chromium.

```sh
python scripts/audit_rl04c.py
python scripts/audit_rl04_index.py
python scripts/preview_rl04c.py --test
python scripts/preview_rl04c.py
```
