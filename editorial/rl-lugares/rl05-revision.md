# RL-05 · Lugares de Génesis

**18 de diciembre de 2026 · Propuestas para revisión editorial.** La base es el [cierre de RL-04](rl04f-aprobacion.json) de la rama `revision-lugares`, revisión `8ab90fbc59b0c0caf712e65ab47f7cd2f8fb8528`. Las fichas públicas, las escenas, los datos y el texto bíblico se mantienen intactos.

La propuesta contaría **387 parejas de ficha y versículo en 262 versículos**. El índice anterior y la entrega cartográfica tienen 379 parejas cada uno, con cuatro diferencias de identidad. La incorporación de diez menciones de la cueva y la clasificación contextual de dos referencias a Egipto explican el aumento neto de ocho. Los resultados incluyen la nota aprobada de Rehobot-ir, todavía pendiente de integración.

| Control | Resultado |
|---|---|
| Censo | 102 fichas principales y 4 remisiones. Tres redirecciones conservadas |
| Texto | 34 escenas y 1.533 versículos cotejados con la fuente BES, normalizando espacios y restituyendo caracteres indicados por el marcado |
| Evidencia | 478 casos revisados. 386 explícitos, 1 recuperado, 90 contextuales y 1 de identificación discutida |
| Acceso desde el texto | 19 ajustes simulados. 404 enlaces a Lugares en el cuerpo y 1 en la nueva nota |
| Acceso desde las fichas | 387 retornos de mención y 2 contextuales propuestos. Las 107 citas enlazadas del cuerpo se controlan por separado |
| Fuentes | 25 expedientes, 893 unidades, 1.669 localizadores y 819 asignaciones bibliográficas |
| Citas de apoyo | 237 de Génesis, 250 de otros libros y 2 de recepción extrabíblica |

## RL-05.1 · Menciones y homónimos

Aplicar la [matriz de menciones](rl05/menciones.json). Cada registro incluye la referencia, la clase, la razón, las diferencias con la base y, cuando existe, el identificador de palabra hebrea. Una pareja cuenta una vez aunque se repita un término. Las referencias académicas y los intervalos desglosados se conservan aparte. La clasificación propuesta distingue los siguientes casos.

