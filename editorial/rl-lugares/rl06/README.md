# RL-06a · Integración editorial de Lugares

21 de diciembre de 2026 · Rama de revisión. [Cierre de RL-05](../rl05/cierre.json) · [Inventario](inventario.tsv)

Se consolidaron en memoria 106 fichas y 893 párrafos. Se aplicaron los 32 textos por identidad y coincidencia literal con el original, sin deducir el orden a partir del sufijo R. Las 35 referencias se aplican por expediente y clave. En El-Parán R3 conviven la corrección bibliográfica y la textual. Se conservan los siete localizadores BDB como datos separados.

Las 387 menciones E/R coinciden por ficha y versículo con los retornos computables. Egipto conserva su tratamiento hasta Éxodo y sus dos retornos contextuales en Gn 42:5–6. Bela, Cades, Cueva de Macpela y Quiriat-arba conservan sus destinos de remisión.

## Reproducción

Desde la raíz, ejecutar `node editorial/rl-lugares/rl06/integrar.mjs`. Con `--completo` se emite el modelo intermedio por la salida estándar. El programa solo lee los archivos de trabajo. Los controles de identidad se refieren a los expedientes RL-03 fijados por RL-05.

## RL-06b · Catálogo, índice, ventanas y páginas

21 de diciembre de 2026 · Candidato de revisión. Desde la raíz, `node editorial/rl-lugares/rl06/generar.mjs` compara la salida con la rama sin escribir. Con `--escribir` actualiza las páginas existentes. El generador utiliza la plantilla de cada página, las matrices de RL-05, la estructura de RL-02c y las anclas de las 34 escenas.

- 106 fichas, 106 ventanas y 106 filas. Tigris conserva la ruta hidekel y la ruta tigris redirige a ella. Los cuatro subtítulos históricos acompañan a la transliteración. Egipto conserva su cuerpo anterior.
- 101 fichas con fuentes web de consulta. Las cuatro remisiones remiten a sus fichas principales. Los expedientes internos quedan en la documentación editorial.
- 664 enlaces bíblicos comprobados en las páginas, con 303 destinos distintos. Las referencias de contexto de Egipto no cuentan como menciones.
- Se conserva el acceso a la cartografía existente. La lámina p6-17-3 se enlaza como contexto del pozo de Rehobot.
- Las relaciones Mesa y Sefar con Havila están en reserva por la distinción entre persona y región. Hamat carece de ficha. Se conserva el texto sin generar un enlace ficticio.

Quedan para la integración posterior las entradas en escenas, la nota de Rehobot-ir y la coordinación con el atlas RL-04. Quedan pendientes las pruebas de navegador y regresión antes de publicar.
