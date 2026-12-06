# RT-05 — Apertura y propuestas iniciales
Base de trabajo: 2a405d537114a920813b5c746f19bb40bb58a685. Rama revision-rt-tribus. Fecha: 2026-12-06.
Estado: propuestas pendientes de aprobación, sin modificaciones a fichas, Atlas o bibliografía pública.

## Plan
RT-05a: consolidación de referencias bíblicas. RT-05b: remisiones y enlaces a escenas BES 2026. RT-05c: cotejo de fuentes y APA 7. RT-05d: sincronización de fuentes bibliográficas. RT-05e: fichas y artículos relacionados. RT-05f: control y cierre.

## RT-05a.1 — Unificar referencias solapadas sin perder enlaces
Conservar un único apartado Referencias. Para referencias de rango y versículos ya comprendidos, utilizar rango enlazado a su inicio si existe, seguido de enlaces de acceso a los versículos específicos entre paréntesis (vv. o capítulos, con número de capítulo cuando sea necesario). No sustituir un enlace P6 por uno genérico ni eliminar atributos data-p6-backref. Una referencia textual repetida exactamente se fusiona con su versión enlazada; una referencia adicional fuera del rango permanece en el lugar cronológico/canónico correspondiente. No se añaden ni suprimen pasajes por criterio académico sin aprobación. Aplicar a todos los casos constatados y validar los destinos antes de integrar.
Ejemplos:
- Amonitas: Gn 19:30–38 (v. 38); enlazar rango a 19:30 y v. 38 a 19:38.
- Filisteos: Gn 10:14; 21:22–34 (vv. 32, 34); 26:1–33 (vv. 8, 14, 15, 18); todos los enlaces existentes preservados, incluidos los inicios.
- Horeos: Gn 14:6; 36:2, 12, 20–30 (vv. 21, 29, 30).
- Refaítas: Gn 15:20 una sola vez, enlazado; preservar «Otros usos del término» y mover el enlace al lugar correspondiente.
- Israelitas: reunir las referencias adicionales no contenidas (p. ej. Gn 14:13, 36:31, 39:14, 17) en su orden; mantener accesos específicos dentro de rangos de 32, 46, 48–49.
Fichas con párrafos adicionales de referencias: Amonitas, Cananeos, Egipcios, Filisteos, Heteos, Horeos, Moabitas, Refaítas, Dan, Edomitas, Isacar, Ismaelitas, Israelitas, Judá y Madianitas. El patrón se verificará sobre el HTML antes de modificar.

## RT-05a.2 — Residuo editorial en Zabulón
Retirar únicamente los dos párrafos «Objetos y Símbolos» y «Fichas nuevas 106–132 · Borradores de Génesis · Pendientes de aprobación de su redacción.» situados tras las referencias. No retirar contenido académico ni referencias.

## RT-05a.3 — Distinguir referencias directas y relacionadas
Conservar distinciones explícitas en Caldeos (Gn 22:22), Refaítas (otros usos de la palabra) y Zuzitas (Dt 2:20–21). Aplicar una presentación coherente dentro de Referencias, sin convertirlas en menciones directas. No cambiar el corpus de pasajes sin cotejo y aprobación.

## RT-05b.1 — Enlazar referencias de Génesis
Completar enlaces a Génesis 1–50 usando el índice real de anclas gn-cap-versículo del sitio BES 2026, no deduciendo la ruta a partir del capítulo. Enlazar referencias de rangos al primer versículo; preservar enlaces específicos ya existentes y atributos. Las referencias a libros todavía no publicados permanecen como texto, sin destinos ficticios. El cotejo semántico de menciones directas y vinculadas es distinto de verificar que el destino existe.

## RT-05c — Primeros hallazgos bibliográficos
RT-05c.1: Marriner, N., Morhange, C., & Doumet-Serhal, C. (2006). Geoarchaeology of Sidon's ancient harbours, Phoenicia. *Journal of Archaeological Science, 33*(11), 1514–1535. https://doi.org/10.1016/j.jas.2006.02.004 (metadatos: https://cris.haifa.ac.il/en/publications/geoarchaeology-of-sidons-ancient-harbours-phoenicia/).
RT-05c.2: añadir DOI https://doi.org/10.1017/CBO9781316148501 a Potts (2016), conservar año editorial de la segunda edición; Cambridge Core registra 2015 para la fecha de publicación/distribución electrónica, la edición se cita como 2016 en el registro editorial aprobado y la reseña de Antiquity (https://www.antiquity.ac.uk/open/books/2999). No modificar año sin decisión adicional.
Beaulieu y Sader: DOI contrastados en Wiley y De Gruyter Brill (https://onlinelibrary.wiley.com/doi/book/10.1002/9781119257561; https://www.degruyterbrill.com/document/doi/10.15699/9780884144069/html). No se declara cotejo completo de las 38 nuevas obras ni lectura íntegra.

## RT-05d — Desfase constatado
Bibliografía HTML: 261 IDs únicos. data/bibliography_apa7.json: 223 entradas, todas presentes en HTML; faltan las 38 altas de RT-03 en el JSON. data/bibliography.json: 69 entradas históricas, no tratar como catálogo vigente ni renumerar anclas históricas. scripts/check_bibliography.py todavía espera 69 referencias. Propuesta RT-05d.1: incorporar las altas verificadas a la fuente APA7 preservando IDs, categorías, metadatos, anclas heredadas y retornos; adaptar generador y controles sin perder fuentes no tribales. Cotejar el manifiesto/reconstrucción completa en RT-07.
