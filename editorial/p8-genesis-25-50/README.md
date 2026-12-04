# P8 · Integración de Génesis 25–50 (04/12/2026)

Estado vigente (04/12/2026): P8 cerrada técnica y editorialmente en rama de revisión, sin publicación. Véase cierre-p8-20261204.json. P9 no iniciada.

Se mantienen los 13 artículos con «Próximamente». El editor ha aprobado los seis lotes de P6; no se reabre su revisión editorial.

## Base e integración
Base oficial: commit 4f1c35da82784c789ba87dc9ae4d96af88a0d617, Actions 47001611347, artefacto 15670431845 (SHA-256 e735e3f0bbcabf04c2458c92d3f8e490fff22c358d64d56eaf88004cc7faab3e). La rama de integración parte de main dcfe0d0801b13e10bb1786cdb04e325ea6182f5f.

Paquete incorporado por el editor: 821 archivos base + 102 nuevos y 106 reemplazos = 923 archivos, sin eliminaciones; manifiesto SHA-256 verificado. Control local inicial: 1598 peticiones HTTP correctas. Validación HTTP remota inicial: https://github.com/alextorurdi/biblilu/actions/runs/47334121040.

La base exacta P6 se conserva permanentemente en dos fragmentos binarios, verificados por SHA-256 (commit a9ff4868be91453f92581bbd8849b6448f355db1). Ya no depende de la caducidad del artefacto de Actions. El generador oficial dispone de un modo explícito de revisión:
```sh
python scripts/build.py --genesis-p8-preview directorio-nuevo
```
Reconstruye la base congelada, aplica el overlay verificado y armoniza la cartografía. La generación histórica por defecto queda intacta. No es aún una migración completa a datos editoriales nativos ni un modo de publicación.

## Cartografía y controles
El visor común incorpora 15 mapas SVG anteriores y 10 mapas ilustrados aprobados de P6, con búsqueda, ampliación y enlaces entre mapas, fichas y escenas. No se asignan coordenadas artificiales a los mapas raster. Las imágenes se mantienen intactas; proceden de recursos incrustados en dosieres aprobados, no de maestros independientes verificados.

La prueba cartográfica pasó en https://github.com/alextorurdi/biblilu/actions/runs/47335611722 tras corregir una espera asíncrona de la búsqueda. El nuevo modo oficial pasó en https://github.com/alextorurdi/biblilu/actions/runs/47335958853 (dos reconstrucciones idénticas, docs/ intacto, Chromium HTTP a 1366 y 390 px, 34 escenas, 1533 versículos, 264 notas, 13 artículos provisionales, 25 mapas y 21 vistas genealógicas). Artefacto de revisión: https://github.com/alextorurdi/biblilu/actions/runs/47335958853/artifacts/15840288869.

## Bibliografía
222 referencias, 113 con enlaces externos, 51 con DOI. Cotejo automatizado Crossref: 31 coincidencias, 1 aviso de entidad HTML y 19 consultas no confirmadas (18 límites de peticiones, 1 ausencia en Crossref). Ejecución: https://github.com/alextorurdi/biblilu/actions/runs/47335785457. Se han localizado fuentes alternativas para los 20 casos, con reservas de identidad o metadatos cuando procede; no equivale a certificación íntegra de las referencias. Registros: cotejo-bibliografico-20261204.json y reconciliacion-doi-20261204.json. No se suman automáticamente los seis cotejos selectivos a los 18 de P7, pues pueden solaparse. No se han modificado las referencias aprobadas.

## Continuación
- Completar el cotejo individual de las referencias sin DOI (171, incluidas las ya examinadas anteriormente), aclarar los avisos restantes de metadatos y comprobar correspondencia entre citas y fuentes.
- Registrar incidencias editoriales que requieran aprobación, sin corregir silenciosamente textos aprobados.
- Cerrar P8 cuando se hayan superado los controles pendientes. Preparar en P9 la integración de publicación controlada; no desplegar desde la rama de revisión.

Main y docs/ permanecen intactos. No se ha publicado la revisión.

## Avance documental adicional
Se han inventariado individualmente las 222 referencias (inventario-cotejo-p8.json): 96 tienen algún registro de comprobación o localización y 126 quedan sin registro consolidado. De las 171 sin DOI, 45 cuentan con registro. No se suman los 18 cotejos P7 sin identificadores contrastados. Estos conteos no equivalen a certificar íntegramente los metadatos ni el respaldo textual de cada obra.

