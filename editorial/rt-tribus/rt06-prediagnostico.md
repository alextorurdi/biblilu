# RT-06 — Prediagnóstico técnico (no apertura formal)

Base 95888a131081236df63ea5fff5e661852b15df40. RT-05 sigue pendiente de aprobación a.4–6 y f.1. No se modifican fichas ni recursos de publicación.

## Inventario

- 597 registros modales, de ellos 46 de Tribus: 44 principales y dos remisiones visibles.
- 47 entradas de Tribus en data/entries.json y 47 en data/registro_maestro.json; la diferencia es `tribus/amorreo`, ruta histórica redirigida a `tribus/amorreos`. Conservar compatibilidad, sin crear otra fila visible.
- 17 modales contienen encabezados Markdown literales; los 27 restantes utilizan el texto antiguo de RT-03, sin el aparato editorial actual. Longitudes de las 44 fichas principales: 290–8239 caracteres. Cinco cuerpos con residuos detectados por patrón (ver JSON).
- El controlador actual inserta un único párrafo con textContent y no genera enlaces internos del body. Atlas se solicita con el identificador original, sin resolver explícitamente las dos remisiones.

## Propuesta preliminar de trabajo

- RT-06a: generar datos de los 44 modales a partir de las introducciones y títulos aprobados de las fichas, sin resúmenes nuevos; mantener body de texto para compatibilidad.
- RT-06b: presentación homogénea: categoría, título/transliteración, introducción, acceso a ficha completa y Atlas con ID canónico y estado de localización; no replicar la ficha extensa en la ventana modal.
- RT-06c: resolver Hebreos e Israel hacia Israelitas y preservar redirección histórica Amorreo; sincronizar fuentes y registro maestro sin borrar registros no tribales ni confundir menciones enlazadas con referencias bibliográficas.
- RT-06d: controles estáticos y Chromium 320/390/1280, clics reales en escenas BES, teclado Escape, retorno del foco, enlaces de ficha y Atlas, regresión de categorías no tribales. Reconstrucción integral RT-07.

## Límites

Diagnóstico estático, sin pruebas de navegador nuevas. No se autoriza integración ni apertura formal hasta resolver RT-05. Las propuestas deberán ajustarse a las decisiones finales sobre referencias y a la pauta editorial aprobada.
