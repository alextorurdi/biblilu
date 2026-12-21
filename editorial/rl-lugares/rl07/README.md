# RL-07 · Prepublicación de Lugares

21 de diciembre de 2026 · RL-07a–c completadas. Publicación pendiente de autorización expresa. No se ha actualizado main.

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

## RL-07d · Procedimiento tras autorización

1. Confirmar autorización expresa y comprobar que la base de main no ha cambiado. Conservar su identificador como referencia de reversión. Si ha cambiado, repetir la comparación antes de publicar.
2. Partir del árbol de main. Aplicar solo los objetos de docs y data enumerados en paquete.json. Mantener aparte de docs las herramientas, la documentación y los expedientes editoriales de RL necesarios para reproducir el candidato. Conservar el protocolo RL-OPT-01. Evitar la fusión íntegra de revision-lugares, que contiene las pruebas del visor.
3. Verificar el árbol preparado antes de actualizar la referencia. Ejecutar `node scripts/build_registry.mjs --check` y `python scripts/build.py --check` con historial que incluya la base pública. El control inicializa un índice temporal, regenera las escenas, fichas y registro, y coteja los objetos. No escribe el sitio público.
4. Actualizar main únicamente tras autorización, sin forzar su referencia. Esperar la ejecución de Pages y cotejar el sitio desplegado, incluidos redirección, nota 70, atlas, créditos, archivos gráficos y retornos. Registrar el cierre solo después de comprobar el resultado público.
