# HOM-MENCIONES — Registro editorial

## HOM-00 — Apertura e inventario (2026-12-09)

Base pública RIM cerrada 3e6be65; rama revision-hom-menciones. Acuerdo opción C RIM-05d.4 recuperado literalmente. Inventario individual de 156 registros (143 principales, 13 remisiones, 155 modales), paridad de listas fuente/maestro/modal; 774 valores históricos (671 exactos Gn, 16 complejos Gn, 87 extragenésicos), 850 retornos de catálogo. Lectura directa de 34 escenas, 1533 versículos y 262 notas: 720 enlaces de texto, 35 enlaces de nota asociados, 700 pares entrantes; 44 sin mención exacta y 15 menciones exactas sin entrante. Sin IDs desconocidos ni notas con enlaces sin anclaje. Cotejo semántico y original, HTML individual y decisiones pendientes. HOM-00.1–7 propuestas para aprobación, no cambios de contenido ni publicación.

## HOM-00 — Cierre definitivo (2026-12-09)

Aprobación expresa HOM-00.1–7 íntegra; plan y criterios cerrados, sin propuestas pendientes. Se abre HOM-01 para matriz unificada y cotejo individual de 156 registros. Criterios E/R/C/A/X/D y conservación íntegra del contenido aprobado. Sin publicación.

## HOM-01a/b — Matriz base y cotejo documental (2026-12-09)