- **Egipto.** En [Gn 42:5](https://biblehub.com/interlinear/genesis/42-5.htm) la traducción aclara el destino del viaje. En [Gn 42:6](https://biblehub.com/interlinear/genesis/42-6.htm) explicita el país gobernado por José. Falta el nombre propio hebreo en ambos versículos. Proponemos 68 menciones computables y dos accesos contextuales con sus vueltas. Se conserva la redacción de la ficha hasta Éxodo y las dos vueltas del módulo cartográfico externo.
- **Canaán y Adulam.** Conservar [Gn 50:11](https://biblehub.com/interlinear/genesis/50-11.htm) y Gn 38:1,12. La traducción expresa geográficamente la procedencia indicada por el gentilicio. En Gn 38:20 el topónimo queda implícito, sin nota de recuperación.
- **Asiria y Egipto.** El hebreo contiene el topónimo en [Gn 25:18](https://biblehub.com/interlinear/genesis/25-18.htm) para Asiria y en Gn 41:30,34,48 y 46:7 para Egipto. Al faltar una expresión geográfica equivalente o una nota que la recupere, mantenerlos como contexto.
- **Hidrónimos.** Contar el Nilo en Gn 41:1,17 y conservar como contexto las referencias al río en 41:2,3,18. En Gn 15:18 el hidrónimo «río de Egipto» no añade una mención autónoma del país. La identificación con el Nilo sigue discutida. Conservar la explicación de la actual nota 107.
- **Galaad y Edom.** Mantener las cuatro menciones de la [región](https://biblehub.com/hebrew/1568.htm) en Gn 31:21,23,25 y 37:25 y las tres del [hito del pacto](https://biblehub.com/hebrew/1567.htm) en 31:47–49, con los enlaces independientes a Majano. Conservar los seis usos territoriales de Edom en 32:3 y 36:16,17,21,31,32. En 36:43 prevalece el colectivo de Tribus.
- **Enoc, Sidón y Quiriat-arba.** Aplicar las decisiones de [RL-01c.3](rl01c3-propuestas.json). El primer Enoc de Gn 4:17 y el de 4:18 remiten al hijo de Caín. El segundo de 4:17 permanece en la ciudad. Sidón de 10:19 es geográfico. En 35:27 Quiriat-arba y Hebrón remiten a la misma ficha, con un retorno. Se mantienen aparte las correcciones pendientes del Onomástico.

## RL-05.2 · Cueva de Macpela y Macpela

Conservar la [remisión por especificidad aprobada](rl01b-decisiones.json) y aplicar una navegación más precisa que la de P3. La evidencia distingue [cueva](https://biblehub.com/hebrew/4631.htm) y [Macpela](https://biblehub.com/hebrew/4375.htm).

| Versículos | Enlace visible propuesto | Retornos de mención |
|---|---|---|
| Gn 23:9 y 25:9 | «cueva de Macpela» a la cueva | Desde ambas fichas |
| Gn 23:19, 49:30 y 50:13 | «cueva del campo de Macpela» a la cueva | Desde ambas fichas |
| Gn 23:17 | «Macpela» al lugar y «cueva» a la cueva | Desde ambas fichas |
| Gn 23:11,20 y 49:29,32 | «cueva» a la cueva | Solo desde la cueva |
| Gn 50:5 | Conservar «tumba» sin añadir enlace geográfico | Contexto de sepultura |

El resultado son diez menciones de la cueva y seis del lugar. En cinco expresiones compartidas prima el destino específico. Se respeta «Efrón el hitita» y «hijos de Het». La cueva de Lot de Gn 19:30 queda excluida.

## RL-05.3 · Nota de Rehobot-ir y navegación

Aplicar el [plan de enlaces y retornos](rl05/navegacion.json) y la [tabla de equivalencias de notas](rl05/notas.json) en la futura integración. La simulación verifica posiciones y solapamientos, sin reescribir HTML.

- En Gn 10:11 la llamada iría tras «amplias calles», antes de la coma. Usar literalmente la [nota aprobada en RL-01c.2c](rl01c2-propuestas.json) con enlace en «Rehobot-ir» a `lugares/rehoboot`. La mención recuperada se cuenta una sola vez. La [doble interpretación](https://classic.net.bible.org/passage.php?passage=Gen+10%3A11) queda expresa.
- La nota nueva ocuparía el número 70. La de Asur, al final del versículo, pasa de 70 a 71. Se mantienen las primeras 69 y se desplazan las 195 restantes. La 192 pasaría a 193. La 214 pasaría a 215 con llamadas en Gn 37:5 y 37:8. El candidato tendría 265 notas y 266 llamadas. El expediente conserva las huellas del texto normalizado previo de cada nota.
- Añadir los accesos ausentes a Egipto en Gn 26:2 y 46:3–4 y a Betel en 35:1. Enlazar «Valle del Rey» con Save en 14:17, sin aumentar la cuenta. Ampliar el enlace de 36:37 a «Rehobot, junto al río». El pozo de 26:22 conserva su propio destino.
- Los 396 accesos actuales a Lugares se refieren a 376 parejas. Los 618 retornos de los módulos históricos llegan a destinos válidos, aunque 215 repiten una pareja. De las 403 parejas distintas, conservar 375 computables y dos contextuales. Apartar las 26 ajenas al recuento y añadir las doce que faltan, diez de la cueva, Sidón y Rehobot-ir. Preservar por separado las citas del cuerpo.
- En RL-06 habrá que probar las llamadas, referencias inversas, vínculos de notas, formato de las palabras de Dios y controles de regresión en HTML, modales y generadores antes de cualquier publicación.

## RL-05.4 · Relaciones y artículos

La [matriz de relaciones](rl05/relaciones.json) distingue 174 pares recíprocos y 132 direcciones sin inversa. No generar inversas por simetría. De las 480 direcciones, 181 comparten una mención computable. Un pasaje de apoyo o la aparición de un nombre en la otra ficha solo constituyen indicios.

Se han revisado por separado las [34 direcciones sin apoyo compartido ni coincidencia literal del título](rl05/contextos.json). Proponemos mantener 20 como contexto, presentar 9 únicamente como hipótesis, agrupar Macpela–Quiriat-arba bajo Hebrón y dejar cuatro en reserva. Estas últimas son Adulam–Hebrón, Elasar–Asiria y los enlaces de los montes de Ararat al Éufrates y al Tigris. La falta de enlace no cambia la cartografía aprobada.

| Caso | Tratamiento propuesto |
|---|---|
| 52 relaciones con otros apéndices | Conservar los 38 destinos comprobados. Separar la anotación de Eliezer de la ruta para Damasco |
| 20 entradas pendientes | Desglosadas en 25 destinos. Adoptar 24 rutas verificadas. Hamat carece de ficha y se conserva sin enlace. Evitar la sustitución por la tribu de los hamateos |
| Havila | En Gn 25:18 enlazar Sur con `lugares/shur`. En Mesa y Sefar remitir al [hijo de Joctán de Gn 10:29](https://biblehub.com/interlinear/genesis/10-29.htm) cuando se trate de la genealogía, sin identificarlo con la región |
| Amrafel y Harán | Para Amrafel conservar el ID `onomastico/amrafael` que usan 14:1,9. En la familia de Taré, Harán es el personaje de 11:26 |
| 53 enlaces heredados entre fichas | Mantener siete que la propuesta de base no recogía. El vínculo Tigris–Hidekel se resuelve con la redirección aprobada, evitando que la propia ficha se enlace a sí misma |
| Artículos | Mantener ocho enlaces a tres páginas «Próximamente». Trasladar el vínculo de «Ríos del Edén» de Tigris a la ficha consolidada `lugares/hidekel`. El contenido de los artículos queda a cargo del editor |

## RL-05.5 · Redacción, cartografía y bibliografía

Las [dos correcciones propuestas](rl05/propuestas.json) afectan solo a los cuerpos académicos y a su trazabilidad posterior.

1. En Galaad, dejar «Jacob huyó de Padán-aram con su familia y sus bienes, cruzó el río y se encaminó hacia Galaad». [Gn 31:21](https://biblehub.com/interlinear/genesis/31-21.htm) usa el término río. Se mantiene la [reserva del editor](../p3-lugares-decisiones-genesis-25-50.md) para una posible nota interpretativa posterior.
2. En la ficha del pozo, homogeneizar las dos referencias a «Rehobot-ir» y «Rehobot junto al río». [Hastings](https://www.studylight.org/dictionaries/eng/hdb/r/rehoboth.html) y [Brown–Driver–Briggs, entrada 7344, acepción 2](https://biblehub.com/hebrew/7344.htm) recogen la propuesta tradicional de er-Ruhaibeh. No justifican fijar el pozo en Bīr Abū Juheidim. Conservar la representación regional sin punto en la lámina de Isaac `p6-17-3`.

Las [referencias de apoyo](rl05/referencias.json) se han desglosado en 2.012 parejas de ficha y versículo de Génesis y 304 intervalos de 41 libros externos. Se verificaron los límites de las citas principales. Se conservan las advertencias de numeración hebrea, las variantes textuales y los testimonios de Jubileos y del Apócrifo del Génesis fuera del cómputo.

| Fuente | Resolución o reserva |
|---|---|
| Canaán | [Astour, 1965, p. 348](https://tekhelet.com/pdf/Astour-Canaan-1965.pdf) propone una derivación relacionada con Occidente. Evitar atribuirle la tesis de la púrpura. Conservar la discusión de alternativas en Lugares. Registrar el cotejo para Tribus sin modificarlo |
| Sodoma | La [retractación de Scientific Reports 15, 14291](https://doi.org/10.1038/s41598-025-99265-5) de 24 de abril de 2025 queda como antecedente historiográfico. Excluir el artículo de 2021 como prueba de destrucción o identificación |
| Dinaba | La [entrada de Gesenius](https://www.studylight.org/lexicons/eng/hebrew/1838.html) formula la asociación con el saqueo como posibilidad. Falta comprobar la paginación de la edición de 1857. Conservar el origen incierto |
| Léxico | Precisar los localizadores de Brown–Driver–Briggs para [Beerseba](https://biblehub.com/hebrew/884.htm), [Esec](https://biblehub.com/hebrew/6230.htm), [Gaza](https://biblehub.com/hebrew/5804.htm), [Gerar](https://biblehub.com/hebrew/1642.htm), [Rehobot](https://biblehub.com/hebrew/7344.htm), [Seba](https://biblehub.com/hebrew/7656.htm) y [Sitna](https://biblehub.com/hebrew/7856.htm) |
| Quezib | El [sumario de la revista](https://www.jstor.org/stable/i23485147) confirma a Mark Leuchter, *Journal of Biblical Literature* 132(2), 2013, pp. 209–227. Conservar [Elitzur, 2004](https://www.eisenbrauns.org/books/titles/978-1-57506-071-2.html) como referencia bibliográfica. Ambos quedan fuera de la justificación directa mientras falte un pasaje cotejado |

**Pendiente antes del cierre de RL-05.** La verificación de claves y de las 26 rutas locales está completa. El inventario recoge 459 URL web distintas. No se ha certificado la lectura íntegra de todas las obras. Un filtro sobre el campo de acceso heredado de RL-03 señala 537 unidades con al menos una fuente de acceso parcial o pendiente. La cifra incluye unidades respaldadas además por otras fuentes. Para cada caso hay que comprobar si la fuente disponible sostiene la afirmación concreta y mantener la reserva o retirar la atribución cuando proceda. Los índices de la matriz permiten hacerlo por obra y unidad, sin releer las fichas completas.

De las 82 asignaciones sin uso directo en las matrices, 76 corresponden a expedientes de método o preparación. Separar como bibliografía auxiliar las otras seis, en Bela, Cueva de Macpela, Quezib y Quiriat-arba. No presentar HALOT para Adulam ni Reyburn y Fry para los pozos como consultas íntegras. La aprobación de estas propuestas no certifica el resto de la bibliografía ni autoriza la publicación.

## Reproducción del control

El [flujo de revisión](../../.github/workflows/rl05-revision.yml) fija las dos entradas externas y verifica sus huellas antes de procesarlas. Los lemas y los identificadores proceden de [Open Scriptures Hebrew Bible](https://github.com/openscriptures/morphhb/tree/6a5db284c715c18b239422e57bb89684e6a19f00), bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). La selección de lemas, el cruce editorial y la equivalencia de 33 referencias de Gn 31–32 son propios del proyecto. El control de límites usa la tabla numérica predeterminada de [Bible Passage Reference Parser](https://github.com/openbibleinfo/Bible-Passage-Reference-Parser/blob/38cc83b455948923177f6f3acdf4b8f87412215b/esm/lang/en.js), sin ejecutar el programa externo.

El [programa](../../scripts/audit_rl05.py) compara las seis salidas con los archivos guardados. La opción de generación escribe exclusivamente en `build/rl05`. [RL-OPT-01](../rl-opt-01.md) fija el próximo control orientativo en el 24 % al cierre de RL-05. El último saldo comunicado del 31 % es histórico. La fase sigue abierta.