- cotejo-notas-p6-20261204.json: las 35 fuentes citadas en las notas P6 tienen registro individual; 25 se han cotejado en esta sesión (6 identificaciones, 13 metadatos y 6 cotejos textuales selectivos), 10 remiten a controles previos.
- cotejo-lexicos-lugares-20261204.json: 17 referencias adicionales, incluidos los siete artículos de Jericke y los principales léxicos. Se documenta propuesta de corregir la responsabilidad editorial de Ortsangaben der Bibel y uniformar fechas de actualización sin renumerar sufijos; no se ha aplicado.
- Continuar con las 126 referencias sin registro consolidado y las reservas de metadatos/atribución consignadas en los registros. Mantener sin modificar las notas y referencias aprobadas hasta resolver las incidencias.

No se ha cambiado el sitio ni la rama main en este avance documental. P8 continúa abierta.

## Decisión editorial P8-BIB-01 — aprobada (04/12/2026)
El editor aprueba la corrección de las siete referencias de Jericke. Implementada mediante scripts/build_genesis_p8_preview.py (commit 69c91223acb4cfdaf4b1f97b216a295e9ee6f70a). Se atribuye la edición de Ortsangaben der Bibel a J. C. Gertz y E. Gaß, se conservan los sufijos 2016a–g y los identificadores, y se indican las fechas de actualización verificadas y la fecha de consulta 04/12/2026. Se emplean las URL oficiales www.odb.bibelwissenschaft.de comprobadas directamente. El inventario bibliográfico anterior documenta la situación antes de esta corrección; su cobertura de 96/222 no cambia. Validación: https://github.com/alextorurdi/biblilu/actions/runs/47338589942. P8-BIB-02 y las 126 referencias sin cotejo consolidado permanecen pendientes. No se publica ni se modifica main.

## Avance documental — lote 03 (04/12/2026)
P8-BIB-01 queda aprobada, implementada y validada: Actions 47338589942 terminó correctamente, incluidas dos reconstrucciones reproducibles y pruebas HTTP reales. No se ha modificado main ni docs/.

Se han incorporado 41 registros nuevos de cotejo en cotejo-bibliografico-lote-03-20261204.json: 32 coincidencias de metadatos principales, 7 identificaciones con reservas de comprobación y 2 discrepancias de metadatos. Inventario actualizado: 137/222 referencias con registro, 85 sin registro consolidado; 86 de las 171 referencias inicialmente sin DOI tienen registro. No se certifica el respaldo textual de todas las citas. Las cuatro propuestas P8-BIB-02a–d (Algaze, Day, Emerton y Biblia Hebraica Stuttgartensia) quedan documentadas, sin aplicar. Las reservas previas P8-BIB-02 siguen vigentes. No se modifica la bibliografía visible ni las notas en este lote.

Punto exacto de continuación: 85 referencias pendientes (filtrar estado pendiente en inventario-cotejo-p8.json), y resolución editorial de las propuestas y reservas documentadas. P8 permanece abierta y P9 no iniciada.

## Decisiones P8-BIB-02a–d y lote 04 (04/12/2026)
El editor aprueba las cuatro propuestas del lote 03. Implementadas en commit 2fc797ff573a408737d497a36ce1b0208722075e y validadas en https://github.com/alextorurdi/biblilu/actions/runs/47341808676 (dos reconstrucciones idénticas y pruebas HTTP reales). Se conservan 222 referencias, anclas y enlaces internos; se añaden dos DOI a la bibliografía generada, de 51 a 53. El inventario mantiene los conteos de la base original (51 DOI) para trazabilidad. No se modifica la rama main ni docs/.

Lote 04: 35 registros nuevos (26 metadatos confirmados, 2 metadatos principales confirmados con reservas, 5 identificaciones y 2 discrepancias). Inventario: 172/222 con registro, 50 pendientes, 121 de las 171 referencias inicialmente sin DOI con registro. No se certifica el respaldo textual de todas las afirmaciones. Propuestas P8-BIB-02e (URL de Granger-Taylor) y 02f (subtítulo Hess 2009), pendientes de aprobación, recogidas en cotejo-bibliografico-lote-04-20261204.json. Reservas de ediciones y paginación conservadas sin modificaciones.