Matriz hom01-matriz-base.json: unión de 156 registros y 861 parejas ficha–versículo (RT 234, RM 151, RO 218, RSV 258), más 16 referencias históricas complejas y 87 extragenésicas separadas. Sin clasificación E/R/C/D automática ni cambios operativos. HOM01b: script check_hom01.py y workflow hom01-control.yml de solo lectura, ejecución 48352297905 sobre 41989cb. Coteja 156 HTML por blob, 34 escenas, BES, notas, retornos y fuente OSHB/WLC fijada al commit 6a5db284c715c18b239422e57bb89684e6a19f00 y blob dcc8be362134981d3054e9b64d3a465d08492a33 (Original work of the Open Scriptures Hebrew Bible available at https://github.com/openscriptures/morphhb; CC BY 4.0 para lemas/morfología). Coincidencias candidatas no equivalen a menciones; validación semántica y concordancias individuales pendientes.

## HOM-01a/b — Control documental completado (2026-12-09)

Primera ejecución 48352297905 detecta divergencia de numeración MT/BES Gn 31:55–32:32; corregida conservando ambas referencias y comprobando las 33 anotaciones del OSHB en 0e6a752. Ejecución 48352567645, job 148476845062, artefacto 16307158277: success. Cotejo de 156 HTML por blob, 1533 versículos BES y OSHB alineados, 262 notas, 263 llamadas, 1096 ocurrencias de retornos HTML sin destino inválido; 13 fichas con diferencias de conjuntos retorno. Matriz base 861 pares ampliada a 7202 candidatos mediante referencias, búsqueda BES y semillas hebreas automáticas (140 fichas con semillas, 16 sin ellas). No son menciones certificadas; candidatos amplios, homónimos y palabras comunes necesitan depuración. Se registran cuatro ejemplos preliminares y antecedentes en hom01ab-control.json. HOM-01c abierta; falta validación semántica individual y cobertura de concordancias, luego HOM-01d. Sin cambios operativos ni publicación.

## HOM-01c.1–3 — Cotejo lexicográfico y depuración (2026-12-09)

Selección individual de 156 registros frente a HebrewStrong.xml, commit 21c9add13bc727d3a951361778e97e3ff7afd1ce, blob 6ea1abdaf8c095a634097014dea43428ea5f358f, y OSHB fijado en HOM01b. 234 asignaciones núcleo, 42 condicionadas, 8 construcciones; 16 fichas previamente sin semillas resueltas lexicográficamente. Separación de gentilicio/persona/topónimo, 13 nombres de antepasados tribales, usos compartidos de H7198, H8242, H6086, H7626, H4731, H5141, H4397, H5175, H8163, H953, H8247, entre otros. Tres registros sin concordancia curada pertinente: Sidonios, Elamitas y Mesa (conservar contexto). Ejecución 48357049652, job 148493044835, artefacto 16310712213: success. 830 pares curados, 545 pares con homónimos filtrados; cotejo independiente de cada ID sin discrepancias (hom01c3-concordancia.json). De 7202 anteriores se conservan 1075 prioritarios, 6127 quedan documentados fuera de cola, y 37 nuevos: 1112 activos, preservando los 861 de base. 187 pares con justificación manual individual, 925 restantes requieren confirmación semántica individual; las clasificaciones automáticas no son aprobaciones. HOM01c.1–3 completadas; HOM01c.4 abierta, incluidas referencias abreviadas y reservas. Sin modificación de catálogos ni publicación.


## HOM-01c.4 — Consolidación semántica de parejas activas (2026-12-09)

Cotejo por lotes de 925 parejas: RT 238, RM 180 (178 en lote y 2 en complemento), RO 237, RSV 270. Con las 187 anteriores: 1112 parejas únicas de 156 registros, 861 de base preservadas, 0 desajustes de cobertura, 0 parejas sin BES, 0 sin justificación individual. Clasificación propuesta E 643, R 8, C 229, D 232; no son aprobaciones. Las 209 D iniciales de esta fase se contrastaron con las notas ancladas en las 34 escenas (42 parejas con nota, 38 notas distintas); R recuperadas: Tumba Gn 23:4 n.135, Terafín Gn 31:19 n.190, Tamarisco Gn 21:33 n.131, Lentejas Gn 25:34 n.157. 16 X históricas expandidas a 113 unidades (E 43, C 64, D 6), sin duplicar la matriz activa. 87 A históricas preservadas. Normalización documental de las 156 fichas: 398 referencias Gn exactas, 153 rangos Gn, 1932 referencias externas normalizadas, 0 errores sintácticos. Ocho referencias exactas adicionales cotejadas: C 6, D 2; no promovidas. Seis nuevas propuestas E fuera de la matriz para hijos de Het en Gn 23:3,5,7,16,18,20; requieren aprobación. 1343 parejas documentales de rangos fuera de matriz y 6127 pares no prioritarios se preservan para revisión de indicios, sin certificar exhaustividad. Matriz consolidada commit 9421bbb; control fad111a. Comparación de rama contra base pública: sin cambios en docs/ ni data/. HOM-01c.4 cobertura activa completa, propuestas pendientes; HOM-01d control independiente y omisiones restantes antes del cierre definitivo. Sin publicación.


## HOM-01d — Controles independientes y dictamen de cierre propuesto (2026-12-09)

Matriz 9421bbb cotejada directamente contra BES y OSHB fijado: 156 registros, 1112 pares activos (E 643/R 8/C 229/D 232), 861 base, 1533 versículos, 20629 palabras originales, 33 desplazamientos MT verificados; 0 discrepancias y 0 duplicados. Ejecución inicial 48365086355 falla por comprobador que no consideraba sintagmas (ben-bāqār); corregido en 09a6748. Segunda ejecución 48365365046, job 148522775414, artefacto 16313263115 (sha256:a5076de476c6e98feec00b821cecd02fa315cd48eaeefc46a993945c5e330165): success; 1633 comprobaciones de palabras/sintagmas, 262 notas, 263 anclajes, 8 R ancladas. Se reconstruyeron las 6127 parejas no prioritarias y se cruzaron indicios: 323 intersectan los 421 indicios BES/MT, 601 intersectan rangos normalizados; ninguna coincidencia de lema seleccionado queda sin registrar, ninguna coincidencia literal previa queda sin revisar. No equivale a lectura semántica individual de toda evidencia residual. 421 indicios únicos BES/MT (E6/C400/D15); 229 pares de notas (231 señales, 15 con lema, C217/D12); 8 referencias exactas adicionales. Unión deduplicada 640 (E6/C605/D29) fuera de la matriz activa. Filtro H2845 requiere normalizar 'hijos de het'; 6 E propuestas no incorporadas. Nota 55 Nefilim y 147 Puerta ancladas verificadas, faltaba campo explícito en matriz: overlay documental. 13 remisiones, 79 pares, 77 grupos coincidentes, 48 dobles E/R (37 propuestas de mismo referente y 11 taxonómicos), 26 grupos de clases distintas; no fusionar por ruta. Tres falsas coincidencias entre árboles Gn2:9 resueltas mediante IDs de sintagmas, Ídolo/Terafín Gn31:19 comparte H8655. Informe hom01d-control.json (7badadb), indicios y políticas en archivos hom01d-*; sin cambios en docs/data/assets. Dictamen apto para cierre documental de HOM-01 previa conformidad con reservas y cola de propuestas; no cierre definitivo aún, ni autorización de nuevas menciones ni publicación. HOM-02–05 resolverán propuestas por apéndice.


## HOM-01 — Cierre definitivo documental y apertura HOM-02 (2026-12-09)

Aprobación expresa de HOM-01d.1, HOM-01d.2a, HOM-01d.2b, HOM-01d.3a, HOM-01d.3b, HOM-01d.4, HOM-01d.5. Controles finales de matriz e indicios, ejecución 48365365046 y ausencia de modificaciones operativas satisfactorios. Se preserva matriz histórica; metadatos de notas 55/147 aprobados en capa complementaria. Sin bloqueantes documentales; se trasladan 232 D activas, 29 D adicionales, seis altas posibles y decisiones particulares de remisiones a HOM-02–05. HOM-02a abierta con inventario inicial de Tribus: 294 pares activos y 412 indicios adicionales. Cómputo y publicación no autorizados.


## HOM-02a — Cotejo y propuestas (2026-12-09)

Cruce de 47 registros y 706 parejas con BES y OSHB fijado, catálogo histórico y evidencia HOM-01d. Propuestas {"E":152,"C":554}, 134 computables deduplicadas propuestas; 7 históricas C. H2753 en Gn 36:30 gentilicio morfológico, excepción contextual; Gn 36:22 Hori personal. Siete propuestas pendientes. No se modifican contenidos ni publicación. Cotejo semántico dirigido a casos pendientes y ratificación documental de E/C anteriores, no lectura filológica exhaustiva nueva.


## HOM-02a — Cierre definitivo y apertura HOM-02b (2026-12-10)

Aprobación expresa HOM-02a.1, HOM-02a.2, HOM-02a.3, HOM-02a.4, HOM-02a.5, HOM-02a.6, HOM-02a.7. Matriz editorial aprobada de 47 registros y 706 parejas: 152 E, 554 C, 0 D/R; 18 duplicidades de identidad excluidas del cómputo, 134 menciones globales, 99 históricas conservadas y 35 altas netas de duplicidades, 7 históricas C. Controles satisfactorios; sin propuestas pendientes. HOM-02b abierta con inventario de altas/bajas por registro; cotejo operativo y reglas pendientes, integración de producción reservada a HOM-06. Sin publicación.


## HOM-02b.1 — Cotejo de catálogos y modales (2026-12-10)

47 registros fuente y maestro, 46 modales; Amorreo exclusión deliberada. Paridad histórica de 106 menciones; 35 altas, 7 bajas, 134 computables sin duplicados. 9 registros con cambios de listas. Cinco propuestas pendientes: sincronización, remisiones, Hebreos diferenciado, identidad semántica separada de navegación y preservación de contenidos. Campos técnicos preliminares. Sin cambios operativos ni publicación.


## HOM-02b.1 — Cierre y apertura HOM-02b.2 (2026-12-10)

Aprobadas las cinco propuestas y aclaración Amorreo: redirección técnica heredada, sin entrada autónoma de índice ni modal, nuevos enlaces a Amorreos. Controles de 47 registros, 134 menciones únicas, 35 altas y 7 bajas satisfactorios. Cierre documental definitivo. HOM-02b.2 abierta con inventario preliminar de referencias y retornos; 15 altas candidatas, 113 retornos no computables existentes. Pendiente cotejo directo de HTML y propuestas finales. Sin cambios operativos.


## HOM-02b.2 — Cotejo de referencias y retornos (2026-12-10)

Cinco lotes verificados directamente: 47 fichas, 27 escenas, 232 retornos actuales presentes y 15 nuevos con destino válido. 247 retornos propuestos: 134 computables y 113 académicos/contextuales. 1005 referencias normalizadas, sin divergencias entre texto de referencias HTML y catálogo. Cinco propuestas pendientes. Sin cambios operativos.


## HOM-02b.2 — Cierre definitivo documental (2026-12-10)

Aprobadas HOM-02b.2a–e; 47 registros, 232 retornos ratificados y 15 altas, 247 destinos válidos (134 E y 113 contextuales), sin duplicados ni computables sin retorno. Cierre 7e80f52. Integración operativa reservada a HOM-06.

## HOM-02b.3 — Cotejo de enlaces entrantes (2026-12-10)

Relectura independiente de las 34 escenas y 1533 versículos en tres lotes: 123 ocurrencias tribales, 119 pares, paridad íntegra con HOM-00; 112 pares computables enlazados, 22 computables sin enlace propio y siete entradas no computables. Seis reasignaciones Hebreos/Israelitas propuestas, un enlace contextual Israelitas Gn 49:24 a resolver, 16 solapamientos con Lugares/Onomástico para acceso secundario sin perder enlaces existentes. Cinco propuestas pendientes. No se modifica BES, notas ni producción; viabilidad técnica en b.4 y HOM-06.


## HOM-02b.3 — Prioridad Onomástico y Lugares (2026-12-10)

Política expresa del usuario: un único enlace primario en expresiones que identifican persona/lugar con gentilicio; relaciones ordinarias entre fichas, sin navegación secundaria especial ni cambios BES. 16 solapamientos previos y 18 pares adicionales (19 ocurrencias). Se conservan 134 menciones/247 retornos. Propuesta de 100 pares directos y 34 indirectos, o 98/36 si se homogeneizan Gn 25:10 y 49:32. Comprobadas 17 relaciones distintas en HTML: dos existentes, 15 sin hipervínculo. Propuestas reformuladas en hom02b3-politica-prioridad.json, pendientes de conformidad para aplicación; sustituye propuestas originales de b.3. Sin cambios operativos ni publicación.


## HOM-02b.3 — Consolidación y avance a b.4 (2026-12-10)

Política aprobada y continuación expresa; aplicación documental sin aprobación individual literal ni publicación. Simulación de 27 intervenciones: 19 retirar marcado redundante, dos reasignar solo Het (Gn 25:10 y 49:32; interpretación de homogeneidad), cinco reasignar Hebreos, una reasignar Jacob. 98 pares directos/36 indirectos, 101 ocurrencias tribales previstas; cobertura exacta de las 134 menciones/247 retornos, sin solapamientos ni pérdidas. 17 relaciones válidas; 2 existentes en HTML y 2 en modal, 3 en al menos una interfaz y 14 ausentes en ambas; 15 faltantes en cada interfaz. Se conserva navegación ordinaria. Consolidación en hom02b3-consolidacion.json.

## HOM-02b.4 — Cotejo técnico y propuestas (2026-12-10)

Lectura directa de los dispatchers build.py/build_registry.mjs, stage RIM, scripts históricos RT/P9/T8 y app.js. RIM es prioridad activa; HOM deberá precederlo únicamente con manifiesto aprobado y reproducible. Relación modal ya existe en relatedTribes (Ur de los caldeos y Jacob); aprovechar mecanismo sin alterar estructura de escenas. Cinco propuestas técnicas pendientes, registradas en hom02b4-cotejo.json. No se ejecutan generadores ni navegador, no se modifica producción. HOM-06 integra, HOM-07 autoriza publicación.


## HOM-02b.3 — EX01, excepción expresa hijos de Het (2026-12-10)

Usuario aprueba explícitamente la excepción: el sintagma completo hijos de Het se refiere al pueblo y enlaza a Heteos; no extrapolar a hijos de Israel ni otras fórmulas. Cotejo de los 1533 versículos BES: nueve casos (Gn 23:3,5,7,10,16,18,20;25:10;49:32), siete reasignaciones y dos enlaces existentes conservados. Gn 23:10 mantiene Efrón en Onomástico, elimina el marcado redundante de hitita y enlaza el sintagma tribal, una única mención. Revocada la propuesta de dirigir hijos de Het a Onomástico. Nuevo modelo: 107 pares directos, 27 indirectos, 110 ocurrencias previstas, 32 intervenciones (19 retiradas de marcado, siete reasignaciones de sintagma, cinco Hebreos y una Jacob); 134 menciones, 247 retornos y 17 relaciones ordinarias preservados. Sin pérdidas, solapamientos ni destinos inválidos en simulación. EX01 registrada en hom02b3-excepcion-hijos-de-het.json; actualizadas política, consolidación y propuestas HOM-02b.4. Sin cambios operativos ni publicación.


## HOM-02b.3 — VIS01, hiperenlace del sintagma identificativo completo (2026-12-10)

Regla de presentación aprobada expresamente: nombre y gentilicio forman un único enlace al destino prioritario; no cambia el modelo de menciones. Cotejadas 19 expresiones en 16 versículos y 11 escenas con simulación estática de cada sustitución: texto íntegro preservado, destinos primarios intactos, sin enlaces anidados. Se incluyen aposiciones identificativas y construcciones con llamado, acotadas al sintagma mínimo completo (sin oración explicativa posterior). Ur de los caldeos ya enlaza íntegramente en Gn 11:28,31;15:7. Gn 23:10: Efrón el hitita → Onomástico; hijos de Het → Heteos (EX01). Se mantienen 134 menciones, 107 pares directos/27 indirectos, 247 retornos, 17 relaciones y 32 intervenciones; 19 son ahora fusiones de enlaces, no retirada simple. Actualizadas consolidación, política, EX01 y propuestas HOM-02b.4. Evidencia exacta y offsets en hom02b3-presentacion-sintagmas.json. Sin cambios operativos ni publicación; integración y pruebas en HOM-06.


## HOM-02 — Cierre definitivo documental (2026-12-10)

Aprobación expresa de HOM-02b.4a–e. Controles finales: 47 registros, 46 modales, 134 menciones, 247 retornos únicos, 107 pares directos, 27 indirectos, 110 ocurrencias tribales previstas, 32 intervenciones (19 VIS01, siete EX01, cinco Hebreos y una Jacob), 17 relaciones. Sin pérdidas, solapamientos ni duplicidades. Cierre en hom02-cierre.json; integración y pruebas reservadas a HOM-06.

## HOM-03a — Apertura e inventario de Materiales (2026-12-10)

27 fichas, 27 modales; {"registros":27,"activas":204,"clases_activas":{"E":129,"C":27,"D":48},"indicios_adicionales":22,"clases_adicionales":{"C":21,"D":1},"indicios_solapados_activos":0,"pares_unicos_a_cotejar":226,"referencias_contextuales_rango_fuera":99,"rangos_historicos":5,"historicas":241,"historicas_Gn_exactas":149,"historicas_Gn_rango":5,"historicas_externas":87,"retornos":151,"paridad_menciones":true,"modales":27}. Inventario consolidado en hom03a-inventario.json. Prioridades: Plata, Agua, Piedra, aromáticos, equivalencias materiales y referencias/rangos. Pendiente cotejo semántico individual y propuestas; sin aprobación de cambios ni publicación.


## HOM-03a — Cotejo documental y propuestas (2026-12-10)

27 fichas; 226 parejas únicas: 146 E propuestas, 80 C, ninguna R/D pendiente de clasificación propuesta. 129 E previas contrastadas con OSHB fijado, 49 D revisadas con BES, original y notas ancladas pertinentes. 99 parejas de rangos documentales cotejadas (94 versículos distintos; dos parejas ya en matriz), unión 323; 87 referencias históricas externas preservadas fuera del cómputo. De 149 menciones históricas exactas, 145 conservadas, una alta (Piedra Gn 2:12) y cuatro bajas (Agua Gn 6:17; Piel animal Gn 27:11; Sangre Gn 9:6 y 49:11). Siete propuestas HOM-03a.1–7 pendientes de aprobación, documentadas en hom03a-cotejo.json. No cambios operativos ni publicación; ratificación documental de clasificaciones previas, no nueva concordancia exhaustiva. Retornos, modales y generadores pendientes de HOM-03b/HOM-06.


## HOM-03a — Cierre definitivo documental (2026-12-10)

Aprobación expresa de HOM-03a.1–7 registrada en hom03a-matriz-aprobada.json (17babc7); acta de cierre hom03a-cierre.json (872d777). Controles satisfactorios: 27 fichas, 226 parejas únicas, 146 E y 80 C, 49 D resueltas (17 E y 32 C), ninguna pendiente, sin duplicados ni evidencia original faltante en computables. No integración operativa ni publicación.

## HOM-03b — Apertura (2026-12-10)

Inventario de sincronización hom03b-inventario.json (3bae4cb): 27 fichas y modales, 241 menciones históricas, 146 computables, 151 retornos inventariados, 158 ocurrencias entrantes (145 pares), dos pares entrantes no computables y tres computables sin entrante. Subfases b.1–b.4. Sin cambios de producción.

## HOM-03b.1 — Cotejo y propuestas (2026-12-10)

Lectura directa de los 27 registros de fuente, maestro y catálogo modal. Paridades de menciones, identidad, nombre, título, transliteración, referencias, retornos, relaciones y cuerpo modal correctas; sin discrepancias. Propuestas de 146 menciones únicas frente a 241 elementos históricos: una alta, cuatro bajas exactas, cinco rangos y 87 referencias extragenésicas fuera del cómputo, conservando documentación. 15 cambios de contenido y un cambio adicional solo de orden (Perfume, Gn 37:25 antes de 43:11); 11 listas intactas. Cinco propuestas HOM-03b.1a–e pendientes, en hom03b1-cotejo.json (8ea9b19). Verificación directa de destinos, entradas y generadores pendiente. No integración operativa ni publicación.


## HOM-03b.1 — Cierre definitivo documental (2026-12-10)

Aprobación expresa HOM-03b.1a–e; 27 fichas, 146 menciones idénticas a matriz aprobada, sin faltantes, extras, duplicados ni discrepancias de capas; orden correcto y Mirra sin menciones. Acta hom03b1-cierre.json (a44a8dc). Integración operativa diferida a HOM-06.

## HOM-03b.2 — Cotejo de referencias y retornos (2026-12-10)

Lectura directa de 27 fichas y 23 escenas en seis lotes; 151 retornos actuales presentes en HTML (198 ocurrencias), un nuevo destino Piedra Gn 2:12 válido, total 152 destinos únicos por ficha-versículo, 146 E y seis C. Sin faltantes, extras, discrepancias de referencias ni destinos inválidos. 532 referencias normalizadas existentes (424 externas, 108 internas, 25 de estas rangos/capítulos), se propone añadir solo Gn 2:12 en Piedra, total 533. Cinco propuestas HOM-03b.2a–e pendientes de aprobación, documentadas en hom03b2-cotejo.json (2210b5d). Cotejo estático, no navegación real ni revisión exegética de referencias externas. No cambios de producción, no publicación.


## HOM-03L — Ampliación Ládano (2026-12-10)

Opción C aprobada expresamente: conservar Mirra independiente, crear Ládano (lōṭ) y dos notas editoriales en Gn 37:25 y 43:11. Plan hom03l-plan.json: fuentes candidatas, reserva botánica, propuesta de título Mirra (mōr), preservación de Perfume E, dos R candidatas condicionadas a aprobación e integración, numeración por auditar y addendum versionado. Proyección condicionada: 28 fichas/modales, 148 menciones, 154 retornos, 535 referencias normalizadas. HOM-03b.2a–e permanecen pendientes. No cambios operativos ni publicación.


## HOM-03L.1 — Cotejo documental de Ládano (2026-12-10)

OSHB fijado: 1533 versículos; H3910 dos ocurrencias (Gn 37:25 y 43:11, wālōṭ), H4753 cero, H3876 treinta. BDB/Strong/Koops respaldan ládano probable, HALOT recoge alternativa Pistacia mutica; Kew diferencia C. creticus oriental y C. ladanifer occidental. Cuatro fuentes reutilizables (BDB, HALOT, Koops, Kew), tres altas APA7 propuestas (Lardos 2011, Frazão 2022 y 2024); Heródoto contextual. Reserva de cotejo visual/edición HALOT y acceso Zohary. Seis propuestas HOM-03L.1a–f pendientes en hom03l1-cotejo.json. No cambios operativos, no publicación; HOM-03b.2a–e permanecen pendientes.


## HOM-03L.1 — Cierre documental definitivo (2026-12-10)

Seis propuestas aprobadas; dos ocurrencias H3910 y ninguna H4753 en 1533 versículos; cuatro IDs existentes y tres altas propuestas sin colisión. Acta hom03l1-cierre.json (a009b3b). Reservas HALOT/Zohary conservadas.

## HOM-03L.2 — Candidato editorial (2026-12-10)

Ficha completa Ládano (lōṭ), modal y dos R candidatas condicionadas a notas; ajustes de Mirra (mōr), Perfume y relaciones recíprocas; referencias y bibliografías de fichas previas preservadas. Tres imágenes candidatas con autor/licencia verificados en Commons: L-G1 resina sólida moderna (dominio público), L-G2 espirales museísticas (CC BY 4.0), L-G3 Cistus creticus (CC BY-SA 4.0, opcional). No descarga ni examen visual del binario. Siete fuentes aprobadas asignadas; autoría Frazão 2022 confirmada, sin corrección necesaria; Heródoto pendiente normalización. Seis propuestas HOM-03L.2a–f en hom03l2-candidato.json (20b0943). HOM-03b.2 permanece pendiente. Sin modificaciones operativas ni publicación.


## HOM-03L.2 — Cierre documental definitivo (2026-12-10)

Seis decisiones aprobadas y selección L-G1 principal, L-G3 complementaria, con pies aprobados. Candidato actualizado (4a7d889); acta hom03l2-cierre.json (e25d7b2). Descarga, comprobación visual y hashes pendientes de HOM-06.

## HOM-03L.3 — Aprobaciones y rectificación de numeración (2026-12-10)

Aprobación expresa de L.3a–f, textos, anclajes y política de enlaces preservados. La propuesta previa de números 218/237 no respetaba los anclajes reales y la secuencia global: la antigua 217 está en Gn 37:28 y la antigua 237 en Gn 44:16. Propuesta rectificada HOM-03L.3e-R: Gn 37:25 nota 217, Gn 43:11 nota 238; antiguas 217–236 +1 y 237–262 +2. Censo directo 34 escenas, 262 notas/263 llamadas, proyección 264/265, 46 notas renumeradas, ocho escenas afectadas, 43 enlaces bibliográficos afectados. Simulación reversible byte a byte de ocho escenas, sin colisiones ni desajustes. Registro hom03l3-notas.json (e5f35b0) y tres lotes de censo. Rectificación numérica pendiente de ratificación; no cierre definitivo de L.3 ni modificación HTML.

## HOM-03L.4 — Preparación documental condicionada (2026-12-10)

Addendum hom03l4-addendum.json (04e909d) conserva matrices históricas y añade dos parejas R candidatas para Ládano; 28 fichas/modales, 228 pares semánticos (146 E, 2 R, 80 C), 148 menciones proyectadas, 154 retornos (6 C), 535 referencias normalizadas proyectadas. Proyección determinista con orden de entrada inverso, sin duplicados ni menciones sin retorno. Ocho dependencias de generadores/controles revisadas; pruebas integrales de reproducibilidad, regresión y navegador preparadas, no ejecutadas. HOM-03b.2a–e pendientes y rectificación de números por ratificar; no activar R ni publicar. No cambios operativos.


## HOM-03L.3 — Cierre definitivo documental (2026-12-10)

Ratificación expresa de HOM-03L.3e-R: Gn 37:25 nota 217 y Gn 43:11 nota 238; mapa 217–236 +1 y 237–262 +2, secuencia 1–264, 46 renumeradas, nota 192 intacta en mapa, 43 enlaces bibliográficos afectados. Censo y simulación anteriores preservados; mapa y consistencia documental revalidados. Acta en hom03l3-notas.json (a7c8a62). Cierre documental, sin HTML ni publicación.

## HOM-03L.4 — Consolidación y controles documentales (2026-12-10)

Addendum actualizado (a799c7c): siete blobs fuente cotejados, 28 fichas, 228 pares (146 E, 2 R, 80 C), unión con rangos 325, 148 menciones proyectadas, 154 retornos (6 C) y 535 referencias proyectadas; paridad con matriz y retornos b.2, sin duplicados ni computables sin retorno. Orden inverso comprobado. Dos R aprobadas editorialmente pero inactivas hasta HOM-06. D8: se retira cifra 333 sin universo definido, se separan métricas y queda pendiente cotejo de métrica histórica en b.4. Cuatro propuestas L.4a–d pendientes; HOM-03b.2a–e pendientes. No ejecución de generadores, navegador, descarga ni publicación.


## HOM-03L.4 y HOM-03L — Cierre definitivo documental (2026-12-10)

Aprobación expresa L.4a–d. Verificados siete blobs, cierres L.1–3, dos destinos actuales de versículo y enlaces a Perfume preservados; 28 fichas, 228 pares (unión 325), 148 menciones proyectadas, 154 retornos y 535 referencias, sin duplicados. L4-I01-R: check_rm06.py confirma que 271 era bibliografía global histórica; base vigente 330 entradas y tres altas sin colisión, 333 proyectadas sin Heródoto. No confundir con pares semánticos. Addendum f891fcb; acta hom03l-cierre.json (9f496a6). Cierre documental definitivo HOM-03L; R inactivas hasta HOM-06. Reservas conservadas.

## HOM-03b.2 — Propuestas revisadas r2 (2026-12-10)

hom03b2-cotejo-r2.json (6fd67c7) sustituye las propuestas pendientes de hom03b2-cotejo.json, preservado como evidencia histórica. 27 fichas actuales y una nueva proyectada; 151 retornos existentes más Piedra y dos Ládano = 154 (146 E, 2 R proyectadas, 6 C). 532 referencias existentes más tres = 535 (424 externas, 111 internas; 25 rangos/capítulos). Dos anclajes de Ládano cotejados directamente, notas 217/238 todavía no integradas. HOM-03b.2a–e revisadas pendientes de aprobación. Sin producción ni publicación.


## HOM-03b.2 — Cierre definitivo documental (2026-12-10)

Aprobación expresa de r2 a–e; 28 fichas proyectadas, 151 retornos actuales y tres altas, 154 destinos (146 E, 2 R proyectadas, 6 C), 535 referencias (111 internas, 424 externas), 148 menciones proyectadas y cero duplicados o faltantes. 69 menciones cubiertas por rangos académicos, no referencias exactas individuales; mantienen retorno exacto. R inactivas. Acta hom03b2-cierre.json (4bf9db8). HOM-03b.3 abierta; cotejo directo de enlaces entrantes y propuestas. No producción ni publicación.


## HOM-03b.3 — Cotejo individual y propuestas (2026-12-10)

Cuatro lotes de lectura directa: 34 escenas, 1533 versículos, 262 notas, 158 ocurrencias de enlaces (156 texto y 2 nota), 145 parejas, paridad exacta con inventario. 143 E enlazadas, 2 C impropias (Piel animal Gn 27:11 y Sangre Gn 49:11) y 3 E sin enlace propio (Piedra Gn 2:12,31:48,31:51). Proponer alta Piedra Gn 2:12 separada de Ónice; mantener Majano/Estela en Gn 31:48,51 con acceso indirecto vía relaciones recíprocas fuente/HTML verificadas, prueba modal pendiente. Retirar dos enlaces C sin cambiar BES ni retornos. Incorporar R Ládano notas 217/238, preservar Perfume; Plata notas antiguas 218/238 pasan a 219/240. Proyección 159 ocurrencias, 144 E directas + 2 R por nota + 2 E indirectas = 148 menciones, 154 retornos. Cinco propuestas pendientes en hom03b3-cotejo.json (71894d8). Sin cambios operativos ni publicación; generadores y pruebas en b.4/HOM-06.


## HOM-03b.3 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–e; 158 ocurrencias actuales, 156 conservadas, dos retiradas y tres altas proyectadas; 159 ocurrencias, 144 E directas, dos R por nota y dos E indirectas, 148 menciones y 154 retornos. Cobertura por ficha completa; notas Plata 218→219 y 238→240, retornos C preservados. Acta hom03b3-cierre.json (2daa1b2). HOM-03b.4 abierta. No integración ni publicación.


## HOM-03b.4 — Cotejo técnico y propuestas (2026-12-10)

26 dependencias de lectura directa; dispatchers activos RIM, stage aislado y snapshots históricos preservados. Generadores RM/P9/bibliografía/PA09a y pruebas históricas no aptos para ejecución sobre candidato actual por constantes y fuentes obsoletas; estado bibliografía RO05c 330 no admite generador de 69. Tres intervenciones de texto simuladas reversibles (Piedra offset BES 58), 43 enlaces bibliográficos renumerados y revertidos exactamente; nota 192 HTML exacto. Se mantienen 28/148/154/535, proyección 264/265 y 333 fuentes sin Heródoto. Seis propuestas pendientes HOM-03b.4a–f en hom03b4-cotejo.json (8466671). Cotejo dirigido, no ejecución de generadores/navegador; inventario completo de workflows y pruebas reales en HOM-06. No producción ni publicación.


## HOM-03b.4 y HOM-03 — Cierre definitivo documental (2026-12-10)

Aprobación expresa b.4a–f. Coherencia de subfases, 26 dependencias, mapa de 264 notas/265 llamadas, nota 192 y numeración Plata, tres intervenciones de texto y 43 enlaces bibliográficos reversibles. Se preservan 28 fichas, 148 menciones, 154 retornos, 535 referencias y 159 ocurrencias proyectadas; bibliografía 333 sin Heródoto. Acta hom03-cierre.json (c7ceb67). HOM-04 abierta para inventario y cotejo de Objetos. Integración y certificación operativa pendientes HOM-06; sin publicación.


## HOM-04a — Inventario y cotejo semántico inicial de Objetos (2026-12-10)

36 fichas, 276 parejas activas (180 E, 5 R, 35 C, 56 D), 149 rangos externos a matriz activa, indicios literales/rechazos/notas/exactos cotejados con BES y concordancia previamente auditada. Unión inicial 454; barrido literal de 1533 versículos añade un C Aretes Gn 41:42. Revisión r2 recupera cinco E de rangos: Ídolo y Terafín Gn 31:30,32; Majano Gn 31:47. Resultado propuesto 455 parejas (216 E, 5 R, 234 C), 221 menciones, 202 conservadas, 19 altas, ocho bajas respecto de 210 históricas exactas; 11 entradas históricas de rango/lista y 603 referencias normalizadas. Ocho propuestas pendientes; cinco R ancladas directamente, Cilicio 220→221. hom04a-cotejo.json (1615f82). Cotejo inicial y barrido dirigidos, no nueva auditoría XML exhaustiva ni control final de variantes o HTML de fichas; no cierre HOM-04a ni integración/publicación.


## HOM-04a — Control adicional y sincronización de estado (2026-12-10)

Control independiente de matriz r2: 455 parejas únicas, paridad de 36 listas y de los textos con los 1533 versículos BES, 216 E/5 R/234 C, 221 menciones, 202 conservadas, 19 altas, ocho bajas, 603 referencias; cero errores de paridad. Barrido adicional de variantes: 26 coincidencias descartadas (prenda genérica, objeto distinto o identidad no demostrada), ninguna nueva computable. Lectura directa de seis escenas y notas pertinentes, incluidas 191 y 194. Control en hom04a-control-adicional.json (83855bd). Plan general sincronizado con cierre de Materiales y apertura de Objetos (c30cc27). Ocho propuestas HOM-04a.1–8 siguen pendientes de aprobación. Sin nueva auditoría XML exhaustiva ni control integral de 36 HTML, sin integración ni publicación.


## HOM-04a — Cierre definitivo documental (2026-12-10)

Aprobacion expresa HOM-04a.1–8. Revalidacion de las 455 parejas unicas con los 1533 versiculos BES, 216 E/5 R/234 C, 221 menciones, 19 altas, ocho bajas, 202 conservadas, 603 referencias y 26 variantes descartadas; cero errores o propuestas pendientes. Matriz aprobada (c99b4a5), acta de cierre (136bedf). Sin integracion ni publicacion.

## HOM-04b y HOM-04b.1 — Apertura, inventario y cotejo de tres capas (2026-12-10)

Lectura directa de los tres catalogos y comparacion individual de las 36 fichas y 36 modales. Paridades de identidad, nombre, titulo, transliteracion, menciones historicas, referencias, retornos, relaciones, bibliografia, cuerpo y parrafos modales correctas. 221 elementos historicos (210 exactos y 11 rangos/listas) pasan a 221 computables (19 altas, ocho bajas exactas, 11 rangos fuera del indice); 15 listas cambian, 21 intactas, cero discrepancias. Inventario: 213 retornos unicos (13 contextuales, 21 computables sin retorno), 227 ocurrencias entrantes/202 pares (tres no computables, 22 computables sin entrante propio). Inventario (a16d498), cotejo (baa5673). Cinco propuestas HOM-04b.1a–e pendientes; comprobacion directa de destinos y enlaces en b.2/b.3; no se modifican catalogos de produccion ni se publica.


## HOM-04b.1 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–e; relectura de tres catálogos y matriz aprobada, 36 fichas, 221 pares, 15 cambios, orden numérico, sin faltantes, extras ni errores. Aprobaciones f5d98cd; acta 2bd5ed4. Sin integración ni publicación.

## HOM-04b.2 — Cotejo directo de retornos y referencias (2026-12-10)

Lectura de 34 escenas (1533 anclajes únicos) y 36 fichas HTML, seis lotes. 213 retornos actuales comprobados en sección Referencias y destino, 21 altas válidas: total 234 (216 E, 5 R, 13 C). 285 ocurrencias de enlaces a Génesis en fichas completas, diez destinos adicionales de cuerpo fuera de Referencias, dos de ellos coinciden con altas de Puerta. Paridad de texto documental de 36 fichas, 603 referencias normalizadas (451 externas, 152 internas, 44 de rango/capítulo); 25 computables sin cobertura en lista normalizada (18 ya visibles como retornos y siete nuevas), proyección lógica 628, 115 computables cubiertas solo por rango. Etiqueta Puerta Gn 24:60 nota 146 desactualizada: llamada real 147; cinco R locales contrastadas, Cilicio 220→221. Cero destinos inválidos, faltantes o extras en sección Referencias. Cotejo 631c908, cinco propuestas pendientes. No revisión exegética de referencias externas ni navegador; no se modifica producción.


## HOM-04b.2 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–e; 234 retornos (216 E, 5 R, 13 C), 221 menciones, 628 referencias proyectadas, cero errores o faltantes. Aprobaciones 2852a54; acta 514aa15. Corrección etiqueta Puerta 146→147 aprobada para HOM-06.

## HOM-04b.3 — Cotejo directo y propuestas (2026-12-10)

Tres lotes de lectura de 34 escenas: 1533 versículos, 262 notas, 227 ocurrencias/202 pares, paridad exacta con inventario. 199 pares computables actuales y 3 contextuales. Retirar dos enlaces a arqueros, conservar enlace comparativo Pozo nota 216 sin cómputo. 22 menciones sin enlace propio: 17 altas directas (16 texto/1 nota) y cinco indirectas Ídolo vía Terafín; añadir además enlace de identificación en nota 190 sin duplicar cómputo. Relación recíproca verificada en fuente y HTML, acceso modal faltante propuesto para HOM-06. Simulación reversible de 20 intervenciones, sin anidamiento en fragmentos, nombres propios preservados. Proyección 243 ocurrencias (236 texto, 7 nota), 216 pares directos, 5 indirectos, una pareja contextual accesible, 221 menciones y 234 retornos. Cotejo a1676dc, cinco propuestas pendientes. Sin ejecución de generadores/navegador ni modificaciones de producción.


## HOM-04b.3 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–e; control adicional 71b984b y revalidación de 11 fuentes, 227 ocurrencias de tres lotes, 225 conservadas, dos retiradas, 18 altas y 243 proyectadas (236 texto, siete nota); 216 pares directos, cinco indirectos, un par contextual Pozo Gn 37:24; 221 menciones, 234 retornos, 628 referencias. Cero discrepancias, faltantes o propuestas pendientes. Aprobaciones 83b8e71; acta 8594e54. HOM-04b.4 abierta; integración y pruebas operativas en HOM-06. Sin publicación.


## HOM-04b.4 — Cotejo técnico y propuestas (2026-12-10)

28 dependencias leídas; dispatchers RIM activos, stage HOM global previsto, generadores RO históricos incompatibles con decisiones HOM (apply_ro06.py reintroduce Arco Gn 49:23). Proyección determinista 36 fichas, 15 listas modificadas, 221 menciones, 234 retornos, 628 referencias y 243 ocurrencias; cero duplicados y divergencias de capas. Simulación reversible de 20 intervenciones en siete escenas, nota 192 exacta. Puerta nota 146→147 identificada en HTML, tres campos fuente y uno maestro; mapa de cinco R correcto, Cilicio 220→221. Relación canónica Ídolo/Terafín recíproca en fuente/maestro, ausente de modal; JS fuente/público idéntico. Seis propuestas pendientes a–f en hom04b4-cotejo.json (56f2bdd). Cotejo dirigido, no ejecución de generadores, workflows, reconstrucción ni navegador; inventario exhaustivo de workflows en HOM-06. No producción ni publicación.


## HOM-04b.4 y HOM-04 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–f. Revalidadas 28 dependencias, seis fuentes y siete escenas sin divergencias; 20 intervenciones reversibles, 36 fichas, 221 menciones, 234 retornos, 628 referencias, 243 ocurrencias proyectadas y nota 192 protegida. Aprobaciones 593839b; acta e50ea3e. HOM-05a abierta. Integración y certificación operativa en HOM-06; sin publicación.


## HOM-05a — Inventario y cotejo semántico preliminar (2026-12-10)

46 fichas/maestro/modales, 36 principales y diez remisiones, 206 menciones históricas exactas, 254 retornos, 338 parejas activas (200 E, 3 R, 42 C, 93 D) y 443 indicios adicionales deduplicados: 781 parejas. Inventario dd2990c, rectificación del contador por clave canónica d43d08c (ninguna pareja alterada). Paridad de capas y BES 1533 versículos sin discrepancias. Primera pasada por 338 parejas con evidencia OSHB heredada, 46 fichas; clasificación preliminar 180 E/3 R/130 C/25 D; 72 D anteriores con resolución propuesta, 21 pendientes y cuatro nuevas D por solapamiento. Relectura directa de notas 55, 131, 157, 248 y 9; tres R conservadas. Se mantiene incertidumbre de taxonomía, anáfora, remisiones y Ángel de Jehová; 443 indicios conservados sin cierre semántico. Cotejo preliminar cfb1676. No nueva auditoría XML exhaustiva ni control final de HTML; no se solicitan aprobaciones definitivas aún. Pendientes cotejo de indicios, 25 D, revisión de solapamientos y propuestas finales. No integración ni publicación.


## HOM-05a — Inventario y cotejo semántico (2026-12-10)

46 fichas/modales, 36 principales y diez remisiones, 206 menciones históricas, 254 retornos actuales. Inventario 338 activas (200 E, 3 R, 42 C, 93 D) y 443 adicionales únicas, total 781. Lectura directa de BES y XML OSHB fijado (blob dcc8be362134981d3054e9b64d3a465d08492a33, 1533 versículos), evidencia y clasificación por pareja. Proyección 201 E, 3 R, 577 C; 204 menciones (198 conservadas, seis altas y ocho bajas), ninguna D residual propuesta ni duplicados. Tres R verificadas en notas 55, 131 y 157. Control adicional de 46 patrones BES sin parejas fuera de matriz, seis fragmentos Encina y prioridad Lugares/Onomástico a resolver en b.3. Propuestas a.1–10 pendientes en hom05a-cotejo.json (7d09bb7). Cotejo dirigido y ratificación de evidencia previa, no nueva auditoría semántica exhaustiva de los pares no prioritarios, no revisión integral de HTML, no cambios operativos ni publicación.

## HOM-05a — Aprobación del lote 01 y conciliación documental (2026-12-10)

Aprobaciones expresas HOM-05a.1–4 según hom05a-cotejo-lote-01.json: árboles del Edén; Asno/Burro/Onagro/Asno montés; serpientes; Nefilim/Paloma/Pichón. Registro 5cc66c6. No confundir con los IDs homónimos del borrador hom05a-cotejo.json (7d09bb7). Lote 02 4062558: 258 activas y 443 indicios clasificados. Conciliación fe8bf33, hom05a-cotejo-conciliado.json: 54 discrepancias entre borradores, 19 protegidas por aprobación expresa; 46 fichas, 781 parejas únicas (220 E, 3 R, 558 C), 205 computables (198 conservadas, siete altas, ocho bajas; 206 históricas), cero D y justificaciones faltantes. Se preserva Cordero Gn 30:40 por BES crías y H3775 como propuesta pendiente. La versión conciliada prevalece como propuesta de trabajo sin borrar antecedentes; quedan pendientes exclusivamente las propuestas 5–10 de dicha versión y el control independiente de exhaustividad. El cribado de 443 indicios no constituye lectura manual independiente de todos; se utiliza evidencia OSHB del cotejo alterno sin afirmar nueva auditoría completa. No se modifican catálogos, generadores, escenas ni web pública; HOM-05a sigue abierta.

## HOM-05a — Control independiente de la versión conciliada (2026-12-10)

Control 98b39bb: 1.533 versículos OSHB, 568 palabras originales verificadas sin discrepancias; 459 coincidencias de lemas seleccionados, ninguna fuera de las 781 parejas; 80 parejas del lote 01 aprobado preservadas sin diferencias; listas individuales coherentes. Se mantiene la propuesta conciliada de 205 menciones (198 conservadas, siete altas, ocho bajas), pendiente aprobación 5–10. Propuesta de rectificación HOM-05a.9: Matorral Gn 22:13 E semántica duplicada sin cómputo autónomo, no C; sin alterar el total ni la matriz conciliada hasta aprobación. Gn 4:4 Oveja y Gn 30:40 Cordero quedan sujetos a aprobación explícita de 05a.6. Sin modificaciones operativas ni publicación.

## HOM-05a — Aprobación de la matriz conciliada y rectificación editorial (2026-12-10)

El editor aprueba HOM-05a.5, .6, .7, .9 y .10 y rectifica .8: Gn 21:17, 31:11 y 48:16 permanecen en Ángel de Jehová, con cómputo y destino propios, sin duplicación en Ángeles. La matriz aprobada c49cf53 (hom05a-matriz-aprobada.json) modifica exactamente seis parejas de la versión conciliada, conserva las 80 parejas del lote 01 y la evidencia del control independiente 98b39bb. Ángel de Jehová diez E, Ángeles seis E, Querubín una E. 46 fichas, 781 parejas únicas (220 E, 3 R, 558 C), 205 computables: 201 históricas conservadas, cuatro altas, cinco bajas; cero D y aprobaciones pendientes. Se conserva Matorral C según la versión expresamente aprobada; no se aplica la alternativa posterior E sin cómputo. No se modifican BES, notas, fichas, catálogos, generadores, escenas ni web pública. Matriz editorial aprobada; siguiente actuación: certificar cierre documental y sincronizar las tres capas en HOM-05b.1.

## HOM-05a — Cierre definitivo documental (2026-12-10)

Acta a2c17c6: 46 fichas, 781 parejas únicas, 1.533 versículos BES cotejados, 220 E/3 R/558 C, 205 computables (201 conservadas, cuatro altas, cinco bajas), cero errores y aprobaciones pendientes. Revalidados SHA de fuentes, delta exclusivo de seis parejas, 80 decisiones del lote 01 y evidencia del control OSHB previo 98b39bb (568 palabras, 459 coincidencias de lemas, ninguna fuera). Ángel de Jehová diez, Ángeles seis, Querubín una. Cierre documental, no operativo.

## HOM-05b.1 — Cotejo individual y propuestas de sincronización (2026-12-10)

Cotejo b94e64e (hom05b1-cotejo.json): 46 registros en cada capa (138 registros), 36 principales y diez remisiones, paridad de menciones históricas, títulos, nombres, transliteraciones, cuerpos modales, living_modal, referencias, retornos, relaciones, bibliografía, identidad y rutas. Proyección 205 menciones, ocho listas modificadas por contenido, 38 sin cambios, cero cambios sólo de orden, cuatro altas y cinco bajas, cero errores. 254 retornos actuales (52 no computables, tres menciones sin retorno); 247 ocurrencias entrantes (234 pares, 30 no computables, una mención sin entrada directa, Onagro Gn 16:12 con destino histórico Asno montés). Cinco propuestas a–e pendientes de aprobación; destinos HTML y referencias en b.2, entradas/prioridades b.3, generadores b.4, integración global HOM-06. No se modifican catálogos ni sitio público.

## HOM-05b.1 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–e y cierre 1a5e877. Siete fuentes revalidadas, 46 fichas en tres capas, 205 menciones, ocho listas modificadas por capa (24 campos), simulación reversible sin divergencias. Integración en HOM-06.

## HOM-05b.2 — Cotejo individual de retornos y referencias (2026-12-10)

Lectura directa por lotes de 34 escenas (1.533 anclajes, 262 notas) y 46 fichas HTML, paridad de referencias con catálogo. Destinos 1cecafc, a652248, 04a222f; fichas 88e2d7b, 25d7c02, 09c3001, 6668f3d. Consolidación a5c0bdd y aclaración de recuento 2fd0e8a: 254 retornos actuales verificados (202 computables, 52 documentales), tres altas exactas ya enlazadas en cuerpo, proyección 257 (202 E, 3 R, 52 C funcionales). 518 referencias normalizadas existentes (277 internas, 241 externas, 32 rangos internos); 521 visibles proyectadas (280 internas, 241 externas), sin ampliación de cobertura documental, cero menciones sin referencia o retorno proyectado. 264 ocurrencias HTML de referencia actuales, 267 proyectadas, 11 destinos académicos adicionales fuera de Referencias preservados. Rectificar cinco etiquetas contextuales E (Árbol del Conocimiento Gn 3:3,11,12,17; Oveja Gn 4:4); verificar R 55,131,157. Cinco propuestas a–e pendientes de aprobación. Referencias externas cotejadas formalmente, no nueva auditoría exegética; sin cambios operativos ni publicación. HOM-05b.3 resolverá enlaces entrantes y prioridades.

## HOM-05b.2 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–e. Revalidadas nueve fuentes por SHA y las 46 filas: 254 retornos actuales, tres altas, 257 proyectados (202 E, 3 R, 52 C), 205 computables, destinos válidos y paridad documental, sin faltantes. 518 referencias normalizadas, 521 proyectadas, cinco etiquetas a rectificar. Integración en HOM-06; sin publicación. HOM-05b.3 abierta.

## HOM-05b.3 — Cotejo integral y propuestas definitivas (2026-12-10)

Seis lotes de 34 escenas, 247 ocurrencias/234 parejas, 204 computables directas y 30 no computables; paridad con inventario. 13 repeticiones de parejas computables, 25 enlaces documentales en 20 notas relectas, tres R preservadas y tres menciones Ángel de Jehová protegidas. Redirigir Gn 16:12 a Onagro, aplicar prioridad Lugares en tres Encina, mantener otras tres, agrupar Mamre el amorreo, retirar cuatro enlaces imprecisos. Nueve intervenciones simuladas en siete escenas, texto visible idéntico; proyección 240 ocurrencias, 202 parejas computables directas y tres indirectas, 205 menciones, 257 retornos. Encina de More relación recíproca verificada; añadir Encina/Mamre lugar y acceso Mamre persona/Amorreos en HOM-06. Matriz y controles 8d4f337; cinco propuestas a–e pendientes de aprobación. Simulación textual, no DOM/navegador ni ejecución de generadores; no integración ni publicación.

## HOM-05b.3 — Cierre definitivo documental (2026-12-10)

Aprobación expresa a–e. Revalidadas ocho fuentes por SHA, 247 ocurrencias, 234 parejas, 240 ocurrencias proyectadas, 202 menciones directas y tres indirectas, 205 computables, 25 enlaces de notas contextuales, nueve intervenciones simuladas con texto visible intacto. Relaciones nuevas y validación DOM/modal pendientes de HOM-06. HOM-05b.4 abierta. Sin integración ni publicación.

## HOM-05b.4 — Cotejo técnico y propuestas definitivas (2026-12-10)

Proyección documental 46 fichas, 205 menciones, 257 retornos, 521 referencias, 240 ocurrencias, sin duplicados ni divergencias de capas; determinista. Recuperado inventario histórico RSV-06c.1 y siete dependencias específicas leídas (1f33f5c); cotejadas decisiones HOM-02/03/04b.4. Se preservan P6, bibliografía, gráficos y notas R 55/131/157, nota 192 exacta, mapa global Ládano. Stage HOM único sobre RIM fijo, relaciones ordinarias, pruebas negativas, regresiones y navegador. Seis propuestas pendientes a–f en hom05b4-cotejo.json. No nueva auditoría de todos los scripts/workflows históricos ni ejecución de generadores; inventario activo exhaustivo en HOM-06. Sin integración ni publicación.

## HOM-05b.4 y HOM-05 — Cierre definitivo documental

Aprobación expresa a–f. Once fuentes y siete dependencias RSV revalidadas por SHA, 46 fichas, 205 menciones, 257 retornos, 521 referencias proyectadas, 240 ocurrencias, sin duplicados. HOM-05 cerrada en alcance documental; HOM-06 abierta para integración aislada. Sin publicación ni certificación operativa.

## HOM-06 y HOM-07 — Cierre definitivo (2026-12-11)

Integración, reproducibilidad y controles estáticos, funcionales, visuales y de regresión superados (48726262654). Certificación y prepublicación satisfactorias (48726735632, 48726735603, 48727543199). Autorización expresa registrada en abed804; publicación mediante avance de main sin forzar. GitHub Pages 48728487381 y verificación pública HOM 48728489152 satisfactorias: 995/995 recursos HTTP idénticos, pruebas Chromium a 320/390/1440 px, notas 217 y 238, imágenes Ládano y navegación correctas; sin errores JS en la muestra. Edición consolidada y controles históricos satisfactorios; verificadores públicos RIM/T9 sustituidos por HOM. Balance: 157 fichas, 708 menciones, 892 retornos, 752 entrantes, 27 relaciones, 1533 versículos BES y 264 notas; 996 archivos, 64 modificados, cuatro nuevos, cero eliminados. HOM-MENCIONES cerrada definitivamente. Actas: hom06-cierre.json, hom07b-certificacion.json, hom07d-cierre.json y hom-cierre.json. No se afirma clic individual en todos los enlaces ni verificación de todos los externos.
