# BIBLILU · Génesis 25–50 · Fase 4: fichas de apéndices

**Estado al 30/11/2026: 137 fichas definitivas más un alta adicional (Zera), integradas en la versión editorial sin publicación web; pendiente reejecutar el control integral P4.** El editor ha entregado los textos definitivos, su bibliografía y las coordenadas. Esta entrega sustituye las leyendas antiguas de «pendiente de aprobación» del Word y de los primeros borradores.

P3 estaba cerrada desde el 25/11/2026: 874 versículos BES, 19 escenas y 1.973 menciones reconciliadas. Al iniciar esta entrega, P4 contenía un inventario de 137 altas, 109 IDs propuestos, 28 IDs por fijar y cinco cotejos de identidad. Ahora las 137 redacciones están aprobadas e implementadas en un catálogo editorial reproducible. Los textos bíblicos y las páginas públicas permanecen en su estado anterior; la publicación corresponde a P9.

## Entrega por apéndice

| Apéndice | Fichas definitivas | Lectura |
|---|---:|---|
| Onomástico | 33 | [Textos](p4-genesis-25-50/fichas/onomastico.md) |
| Lugares | 31 | [Textos](p4-genesis-25-50/fichas/lugares.md) |
| Seres Vivos | 10 | [Textos](p4-genesis-25-50/fichas/animales.md) |
| Materiales | 15 | [Textos](p4-genesis-25-50/fichas/materiales.md) |
| Tribus | 17 | [Textos](p4-genesis-25-50/fichas/tribus.md) |
| Objetos y Símbolos | 27 | [Textos](p4-genesis-25-50/fichas/objetos.md) |
| Instrumentos Musicales | 1 | [Texto](p4-genesis-25-50/fichas/instrumentos.md) |
| Medidas y Unidades | 4 | [Textos](p4-genesis-25-50/fichas/medidas.md) |
| **Total** | **138** | [Registro maestro](p4-registro-maestro-altas-genesis-25-50.md) |

## Implementación realizada

- Los 28 IDs pendientes están fijados, sin colisiones con las 451 rutas históricas. Hamor, Hira, Potifar, Potifera y Siquem (hijo de Hamor) disponen de aprobación textual e identidad explícita en la entrega definitiva.
- Se han resuelto 62 menciones de P3 que estaban clasificadas sin ID. Se preservan las 1.973 menciones, sus posiciones, contextos y exclusiones.
- Se añaden tres remisiones: **Israel → Israelitas**, **Hebreos → Israelitas** y **Almendra → Almendro**. La remisión Vaca → Ganado Bovino ya estaba corregida y se conserva.
- Se preparan nuevas menciones y relaciones para 139 fichas históricas, sin reescribir sus textos aprobados. Se preservan las distinciones persona/tribu/lugar y los homónimos.
- Se completa la revisión retrospectiva de las 42 nuevas fichas de Materiales y Objetos en Gn 1–24, con las variantes y controles contextuales documentados en [el inventario retrospectivo](p4-genesis-25-50/retrospectiva-genesis-1-24.json). Los metadatos de las fichas incorporan las referencias válidas; los enlaces sobre el texto se aplicarán en P6.
- Se conserva la redacción de las fichas. Los ajustes de importación se limitan a controles editoriales pegados al texto, estilos de título incorrectos, un rótulo repetido, un espacio y un párrafo duplicado; quedan registrados [caso por caso](p4-genesis-25-50/ajustes-de-importacion.json).

## Bibliografía y coordenadas

La [bibliografía consolidada](p4-genesis-25-50/bibliografia.md) contiene **187 referencias**: 69 históricas intactas, 89 nuevas del documento aportado y 29 referencias adicionales identificadas para las citas incluidas en las fichas. Se reutilizan los IDs de BDB, HALOT y el diccionario de imágenes bíblicas, sin duplicar sus registros. Las citas explícitas se distinguen de la bibliografía de apoyo; la identificación de una referencia no equivale a haber consultado íntegramente la obra.

**P4-BIB-01, aprobada expresamente por el editor:** corregir «Elitzur, 2014» a **«Elitzur, 2004»** en Dotán y Quezib. La decisión y la obra se conservan en [complemento-bibliografico.json](p4-genesis-25-50/complemento-bibliografico.json).

Las [20 filas de coordenadas](p4-genesis-25-50/coordenadas.json) corresponden a **19 fichas**: Belén y Efrata comparten identidad y coordenadas. Esec y Sitna permanecen sin coordenadas puntuales. Se conservan los grados de certeza, las referencias regionales y los emplazamientos hipotéticos del documento; P4 no convierte esos puntos en límites territoriales ni genera mapas.

## Validación y límite del cierre

El control original de 137 fichas consta en el [control reproducible](p4-genesis-25-50/control-validacion.json) comprueba la fidelidad textual de las 137 fichas, IDs, remisiones, menciones, bibliografía, coordenadas, 140 páginas nuevas de revisión, ocho índices y los enlaces internos. Las 451 rutas históricas se conservan. La versión HTML de revisión se genera fuera de `docs/`; no se cambia el flujo público de construcción o publicación.

**Zera (padre de Jobab), Gn 36:33:** alta adicional P4-ALT-138 autorizada por el editor tras el lote original. Se resuelve exclusivamente su mención contextual y se enlaza recíprocamente con Jobab, rey de Edom. Su posible identidad con el hijo de Reuel queda abierta. La redacción es nueva por encargo y el control integral debe repetirse. Permanecen once registros clasificados sin ficha y 47 exclusiones/contextos sin destino.

El cierre comprende las fichas entregadas y sus metadatos. Las notas de las escenas mantienen su propio estado: Tof, Kibrá y Plata/Siclo conservan los acuerdos anteriores; la redacción de la nota de Gn 37:24 requiere todavía validación literal y se presenta junto a la escena en P6. No se trata la aprobación de una ficha como aprobación automática de una nota distinta.

## Punto de reanudación

**Siguiente paso: repetir la consolidación, vista de revisión y control P4; después P5**, recursos documentales y gráficos. Usar el [traspaso P5–P6](p4-genesis-25-50/traspaso-p5-p6.md), el catálogo y las coordenadas de esta entrega. P6 incorporará los enlaces y notas en las escenas; P7 revisará la documentación general; P8 verificará la integración completa y P9 publicará lo aprobado.

Fuentes y reproducción: [README de la entrega](p4-genesis-25-50/README.md), [procedencia y huellas de los documentos](p4-genesis-25-50/fuentes.json). El historial anterior de este archivo conserva el plan inicial del 25/11/2026.
