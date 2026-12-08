# RO — Revisión del apéndice de Objetos y símbolos

Apertura: 2026-12-07.
Base: edición consolidada tras RM, `f0b92cb11df4f7c1f194930348e2e06c5465b557`.
Rama: `revision-ro-objetos`.
Precedentes: RT y RM. Sin publicación ni modificación de fichas.

## RO-00 — Inventario estático

Índice y 36 fichas individuales inspeccionados. 36 entradas principales, sin remisiones detectadas. 7 títulos secundarios normalizados en índice y h1; 28 h1 con transliteración entre paréntesis y Majano sin transliteración en h1 ni data-search, aunque Etimología contiene gal (גַּל). Abrevadero y Brazalete muestran paréntesis en índice y contienen cuerpos extensos en data-search. Espada encendida precede a Espada. 7 iconos de ficha ilustrada; 33 fichas con img, 3 sin img (Abrevadero, Brazalete, Escalera de Jacob); 35 elementos img en total. La presencia de imagen no acredita calidad, naturaleza, licencia ni carga efectiva. Todas las fichas contienen Hechos bíblicos, Simbolismo, Etimología y Referencias. 35 contienen Características y usos; falta Escalera de Jacob, cuya naturaleza visionaria requiere tratamiento específico sin inventar datos físicos. 29 presentan Bibliografía de apoyo; faltan las 7 fichas antiguas (Altar, Arca de Noé, Arco iris, Espada encendida, Puerta, Tienda, Torre de Babel). 14 contienen Menciones bíblicas; Altar, Puerta y Tienda contienen Referencias adicionales. Pendiente inspección visual, de modales, licencias, fuentes y cobertura semántica. No equiparar falta de encabezado con falta absoluta de contenido o fuentes.

## Modelo propuesto

Nombre castellano principal, transliteración secundaria. Introducción, Hechos bíblicos, Características y usos, Simbolismo, Etimología, Referencias, Bibliografía de apoyo, Fichas relacionadas y Artículos relacionados cuando procedan. Para objetos visionarios y señales, adaptar contenido a su naturaleza; no inventar características físicas ni simbolismo. Integrar menciones, referencias adicionales y retornos P6 en Referencias sin perder destinos ni atributos; evitar duplicados exactos y preservar distinciones justificadas. Revisar transliteraciones con aprobación expresa, incluida gal en Majano. Distinguir fotografía arqueológica, fotografía comparativa, ilustración y reconstrucción hipotética; preservar licencias y procedencia.

## Plan propuesto

| Fase | Objeto | Estado |
|---|---|---|
| RO-00 | Inventario, diagnóstico y aprobación del modelo | Cerrada y aprobada |
| RO-01 | Unificación de índice, búsqueda, títulos secundarios e iconos | Cerrada y aprobada |
| RO-02 | Encabezados y estructura; integración de menciones en Referencias | Cerrada y aprobada |
| RO-03 | Revisión académica por lotes de las 7 fichas antiguas y revisión de incidencias en las 29 restantes | Cerrada y aprobada |
| RO-04 | Homogeneización del material gráfico, pies, licencias y accesos | En curso |
| RO-05 | Bibliografía, referencias, enlaces internos y cobertura de menciones BES 2026 | Pendiente |
| RO-06 | Homogeneización y paridad de ventanas modales | Pendiente |
| RO-07 | Integración reproducible, controles y publicación solo con autorización expresa | Pendiente |

Preservar NAV-01 (cuatro enlaces superiores), BES 2026, rutas, anclas, notas, revisiones RT y RM y sus manifiestos históricos certificados. Controlar reconstrucción, enlaces, búsqueda, iconos, páginas y modales en Chromium a 320/390/1280 px; distinguir controles estáticos de visuales e inspección individual de capturas. Registrar decisiones, commits, incidencias y ejecución verificable por fase. Ninguna ampliación académica, modificación semántica de enlaces, nueva imagen ni publicación se da por aprobada por este diagnóstico.

## RO-00 — Cierre y aprobación

El editor aprueba RO-00, el plan y el modelo editorial propuesto el 07/12/2026 y autoriza comenzar RO-01. RO-00 queda cerrada. Sin autorización de publicación.

## RO-01 — Apertura

Normalizar filas con la clase object-index-original existente, conservar los 36 atributos data-search literalmente y las rutas, ordenar alfabéticamente en español y conservar los siete iconos actuales. Majano queda sin título secundario hasta decisión expresa sobre gal (RO-02/03); no añadir iconos antes de RO-04. Unificar columna de acceso y explicar el icono. Controles estáticos y de navegador a 320/390/1280 px; sin cambios en fichas ni publicación.

## RO-01 — Candidato integrado y control preparado

Índice candidato 9919fa67a20a94d8b9e30ba1be7e3aeae729a3bd. Control estático previo a escritura: 36 filas y rutas únicas, 35 títulos secundarios (Majano reservado), 36 atributos data-search preservados literalmente, 36 columnas de acceso, siete iconos originales, orden alfabético español y navegación superior idéntica. Explicación del icono añadida. Script scripts/check_ro01_objetos.py (6ea84bad) y workflow .github/workflows/ro01-objetos.yml (641b857f) preparados para comprobar geometría, seis consultas y tres accesos por resolución a 320/390/1280 px, cuatro enlaces superiores, errores JS y capturas. No se certifica el control visual hasta comprobar la ejecución. Sin modificación de fichas, fuentes ni publicación; cierre de RO-01 condicionado a controles satisfactorios y aprobación editorial.

## RO-01 — Cierre editorial y técnico

