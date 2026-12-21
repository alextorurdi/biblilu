# RL-07 · Publicación definitiva de Lugares

21 de diciembre de 2026 · RL-07d completada. Lugares y el Atlas de Génesis publicados. RL cerrada definitivamente.

## Candidato comprobado

- Base de Pages confirmada en main, directorio /docs, commit `1915f72b5b1fbd92792c463e7f3eef7cf4ecb34f`.
- Revisión técnica `fe14d8d02453f85cebae09c536ffb94778cdf2c9`. Los archivos del sitio y los datos coinciden con el [inventario de objetos Git](paquete.json).
- [Pruebas de navegador](https://github.com/alextorurdi/biblilu/actions/runs/50747964955) a 390 y 1440 píxeles. Se comprobaron 106 fichas, 35 vistas de 26 mapas, 174 opciones y 36 fotografías.
- [Reconstrucción independiente](https://github.com/alextorurdi/biblilu/actions/runs/50748708048) en directorio temporal a partir de main con Node 22. Se reprodujeron los 184 archivos previstos y se preservaron las demás rutas de docs y data. El control de enlaces y anclas locales de las páginas del paquete contó 8.838 referencias y ninguna incidencia. No mide la disponibilidad de las fuentes externas.

| Componente | Archivos |
|---|---:|
| Fichas, índice y redirección de Tigris | 108 |
| Escenas de Génesis con cambios | 30 |
| Atlas y catálogo de mapas | 2 |
| Fondos y fotografías WebP | 39 |
| Aplicación, estilos y ventanas | 3 |
| Catálogo fuente y registro maestro | 2 |
| Total | 184 |

El paquete cambia 143 archivos de docs e incorpora otros 39. El incremento neto en docs es de 14.448.404 bytes. El control no incluye una publicación de prueba. Los 20 archivos de desarrollo añadidos en docs/apendices/cartografia-detalle quedan fuera. Se conserva la cartografía que ya existía en main.

## Metadatos y regresión

Las 106 entradas de Lugares tienen título, descripción y configuración de ventana gráfica en sus páginas. El registro contiene 102 fichas principales y cuatro remisiones de Lugares. Hay 387 menciones computables. En Génesis se mantienen 404 enlaces de Lugares en el texto y uno en la nota 70. Las 265 notas tienen 266 llamadas. El índice conserva Tigris en lugares/hidekel y la antigua ruta lugares/tigris redirige directamente.

El cotejo independiente contra main conserva sin cambios los 493 registros de los demás apéndices tanto en el catálogo fuente como en el maestro, y sus 492 entradas modales. La diferencia preexistente corresponde a tribus/amorreo. Se respeta la excepción aprobada.

## RL-07d · Cierre definitivo

[Autorización expresa](autorizacion.json) · [Entrega en main](https://github.com/alextorurdi/biblilu/commit/0d45d5b2fd501f576c92fb7b0b39a9eb141b45d8) · [Lugares](https://alextorurdi.github.io/biblilu/apendices/lugares/) · [Atlas](https://alextorurdi.github.io/biblilu/apendices/mapas/)

Se preparó la entrega desde la base pública, con los 184 objetos del inventario y sin los 20 archivos de prueba. Se mantuvo RL-OPT-01. La versión técnica y la revisión que incorpora el acta tienen identificadores distintos. Sus árboles docs y data son idénticos.

| Control | Resultado |
|---|---|
| [Reconstrucción y navegador antes de publicar](https://github.com/alextorurdi/biblilu/actions/runs/50751105570) | 184 archivos reproducidos y 8.838 referencias locales sin incidencias |
| [Despliegue de Pages](https://github.com/alextorurdi/biblilu/actions/runs/50751277473) | Completado |
| [Cotejo público y navegación](https://github.com/alextorurdi/biblilu/actions/runs/50751279083) | 1.042 archivos idénticos por SHA-256, incluidos los 182 de la entrega web. Pruebas a 390 y 1440 px |
| [Validación de la edición consolidada](https://github.com/alextorurdi/biblilu/actions/runs/50796759007) | Correcta |
| [Regresión HOM, RUM y RL](https://github.com/alextorurdi/biblilu/actions/runs/50796758825) | Superada |

Se verificaron la redirección de Tigris, la fotografía y los créditos, el retorno a Gn 2:14, la búsqueda de Hidekel en el atlas y el enlace de la nota 70 de Gn 10:11 a Rehobot-ir. El control de HOM se adaptó al inventario autorizado de Lugares y a la renumeración de Ládano. Estas correcciones del verificador no modificaron docs ni data.
