# RON-04d · Cierre de genealogías

26 de diciembre de 2026 · Aprobadas RON-04b.1 a RON-04b.5 y RON-04c.1 a RON-04c.3. La Checklist en la raíz de la revisión 2a1fb4e conserva el blob 2d35c57fce458175c3a84d1c3c528f96adb91b94 cotejado en RON-03j.

[Consolidación](ron04d.mjs) sobre [el módulo del visor](ron04b.mjs). Usar consolidar con el HTML del visor, enlaces.json deserializado, catálogo y las 325 fichas de los 26 lotes de RON-03. La salida contiene las fichas y títulos para integración, la nota del índice y el visor. [Datos de control](ron04d.json).

- 19 intervalos normalizados. Cam, Jafet y Abraham sin fechas en el título. Se incorpora el cálculo condicional a Relaciones familiares de Abraham.
- 282 indicadores, incluidos los 28 recuperados. En las 279 principales el bloque se inserta tras Relaciones familiares. Las tres remisiones conservan el acceso a la principal. Las 43 fichas sin árbol permanecen sin indicador.
- 29 destinos en la complementaria de los horeos, incluida Aholibama. Los 54 retornos de estas fichas conducen a versículos de Gn 36 con enlace a la ficha correcta.
- Se aplicaron los acuerdos de [RON-04b](ron04b.md). Los tres grupos de Dedán adoptan además el color de los demás colectivos.

## Prueba del candidato aislado

Edge 159, páginas servidas en memoria con HTML y tabla de enlaces locales. En cada ancho se cargaron las 21 vistas. Se controlaron los límites de los rótulos, el ancho de página, el aumento, la selección por fragmento y la dirección de retorno. Se ejercitaron los controles de reducción, tamaño original y ajuste. Se probaron Aholibama por clic y toque, Lotán por teclado, Zera y Varona por búsqueda y la descarga de la lámina 01 como SVG, con análisis XML.

| Ventana | Rutas correctas | Rótulos seleccionados menores de 12 px antes | Después |
|---|---:|---:|---:|
| 1440 × 900 | 589/589 | 276 | 0 |
| 390 × 900 con emulación táctil | 589/589 | 529 | 0 |

Al abrir un destino se amplía la selección si el texto mide menos de 18 px de alto. Se conserva el ajuste manual. Las pruebas corresponden al visor aislado. La verificación de la integración con las páginas definitivas, sus modales y los estilos comunes corresponde a RON-06. Sin publicación.

Se cierra RON-04 en la rama editorial y se abre [RON-05a](../ron05/ron05a.md).
