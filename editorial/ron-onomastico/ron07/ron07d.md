# RON-07d · Publicación y cierre definitivo del Ontológico

26 de diciembre de 2026 · RON cerrado por autorización expresa del titular tras superar los controles finales.

## Edición publicada

Desde la base 324498f96d501d496434483ef412c3f367f8efef se integraron los 340 archivos del [manifiesto aprobado](manifiesto.json) en la [entrega pública](https://github.com/alextorurdi/biblilu/commit/d5c999bc797aa1176ad67fcb4190bb2f9bd80db0). Son 338 archivos de docs y dos de data, con un total de 7.962.538 bytes. El [índice publicado](https://alextorurdi.github.io/biblilu/apendices/onomastico/index.html) da acceso a las 325 páginas.

## Comprobaciones

- [RON-07d](https://github.com/alextorurdi/biblilu/actions/runs/51964433705) validó el manifiesto y las huellas SHA-256 de los 1.042 archivos servidos por GitHub Pages. Cero discrepancias. En Chromium se comprobaron índice, búsqueda, escena, ventana modal, ficha y árbol a 390, 768 y 1440 píxeles.
- T9, RIM y las tres comprobaciones históricas P3 pasaron en la entrega inicial.
- La reconstrucción y HOM fallaron inicialmente porque aún tomaban la edición de Lugares como estado final. La [corrección técnica](https://github.com/alextorurdi/biblilu/commit/c191c65a3ea4f628806e21ba53888b91d3bcd69b) incorporó RON a la secuencia de verificación. Los árboles Git de docs y data permanecieron idénticos a los de la entrega.
- La [reconstrucción](https://github.com/alextorurdi/biblilu/actions/runs/51964714980) reprodujo los 340 archivos desde RL. [HOM](https://github.com/alextorurdi/biblilu/actions/runs/51964714871) volvió a verificar 1.042 de 1.042 archivos públicos y superó la prueba de navegador.

Se mantienen los límites documentados en [RON-05d](../ron05/ron05d.md) y [RON-06b](../ron06/ron06b.md). Se localizaron 14 referencias externas mediante búsqueda y 96 PNG se cotejaron por inventario sin inspección visual individual. La comparación pública de huellas comprueba la integridad de los archivos del sitio.

RON-07d, RON-07 y RON quedan cerrados definitivamente. No quedan propuestas editoriales ni incidencias de despliegue pendientes.
