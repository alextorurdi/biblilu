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

## RL-06c · Escenas, notas y atlas

21 de diciembre de 2026 · Base de revisión 7954558. Sin publicación.

Se aplicaron los 19 ajustes de navegación y la nota 70 de Gn 10:11. Las 34 escenas se contrastaron con la matriz de navegación. Hay 404 enlaces de Lugares en el texto y uno en nota. Las 264 notas anteriores conservan el contenido y se renumeraron 195. Las 266 llamadas de las 265 notas tienen retorno, incluidas las dos de Gn 37:5,8.

El atlas de RL-04f ocupa la ruta de Mapas. Contiene 26 mapas, 35 vistas, 174 opciones, 127 asociaciones y siete referencias puntuales. Los fondos y las 36 imágenes están en docs/assets/atlas-genesis y reutilizan los objetos Git aprobados. Se corrigieron los vínculos de Save, Bosra, Beerseba y Egipto. En Edom se mantiene el anclaje en R11 con el texto de RL-05. Las 32 fichas ilustradas incluyen atribución, fuente, licencia y cambios. La búsqueda incorpora las variantes de On, Pau, Peniel y Ramesés.

Ejecutar `node editorial/rl-lugares/rl06/escenas.mjs` y `node editorial/rl-lugares/rl06/generar.mjs` desde la raíz para comprobar la rama. El modo `--escribir` de escenas admite como origen las escenas de RL-06b. El generador de fichas requiere los recursos gráficos ya copiados a la ruta del atlas.

## RL-06d · Reproducción y regresión en navegador

21 de diciembre de 2026. La política de imágenes de la maqueta admitía solo imágenes incrustadas. Se corrigió el generador y el atlas para admitir también las imágenes del mismo origen. Las pruebas locales en Chrome 159 se completaron a 390 × 844 y 1440 × 960. En ambos tamaños se recorrieron 35 vistas, 174 opciones y 106 fichas sin desbordamiento horizontal de la página. Se decodificaron las 36 fotos, se probó el zoom y se comprobó la navegación desde Hidekel a Tigris, la búsqueda de variantes y la nota 70 con acceso a Rehobot-ir.

La primera prueba automatizada intentó restablecer el zoom cuando ya estaba al 100 %. Se corrigió el orden para ampliar antes de restablecer. El control de GitHub Actions incluye además la decodificación en las páginas individuales y guarda capturas durante siete días.

Gn 10:29 identifica a Havila, hijo de Joctán, y enlaza a onomastico/havila-ii. Gn 10:30 describe los límites territoriales. No se añade desde Mesa o Sefar un enlace geográfico basado en ese nombre personal. Hoba conserva Lebo-Hamat sin crear un destino inexistente.

El candidato sigue en revision-lugares. La publicación y su comprobación externa corresponden a RL-07.

### Registro y reproducción

La ejecución [50747699860](https://github.com/alextorurdi/biblilu/actions/runs/50747699860) superó los controles en Chromium. El registro se comprueba después de generar fichas con `node editorial/rl-lugares/rl06/registro.mjs`. La opción `--escribir` actualiza Lugares, conserva los registros de los demás apéndices y recalcula los totales. Tigris se registra en lugares/hidekel. La ruta histórica lugares/tigris redirige y queda fuera del recuento. El registro contiene 102 fichas principales y cuatro remisiones de Lugares.

El generador histórico scripts/build.py escribe un catálogo de ventanas sin los modelos actuales. Para reproducir esta rama se parte del sitio consolidado y se ejecutan los controles de RL-06. La reconstrucción completa desde la versión inicial del sitio queda fuera de esta prueba.
