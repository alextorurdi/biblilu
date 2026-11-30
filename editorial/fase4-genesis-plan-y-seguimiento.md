# BIBLILU · Génesis 25–50 · Fase 4: fichas de apéndices

**Estado al 30/11/2026: 137 fichas definitivas más un alta adicional (Zera), integradas y verificadas en la versión editorial sin publicación web; P4 cerrada técnicamente.** El editor ha entregado los textos definitivos, su bibliografía y las coordenadas. Esta entrega sustituye las leyendas antiguas de «pendiente de aprobación» del Word y de los primeros borradores.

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

El [control reproducible](p4-genesis-25-50/control-validacion.json) de las 138 fichas concluyó OK en [GitHub Actions, ejecución 46372215585](https://github.com/alextorurdi/biblilu/actions/runs/46372215585), sobre la integración de la rama de revisión con el commit 009fcc1. Se verificaron 141 páginas nuevas (138 fichas y tres remisiones), ocho índices, 3.213 enlaces locales, las 451 rutas históricas y 139 actualizaciones de metadatos. La consolidación, la construcción HTML fuera de `docs/` y el control completo se ejecutaron correctamente. La comprobación `git diff --exit-code -- data docs` no detectó cambios. El flujo de CI se creó en una rama aislada y no se necesita incorporarlo a main para registrar el resultado.

**Zera (padre de Jobab), Gn 36:33:** alta adicional P4-ALT-138 autorizada por el editor tras el lote original. Se resuelve exclusivamente su mención contextual y se enlaza recíprocamente con Jobab, rey de Edom. Su posible identidad con el hijo de Reuel queda abierta. La redacción es nueva por encargo, no incluida entre los 137 textos originales entregados por el editor; su integración superó el control integral. Permanecen once registros clasificados sin ficha y 47 exclusiones/contextos sin destino.

El cierre comprende las fichas entregadas y sus metadatos. Las notas de las escenas mantienen su propio estado: Tof, Kibrá y Plata/Siclo conservan los acuerdos anteriores; la redacción de la nota de Gn 37:24 requiere todavía validación literal y se presenta junto a la escena en P6. No se trata la aprobación de una ficha como aprobación automática de una nota distinta.

## Punto de reanudación

**Siguiente fase: P5**, recursos documentales y gráficos. Usar el [traspaso P5–P6](p4-genesis-25-50/traspaso-p5-p6.md), el catálogo y las coordenadas de esta entrega. P6 incorporará los enlaces y notas en las escenas; P7 revisará la documentación general; P8 verificará la integración completa y P9 publicará lo aprobado.

Fuentes y reproducción: [README de la entrega](p4-genesis-25-50/README.md), [procedencia y huellas de los documentos](p4-genesis-25-50/fuentes.json). El historial anterior de este archivo conserva el plan inicial del 25/11/2026.


**Actualización posterior P5-GEN-01 (30/11/2026):** el editor autorizó el alta independiente de Disón (hijo de Aná), con ID `onomastico/dison-hijo-de-ana`, y la reasignación de Gn 36:25. Disón (hijo de Seir) conserva título e ID histórico; Gn 36:26 y los cuatro hijos Hemdán, Esbán, Itrán y Querán permanecen asociados a él. El catálogo editorial vigente contiene 139 fichas (34 onomásticas); las 138 del cierre original P4 siguen siendo el hito histórico de aquella validación. Control integral de esta rectificación superado, sin publicación web.

**Validación P5-GEN-01:** [GitHub Actions 46376082061](https://github.com/alextorurdi/biblilu/actions/runs/46376082061) — OK, 139 fichas, 142 páginas, 3.233 enlaces locales y 29 nodos SVG; sin cambios en data/, docs/ ni assets/.
