# RM-06 — Modelo de homogeneización de ventanas modales

Base certificada RM-05: 661d5f1be7b1a9bc9c9e0f282e2c8780b17ebca4, ejecución 47708467667. Modelo RT-06, adaptado a Materiales. Sin publicar.

## Diagnóstico
- 597 registros modales, de los que 27 corresponden a Materiales. Los 27 cuerpos actuales contienen sintaxis Markdown que app.js presenta como texto literal; sus extensiones van de 289 a 1331 palabras por ficha.
- 27 fichas completas con nombre y transliteración en líneas diferenciadas. En las ventanas modales el título conserva paréntesis. Plata mantiene la transliteración anterior keseph en el modal, fuente y registro maestro.
- Contrastados los párrafos anteriores a Hechos bíblicos (sin la figura ni su pie). Las introducciones de las 27 fichas tienen entre 21 y 76 palabras. Cinco contienen dos párrafos: Bronce, Gofer, Mirra, Ónice y Piedra. Es importante conservar el segundo párrafo, especialmente las reservas de identificación.
- La fuente data/entries.json y el registro maestro contienen 598 registros totales, frente a los 597 del recurso modal. No cambiar cardinalidades, identificadores ni entradas ajenas a Materiales.
- Se han detectado cuatro puntos dobles al final de las introducciones de Leche, Perfume, Piel animal y Polvo.

## RM-06a — Contenido y sincronización
Extraer de cada HTML aprobado el nombre, transliteración y todos los párrafos introductorios anteriores al primer h2, excluyendo figura y pie de imagen. Sin resumir ni añadir redacción. Generar el cuerpo modal a partir de esa introducción, respetando los párrafos y reservas. Mantener el cuerpo académico completo en data/entries.json, sincronizado con el HTML, con campo modal_body separado; sincronizar nombre, título, transliteración, referencias, enlaces de referencias y relaciones en la fuente y el registro maestro. Mantener las menciones históricas separadas de los pasajes citados; cotejar las tres nuevas apariciones aprobadas (Polvo Gn 28:14, Perfume Gn 37:25, Agua Gn 49:25), añadir a menciones solo si faltan, sin eliminar las anteriores. Conservar keseph como variante de búsqueda de Plata, sin emplearla como título canónico. Preservar todas las demás categorías, las nueve redirecciones históricas y los cuatro enlaces superiores. Registrar el procedimiento reproducible y remitir la reconstrucción integral a RM-07.

## RM-06b — Presentación
Como en Tribus: categoría MATERIALES, nombre en castellano, transliteración secundaria en la línea siguiente (clase material-title-secondary coherente con la ficha completa), introducción exacta en uno o dos párrafos y enlace «Abrir la ficha completa ↗». Sin repetir imagen, pie, referencias, bibliografía, Atlas ni secciones académicas en el modal. Las 27 fichas conservan todos esos elementos. Aplicar una rama material_modal en el JS compartido; conservar el comportamiento de Tribus, otros apéndices, cierre y foco. Mantener assets/app.js y docs/assets/app.js idénticos.

## RM-06c — Correcciones ortotipográficas
Eliminar únicamente el punto final duplicado en estas cuatro introducciones, antes de extraer el contenido modal, sincronizando ficha y modal:
- Leche: «productos lácteos..» → «productos lácteos.»
- Perfume: «religiosas y funerarias..» → «religiosas y funerarias.»
- Piel animal: «flexible y duradero..» → «flexible y duradero.»
- Polvo: «su fragilidad y su mortalidad..» → «su fragilidad y su mortalidad.»

No alterar otros enunciados, léxico, bibliografía o escenas.

## RM-06d — Control técnico y visual
Comprobar paridad de 27 nombres, transliteraciones, introducciones y enlaces a ficha completa; preservar 597 modales y 598 registros fuente y maestro. Verificar los campos históricos de menciones, 55 retornos P6, 156 enlaces en escenas, 27 imágenes, 27 relaciones de ficha (apartados) y 271 fuentes bibliográficas. Regresión de todas las categorías no modificadas y del comportamiento de Tribus. Chromium a 320/390/1280 px: abrir las 27 ventanas desde disparadores reales donde existan (identificar explícitamente los casos que requieran disparador de prueba), cerrar mediante botón y Escape, foco, navegación a ficha completa, límites del diálogo, errores JS y ausencia de Markdown literal. Generar capturas. No dar por inspeccionadas las capturas individuales sin verlas. La reconstrucción y publicación se reservan a RM-07.

RM-06a/b/c requieren aprobación editorial; RM-06d será control posterior.