Punto exacto de continuación: 50 referencias pendientes en inventario-cotejo-p8.json y resolución de propuestas y reservas. P8 abierta; P9 no iniciada.

## Decisiones P8-BIB-02e–f y lote 05 (04/12/2026)
El editor aprueba las propuestas 02e y 02f. Aplicadas mediante commit d45821f14dd245106f9684929ab6c0e7ae0a7ffa (URL oficial UCL y subtítulo de Hess) y validadas en https://github.com/alextorurdi/biblilu/actions/runs/47342590119. Se conservan las 222 referencias, anclas y vínculos internos. El generador sigue sin escribir en docs/.

Lote 05: 49 nuevos registros (29 metadatos confirmados, 7 metadatos principales con reservas, 12 identificaciones y 1 discrepancia); 221/222 tienen ahora registro de cotejo. Queda una referencia sin evidencia independiente suficiente: Tiras (1988), ISBE, vol. 4, p.859. El catálogo de la edición y una cita secundaria coinciden, pero no se ha consultado esa página; no confundir con la edición de 1915. No se suprime ni sustituye la referencia. Propuesta P8-BIB-02g: completar subtítulo y DOI de Routledge 2015, pendiente de aprobación. Véase cotejo-bibliografico-lote-05-20261204.json.

P8 continúa abierta: resolver 02g, decidir sobre la reserva de Tiras, consolidar reservas bibliográficas de los lotes previos y realizar control final. 221 registros no equivalen a certificar 221 obras íntegramente ni todas las atribuciones. P9 no iniciada.

## Decisiones P8-BIB-02g y P8-BIB-03 (04/12/2026)
02g aprobada e implementada en 24d1c8db4ac85fac105ef6d33d2949d83c2561a3; Actions 47343533154 superada. P8-BIB-03: el editor autoriza buscar una fuente alternativa a la entrada ISBE de Tiras (1988). Localizadas fuentes textuales Skinner 1910, Demsky 2023 y Billigmeier 1977, p.9 (original inspeccionado); Strong 1890 H8494 indica probable origen extranjero. La propuesta exacta de sustitución bibliográfica, identificación y etimología está en cotejo-bibliografico-lote-05-20261204.json; pendiente de aprobación de esa redacción. No se ha alterado la ficha. Inventario original: 221/222 con registro, una fuente sin verificar para la que ya hay alternativa localizada. La referencia de 1988 no se presenta como verificada.

Reconciliación final: registro-reservas-bibliograficas-p8.json reúne 56 referencias con observaciones extraídas de los lotes (incluye cautelas generales y correcciones aprobadas; no son 56 errores). Falta discriminar y resolver reservas sustantivas. P8 abierta; P9 no iniciada. No se modifica main ni docs/.

## P8-BIB-03 aprobada y validación integral (04/12/2026)
El editor aprueba literalmente la ficha Tiras y la sustitución de ISBE 1988 por Billigmeier 1977, reutilizando Skinner, Demsky y Strong. Implementación: 05bfc1eb2d2ea1ceb4beda06a8d33b7949de5d5a. Validaciones superadas: https://github.com/alextorurdi/biblilu/actions/runs/47344553047 y https://github.com/alextorurdi/biblilu/actions/runs/47344831963. Conservados alias bib-tiras-1988-33 y ref-33, ficha, índice, bibliografía y cuatro enlaces inversos sincronizados. La entrada retirada no se considera verificada. Inventario activo 222/222 con registro de cotejo o identificación, sin referencias sin registro; 54 DOI en la versión generada (51 en base). No equivale a certificar todos los metadatos ni atribuciones.

Control estático integral nuevo scripts/check_genesis_p8_preview.py y navegador HTTP: 676 páginas, 923 archivos, 34 escenas, 1533 versículos, 264 notas, 222 referencias, 25 mapas, 20176 enlaces en HTML (19819 locales, 357 externos), 8025 fragmentos y 2840 vínculos contextuales, cero errores detectados. Pruebas específicas de Tiras y buscador bibliográfico superadas a 1366 y 390 px. Resultado: https://github.com/alextorurdi/biblilu/actions/runs/47344831963/artifacts/15845038809; sitio de revisión: https://github.com/alextorurdi/biblilu/actions/runs/47344831963/artifacts/15847391873. No se validan destinos externos en ese control ni se comprueba cada parámetro dinámico individual de genealogía/atlas; se conservan las pruebas funcionales.

