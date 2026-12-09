# RIM-06a — Cotejo y propuestas de modales
Fecha 2026-12-09. Base 8760633104edb1bdffa4fd347487aabdfeeb836f. Pendiente aprobación. Sin cambios operativos.

## Precedentes reales
27 material_modal, 36 object_modal y 46 living_modal, 109 en total. Los 109 body modales son iguales a modal_body de fuente; RM y RO contienen párrafos introductorios y canonical propio; diez remisiones RSV incluyen «Ver …» en body y referral estructurado. El renderizador usa textContent, no interpreta Markdown. Los tres instrumentos tienen cinco encabezados Markdown históricos y no rama estructurada propia; Tof carece de transliteración estructurada y usa categoría con mayúscula distinta.
## RIM-06a.1 — Modelo común
Campo instrument_modal con name, transliteration, canonical, paragraphs. Categoría Instrumentos musicales, nombre principal, transliteración en segunda línea cursiva, introducción exacta de HTML sin figuras/pies/secciones, botón Abrir la ficha completa ↗. No resumir ni añadir redacción, no incluir bibliografía, menciones, contadores ni remisiones. Mantener cuerpo completo en fuente, modal_body separado y body breve en recurso publicado.
## RIM-06a.2 — Kinnor

*kinnôr*

Instrumento musical de cuerda utilizado en el antiguo Israel y en otras culturas del Oriente Próximo. Generalmente identificado como una lira, la BES 2026 lo traduce como «arpa» en Génesis 4:21. Se utilizaba en celebraciones, actividades cortesanas, acompañamiento del canto y manifestaciones de alabanza religiosa.

[Abrir la ficha completa](../../docs/apendices/instrumentos/kinnor/index.html).

## RIM-06a.3 — Tof

*tōf*

Instrumento musical de percusión utilizado en el antiguo Israel y en otras culturas del Oriente Próximo. Generalmente identificado como un tambor de marco, aparece en la Biblia asociado a celebraciones, danzas, victorias militares y expresiones de alabanza religiosa. En Génesis 31:27, el término hebreo se incluye en la expresión «cantos y música» de la BES 2026.

[Abrir la ficha completa](../../docs/apendices/instrumentos/tof/index.html).

## RIM-06a.4 — Ugab

*ʿûḡāḇ*

Instrumento musical del antiguo Israel, interpretado generalmente como un instrumento de viento. La BES 2026 lo traduce como «flauta» en Génesis 4:21, aunque no se conoce con certeza su forma original. Los textos bíblicos lo asocian tanto a la alegría y la alabanza como al duelo.

[Abrir la ficha completa](../../docs/apendices/instrumentos/ugab/index.html).

## RIM-06a.5 — Integración técnica y controles
RIM06b sincronizará fuente/maestro/modal; RIM06c adaptará generadores. Añadir tratamiento instrument_modal al JS compartido, sin tocar las ramas RM/RO/RSV/RT y con texto seguro mediante textContent. Aplicar solo estilo puntual de título secundario; los dos app.js son idénticos, los CSS no: docs conserva PA-09b de notas, preservar diferencia. Tof normalizar título estructurado Tof (tōf) y categoría Instrumentos musicales. Sin modificar HTML de fichas ni escenas en esta decisión. Conservar 598 fuente/maestro y 597 modales, 32 referencias, cuatro menciones C, seis figuras, 18 asociaciones. RIM06d comprobar seis enlaces de entrada reales (dos texto, cuatro nota) a 320/390/1280, botón, Escape, foco, enlace canónico, límites y ausencia de Markdown literal; regresión otros apéndices. No nuevas pruebas visuales aún.
