# RT — Revisión del apéndice de Tribus

Fecha de apertura y aprobación: 2026-12-05.
Base pública: `48a0b5480fe36d775817e5957a9ab7b6c5ff307d`.
Rama de trabajo: `revision-rt-tribus`.

## RT-00 — Cierre del inventario y diagnóstico

**Estado: cerrado y aprobado por el editor.**

El editor aprueba el plan RT y el modelo editorial propuesto, y autoriza comenzar RT-01. Inventario de partida: 46 entradas (44 fichas principales y 2 remisiones: Hebreos e Israel → Israelitas). 27 transliteraciones visibles en el índice y 19 entradas sin ellas, de las cuales 17 son fichas principales. 21 iconos de localización en el Atlas; catálogo cartográfico de 27 pueblos, seis sin geometría. Las 17 fichas P4 disponen de referencias regionales aprobadas en P5, sin geometrías aprobadas. Se conserva esa distinción.

Modelo aprobado: nombre castellano principal, transliteración secundaria; introducción, Hechos bíblicos, Identificación, Cultura, Etimología y Referencias; Bibliografía de apoyo, Fichas relacionadas, Menciones bíblicas y Artículos relacionados cuando procedan. No crear contenido especulativo para llenar apartados. Las remisiones conservan su condición y destino.

## Plan

| Fase | Objeto | Estado |
|---|---|---|
| RT-00 | Inventario y diagnóstico | Cerrado |
| RT-01 | Unificación del índice | Candidato preparado; pendiente de revisión editorial y visual |
| RT-02 | Encabezados y estructura | Pendiente |
| RT-03 | Revisión y ampliación de fichas antiguas | Pendiente |
| RT-04 | Integración cartográfica en el Atlas | Pendiente |
| RT-05 | Bibliografía, remisiones y enlaces | Pendiente |
| RT-06 | Homogeneización de ventanas modales | Pendiente |
| RT-07 | Control integral y publicación | Pendiente |

## RT-01 — Candidato

Commit: `b73e8a4e48501f37a9020de41934359ff22b63e2`.

- Se conservan las 46 rutas y los 46 valores de búsqueda originales.
- Se muestran las 44 transliteraciones existentes en los títulos o datos de búsqueda, sin modificaciones lingüísticas.
- Se identifican las dos remisiones con «Ver Israelitas» en lugar de asignarles una transliteración no aprobada.
- Orden alfabético español, con Israel antes de Israelitas.
- Todas las filas usan la misma estructura de título y columna de iconos; se conservan los 21 iconos cuya geometría existe en el Atlas actual.
- Se añade una breve explicación de la composición del índice y del significado del icono.
- No se añaden geometrías, iconos no respaldados, fichas ni nuevos destinos. RT-04 resolverá la integración cartográfica.

Controles estáticos realizados: 46 filas y rutas únicas, 44 transliteraciones, 2 remisiones, 21 iconos coincidentes con las geometrías del GeoJSON, preservación de los 46 datos de búsqueda y orden alfabético español. Pendientes: verificación visual en navegador y aprobación editorial del candidato. La rama de trabajo contiene un índice candidato y no modifica la publicación certificada de Génesis. Su manifiesto de publicación y reconstrucción se actualizará en RT-07, no se declara cerrado el control integral actual de la rama.