Reconciliación de las 56 observaciones: 10 metadatos reconciliados sin cambios, 17 cautelas sin cambio, 1 corrección ya aprobada, 3 casos corroborados indirectamente, 4 propuestas en el registro y 21 reservas no resueltas. Dos propuestas adicionales se originan en observaciones de los otros lotes: conjunto P8-BIB-02h–m (BDB, HALOT, Jericke 2013, Van Wolde, Riley, Paz). Consultar registro-reservas-bibliograficas-p8.json. Ninguna de estas seis se ha aplicado; pendiente decisión editorial. Las 21 reservas de metadatos/paginación/edición/acceso no resueltas no son necesariamente errores: conservar con reserva explícita o revisar en una siguiente ronda. No se ha revisado exhaustivamente la totalidad de afirmaciones de las obras. La integración usa un modo de revisión del generador; el modo histórico y los datos nativos de publicación siguen sin migrarse. P8 abierta, P9 no iniciada, main y docs/ intactos.

## Decisiones finales P8-BIB-02h–m y P8-BIB-04 (04/12/2026)
El editor aprueba las seis propuestas de normalización bibliográfica y decide conservar las 21 referencias con sus reservas documentales registradas. Aplicación de 02h–m: 5ad7a839b780c194378e0108cfeab9be6e263b1d; validación superada en https://github.com/alextorurdi/biblilu/actions/runs/47345831572. P8-BIB-04 queda aprobada y registrada; las reservas no se consideran resueltas factual ni documentalmente por la aprobación. Registro: registro-reservas-bibliograficas-p8.json. No quedan propuestas bibliográficas pendientes de decisión de los lotes revisados. Se conservan 222 referencias vigentes y sus enlaces, 54 DOI generados y la trazabilidad histórica de Tiras.

Control adicional de texto: scripts/check_genesis_p8_preview.py compara el texto RVR60 de 659 versículos y BES 2026 de 874 contra las fuentes JSON editoriales, recuperando los signos de la fuente y eliminando etiquetas y marcadores visuales; coteja también las 111 notas P6 con los seis lotes, normalizando espacios y marcas de cursiva. Commit 8b6ddeb5ddd29c716efdcdbc2383c2b5e6131720; ejecución https://github.com/alextorurdi/biblilu/actions/runs/47346066689, reconstrucción y control estático superados. Pendiente confirmar conclusión de esta ejecución y registrar informe de cierre. Main y docs/ intactos. P9 no iniciada.

## CIERRE P8 — 04/12/2026
P8 cerrada en la rama de revisión, sin publicación. Todas las decisiones bibliográficas P8-BIB-01, 02a–m, 03 y 04 registradas y aplicadas según su alcance. Las 21 reservas aceptadas se conservan; no se declara su resolución factual. Control final superado en https://github.com/alextorurdi/biblilu/actions/runs/47346066689: 659 versículos RVR60 + 874 BES y 111 notas P6 cotejados con sus fuentes editoriales, sin diferencias tras normalizar marcado y espacios; 676 páginas, 923 archivos, 34 escenas, 264 notas, 222 referencias, 25 mapas, 21 vistas genealógicas, 13 artículos provisionales, 19819 enlaces locales y cero errores estáticos detectados. Dos generaciones idénticas y pruebas Chromium HTTP en escritorio/móvil superadas. Informe permanente: [cierre-p8-20261204.json](cierre-p8-20261204.json). Artefacto de revisión: https://github.com/alextorurdi/biblilu/actions/runs/47346066689/artifacts/15848335012. Artefacto de control: https://github.com/alextorurdi/biblilu/actions/runs/47346066689/artifacts/15844954839.

**Siguiente fase: P9 (no iniciada).** Integrar los contenidos aprobados en las fuentes oficiales de publicación, actualizar el pipeline y registro maestro, reconstruir y verificar la salida; no desplegar hasta autorización editorial de publicación. La entrada de revisión del generador no sustituye todavía la generación nativa. Se mantienen los límites documentales de los cotejos y el estado «Próximamente» de los artículos. La rama main permanece en dcfe0d0801b13e10bb1786cdb04e325ea6182f5f y docs/ no ha sido modificado.
