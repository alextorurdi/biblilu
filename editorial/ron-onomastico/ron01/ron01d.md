# RON-01d · Cambios de nombre, variantes y remisiones

21 de diciembre de 2026 · Rama de trabajo editorial · Sin publicación

## Cierre de RON-01c

El editor rechazó RON-01c.3 y aprobó RON-01c.1, RON-01c.2, RON-01c.4 y RON-01c.5. Este registro prevalece sobre las propuestas del informe anterior.

- **01c.1** Queda ratificada la distribución de los 24 grupos sin fusiones.
- **01c.2** El candidato en memoria incorpora los siete descriptores a los títulos del catálogo, registro, índice, buscador, modales y páginas. No se modifican los identificadores ni la redacción bíblica.
  - Bela (hijo de Benjamín)
  - Elón (hijo de Zabulón)
  - Jobab (hijo de Joctán)
  - Saúl (hijo de Simeón)
  - Súa (hijo de Abraham y Cetura)
  - Uz (hijo de Disán)
  - Zera (hijo de Reuel)
- **01c.3 RECHAZADA** Se conserva **Timna (hija de Seir)** en la ficha, el índice, el registro, el catálogo y el modal. Se conserva la URL timna-hija-de-seir y la relación con Lotán en el cuerpo (Gn 36:22). Se deja intacto el rótulo preexistente de la lámina. No se integra la sustitución propuesta.
- **01c.4** Se mantienen seis fichas. Para la redacción de RON-03, Mahalat y Basemat hija de Ismael comparten padre y hermano (28:9 y 36:3). Ada y Basemat hija de Elón comparten nombre y gentilicio paternos (26:34 y 36:2). Explicar la posible equivalencia sin darla por demostrada. Judit y Aholibama tienen filiaciones diferentes y solo se comparan.
- **01c.5** Mantener los hijos de Gn 36:26 bajo Disón hijo de Seir por la decisión P5-GEN-01 y explicar que el versículo omite el patronímico. Mantener a Betuel como padre de Labán según 28:5. Explicar la expresión «hijo de Nacor» de 29:5 junto a 24:29,47 sin duplicar la filiación. Distinguir a Zera padre de Jobab y Zera hijo de Reuel sin afirmar una separación biográfica segura. Trasladar a redacción y control del árbol.

## Controles de RON-01d

Se cotejaron 325 filas y las tres remisiones. Las tres conducen a una principal, no forman cadenas, comparten el nodo de destino y carecen de cómputo propio. Se revisaron las grafías en los 1.533 versículos y los enlaces de las 34 escenas. El archivo JSON detalla las referencias y el resultado por destino.

- Abram y Sarai están presentes en 57 y 16 versículos respectivamente. Gn 17:5 y 17:15 contienen los cambios de nombre. Varona es una remisión histórica. Gn 2:23 usa «mujer» y Gn 3:20 introduce Eva.
- Jacob / Israel (32:28 y 35:10), Esaú / Edom (25:30), Benoni / Benjamín (35:18) y José / Zafnat-panea (41:45) se conservan en sus fichas. La búsqueda de un nombre no determina el sentido de cada aparición.
- En Gn 42:5, 45:21, 46:8 y 50:25 el enlace de Israel corresponde a Jacob. En 49:24 prevalece HOM-02a.4 y HOM-02b.3 sobre P3. «Roca de Israel» conserva el destino personal y valor contextual sin cómputo tribal. Gn 33:20 contiene el nombre compuesto del altar. En Gn 36:43 se distinguen la jefatura de Edom y Esaú.
- Se probaron **18 consultas y 24 combinaciones de consulta y destino**. Antes de incorporar los alias propuestos, 17 de 24 recuperan la ficha principal en el índice y 11 de 19 encuentran el nodo correspondiente en el visor. Cinco destinos no tienen nodo. Varona ya recupera la remisión. En la prueba se exige además recuperar Eva. La consulta Zera recupera al hijo de Simeón por una frase incidental de su ficha, que podría desaparecer al editarla.
- La simulación añade alias a la búsqueda y cubre las 24 combinaciones del índice y las 19 aplicables del visor. Mide recuperación del destino esperado, no posición ni ausencia de otros resultados. No ejecuta la interfaz en navegador. La prueba no cambia el sitio ni los rótulos pendientes.

## Propuestas pendientes

1. **RON-01d.1** Conservar Abram → Abraham, Sarai → Sara y Varona → Eva. Incorporar la búsqueda de la principal por el nombre remitido. No crear un enlace automático desde el sustantivo «mujer».
2. **RON-01d.2** Mantener una sola ficha para cada par Jacob / Israel, Esaú / Edom, Benjamín / Benoni y José / Zafnat-panea. Habilitar ambas formas en el índice y en el visor. Mantener Quesed como forma BES y recuperar la ficha también por Kesed. Preservar la distinción de Hadad y Hadar aprobada en RON-01b.
3. **RON-01d.3** Adoptar como nombres visibles las grafías BES Amrafel, Asquenaz, Put, Pérez y Zimrán en lugar de Amrafael, Askenaz, Fut, Fares y Zimram. Mantener las grafías anteriores en el buscador y conservar las URL. Sincronizar los descriptores dependientes, por ejemplo Hezrón (hijo de Pérez), y conservar las citas históricas literales.
4. **RON-01d.4** Adoptar Zera (hijo de Judá) y Zera (hijo de Simeón) como rótulos BES para las fichas históricas Zara y Zohar hijo de Simeón. Conservar ambas formas antiguas, las notas de variante y sus rutas. Presentar los cuatro referentes de Zera con parentesco. Zohar (heteo), padre de Efrón, conserva su nombre y destino. Nunca aplicar sustitución global.

La matriz de alias ensaya la recuperación sin decidir aún el rótulo principal. Si se aprueban nuevos rótulos se invertirán los alias según corresponda. Para reproducir el control desde la raíz con historial completo ejecutar `node editorial/ron-onomastico/ron01/ron01d.mjs`.