El editor autoriza cerrar RO-01 e iniciar RO-02 tras controles satisfactorios. Ejecución [47781010291](https://github.com/alextorurdi/biblilu/actions/runs/47781010291), trabajo 146499694653, artefacto 16042388328, commit de control 641b857f1b63d7f8c16f488d61208361e1d496ac: éxito. Chromium a 320/390/1280 px: 36 filas, 35 transliteraciones, 7 iconos, seis búsquedas y tres accesos por resolución, cuatro enlaces superiores, cero desbordamientos y errores JS. Capturas generadas, no inspeccionadas individualmente. Aviso no bloqueante de obsolescencia de Node.js en Actions. Sin correcciones necesarias. **RO-01 cerrada definitivamente.** Sin publicación.

## RO-02 — Apertura

Normalizar los 28 h1 con transliteración entre paréntesis usando object-title-secondary; preservar los siete ya normalizados. Majano queda reservado a decisión expresa. Inventariar y proponer integración de menciones, referencias adicionales y retornos P6 en Referencias, sin perder destinos, anclas ni atributos; eliminar únicamente duplicados exactos. Reservar ampliaciones académicas a RO-03 y revisión semántica de enlaces a RO-05. Mantener NAV-01, BES 2026, RT, RM, imágenes y modales. Sin publicación.

## RO-02a — Encabezados integrados

Candidato f6d55be7ff312bd0e129938072fce53cf877f85d. Comparación con 5dcab709d22cc3734f02f697c790dde5d36f4ae9: 28 commits y exactamente 28 HTML individuales modificados, sin otros archivos. Sustitución exclusiva del h1 con paréntesis por el formato object-title-secondary, preservando nombre y transliteración literal. Siete encabezados anteriores intactos; Majano reservado. 35/36 normalizados; certificación visual conjunta pendiente de RO-02e.

## RO-02b — Inventario y propuestas pendientes de aprobación

14 secciones Menciones bíblicas: Abrevadero, Altar, Arca de Noé, Arco iris, Arco y flechas, Aretes, Brazalete, Espada encendida, Manto, Pozo, Puerta, Tienda, Torre de Babel y Velo. Tres Referencias adicionales: Altar, Puerta y Tienda. 29 fichas con details.p6-backlinks, 117 enlaces de retorno P6 (inventario estático). Se detectan duplicados exactos y coexistencia de rangos con versículos concretos. Hay 7 navegaciones object-related y 16 secciones h2 Fichas relacionadas; su normalización se reserva a RO-02d.

- RO-02b.1: trasladar las 14 secciones Menciones bíblicas a Referencias, conservando todos los destinos y atributos. Eliminar únicamente duplicados exactos, conservando la variante enlazada frente a la no enlazada y los atributos de retorno. Ejemplo: Gn 8:20 de Altar; conservar Gn 12:7-8 y los versículos 12:7 y 12:8 hasta RO-05.
- RO-02b.2: integrar Referencias adicionales de Altar (Gn 35:1, 3), Puerta (Gn 28:17; 34:20, 24) y Tienda (Gn 26:25; 31:33, 34; 33:19; 35:21), preservando la forma enlazada existente cuando coincida exactamente; no eliminar referencias diferentes o ampliar rangos.
- RO-02b.3: incorporar los 29 bloques de retornos P6 dentro de Referencias, preservando los 117 enlaces, atributos data-p6-backref y agrupación por escena; conservar el mecanismo de retorno y evitar duplicaciones visuales sin perder atributos. No crear nuevos destinos en esta fase.
- RO-02b.4: mantener un único encabezado Referencias por ficha, retirar solo contenedores vacíos resultantes y conservar anclas, enlaces de navegación, referencias externas, textos y orden de las restantes secciones. Reservar la revisión de cobertura y consolidación semántica de rangos a RO-05.

Pendiente aprobación de RO-02b.1–4 antes de integrar los traslados. No se modifican referencias, fichas relacionadas, imágenes, modales ni edición pública en esta actuación.

## RO-02b — Aprobación editorial

Aprobadas RO-02b.1, RO-02b.2, RO-02b.3 y RO-02b.4. Integrar menciones, referencias adicionales y retornos P6 según el precedente RM, manteniendo el párrafo de referencias generales (incluidas citas abreviadas y rangos), eliminando duplicaciones exactas de los bloques suplementarios y conservando los retornos agrupados y sus atributos. RO-02c y RO-02d quedan abiertas para propuestas. Sin publicación.

## RO-02b — Integración realizada

Candidato 9087659f7ef1f62faf30bea4d4bd673bea8a9db7; comparación con 23401df8c663133423e86fee51696eed33b15290: 35 commits, 35 fichas modificadas, Cabaña no requería cambios, ningún archivo ajeno. Las 36 fichas se procesaron comprobando encabezado de Referencias, ausencia de encabezados suplementarios y conservación de todos los destinos href originales. Se integraron 14 secciones Menciones bíblicas, 3 Referencias adicionales y 29 bloques P6 con 117 enlaces; los bloques P6 se conservaron literalmente dentro del apartado Referencias. Se eliminaron duplicados exactos de los suplementos frente a enlaces del párrafo general o retornos P6 y las referencias adicionales no enlazadas ya representadas por un enlace equivalente. Se mantuvo intacto el párrafo de referencias generales, incluyendo citas abreviadas y rangos, y se conservaron atributos y agrupación P6; la duplicación semántica residual se revisará en RO-05. Controles de navegador, validación de destinos y comparación integral pendientes de RO-02e. Sin publicación.

## RO-02c — Casos especiales (propuestas)

- RO-02c.1: Majano. Incorporar gal como título secundario en índice y h1 y añadirlo al data-search sin retirar los términos existentes. Es el término ya consignado en la Etimología (גַּל); conservar redacción y fuentes. La comprobación filológica exhaustiva corresponde a RO-03.
- RO-02c.2: Escalera de Jacob. Añadir el encabezado Características y usos con un párrafo que delimite la descripción visionaria, sin atribuirle existencia material ni inventar dimensiones o uso: «La escalera de Jacob no se presenta como un objeto material, sino como una estructura contemplada en un sueño. El relato describe su extensión desde la tierra hasta el cielo y el movimiento de los ángeles por ella (Gn 28:12), pero no precisa su forma, sus materiales ni sus dimensiones. La identificación como escalera, escalinata o rampa se examina en Etimología.» Conservar Hechos bíblicos, Simbolismo y Etimología. Ampliaciones comparativas académicas reservadas a RO-03.

## RO-02d — Fichas relacionadas (propuestas)

- RO-02d.1: convertir los siete bloques nav.object-related (Altar, Arca de Noé, Arco iris, Espada encendida, Puerta, Tienda y Torre de Babel) en un h2 Fichas relacionadas seguido de lista de enlaces, siguiendo el modelo RM. Mantener etiquetas, destinos y orden; preservar todos los párrafos explicativos que acompañen a las relaciones.
- RO-02d.2: mantener las 16 secciones h2 ya existentes, revisar coherencia estructural y situarlas después de Referencias y Bibliografía de apoyo cuando exista; mantener Artículos relacionados separado. No crear secciones vacías ni nuevas relaciones; la cobertura, reciprocidad y normalización de rótulos se reservan a RO-05.

RO-02c.1–2 y RO-02d.1–2 pendientes de aprobación. Sin cambios en casos especiales o relaciones por estas propuestas. RO-02e pendiente.

## RO-02c/d — Aprobación editorial

Aprobadas RO-02c.1, RO-02c.2, RO-02d.1 y RO-02d.2. Integrar gal en Majano, el párrafo aprobado de Características y usos de Escalera de Jacob y el formato convencional de Fichas relacionadas; continuar con RO-02e. Sin autorización de publicación.

## RO-02c/d — Integración realizada

Majano: gal añadido al índice, data-search (sin suprimir términos previos) y h1, commits d1798a2 y afd7ffd. Escalera de Jacob: párrafo aprobado íntegro antes de Simbolismo, commit 1c26066. Siete bloques nav.object-related convertidos a h2 y ul conservando literalmente 55 enlaces, etiquetas y orden; candidato 0a452c81c8de603eff761799e5da3222e21e48db. Las 16 secciones convencionales comprobadas ya tenían orden correcto y no precisaron cambios. Total 23 secciones Fichas relacionadas; no se crean relaciones nuevas. Artículos relacionados intactos.

## RO-02e — Control integral iniciado

Script scripts/check_ro02_objetos.py (f50c93c) y workflow .github/workflows/ro02-objetos.yml (7505cb7). Comparación estática con base RO-01 5dcab70: 36 encabezados y cinco apartados básicos, 36 Referencias únicas, 29 bloques P6/117 retornos exactos, 23 secciones relacionadas, conservación de destinos, IDs, navegación e imágenes; comprobación de archivos y anclas internos. Chromium 320/390/1280 px: índice, búsqueda gal, 36 fichas por resolución, cuatro enlaces superiores, apertura/cierre de retornos P6, desbordamientos y errores JS; capturas de índice y seis fichas por resolución. Pendiente resultado de ejecución, no se declara certificación ni cierre hasta comprobarlo. Sin publicación.

## RO-02 — Cierre definitivo

El editor autoriza cierre condicionado a controles satisfactorios e inicio de RO-03. Ejecución [47783740758](https://github.com/alextorurdi/biblilu/actions/runs/47783740758), trabajo 146508707355, artefacto 16044230165, commit controlado 7505cb746e80f7613b682331e466cc28451f2c5c: éxito. 36 fichas y encabezados, 36 apartados únicos de Referencias, 29 bloques P6 y 117 retornos preservados, 23 secciones Fichas relacionadas, 322 destinos internos y cero incidencias. Chromium a 320/390/1280 px: 36 fichas por resolución, cero desbordamientos y errores JS. Capturas generadas, no inspeccionadas individualmente. Aviso no bloqueante de obsolescencia de Node.js. No se requieren correcciones. **RO-02 cerrada definitivamente.** Sin publicación.

## RO-03 — Apertura

Revisión académica de las siete fichas antiguas, con prioridad para incorporar bibliografía de apoyo verificable y revisar el contenido ya publicado; conservar redacción respaldada, separar descripción textual, identificación arqueológica e interpretación teológica, y someter ampliaciones y nuevas fuentes a aprobación editorial. Lotes propuestos: RO-03a Altar y Puerta; RO-03b Arca de Noé y Torre de Babel; RO-03c Arco iris y Espada encendida; RO-03d Tienda; RO-03e revisión de las otras 29 fichas, incluyendo la filología de Majano y Escalera de Jacob, y comprobación de incidencias; RO-03f control final y cierre. Verificar bibliografía APA 7 y enlaces, evitar duplicaciones de obras existentes. Reservar imágenes y licencias a RO-04, cobertura semántica y reciprocidad a RO-05, modales a RO-06 y reconstrucción/publicación a RO-07. Ninguna ampliación académica queda aprobada por la apertura. Sin publicación.

## RO-03a — Propuestas académicas

Revisadas las fichas Altar y Puerta y la bibliografía existente. Propuestas RO-03a.1 y RO-03a.2 (incluidas 2a y 2b), y RO-03a.BIB documentadas en [ro03a-propuestas.md](ro03a-propuestas.md). Reutilizar Brown et al. (1906); proponer cuatro obras nuevas: Aharoni (1974), Biran (1981), Danker (2000), Frese (2020). Corrección de referencia RVR60 en Gn 7:16 y distinción pýlē/pylṓn. Verificados registros editoriales y extractos accesibles, no lectura íntegra de todas las obras. Pendiente aprobación editorial; no se modifican fichas, bibliografía, modales ni publicación.

## RO-03a — Aprobación, integración y cierre del lote

Aprobadas RO-03a.1, RO-03a.2, RO-03a.2a, RO-03a.2b y RO-03a.BIB. Altar integrado 8f3d7286713a08b7eddc4058e820f6eda4d1f374 (Señor según BES local Gn 8:20 y 13:4); Puerta 7ebf81bef5f6a198890c6a8cfe773d4dcf12627f. Bibliografía HTML 318719fdc423b484e70a500d082b8d2bb4fed6b6 y catálogo JSON 60e0902542d5f1e1b171fd7dc35b959c10b8b6ad: 275 IDs únicos concordantes, cuatro altas, Brown et al. reutilizado. Control estático de 7 enlaces de apoyo y sus retornos recíprocos, 7 retornos P6, cuatro enlaces superiores por ficha y conservación de destinos originales. RO-03a cerrado editorialmente; controles visuales integrales pendientes de RO-03f, sincronización de modales y reconstrucción reservadas a RO-06/07. Sin publicación.

## RO-03b — Apertura

Revisar Arca de Noé y Torre de Babel, con distinción entre relato bíblico, comparación con testimonios literarios mesopotámicos y contexto arqueológico, sin atribuir identificación histórica demostrada a estructuras concretas. Presentar cambios y bibliografía para aprobación antes de integrar.

## RO-03b — Propuestas académicas

Revisadas Arca de Noé y Torre de Babel y catálogo de 275 obras. Propuestas RO-03b.1a–e y RO-03b.2a–e y RO-03b.BIB registradas en [ro03b-propuestas.md](ro03b-propuestas.md). Correcciones de RVR60, duración de construcción, ṣōhar y etimología Bāḇel; ampliaciones mesopotámicas y Etemenanki con distinción entre vestigios y testimonios escritos. Reutilizar Brown et al. y Walton; seis altas propuestas. Fechas de volumen George 2005–2006 y Pedersén 2023 registradas con variantes editoriales. Pendiente aprobación; sin modificaciones a fichas, catálogo ni publicación.

## RO-03b — Aprobación, integración y cierre del lote

Aprobadas RO-03b.1a–e, RO-03b.2a–e y RO-03b.BIB. Arca de Noé integrada en 8effb613df9cbc6be99858990bfa379c2d6ed832; Torre de Babel en b4ec31536b95edfabdf5878c1415d8b0a4e2ebe4. Bibliografía HTML 5ef05b855b8479c2ae099bc1a30d87e3f0fc7ebf y catálogo APA 7 JSON 3b457c38f5cd6933406a3e7f15581c83b05bcd54: seis altas, reutilización de Brown y Walton, 281 identificadores únicos concordantes. Comprobados nueve enlaces de apoyo y sus retornos recíprocos, conservación de todos los destinos href originales de ambas fichas, tres imágenes intactas, cuatro enlaces superiores por ficha y ausencia de menciones RVR60 en ambas. RO-03b cerrado editorialmente. Controles visuales integrales pendientes de RO-03f; revisión gráfica y modales reservadas a RO-04/06. No se verificó nuevamente el acceso externo a todas las fuentes en esta integración. Sin publicación.

## RO-03c — Apertura

Revisar Arco iris y Espada encendida, distinguiendo léxico hebreo, descripción del fenómeno o imagen narrativa, contexto cultural y simbolismo bíblico. Examinar qeshet como arco y arco iris, y la expresión hebrea de Gn 3:24, sin convertir la imagen narrativa en una reconstrucción material demostrada. Verificar fuentes existentes, proponer bibliografía especializada adicional y someter las modificaciones a aprobación antes de integrarlas. Sin publicación.

## RO-03c — Propuestas académicas

Revisadas las fichas Arco iris y Espada encendida y el catálogo de 281 obras. Propuestas RO-03c.1a–d, RO-03c.2a–d y RO-03c.BIB documentadas en [ro03c-propuestas.md](ro03c-propuestas.md). Correcciones de terminología BES y morfología hebrea, ampliación física del arco secundario y contraste de interpretaciones del arco divino y la espada del Edén. Reutilizar Brown y Danker; cinco altas propuestas, incluida fuente meteorológica institucional. Pendiente aprobación editorial. No se modifican fichas, bibliografía, imágenes ni publicación.

## RO-03c — Aprobación, integración y cierre del lote

Aprobadas RO-03c.1a–d, RO-03c.2a–d y RO-03c.BIB. Arco iris integrado en 163b27a4df7a699c5b6a1d0262dc6fefcd1165f0; Espada encendida en 2055083549c1ea5407ca7dd088c362d9bb5a9f7c. Bibliografía HTML fa843b9b7d91e67264f8f07a43f1ce9a0febfbf0 y catálogo APA 7 JSON 959d2c6dcd1573ce3692a70d8d772e6c8c4f97da: cinco altas, reutilización de Brown y Danker, 286 identificadores únicos concordantes. Comprobados ocho enlaces de apoyo y sus retornos recíprocos, conservación de todos los destinos href originales, dos imágenes intactas, cuatro enlaces superiores por ficha y ausencia de menciones Jehová, RVR60 o Reina-Valera 1960 en ambas. RO-03c cerrado editorialmente. Controles visuales integrales pendientes de RO-03f; imágenes y modales reservados a RO-04/06. No se verificó nuevamente el acceso externo a todas las fuentes en esta integración. Sin publicación.

## RO-03d — Apertura

Revisar Tienda, última de las siete fichas antiguas: terminología hebrea y distinción entre tienda doméstica, nomadismo pastoril y tienda cultual; materiales, estructura, usos y contexto histórico, diferenciando testimonios bíblicos, analogías etnográficas y evidencias arqueológicas. Comprobar bibliografía existente, proponer fuentes especializadas y someter toda modificación académica a aprobación antes de integrarla. Sin publicación.

## RO-03d — Propuestas académicas

Revisada Tienda y catálogo de 286 obras. Propuestas RO-03d.1a–b, RO-03d.2a–c, RO-03d.3, RO-03d.4a–b y RO-03d.BIB documentadas en [ro03d-propuestas.md](ro03d-propuestas.md). Ampliación de Hechos bíblicos y organización familiar, distinción entre evidencia arqueológica y analogía etnográfica, precisión léxica hebrea y griega; conservar Simbolismo. Reutilizar Brown y Danker; dos altas propuestas (Hendrix 1992 y Rosen y Saidel 2010). Pendiente aprobación. Sin cambios en ficha, catálogo, imágenes ni publicación.

## RO-03d — Aprobación, integración y cierre del lote

Aprobadas RO-03d.1a–b, RO-03d.2a–c, RO-03d.3, RO-03d.4a–b y RO-03d.BIB. Tienda integrada en 7272ff471072c25039ac7b0f6eb841bf734a5fff. Bibliografía HTML 46bda2843c3b44bf3a2c9ff43b609c1e2997131d y catálogo APA 7 JSON 229b2672311f63aab87d8dbda38d0e38496dcbeb: dos altas, reutilización de Brown y Danker, 288 identificadores únicos concordantes. Comprobados cuatro enlaces de apoyo y sus retornos recíprocos, siete retornos P6 intactos, conservación de todos los destinos href originales, fotografía y créditos intactos, Simbolismo idéntico, cuatro enlaces superiores y sección Artículos relacionados (Vida nómada) idéntica. RO-03d cerrado editorialmente. Controles visuales integrales pendientes de RO-03f; imágenes y modales reservados a RO-04/06. No se verificó nuevamente el acceso externo a todas las fuentes en esta integración; el enlace Hendrix conduce al índice del número. Sin publicación.

## RO-03e — Apertura

Completada la revisión académica de las siete fichas antiguas. Revisar las 29 restantes mediante inventario de contenido y fuentes: coherencia de hechos bíblicos con BES 2026, identificación y terminología, respaldo de afirmaciones históricas o arqueológicas, límites de las analogías y reconstrucciones, distinción entre hechos e interpretación y ausencia de afirmaciones no respaldadas. Priorizar incidencias ya documentadas de Majano y Escalera de Jacob, y las ampliaciones de Abrevadero y Brazalete; examinar todas las restantes sin imponer reescrituras innecesarias. Clasificar hallazgos por ficha y presentar propuestas numeradas, incluidas correcciones bibliográficas, para aprobación editorial. Reservar auditoría de imágenes a RO-04, enlaces a RO-05, modales a RO-06 y certificación integral a RO-03f/RO-07. Sin publicación.

## RO-03e — Propuestas académicas

Inventariadas las 29 fichas restantes. Revisión selectiva de contenido y fuentes, no cotejo exhaustivo de todos los versículos ni de todas las obras. Propuestas RO-03e.1a–b, 2a–d, 3a–d y BIB registradas en [ro03e-propuestas.md](ro03e-propuestas.md). Detectadas incidencias de terminología BES, residuos de edición, equivalencias invertidas de Bastón y transliteración de Manto, entre otras precisiones. Una alta bibliográfica propuesta (Avner 2023), catálogo 288→289. Pendiente aprobación. Sin cambios en fichas, catálogo, imágenes ni publicación.

## RO-03e — Aprobación, integración y cierre del lote

Aprobadas RO-03e.1a–b, 2a–d, 3a–d y BIB. Integradas las 19 fichas previstas y, tras barrido de las diez restantes, corregido punto duplicado de Terafín conforme a 1b (b4d6cf952e08cfde706d5fa650172eda372d61cd). Balance: 29 examinadas, 20 modificadas, 9 conservadas. Túnica conserva RVR1960 en comparación explícita. Bibliografía HTML 2cf78ed119e45ca1fbb432e9a3e481f38e3bdabe y catálogo APA 7 JSON 180c81dc657f9a2465a0e0b16af9acf958fed501: 289 identificadores únicos concordantes; una alta Avner (2023), retornos de Noonan y Avner incorporados. Conservación de destinos originales comprobada durante cada modificación sustantiva. RO-03e cerrado editorialmente. No se repitió comprobación externa de todas las fuentes.

## RO-03f — Apertura y certificación

Candidata académica de las 36 fichas. Script scripts/check_ro03_objetos.py (2301027c16ce9d77f51d85c3cf4d9e757c10ec29) y workflow .github/workflows/ro03-objetos.yml (21e291421cb8e38f570a65e1d2d8e6daf3c4bc6c). Ejecución [47819650658](https://github.com/alextorurdi/biblilu/actions/runs/47819650658) en curso al consultar. Verificar estructura, bibliografía, conservación de destinos, IDs, imágenes y retornos P6, residuos editoriales, navegación, navegador Chromium a 320/390/1280 y capturas. Las carencias históricas de reciprocidad se registrarán para RO-05; las nuevas de RO-03e deberán estar resueltas. Cierre definitivo condicionado al resultado satisfactorio y corrección de incidencias. No se publica.

## RO-03f — Primera incidencia y corrección

Ejecución 47819650658, trabajo 146630568878: fallo estático por puntuación duplicada en Ídolo (línea 71 del control), antes de las pruebas Chromium. Barrido complementario del tramo restante detectó el mismo defecto en Pozo y Saco. Corregidos exclusivamente los puntos duplicados: Ídolo d4c2ee33c184026d042ef88de25fb9757dea9ff2, Pozo e338d56b595ab47ebe211d3f31e6acda27b2bbac, Saco e187463476a2e93231d3c2cdef1a93e7afc3bf03. Sin cambios académicos adicionales. Certificación pendiente de nueva ejecución satisfactoria; RO-04 no abierta todavía. Sin publicación.

## RO-03 — Cierre definitivo

El editor autoriza cierre condicionado a controles satisfactorios e inicio de RO-04. Ejecución [47821007895](https://github.com/alextorurdi/biblilu/actions/runs/47821007895), trabajo 146635201730, artefacto 16060315956, candidato e187463476a2e93231d3c2cdef1a93e7afc3bf03: éxito. 36 fichas y encabezados normalizados, 36 apartados de Referencias y Bibliografía de apoyo, 289 identificadores bibliográficos únicos concordantes, 95 enlaces de apoyo sin retornos pendientes, 29 bloques P6 y 117 retornos preservados, 23 apartados de fichas relacionadas, 341 destinos internos y cero incidencias. Chromium a 320/390/1280 px: 36 fichas por resolución, cero desbordamientos y errores JS. Capturas generadas, no inspeccionadas individualmente. Avisos no bloqueantes de obsolescencia Node.js y punycode. RO-02 también superado en ejecución 47821007732 del mismo candidato. No se requiere corrección adicional. Revisión externa integral de fuentes reservada a RO-05. **RO-03 cerrada definitivamente.** Sin publicación.

## RO-04 — Apertura

Homogeneización del material gráfico de las 36 fichas. Inventario inicial RO-00: 33 fichas con imágenes, 35 elementos img, tres sin imagen (Abrevadero, Brazalete, Escalera de Jacob), siete iconos de ficha ilustrada. RO-03 preservó imágenes originales; estas cifras se verificarán de nuevo en el inventario gráfico. Subfases propuestas: RO-04a inventario de imágenes, rutas, autores, procedencia, licencias, pies, alt, naturaleza y estado de carga; RO-04b propuestas de homogeneización de clasificación, pies y créditos, diferenciando fotografía arqueológica, analogía etnográfica, ilustración, reconstrucción e imagen visionaria; RO-04c propuestas de cobertura para las tres fichas sin imagen y cualquier carencia justificada; no incorporar ni generar imágenes sin aprobación expresa; RO-04d coherencia de iconos del índice y acceso a imágenes/fuentes, conservación de atributos y destinos; RO-04e integración de decisiones aprobadas y controles estáticos y visuales Chromium 320/390/1280 px, inspección de capturas y registro de reservas documentales o de carga; cierre condicionado a resultados. Preservar contenidos académicos certificados, navegación NAV-01, BES 2026 y retornos; reservar cobertura semántica y auditoría bibliográfica a RO-05, modales a RO-06 y publicación a RO-07 con autorización expresa. Sin publicación.

## RO-04a — Inventario gráfico y control de carga

Inspeccionados los HTML de las 36 fichas y el índice: 33 fichas ilustradas, 35 img, 27 archivos P5 locales, dos recursos propios del Arca y seis imágenes externas Commons; Abrevadero, Brazalete y Escalera de Jacob sin imagen. Todas las imágenes tienen alt y pie declarado. Siete iconos de índice corresponden exclusivamente a las fichas antiguas; 26 fichas con imagen carecen de icono. Incidencias I01 cobertura de iconos; I02 pies ingleses, nombres de archivo y texto importado; I03 alt poco descriptivo; I04 tres modelos de figura; I05 clasificación documental indiferenciada; I06 dependencia externa y peso de originales. Cotejadas seis páginas Commons externas: autores y licencias declarados concordantes; también Avner 2023 y política Open Access del Met, con consulta de algunas piezas (arco 544262, bastón 550419, alforja 561804). El cotejo individual de las 27 imágenes P5, sus licencias originales y correspondencia binaria/visual permanece pendiente; no se certifica por mera presencia del crédito. Script scripts/check_ro04a_objetos.py ab9f4243196f87f17c8ab73a1937819ea7ebf43c y workflow 28d65f891eacf677a5e89f74b3f6b39853c9e63a: inventario JSON de las 36 fichas, rutas, tamaños y SHA256 locales, alt, pies y enlaces, decodificación real en Chromium con dimensiones naturales y errores. Ejecuciones al consultar: 47822779109: in_progress. RO-04a sigue abierta hasta comprobar resultados y completar cotejo documental. No se modifican imágenes, fichas ni publicación.

## RO-04a — Resultados y cierre de inventario

Ejecución 47822779109, trabajo 146641276065, artefacto 16060918286: éxito; 36 fichas, 35 imágenes, 29 locales existentes, seis externas, 35 decodificadas, cero fallos. Cotejo individual de 12 registros Met directos y flecha 36.3.213 (Met 549080), Commons de Aretes, Cabaña, Carro, Cilicio, Cisterna, Estela, Ídolo, Pozo, Terafín, Tumba, Yugo; Avner figura 39 y CC BY 4.0 confirmados. Incidencia I07: Túnica, fuente Flickr exacta localizada pero licencia no confirmada; I08: Velo, dominio público Australia con reserva territorial; I09: Pozo/Yugo, precisar declaración LOC sin restricciones conocidas. Flecha Commons inaccesible, registro Met de pieza con imagen de dominio público confirmado. Identidad visual/binaria de copias P5 pendiente. Inventario y diagnóstico RO-04a completados con reservas explícitas, no certificación definitiva de derechos. Reservas deben resolverse antes de cierre RO-04 y publicación. Sin cambios en fichas.

## RO-04b — Apertura y propuestas

Propuestas RO-04b.1–5 en [ro04b-propuestas.md](ro04b-propuestas.md): presentación, pies y alt, clasificación, créditos y licencias, alojamiento local optimizado de seis imágenes externas. Pendientes de aprobación editorial; no se modifican imágenes, fichas ni publicación.

## RO-04b — Integración parcial de decisiones aprobadas

Aprobadas RO-04b.1–5. Normalizadas las figuras de las 33 fichas ilustradas (último commit 6eb89a9e0d7cf27a876a92389ea41611f5a1a60f): clases de presentación, pies y alt en castellano, clasificación gráfica, créditos y reservas, enlace museístico de flecha y formulación LOC de Pozo/Yugo. Conservadas las 35 imágenes originales, sin nuevos recursos ni publicación. Pendientes: verificación de identidad visual de P5, resolución de licencia de Túnica y Velo, alojamiento local de seis imágenes externas y controles integrales. RO-04b permanece abierta; RO-04c aún no abierta formalmente.

## RO-04b — Cierre de integración

Aprobadas RO-04b.1–5. Segunda ejecución de integración 47881355200, trabajo 146869326171, artefacto 16088689366, éxito: 35 imágenes locales existentes y decodificadas, cero externas y cero fallos. Commit efectivamente integrado 11b594e86923935abe5ebf5d08864aa8676ef45f. Primera ejecución falló exclusivamente por actualización concurrente; resuelta sin sobrescribir trabajo. Túnica: CC BY 2.0 confirmada mediante revisión Flickr 17/05/2022, commit 20282acb9f1588229b00398b320754741b774885. Velo: reserva territorial pendiente de eliminación mediante sustitución aprobada en RO-04c.4. Cotejo visual individual de copias P5 reservado al control gráfico final, no certificado todavía. RO-04b cerrada en cuanto a integración de las cinco decisiones; reservas explícitas trasladadas al control de RO-04. Sin publicación.

## RO-04c — Aprobación y apertura de integración

Aprobadas expresamente RO-04c.1 Abrevadero de Meguido, RO-04c.2 Brazalete de Hepy, RO-04c.3 reutilización de ilustración P6 19-2 y RO-04c.4 sustitución de Velo. Documento ro04c-propuestas.md. Integrar exclusivamente estos cuatro recursos, preservar contenido académico y fuentes, optimizar las tres nuevas imágenes locales, reutilizar la existente P6 sin duplicación. Certificar 36 fichas y 38 imágenes locales decodificadas. No publicar. Iconos de índice reservados a RO-04d.

## RO-04c — Cierre definitivo

Primera ejecución 47890501708 fallida por discrepancia de metadatos de Abrevadero: LicenseShortName Public domain y categoría explícita CC-Zero; comprobación corregida en 70b6c285e0224db9e0233f8b57dc28f1b48de32b, conservando autor y licencia. Segunda ejecución 47890759447, trabajo 146880042741, artefacto 16091563452: éxito, commit integrado a1d3550f1ee336693c73c583a6614e6e2ac887a0. Cuatro propuestas aprobadas incorporadas; tres archivos WebP nuevos y reutilización P6 19-2. 36 fichas ilustradas, 38 imágenes locales, decodificación 38/38 a 320/390/1280 px, cero desbordamientos y errores JS; contenido no gráfico de las cuatro fichas idéntico. Velo sustituido por imagen con CC BY-SA 2.5 comprobada; reserva de Hurley resuelta para la ficha. Capturas generadas, no inspeccionadas individualmente. RO-04c cerrada. Sin publicación.

## RO-04d — Apertura y propuestas

Inventario del índice actual: 36 entradas, siete iconos triangulares existentes y 29 entradas ilustradas sin icono. RO-04d.1: conservar el diseño triangular y añadirlo a las 29 filas restantes, preservar los 36 títulos secundarios, orden, rutas, atributos data-search y navegación; actualizar leyenda para reflejar cobertura completa. RO-04d.2: proporcionar acceso de ampliación a los 38 recursos locales mediante enlace a imagen, conservar acceso al original P6 y enlaces externos de fuente/licencia en pies; preservar esquema del Arca y sus accesos. No incorporar nuevas imágenes ni cambiar contenido académico. RO-04d.3: actualizar controles históricos que fijaban siete iconos, 33 fichas ilustradas y 35 imágenes o exigían identidad de imágenes respecto a RO-02; conservar controles originales como evidencia histórica y preparar nueva certificación con 36 iconos, 38 recursos, 117 retornos P6, navegación y búsqueda, accesibilidad y geometría a 320/390/1280 px. No certificar aún cotejo visual individual P5, reservado RO-04e. Propuestas pendientes de aprobación editorial. Sin publicación.

## RO-04d — Aprobación e integración preparada

Aprobadas RO-04d.1–3. Índice actualizado e93a6a75be586d616cb3348af44fc67e37dd9f68: 36 iconos y leyenda, conservación literal del resto del índice. Procedimiento prepare_ro04d_objetos.py 5809d6377982618c242790370eda3f28ace9aade, control check_ro04d_objetos.py d84f149cb0569c1b5c53e8cb18dcfcdc46aa3a80. Workflow de integración en rama de revisión, condicionado a controles satisfactorios; no modificar las certificaciones históricas. RO-04d queda abierta hasta verificar ejecución y commit efectivo. RO-04e pendiente: control gráfico final y cotejo visual individual P5, preservación de licencias, rutas y manifiestos. Sin publicación.

## RO-04d — Cierre definitivo

Ejecución 47892569680, trabajo 146886437050, artefacto 16091758031: éxito en todos los pasos. Commit integrado bcbce523291231bff64fc7495e05c154bf6151e0. Control: 36 fichas, 36 iconos, 38 accesos locales, 36 encabezados y referencias, 29 bloques P6 y 117 retornos, 23 fichas relacionadas, 378 destinos, 289 entradas bibliográficas, 95 enlaces de apoyo, cero retornos bibliográficos pendientes e incidencias. Chromium 320/390/1280: 38/38 imágenes decodificadas por resolución, cero desbordamientos y errores JS; destinos de ampliación HTTP comprobados. Pies preservados; capturas generadas, no inspeccionadas individualmente. RO-04d cerrada. Sin publicación.

## RO-04e — Apertura

Auditar los 38 recursos locales y manifiestos RO-04b.5/RO-04c, cotejar las 26 copias P5 todavía utilizadas con las fuentes originales concretas (no confundir coincidencia de catálogo y coincidencia de fotografía), registrar metadatos de licencia, autor y créditos, generar pares visuales para comparación individual y documentar excepciones de acceso o recorte. Comprobar pies, alt y enlaces, preservar las 36 fichas ilustradas y controles RO-04d. Los indicadores automáticos de similitud son evidencia auxiliar, no sustituyen inspección visual; mantener reservas explícitas hasta resolución. No sustituir recursos sin aprobación editorial, no publicar. RO-04e abierta.

## RO-04e — Cierre y certificación gráfica

Auditoría 47893574672, trabajo 146890003571, artefacto 16092777140: éxito. 38 recursos utilizados en 36 fichas, diez huellas de manifiesto verificadas, dos originales adicionales del Arca, 26 copias P5 comparadas individualmente con originales: 26/26 similitud fuerte y coincidencia visual, MAE RGB entre 0,093 y 1,694 (escala 0–255), diferencia relativa de proporciones máxima 0,20 %. Cotejo visual efectivo de las 26 láminas descargadas; sin recortes significativos observados. Flecha Commons recuperada; figura 39 y licencia de Avner confirmadas directamente en MDPI. Corregido alt y etiqueta de ampliación de Tumba, documentada transformación de 26 copias P5 y limpiados dos créditos; cambios 4ddd728e…46e60ad6 (25 HTML, sin cambios binarios). Acta individual ro04e-acta.md, commit e43c73fbb90390b8c0a84e172ed5de9f8a2a66f3. Controles de navegador RO-04d válidos para la estructura y recursos auditados; no se han repetido después de los cambios menores de pie/alt y se repetirán en certificación integral RO-07. Capturas RO-04d no inspeccionadas individualmente; sí las 26 comparativas P5. Comprobar antes de publicación ausencia de referencias a la antigua imagen de Velo y retirar del árbol publicable si queda huérfana; conservar historial. RO-04e y RO-04 cerradas respecto a cobertura, accesos, identidad y licencias de las imágenes utilizadas. No se publica.

## RO-05 — Apertura e inventario preliminar

Base certificada RO-04. Bibliografía general: 289 registros; control RO-04d: 95 enlaces de apoyo, cero retornos bibliográficos pendientes, 117 retornos P6 en 29 bloques, 23 fichas con relaciones, 378 destinos válidos. Lectura directa de bibliography_apa7.json y HTML bibliografía: 18 registros incorporados en RO-03 con enlaces de fuente declarados en JSON y retorno a Objetos. Siete carecen de enlaces externos en HTML: Beaulieu 2019, Danker 2000, Frese 2020, George 2003, George 2005–2006, Hendel 1985, Turner 1993. Las otras 11 presentan enlaces externos; presencia no certifica exactitud. Prioridad: verificar datos de autoría, títulos, años, paginación, DOI y URL frente a editor/catálogo; disambiguar Turner/van Wolde, Pedersén, Frese, George, Aharoni, Biran, Hendrix y otras referencias con reservas registradas, sincronizar JSON y HTML solo con datos comprobados. RO-05a inventario y cotejo de bibliografía de apoyo de 36 fichas; RO-05b propuestas de corrección y homogeneización APA 7 y enlaces de fuente, sujetas a aprobación; RO-05c revisión de correspondencia cita-texto y retornos; RO-05d cobertura de referencias bíblicas y enlaces P6; RO-05e relaciones cruzadas con apéndices/artículos y reciprocidad; RO-05f controles de integración y cierre. Preservar rutas, anchors, contenido aprobado, estructura RO-02, gráficos RO-04, BES 2026 y NAV-01. No publicar. RO-05a iniciada con inventario preliminar de los 18 registros nuevos; revisión exhaustiva pendiente.

## RO-05a — Inventario completo y cotejo de RO-03

Leídas las secciones de apoyo de las 36 fichas y cotejados sus identificadores con el catálogo de 289 entradas. Inventario editorial/ro-objetos/ro05a-inventario.json, commit 5429a12cde27cf9f7e90612bdf201648fe63c615: 95 enlaces, 39 registros distintos; BDB 36, Met 12, Danker 4, Day 3, SAHD 3, otras 34 fuentes 37 enlaces. Ocho fichas solo BDB: Bastón, Cabaña, Canasta, Cilicio, Cisterna, Manto, Pozo, Tumba. Cotejo individual de los 18 registros nuevos RO-03, acta ro05a-cotejo-ro03.md (4ae07812c0c3762aaaa84532e42aa593c5e898e5; complemento 46bb8e9adb192b53ed711ec993cc9b3d81d71d10). Todas las obras localizadas y su identidad bibliográfica corroborada; acceso al texto íntegro no universal. Confirmados Aharoni/Biran DOI y paginación, Frese y Danker catálogos, George ambos SOAS, Beaulieu copia, Grossman editor, Pedersén volumen 85 fechado 2023 con DOI/copyright 2024, Wasserman, Lanfer, Met Office, Rosen/Saidel y Avner. Hendrix artículo individual 30/1/4; Hendel JSTOR 3260679 (NLI inaccesible), Turner DOI 10.2307/1518766; van Wolde DOI confirmado en copia aunque resolutor no accesible. Incidencia interpretativa confirmada en Arco iris: Turner rechaza hipótesis militar y vincula signo con firmamento; van Wolde propone arco guerrero y transferencia de poder, no explicación puramente atmosférica. Propuesta de corrección pendiente de aprobación. Noonan 2019 confirmado por editor y respaldo indirecto académico con pp.109–110 para ṭabbaʿat y pp.17,109 para ḥôtām; falta lectura directa de entradas. Cohen 1978 obra confirmada, pasaje específico sullām pendiente. Abrevadero: entradas SAHD šōqeṯ y rahaṭ localizadas. Sello y cordón: atribución Keel sin referencia concreta; Majano: BDB sin cita inline; Saco: alforjas y catálogo egipcio genérico; Tumba: respaldo arqueológico específico pendiente. Las siete fuentes nuevas sin enlace HTML permanecen para RO-05b; no se ha cotejado íntegramente el contenido de los otros 21 registros reutilizados. Inventario y cotejo de identidad RO-03 completados con reservas explícitas trasladadas a RO-05b/c. No se modifican fichas ni catálogo, ni se publica. RO-05b pendiente de formular y aprobar correcciones.

## RO-05b — Propuestas preparadas

Documento ro05b-propuestas.md, commit cfb082346b50f78e43ea1d0369c1c4829b714d03. Cinco lotes pendientes de aprobación: RO-05b.1 criterios APA 7 y presentación de 39 referencias (mantener comillas originales de título, fechas Pedersén y George); RO-05b.2 siete enlaces ausentes, DOI/enlaces de Hendel y Turner, enlace individual Hendrix, acceso editorial Frese y Noonan, copia complementaria van Wolde; RO-05b.3 corrección de atribuciones Turner/van Wolde en Arco iris, contrastadas con texto de artículos; RO-05b.4 precisiones Abrevadero (dos artículos SAHD de mismos autores/fecha, sufijos a/b, conservar estado de trabajo en desarrollo), Anillo y Sello y cordón (Wilson-Wright 2023 consultado, Noonan corroborado indirectamente), Escalera de Jacob (Cohen 1978 p.34 localizado mediante nota NET de Gn 28:12, sin lectura directa de Cohen), Majano (BDB), reemplazo de atribución no documentada a Keel por evidencia museística de sello perforado; RO-05b.5 refuerzo arqueológico-cultural de Saco, Tumba y las otras siete fichas con solo BDB, con fuentes específicas y delimitación cronológica. Ocho nuevas fuentes candidatas; reutilizar Met y NET, deduplicar al integrar. No se modifican fichas ni catálogo. Reservas: lectura directa de Noonan y Cohen no efectuada, texto íntegro de todas las obras no consultado, comprobación exhaustiva de los 21 registros reutilizados y de la correspondencia de todas las citas se mantiene en RO-05c. No publicar.

## RO-05b — Aprobación e integración preparada

Aprobados expresamente RO-05b.1–5 y ocho incorporaciones bibliográficas. Procedimiento reproducible scripts/prepare_ro05b_objetos.py (43e74fe7bb563818d273e96394b7083ac89dd070) y certificación independiente scripts/check_ro05b_objetos.py (792353cbfa10d82bf0bdb34dd56ac1814cfe555e). Se aplican redacciones aprobadas, normalización de listas de apoyo, enlaces externos, ocho entradas nuevas y retornos; objetivo 297 registros, 108 enlaces de apoyo, 47 fuentes distintas. Se preservan IDs, imágenes y navegación, 117 retornos P6, otros apéndices y referencias bíblicas. La ejecución debe completar controles antes de subir candidato; integración y cierre todavía pendientes de confirmación. RO-05c conservará reservas de lectura directa de Noonan/Cohen y cotejo de correspondencia cita-texto y fuentes reutilizadas. Sin publicación.

## RO-05b — Cierre definitivo

Primera ejecución 47898978863 fallida por diferencia de orden del inventario de Altar, sin pérdida de IDs. Corregido 830bd79c87c9f5dd9f76dde7a6921b4774c51469, manteniendo control de duplicados y coincidencia de identificadores. Segunda ejecución 47899392242, trabajo 146910531781, artefacto 16096430385: éxito. Commit integrado c39cac0b19243aa983a7041890b91869a20c51ca. Cinco lotes aprobados integrados; 297 registros generales, ocho nuevas fuentes, 47 fuentes distintas de Objetos y 108 enlaces de apoyo recíprocos; 36 fichas, 117 retornos P6, 38 imágenes preservadas, 386 destinos internos válidos, cero incidencias, JS y desbordamientos a 320/390/1280 px. No hubo cambios de sufijo fuera de Objetos. Se mantienen reservas documentales de lectura directa de Noonan y Cohen y cotejo restante de correspondencia cita-texto. RO-05b cerrada en cuanto a integración técnica y editorial aprobada, no equivale a certificar toda afirmación académica. Sin publicación.

## RO-05c — Apertura

Revisar el candidato c39cac0b: inventariar todas las citas bibliográficas enlazadas dentro del texto y sus contextos (distinguir bibliografía de apoyo de citas expresas, notas y enlaces de procedencia gráfica), comprobar pertenencia a apoyo, retornos y duplicados, detectar bibliografía sin cita expresa sin presumir que es innecesaria; cotejar las 21 fuentes reutilizadas del inventario RO-05a, incluyendo el Museo Egizio retirado de Saco como control histórico, y NET Bible incorporada como fuente de cita indirecta; priorizar pasajes y atribuciones específicos, contrastar identidad y metadatos de fuentes, registrar disponibilidad y reservas sin convertir error HTTP en inexistencia. Comprobar también las incorporaciones RO-05b y correspondencia de las afirmaciones reformuladas. Propuestas de corrección sustantiva y nuevas fuentes sujetas a aprobación. No modificar fichas, catálogo ni publicación durante inventario inicial. RO-05c abierta.

## RO-05c — Inventario directo, cotejo y propuestas

Workflow 9749f353dfcd6be584042ea13376d4ebf342231d y relanzamiento 17e2d374b561d3caa2573b2bedb4fe004f07a2ed sin ejecución devuelta por consulta de SHA; no se certifica ejecución de Actions. Recuento directo de 36 HTML del candidato c39cac0b: 63 ocurrencias de enlaces bibliográficos fuera de apoyo, 108 apoyos, 54 pares ficha-fuente sin cita expresa y cero citas fuera de apoyo; 14 fichas sin enlace bibliográfico en contenido. Acta ro05c-acta.md, 61a94cfffee3b77c4620b2ae5f4766d31e253824: cotejo individual de identidad, disponibilidad y pertinencia temática de 21 fuentes reutilizadas y contraste de ocho incorporaciones RO-05b; lectura de contextos de citas expresas. No se certifica lectura íntegra de todas las obras ni todas las entradas BDB/BDAG; no se recuperaron páginas directas Noonan/Cohen/Roth/Speiser. Propuestas ro05c-propuestas.md, d0c2591349d20a1426ca341f076237037f12ec47: RO-05c.1 citas lexicográficas y accesos; .2 SAHD firmada (Korpel 2011/2021, dos nuevas entradas candidatas) y precisiones de Anillo/Brazalete/Sello; .3 anclajes museísticos en diez fichas; .4 Estela/Ídolo/Terafín; .5 Velo/Túnica/Escalera; .6 Abrevadero/Cisterna/Cilicio y reservas. Se mantienen apoyos complementarios pertinentes; retirar exclusivamente usos sin respaldo específico aprobados, no borrar registros generales. Todas las propuestas pendientes de aprobación, no se han modificado fichas ni catálogo. RO-05c sigue abierta. Sin publicación.


## RO-05c — Aprobación e integración preparada

Aprobación expresa del 7 de diciembre de 2026: RO-05c.1, RO-05c.2, RO-05c.3, RO-05c.4, RO-05c.5 y RO-05c.6. Se recuperaron las propuestas del registro y se comprobó el identificador de los aretes ilustrados (Met 548527, 26.8.92a,b), los 13 registros museísticos y las entradas SAHD firmadas de Korpel. Se preparó el procedimiento reproducible scripts/prepare_ro05c_objetos.py (aa5840fde4928f7c0fad763478d488d747119041) y certificación independiente scripts/check_ro05c_integrado_objetos.py (de0b14b015d140f4137d241514488f324401d876). Las citas BDB se delimitan a la acepción básica del lema hebreo, sin extender el respaldo a las voces secundarias, hipótesis etimológicas, griego ni arqueología; el cotejo exhaustivo permanece como reserva. Objetivo de integración: 299 registros, 106 apoyos, 48 fuentes distintas, 36 fichas, 38 imágenes, 117 retornos P6, cero citas fuera de apoyo y cero retornos bibliográficos ausentes. No publicar. RO-05c permanece abierta hasta confirmar resultado y revisar correspondencia de todas las citas y reservas.


## RO-05c — Cotejo previo a la ejecución y prevención de incidencias

Se consultaron individualmente las 24 transcripciones BDB de BibleHub mediante https://biblehub.com/bdb/{id}.htm: Anillo 2885, Arco y flechas 7198, Aretes 5141, Cabaña 5521, Cama 4296, Canasta 5536, Carro 4818, Cetro 7626, Cilicio 8242, Cisterna 953, Copa 3563, Escalera de Jacob 5551, Espada 2719, Estela 4676, Ídolo 6459, Manto 155, Mesa 7979, Pozo 875, Sello y cordón 2368, Terafín 8655, Tumba 6913, Túnica 3801, Velo 6809, Yugo 5923. 24/24 corresponden a los lemas y acepciones básicas; no se atribuyen a BDB conclusiones etimológicas modernas. Se abrieron las 13 fichas oficiales Met 544262, 549080, 548527, 551048, 544062, 548483, 546307, 555856, 549989, 322443, 544802, 548736 y 544255; se confirmaron identidad, cronología y uso comparativo de cada pieza. Commons DP310894 coincide con inventario 26.8.92a,b de Met 548527. Met 548483 también contiene nota curatorial de introducción del carro hacia 1600 a.C.; la pieza por sí sola no acredita primera aparición, mantener distinción. Se consultaron directamente las dos entradas SAHD de Korpel: fechas, título y estado de trabajo en desarrollo confirmados; chotam §6.4 A.1 describe perforación longitudinal y cordón o alambre. Se verificaron los anclajes textuales de diez fichas en el candidato RO-05b. Incidencia preventiva Terafín: la inserción de cita BDB altera el cierre del párrafo que buscaba el segundo reemplazo; corregida en 73a815ce0895f6ad8564ad3a731c9b1b4c97bc1b sin relanzar Actions. No se ha certificado aún el resultado técnico ni escrito las fichas del nuevo candidato. Ejecución 47901023702 todavía sin trabajos devueltos; no repetir RO-05b ni publicar. Se mantiene RO-05c abierta.


## RO-05c — Cierre definitivo

Ejecución 47901023702, trabajo 146920100688, artefacto 16098045077: todos los pasos satisfactorios; commit certificado 74cea28f34ff28fe0b2341e6e9662f197ae963ce. Se integraron las seis propuestas aprobadas en 26 fichas y en JSON/HTML bibliográfico. Acta de integración ro05c-integracion.json: 299 registros generales, 48 fuentes distintas utilizadas en Objetos, 106 asociaciones de apoyo, 110 citas enlazadas (antes 63), siete apoyos sin cita expresa (antes 54), cero citas fuera de apoyo y cero retornos ausentes. Control independiente: 36 fichas, 38 imágenes preservadas, 117 retornos P6, 387 destinos internos, 36 fichas con cuatro enlaces superiores; Chromium 320/390/1280 px, sin desbordamientos ni errores JS. Siete apoyos complementarios conservados deliberadamente: Oblath 2001 (Escalera), Day 2005 (Estela, Ídolo, Terafín), Sommer 2009 (Ídolo), Avner 2001 (Majano), Van der Toorn 1995 (Velo).

Durante la espera de Actions se preparó una integración alternativa aislada revision-ro05c-integracion-directa, hasta 071058d941edd4e6de29fcbf58f88a41dea367ea; no se fusiona ni se publica, porque el workflow oficial terminó correctamente. Cotejo comparativo posterior: restaurados los dos enlaces bíblicos internos de la frase rahaṭ y su cursiva en Abrevadero (ddaf1c5b8be6522ee76bd9ef5ca446d502fc3d43), orden alfabético de apoyo de Anillo y Sello y cordón (ff574e2, 839a11c), y rótulo original «Escenas y fichas relacionadas» de BDB (2f01b4e505d1ea94639af02fc22226639bbb2bec). Control estático de retornos reales details.bib-uses: 106 asociaciones únicas, 48 fuentes, cero duplicados; cero pérdidas de retornos ajenos a Objetos. Cambios posteriores a Chromium son menores de enlace/orden/rótulo; no se repitió Chromium para evitar ejecuciones redundantes, se repetirá en RO-07. Se mantienen reservas documentales de lectura directa y cotejo lexicográfico no exhaustivo de ro05c-integracion.json. RO-05c cerrada respecto a las seis decisiones y correspondencia técnica; no equivale a certificar toda afirmación de las obras. Sin publicación.

## RO-05d — Apertura

Base: candidato RO-05c 2f01b4e505d1ea94639af02fc22226639bbb2bec. Inventariar las referencias bíblicas de las 36 fichas y contrastarlas con BES 2026 y con las 34 escenas de Génesis, distinguiendo pasajes externos a Génesis, referencias contextuales y menciones enlazables. Comprobar enlaces de ida y vuelta existentes, cobertura de los 117 retornos P6, anclas de versículo y relación con los enlaces de Génesis 1–24; detectar omisiones, ambigüedades, referencias duplicadas o incorrectas sin añadir enlaces automáticos meramente por coincidencia léxica. Formular propuestas de corrección para las incidencias sustantivas antes de integrarlas. Preservar fichas, bibliografía, imágenes y navegación certificadas. No publicar. RO-05d abierta, inventario completo pendiente.


## RO-05d — Inventario inicial

Leídos los apartados Referencias de las 36 fichas y los 34 HTML de escenas. Inventario por escena y primeras incidencias en ro05d-inventario-inicial.md (601ca38126f248e1aee834ef6bf1c255867209e1). Recuento de pares únicos objeto-versículo con data-entry en cuerpo: 78 en escenas 1–15 y 115 en escenas 16–34; en estas últimas se añaden dos pares exclusivos de notas (Pozo 37:24 y Cilicio 37:34), compatibles con los 117 retornos P6. Nota 146 Gn 24:60 ya enlaza Puerta por href. Candidatos de corrección: Cabaña Gn 33:17/nota 201, Abrevadero Gn 30:38,41, Arco y flechas Gn 21:20 y 49:23, retorno Puerta Gn 24:60; normalizar duplicados y distinguir contexto/terminología original de menciones BES. Incidencia adicional: pie del índice Génesis conserva rótulo antiguo RVR/BES. Pendientes cotejo exhaustivo de notas iniciales y anclas/retornos, revisión semántica y propuestas definitivas. Sin modificaciones de fichas o escenas ni publicación; no se ha disparado un workflow nuevo. RO-05d abierta.


## RO-05d — Cotejo de enlaces completado y propuestas

Cotejadas las 34 escenas (1.533 anclas de versículos, cero duplicadas dentro de escena), sus notas y los apartados Referencias de las 36 fichas. Rectificación del recuento inicial: 79 pares de cuerpo Gn 1–24 más Puerta en nota 146, total 80; Gn 25–50: 115 de cuerpo más Pozo nota 214 y Cilicio nota 218, total 117. Excluido el enlace gráfico a Majano tras Gn 31:55. De 197 pares, 196 tienen retorno por ancla, falta Puerta Gn 24:60. Siete destinos repetidos en Altar, Arca de Noé y Tienda. Propuestas RO-05d.1–6 documentadas en ro05d-propuestas.md (eb69ad9d9ba43440b194ec3bc342813407d75ed5): Cabaña, Abrevadero, Arco y flechas, Puerta, normalización y distinción de contexto, rótulo BES del índice. Objetivo tras aprobación: 202 asociaciones (81 + 121), 121 retornos P6, cero pares sin retorno, preservación del texto y notas, imágenes, catálogo y navegación. Pendiente aprobación, integración y control técnico posterior. No se certifica exhaustivamente el sentido de todos los pasajes contextuales ni las referencias extragenésicas. No se modifica la publicación ni se lanza Actions. RO-05d abierta.


## RO-05d — Aprobación

Aprobadas expresamente RO-05d.1–6 el 7 de diciembre de 2026. Integración directa por lotes, sin workflow redundante; comprobar preservación de texto BES, notas, destinos y reciprocidad antes del cierre. No publicar.


## RO-05d — Cierre definitivo

Integradas RO-05d.1–6. Candidato de contenido bb9d99039018827cc7ec4ca1ce13f33f95996470; acta ro05d-acta-cierre.md (236c4a8a7564a2686a15aaa4f03e92334f0af101). Controles directos de 34 escenas y 36 fichas: 1533 anclas, 81 asociaciones en Gn 1–24, 121 en Gn 25–50, 202/202 con retorno, 121 retornos P6, cero rutas erróneas o destinos repetidos en Referencias. 38 imágenes, 299 registros de catálogo, 106 asociaciones bibliográficas de apoyo, 110 citas enlazadas, cuatro enlaces superiores. Texto BES y notas preservados; pie del índice corregido y 34 escenas sin el rótulo antiguo. No se repitió Chromium; se reserva certificación visual integral para RO-07. Sin publicación. RO-05d cerrada.

## RO-05e — Apertura e inventario preliminar

Inventario ro05e-inventario-inicial.md (c9b34a3a725a08f77f94223daa591fdd3ad730d4): 23 fichas con enlaces en Fichas relacionadas; 78 enlaces, 76 a fichas y 2 a Génesis. 22 asociaciones internas a Objetos (10 pares recíprocos y dos direcciones sin retorno en dicho bloque: Pozo→Abrevadero, Torre de Babel→Puerta). 54 enlaces a otros apéndices: 26 Onomástico, 15 Lugares, 10 Materiales, 3 Seres vivos. Pendiente comprobar contexto, reciprocidad de enlaces externos, enlaces inline, entrantes y artículos; formular propuestas. No presumir que todo vínculo temático requiere retorno. Sin modificación de fichas o escenas por RO-05e, sin publicación. RO-05e abierta.


## RO-05e — Cotejo de relaciones y primer lote

Cotejadas 36 fichas y 38 destinos distintos de otros apéndices. Inventario rectificado: 83 enlaces temáticos/contextuales (78 del apartado, cinco fuera de él), 81 a fichas, dos a Génesis; 26 fichas con enlaces temáticos. Internos Objetos: 25 direcciones, 12 pares recíprocos y una relación dirigida etimológica Torre de Babel→Puerta. Pozo↔Abrevadero ya existe (retorno en Etimología). Externos: 56 asociaciones, 12 retornos localizados y 44 no localizados, no errores automáticos. Índice de 13 artículos Próximamente; sin enlaces de Objetos a artículos. Propuestas RO-05e.1–6 en ro05e-propuestas-iniciales.md (748ba1d8f08f77f0465975c9cbc8694a370014ad): homogeneizar enlaces existentes, conservar relación etimológica dirigida, Espada/Espada encendida y Cama/Bastón, primer lote Materiales, reubicar explicaciones contextuales, aplazar enlaces a artículos. Pendientes aprobación, segundo lote y auditoría global de enlaces entrantes. Sin modificaciones de contenido ni publicación; sin nueva ejecución Actions. RO-05e abierta.


## RO-05e — Aprobación del primer lote

Aprobación expresa del 7 de diciembre de 2026 de RO-05e.1–6. Integrar únicamente las relaciones y reubicaciones autorizadas, reservar los artículos y conservar la certificación de RO-05d. Sin publicación.


## RO-05e — Primer lote integrado y controlado

Integradas RO-05e.1–6, 13 fichas de Objetos y 2 de Materiales; candidato 02c3ea865617732ee74d59c9c0b6f1cf68170852. Acta ro05e-integracion-lote1.md (755b12f201e584a456da0816d4fb43ec02ec118f). Controles estáticos de las 15 fichas: destinos únicos, referencias y bibliografía, imágenes y navegación preservadas; no se modificaron escenas ni catálogo. 88 relaciones temáticas salientes de Objetos: 29 internas (14 pares recíprocos y una dirección etimológica), 59 externas (17 con retorno), 28 fichas con apartado. Dos enlaces bíblicos reubicados; reservas de artículos registradas. Sin publicación ni nuevo Chromium.

## RO-05e — Segundo lote de propuestas

Cotejado el contenido de destinos ya conocidos. Propuestas RO-05e.7–11 registradas en ro05e-propuestas-lote2.md (8b588fcaa2c47594623e7dc48fce2ef7f940715a): Aretes↔Oro y aclaración Asfalto→Arca de Noé; Noé→Arca de Noé y Arco iris, Jabal→Tienda; Mamre→Altar y Tienda, Bet-el→Altar, Bet-el↔Escalera de Jacob, Babel→Torre de Babel; Querubín y Árbol de la Vida→Espada encendida; Escalera de Jacob↔Puerta. 15 direcciones nuevas propuestas, un rótulo aclaratorio. Pendiente aprobación, integración y auditoría global de entradas desde todos los apéndices. No se fuerzan relaciones contextuales ni se amplían las fichas antiguas sin aprobación. RO-05e abierta. Sin publicación.


## RO-05e — Aprobación del segundo lote

Aprobación expresa del 7 de diciembre de 2026 de RO-05e.7–11. Integrar 15 direcciones y aclaración de Asfalto; conservar las reservas documentales, referencias bíblicas y navegación. Sin publicación.


## RO-05e — Segundo lote integrado y controlado

Integradas RO-05e.7–11, quince nuevas direcciones y aclaración Asfalto→Arca de Noé; 12 fichas modificadas, candidato 37cd04f5bbac0178a065bb422968a3eb1d56b505. Acta ro05e-integracion-lote2.md (b440db4cc6469b4b36b8c222f0f37a50b11b7694). Comprobación reversible de inserciones y lectura posterior de 12 fichas. Se alcanzó el límite de llamadas en la primera ejecución de escritura después de ocho commits; completadas únicamente las cuatro pendientes, sin duplicados. Recuento directo de las 36 fichas: 29 con Fichas relacionadas, 92 salidas (31 internas, 61 externas), 15 pares internos recíprocos y una dirección etimológica, 28 retornos externos. Cero destinos repetidos. Escenas, bibliografía y recursos gráficos intactos. Sin nuevo Chromium ni Actions.

## RO-05e — Auditoría de entradas y tercer lote

Examinadas 573 rutas de las siete categorías externas de fichas, 12 redirecciones separadas, 561 páginas sin redirección detectada. 34 asociaciones entrantes desde fichas, 28 recíprocas, seis sin dirección inversa; 33 salidas sin retorno. Leídas las 13 páginas de artículos: Próximamente; Vida nómada ya enlaza Tienda y Pozo, sin retorno deliberado. Inventario y propuestas RO-05e.12–16 en ro05e-auditoria-entrantes.md (bcfce2e5a5714b1c9f80c0398d8c6f0257636ac2). Propuestos tres retornos de Materiales y seis pares recíprocos nuevos: Arca/Cuervo, Paloma, Codo; Abrevadero/Camello; Aretes y Brazalete/Siclo. Confirmar reservas de relaciones dirigidas. Objetivo 101 salidas de Objetos, 70 externas con 37 retornos, 40 entradas de otras categorías. Pendientes aprobación, integración y cierre RO-05e; no se ha modificado la publicación.


## RO-05e — Comprobación de estado y precotejo del tercer lote

Se recuperan acta de lote 2 y auditoría de entradas ya registradas; comparación con candidato 37cd04f5bbac0178a065bb422968a3eb1d56b505 confirma que desde él solo se modificaron los tres documentos editoriales. Relectura actual de 15 fichas: Cuervo, Paloma, Codo, Camello, Siclo, Arca de Noé, Abrevadero, Aretes, Brazalete, Anillo, Túnica, Lino, Madera, Sangre y Asfalto. Confirmado el respaldo contextual de las quince nuevas direcciones propuestas en RO-05e.12–15 y la ausencia actual de esos destinos en Fichas relacionadas, así como la distinción de Asfalto y Brea, y el carácter contextual de Anillo/Lino. Se mantienen los criterios y reservas de RO-05e.16; no se da por aprobada ninguna propuesta de este lote por la orden de revisar estado. No se repiten escrituras del lote 2. RO-05e abierta a la espera de aprobación de RO-05e.12–16; sin publicación.


## RO-05e — Aprobación del tercer lote

Aprobación expresa del 7 de diciembre de 2026 de RO-05e.12–16. Integrar 15 direcciones y conservar las relaciones dirigidas y reservas aprobadas. Realizar controles finales y, si son satisfactorios, cerrar RO-05e y abrir RO-05f. Sin publicación.


## RO-05e — Cierre definitivo

Integradas RO-05e.12–16 (15 nuevas direcciones, 11 fichas), candidato 020ad87c5a98b9385ff9dcae21d1a5c3eafe0feb. Acta ro05e-acta-cierre.md (5a8b5fc0abf6489d560e3231fe4b6c4e29dd715a). Relectura de 36 fichas y 27 receptoras: 101 salidas (31 internas, 70 externas), 40 entradas, 15 pares internos y 37 externos recíprocos, cero destinos temáticos repetidos, 29 fichas con apartado. Reservas de 33 salidas y tres entradas dirigidas y dos entradas de Vida nómada aceptadas. Preservados 121 P6, 202 asociaciones bíblicas por ausencia de cambios en escenas y referencias, 38 imágenes, 106 apoyos, 110 citas, 299 registros, NAV-01. Controles estáticos satisfactorios; RO-05e cerrada. Sin publicación.

## RO-05f — Apertura y control inicial

Control inicial ro05f-control-inicial.md (d1c1adfe1eea01a0afd2a11a670b1fb1e2e7d132). Cotejadas 106 asociaciones únicas de apoyo/retorno en 36 fichas: cero faltantes o ajenas. Detectados 90 href repetidos en bibliografía (BDB 89, Ryken 1; 27 de Objetos), debidos a bloques secundarios totalmente redundantes; corregidos en 19d8d84fa3eb676d895dbb7f2a325fa6b35943f6 con preservación del conjunto de destinos en cada fuente. Relectura posterior: 106 retornos efectivos, 48 fuentes, 299 IDs HTML/JSON, cero duplicados de retorno en las 299 fuentes. Decisión estrictamente técnica, sin modificación académica ni catálogo. Pendiente control integral reproducible de escenas, anclas, rutas y preservación de revisiones, coordinación con RO-06/07 para Chromium. RO-05f abierta; sin publicación.


## RO-05f — Cierre definitivo de RO-05

Acta ro05f-acta-cierre.md (ff22a46a610e4c36749807674174a6a6c1d3b821). Control directo de 34 escenas y 36 fichas: 1533 anclas exactas en secuencia, 202 asociaciones recíprocas, 121 P6, rutas y anclas verificadas sin incidencias detectadas; 38 imágenes, 299 registros, 48 fuentes, 106 apoyos/retornos, 110 citas, cero retornos bibliográficos duplicados o ajenos, 101 salidas temáticas y 40 entradas. Verificada preservación de texto BES/notas (cinco anclajes autorizados), 15 fichas externas (solo relaciones aprobadas), RT/RM y sus registros. Se corrigió la lista de control de Aretes Gn 35:4, no la web. Script de repetición check_ro05f_objetos.py e3049b4b208e56c8fa243ca69092619d7405b9ad archivado; no ejecutado como script en esta actuación, controles efectuados directamente. No nuevo Chromium ni Actions. RO-05 cerrada.

## RO-06 — Apertura y prediagnóstico

Propuestas ro06-propuestas.md (3b48fd1fbfa988a08f840bce69077802ef22afa3). 597 modales, 598 registros fuente y maestro, 36 Objetos en cada conjunto; 36 modales con Markdown, 327–1303 palabras; 35 títulos con paréntesis y Majano sin gal. Introducciones HTML de 16–86 palabras, 35 de un párrafo y Puerta de dos, 29 no coinciden literalmente en cotejo básico del texto inicial modal. Dos menciones exactas faltantes (Cabaña Gn 33:17, Arco y flechas Gn 49:23); tres ya presentes. Relaciones aprobadas externas pendientes de sincronización de metadatos. RO-06a contenido y datos; RO-06b presentación; RO-06c menciones y relaciones aprobadas; RO-06d controles estáticos y Chromium 320/390/1280. Pendiente aprobación RO-06a–c. Sin modificación de fichas, datos, JS ni publicación por RO-06.

## RO-06 — Aprobación editorial

Aprobación expresa del 8 de diciembre de 2026 de RO-06a, RO-06b y RO-06c. Integrar exclusivamente el modelo aprobado: 36 introducciones y transliteraciones, cuerpo académico separado, dos menciones exactas, relaciones de Objetos y retornos externos autorizados, tratamiento modal compartido. RO-06d: controles estáticos y Chromium 320/390/1280, distinguir disparadores reales y fixtures, generar capturas. No modificar fichas completas, escenas ni bibliografía, no publicar. Cierre sujeto a resultados comprobados.

## RO-06a–c — Integración efectiva y controles estáticos

Candidato bd07e9ca4da9c334f6a09fe0f45f3875788c4d07, ejecución Actions 47949550139: pasos de integración, paridad de datos, RO-05f y sintaxis JS completados satisfactoriamente. Modelo ro06-modelo-integrado.json: 36 Objetos, 597 modales, 598 registros fuente y maestro; dos menciones exactas incorporadas en los tres conjuntos, 101 relaciones salientes, 106 apoyos, 34 disparadores directos identificados. Sin cambios en HTML de fichas, escenas o bibliografía. Incidencias técnicas: se preservó el CSS público específico PA-09 añadiendo solo regla modal en ambas copias; el comprobador RO-05f usa el href real de la nota en vez de deducirlo de la llamada repetida (nota 212). Ambos controles corregidos y superados. RO-06d continúa abierta mientras se comprueba Chromium a 320/390/1280 y sus capturas. No se publica.

## RO-06d — Cierre definitivo

Ejecución [47949550139](https://github.com/alextorurdi/biblilu/actions/runs/47949550139), trabajo 147083738555, éxito en todos los pasos. Candidato de contenido bd07e9ca4da9c334f6a09fe0f45f3875788c4d07. Controles Chromium a 320/390/1280: 36/36 ventanas por resolución desde disparadores reales (incluidos Cabaña y Cilicio, finalmente localizados mediante búsqueda alternativa), 108 accesos a ficha, cierre mediante botón y Escape, restitución de foco, 15 pruebas de regresión de cinco categorías, cero errores JS y desbordamientos. Artefacto 16118871907, 108 capturas y tres JSON; capturas no inspeccionadas individualmente. Recertificación RO-05f: 36 fichas, 34 escenas, 1533 anclas, 202 pares bíblicos, 121 P6, 38 imágenes, 299 registros de catálogo, 48 fuentes utilizadas, 106 apoyos, 110 citas, cero retornos bibliográficos duplicados, 101 salidas y 40 entradas, 37 recíprocas externas, 402 destinos internos, 573 rutas externas y 12 redirecciones. Se mantienen las correcciones técnicas CSS PA-09 y comprobación de notas por href; ninguna modificación de fichas o escenas por RO-06. Comparación del candidato con bc75d3a66aef41d5c7e02464cd8c75e9d09f5d10: solo registro editorial modificado. RO-06 cerrada definitivamente; no se publica.

## RO-07 — Apertura e inventario preliminar

Base pública main f0b92cb11df4f7c1f194930348e2e06c5465b557, candidato de contenido bd07e9ca4da9c334f6a09fe0f45f3875788c4d07. Comparación previa al cierre: rama de revisión descendiente de main sin divergencia (357 commits por delante, cero por detrás), 61 archivos docs modificados, nueve añadidos, ninguno eliminado en el listado comparativo; 37 páginas del apéndice Objetos (índice y 36 fichas), 15 fichas externas, cuatro escenas e índice Génesis, bibliografía y tres recursos compartidos. Cinco archivos de fuente/estilos modificados. RO-07a: reconstrucción independiente desde base pública RM inmutable con diff binario de docs, verificación de blobs y metadatos, conservar data/objetos_revision.json como capa histórica; RO-07b: integrar ruta del constructor ordinario y verificar NAV-01, enlaces globales, escenas, preservación de RT/RM y datos; RO-07c: certificación integral y consolidación antes de solicitar autorización de publicación. RO-07d/e: integración en main y verificación pública únicamente tras autorización expresa. La comparación inicial no sustituye al inventario completo del árbol ni a la reconstrucción. Sin publicación.

## RO-07a/b — Reconstrucción y controles preparados

Manifiesto ro07-candidato.json (8dc1f29ef07a35817877196cced991f8dd9a53d7) fija base pública f0b92cb11df4f7c1f194930348e2e06c5465b557, candidato bd07e9ca4da9c334f6a09fe0f45f3875788c4d07, lista exacta de 61 archivos modificados, nueve añadidos y ocho metadatos. Constructor stage_genesis_ro.py (535782ac), capa build.py (d8a6726), verificador global check_ro07.py (dd3723c), control de cinco nuevos enlaces y regresión Materiales check_ro07_preservation.py (c4ee238) y control visual ampliado a las 38 imágenes check_ro07_visual.py (b0683b7). Workflow b7a9de8724f984505b3a25e8903f0da41277c609 ejecuta reconstrucción independiente desde RM, comparación de todos los blobs, NAV-01, auditoría de destinos, preservación de escenas, recertificación RO-05f/06d y Chromium en tres tamaños. Permisos de lectura, sin publicación. Pendiente resultado efectivo; RO-07a–c aún no certificadas.

## RO-07a–c — Certificación definitiva previa a publicación

Fecha 2026-12-08. Ejecución [47951541267](https://github.com/alextorurdi/biblilu/actions/runs/47951541267), trabajo 147090618853, éxito en todos los pasos. Candidato de contenido inmutable bd07e9ca4da9c334f6a09fe0f45f3875788c4d07; constructor y controles certificados en b7a9de8724f984505b3a25e8903f0da41277c609. Reconstrucción independiente build.py --check y ordinaria build.py reproducen exactamente 953 archivos (944 de partida, 61 modificados, 9 nuevos, cero eliminados); ocho metadatos cotejados y fuentes históricas preservadas. SHA256 parche 145e762f61156af2d68e1ccb0accbccb1d9ddb7ae46c6ec81f991ca18b6435e6. NAV-01: 681 páginas, cero cambios y cero errores; auditoría global 23385 destinos, cero incidencias. 34 escenas, 1533 versículos, cinco anclajes nuevos autorizados, texto BES y notas idénticos al retirar únicamente dichos enlaces; índice de Génesis cambia solo etiqueta del pie. Regresión RM: 156 enlaces en escenas, 55 retornos P6; modales de otras categorías intactos. Recertificación RO-05f y RO-06: 36 fichas/modales, 202 pares bíblicos, 121 P6, 38 imágenes, 299 registros de bibliografía, 48 fuentes utilizadas, 106 apoyos y 110 citas, 101 salidas y 40 entradas, 597 registros modales, 598 fuente y maestro. Chromium 320/390/1280: 108 pruebas de ventanas desde disparadores reales, 114 cargas de imágenes, cierre por botón y Escape, foco, acceso a ficha completa, 15 pruebas de regresión; cero errores JS o desbordamientos. Artefacto [16120160456](https://github.com/alextorurdi/biblilu/actions/runs/47951541267/artifacts/16120160456), 108 capturas generadas, no inspeccionadas individualmente. No se detectaron incidencias nuevas. Manifiesto certificado 6f2b33de8e60867f75045910dc79277647919a1d; actualizaciones documentales posteriores a la ejecución no alteran constructor ni contenido. Main sigue en f0b92cb11df4f7c1f194930348e2e06c5465b557, sin divergencia. RO-07a, b y c cerradas; candidato consolidado y certificado. RO-07d/e pendientes de autorización expresa de publicación, integración y verificación pública. No se publica.

## RO-07d — Autorización de publicación (08/12/2026)

Publicación definitiva expresamente autorizada por el editor. Candidato de contenido bd07e9ca4da9c334f6a09fe0f45f3875788c4d07; candidato certificado dff44141a07b5e2297996c863e84e809e58b9898. Main comprobado en f0b92cb11df4f7c1f194930348e2e06c5465b557, sin divergencia. Manifiesto de autorización 41b776f4f9dc74c70dd87c19c29232a4f06a6d50. Adaptación exclusivamente del verificador público histórico T9 (d04bd877dcb843e89e96e1d70c7093a1701f64fc) para comprobar 952 recursos públicos por SHA256, excluir .nojekyll, y verificar las 36 fichas y modales desde disparadores reales, 38 imágenes, navegación superior, cierre y foco a 390/1280 px, conservando pruebas de regresión BES, RT y RM. Integración fast-forward condicionada a cotejo sin cambios de contenido/constructor. Cierre definitivo condicionado al resultado efectivo del despliegue público.

## RO-07e — Verificación pública y cierre definitivo (08/12/2026)

Despliegue público del commit b5cf16073f6e412d29695fe8c6830f23e498d2b9 certificado en [ejecución 47952593251](https://github.com/alextorurdi/biblilu/actions/runs/47952593251), trabajo 147094267206, éxito en todos los pasos. Verificación HTTP de los 952 recursos públicos (excluido .nojekyll): 952/952 coincidencias SHA256, 681 HTML y 192 imágenes, cero errores. Chromium a 390 y 1280 px: 36 fichas y 36 modales desde disparadores reales por resolución, 38 imágenes de Objetos cargadas, cuatro enlaces superiores por ficha, navegación a ficha completa, cierre por botón y Escape, restitución de foco, cero errores JS/HTTP ni desbordamientos en las pruebas de Objetos. Regresión de Génesis: 34 escenas, 1533 versículos, 260 notas y 261 llamadas, 100 enlaces de navegación por resolución; regresión RM: 27 fichas e imágenes y tres nuevos enlaces/modales por resolución. Reconstrucción independiente exacta de 953 archivos y ocho metadatos, mismo SHA256 de parche certificado en RO-07c. Evidencia [artefacto 16120205671](https://github.com/alextorurdi/biblilu/actions/runs/47952593251/artifacts/16120205671). Se mantiene la reserva de RO-06/07: las capturas de prepublicación se generaron sin inspección manual individual. Manifiesto de cierre 8bfd3ca82aba4de8032161cbe18b3b79d1e62e7c. Sin nuevas incidencias detectadas ni cambios de contenido/constructor. **RO-07 y la revisión de Objetos (RO) cerradas definitivamente, publicadas y verificadas.**
