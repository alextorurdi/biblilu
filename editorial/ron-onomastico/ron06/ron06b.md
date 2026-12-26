# RON-06b · Control integrado y cierre de RON-06

26 de diciembre de 2026 · Se ejecutó el generador con Node sobre los archivos de la rama editorial. Los recursos de la web se sirvieron en una dirección local temporal, dando prioridad al candidato sobre los originales. Se cerró el servidor al finalizar.

## Correcciones en el candidato

- Se detectaron 14 enlaces a anclas inexistentes y 78 que abrían otra nota. Se reconstruyeron los 99 retornos desde Bibliografía a las notas de las escenas, identificando cada obra por su anclaje o alias y cotejando la secuencia de citas de cada escena. Se corrigieron ruta y rótulo de 92 enlaces. Las siete coincidencias se preservaron. Repetir la sincronización no produce cambios. Los textos de las notas no se han editado.
- Los enlaces de Relaciones familiares distinguen a los cuatro Zera, a Zohar, los dos Hadad y Hadar según la ficha de origen. Se conserva la grafía aprobada. El código de navegación antiguo ya no decide el destino de Zera, Zohar ni Hadar por coincidencia de nombre. Se reconocen también las formas revisadas Pérez, Zimrán, Asquenaz, Put y Amrafel.

## Resultados

| Control | Resultado |
|---|---|
| Páginas HTML | 683 |
| Rutas internas revisadas, con repeticiones | 23.619 |
| Anclas HTML comprobadas | 8.529 |
| Destinos internos ausentes en el inventario de Git | 0 |
| Texto BES, 34 escenas | 1.533 versículos preservados |
| Índices de apéndices recorridos | 8 |
| Pruebas a 390, 768 y 1440 píxeles | 34 escenas por ancho |
| Modales distintos en 390 px | 571, de ellos 322 del Ontológico |
| Muestra en 768 y 1440 px | 12 por ancho |
| Errores de JavaScript o desbordamientos detectados | 0 |
| Recursos solicitados ausentes en la prueba final | 0 |

La prueba de Edge incluyó las hojas de estilo y los scripts de las escenas, selección de fichas de los ocho repertorios, apertura y cierre de modales, texto de las introducciones, subtítulos, acceso a árboles, páginas completas y nueve comprobaciones específicas de parentesco por ancho. Se usaron ventanas emuladas. Se validaron 157 recursos gráficos descargados contra la huella de Git. Para 96 PNG no descargados, incluidos originales ampliables, se verificó la ruta en el inventario de Git. No se comprobó visualmente cada imagen a tamaño completo.

## Reproducción desde la raíz de la rama

1. Ejecutar `node editorial/ron-onomastico/ron06/ejecutar.mjs --exportar` con Node 24.
2. En un clon completo ejecutar `node editorial/ron-onomastico/ron06/enlaces.cjs`. En el ensayo local se utilizó el inventario del árbol Git para incluir las rutas de imágenes no descargadas.
3. Ejecutar `node editorial/ron-onomastico/ron06/navegacion.cjs` con Playwright y Edge. La prueba usa un servidor local transitorio.
4. Generar el manifiesto con `node editorial/ron-onomastico/ron07/manifiesto.cjs` y cotejarlo con el archivo registrado.

Se cierra RON-06. La autorización de publicación corresponde a [RON-07](../ron07/ron07abc.md).
