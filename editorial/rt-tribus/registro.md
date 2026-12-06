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
| RT-01 | Unificación del índice | Cerrado y aprobado |
| RT-02 | Encabezados y estructura | Cerrado y verificado |
| RT-03 | Revisión y ampliación de fichas antiguas | Cerrado y verificado |
| RT-04 | Integración cartográfica en el Atlas | Cerrado y verificado |
| RT-05 | Bibliografía, remisiones y enlaces | Cerrado y verificado |
| RT-06 | Homogeneización de ventanas modales | Cerrado y verificado |
| RT-07 | Control integral y publicación | En curso |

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

## RT-01 — Cierre

**Cerrado el 05/12/2026.** El editor aprueba el candidato RT-01 y autoriza iniciar RT-02. Verificación visual satisfactoria en Chromium a 320, 390 y 1280 px: 46 filas, 44 transliteraciones, 2 remisiones, 21 iconos, seis consultas de búsqueda y dos recorridos de remisión por tamaño. Sin desbordamientos ni errores JavaScript. [Ejecución de control](https://github.com/alextorurdi/biblilu/actions/runs/47555889880). El primer ensayo tenía una expectativa incorrecta de tres resultados para «Israel»; se corrigió a dos, sin modificar los datos de búsqueda aprobados.

## RT-02 — Apertura

Se inicia con la normalización de los encabezados de las 17 fichas P4 mediante la clase existente `tribe-title-secondary`, conservando las 27 fichas anteriores y las dos remisiones. Se inventariarán los apartados de las 46 páginas. El cuerpo académico y las referencias se mantienen íntegros; la reorganización de secciones no equivalentes y la ampliación de contenido se someterán a revisión editorial. No se modificará el Atlas ni las ventanas modales en esta etapa inicial.

## RT-02b — Decisiones editoriales del 05/12/2026

El editor modifica la estructura normativa: se elimina «Menciones bíblicas» como apartado independiente. Las apariciones y menciones bíblicas se incluyen en «Referencias», siguiendo Caldeos. Esta decisión prevalece sobre el modelo registrado en RT-00. Estructura: introducción, Hechos bíblicos, Identificación, Cultura, Etimología, Referencias, Bibliografía de apoyo, Fichas relacionadas y Artículos relacionados cuando procedan.

- RT-02b.1: aprobado con modificación. Integrar «Origen y descendencia» y «Presencia bíblica» de Edomitas en «Hechos bíblicos», sin subapartados y sin alterar los párrafos.
- RT-02b.2: aprobado con modificación. Unificar «En la lectura disponible» y «Menciones bíblicas» en «Referencias» y eliminar duplicados. Incorporar las referencias adicionales y los retornos P6 en el mismo apartado; conservar destinos y atributos de enlace. Las referencias amplias y las menciones de versículos concretos que caen dentro de ellas no se consideran duplicados exactos; revisar la eventual consolidación de rangos en RT-05.
- RT-02b.3: pendiente de decisión. Las únicas fichas con «Controversia» son Amalecitas y Ceneos; se presentan al editor sin modificación del texto.
- RT-02b.4: aprobado. Redactar los apartados ausentes en RT-03.
- RT-02b.5: aprobado. Reservar para RT-05 la revisión general de referencias, rangos, bibliografía y enlaces, sin perjuicio de eliminar ahora las duplicaciones exactas generadas por RT-02b.2.

No se publica ni se cierra RT-02 hasta resolver RT-02b.3 y completar los controles correspondientes.

## RT-02b.3 — Decisión e integración

**Aprobada por el editor:** integrar «Controversia» en «Identificación» en Amalecitas y Ceneos. Los párrafos completos se trasladan al final de Identificación, inmediatamente antes de Cultura, sin subapartado ni cambios de redacción, citas o enlaces. Se elimina el encabezado Controversia en ambas fichas.

Commits: `8cb4c10b60b01a04bb8760478522b9280a5c5292` (Amalecitas) y `987d3f506f48c5b1f8f9751fb2c30841296ee381` (Ceneos). Se verifica la reversibilidad exacta del traslado. La comprobación académica de las afirmaciones queda para RT-03. RT-02 sigue abierta hasta su control final; no se publica.

## RT-02 — Cierre

**Cerrada y verificada el 05/12/2026.** El editor autoriza completar los controles, registrar el cierre e iniciar RT-03. Candidato controlado: `6c3edc1986c873456bf1bf366f15a3071f6a60a7`. [Control integral](https://github.com/alextorurdi/biblilu/actions/runs/47564082556), trabajo 145811765347, artefacto 15950178871. En Chromium a 320, 390 y 1280 px: 46 entradas, 44 encabezados uniformes, 44 apartados únicos de Referencias, cero desbordamientos y cero errores JS. Se verifican 211 destinos internos únicos (archivo/ancla), sin incidencias detectadas; se preservan los destinos originales. La primera ejecución detectó cuatro contenedores vacíos de menciones en Amonitas, Moabitas, Filisteos y Heteos; fueron retirados, sin cambios textuales. La revisión de rangos y fuentes permanece en RT-05. Las ventanas modales quedan para RT-06.

## RT-03 — Apertura

El control de cierre identifica 24 fichas con 60 apartados básicos ausentes (12 Hechos bíblicos, 12 Identificación, 12 Cultura, 24 Etimología), 20 fichas con estructura básica completa y dos remisiones excluidas. Se abre RT-03 con revisión por lotes de las 27 fichas anteriores a P4, conservando las 17 fichas P4 salvo incidencias editoriales constatadas. Priorizar la información disponible y fuentes especializadas; distinguir tradición bíblica, identificación histórica y cultura del lugar de una atribución étnica demostrada. No completar por simetría con conjeturas. Las propuestas de redacción y fuentes se someten a aprobación antes de integrarlas. No se publican cambios.

## RT-03a — Primeras aprobaciones

El editor aprueba RT-03a.1 (Araceos), RT-03a.2 (Arvadeos) y las cuatro incorporaciones bibliográficas. Integradas las dos fichas, preservados los enlaces cartográficos y verificados los seis enlaces bibliográficos de las fichas y sus destinos. La bibliografía HTML contiene 227 entradas únicas, con contador actualizado. Las propuestas RT-03a.3 (Hamateos) y RT-03a.4 (Zemareos) quedan pendientes de aprobación en [rt03-propuestas.md](rt03-propuestas.md). No se altera el Atlas ni la edición pública. La sincronización de modales y fuentes de reconstrucción queda pendiente de RT-06/RT-07; los controles actuales son estáticos.

## RT-03a — Cierre del lote

Aprobadas RT-03a.3 (Hamateos) y RT-03a.4 (Zemareos), esta última con las dos supresiones expresas de los apartados Cultura y Etimología. Se conserva la cita de Brown et al. (1906) asociada a la frase restante sobre el significado etimológico incierto. Se mantiene la restante redacción, las referencias y los enlaces cartográficos. Integración: `3dc7dab5715882f35de4c18c73ec45e5ef57b01b`, `6d20cd3918f1eaf3e4bc0e5e419d23bd8ed99932`. Bibliografía: `c186885a06e63f39d5d5e6f552cea6a56620b6ef` (Arbøll 2023, Hawkins 2000, Badre 2006 y 2013); 231 entradas únicas y contadores concordantes. Se verifican los seis apartados de las cuatro fichas del lote, sus 12 enlaces bibliográficos y sus retornos recíprocos, la conservación de los cuatro accesos al Atlas y la ausencia de las dos frases eliminadas. **RT-03a cerrado editorialmente y validado estáticamente; 4/27 fichas RT-03 integradas.** RT-03b es el siguiente lote (Cananeos, Egipcios, Heteos, Heveos). La actualización cartográfica, modal y la publicación quedan reservadas a RT-04, RT-06 y RT-07.

## RT-03b — Cierre del lote

Aprobadas RT-03b.1–4 (Cananeos, Egipcios, Heteos y Heveos) y seis nuevas obras. Integración de bibliografía: `4bbc4d3035a76dc00efb40dadd03d236184331e2`. Fichas: `9fb420cf93ed677697896ec0cd135a270b94ff5f`, `1e791408942d832b2fd40cbbcb398a701de2696c`, `4ddec4827155cb77f511f8a7577f7f4e9b795d6f`, `529d71957cf5d2edf142ed5ff17dc0d8c508539d`. Verificación estática: cuatro fichas con seis apartados, 16 enlaces bibliográficos con retornos, 36 destinos bíblicos anteriores conservados, cuatro accesos al Atlas y 237 registros bibliográficos únicos. Referencias de versículos comprendidos en rangos quedan preservadas en el mismo apartado para consolidación RT-05. **RT-03b cerrado editorialmente y validado estáticamente; 8/27 fichas RT-03 integradas.**

## RT-03c — Apertura y propuestas

Se presentan Ferezeos, Gergeseos, Jebuseos y Sineos en [rt03c-propuestas.md](rt03c-propuestas.md), commit `ea6e185a32d5a4eb81d7916f51f4a15765088f04`. Se proponen seis obras nuevas y reutilizar Brown et al. (1906). Se mantiene cautela respecto de las identificaciones inciertas y de las inferencias culturales; no se modifican las cuatro fichas, el Atlas ni la bibliografía antes de la aprobación. Pendiente aprobación de RT-03c.1–4. Los controles visuales globales, datos modales y reconstrucción se mantienen pendientes de las fases correspondientes.

## RT-03c — Cierre del lote

Aprobadas RT-03c.1–4 (Ferezeos, Gergeseos, Jebuseos y Sineos) y seis altas bibliográficas. Bibliografía: `164d39a1f47c90812b0c67015ecb97eb82e87ca9`. Fichas: `63c760fc19300d5ea149aa2ee0e67d7e9987e1b7`, `984e4c6156dd8921bcd6ae98e37d1bbe3f1bd7ce`, `ac0cb7f8f7e5f74352f9f835324402136b4c1b70`, `612828fdc97b5ac246855c53790eb71124905e5c`. Verificación estática: cuatro fichas con seis apartados, diez enlaces bibliográficos con retornos, siete destinos bíblicos anteriores conservados, cuatro accesos al Atlas y 243 registros bibliográficos únicos. **RT-03c cerrado editorialmente y validado estáticamente; 12/27 fichas RT-03 integradas.**

## RT-03d — Apertura

Revisión de Amalecitas, Amonitas, Amorreos, Cadmoneos, Ceneos y Cenezeos. Se revisan los textos históricos existentes y las seis etimologías ausentes. Se detectan las referencias textuales obsoletas a «Controversia» en Amalecitas y Ceneos, y la omisión de Caleb en Cenezeos. Las propuestas se someten a aprobación antes de modificar HTML y bibliografía. Sin publicación.

## RT-03d — Cierre del lote

Aprobadas RT-03d.1–6 y ocho altas bibliográficas. Bibliografía: `f3f351880ea236a8318bf87fdff3d3c398ec9aae`. Fichas: `162c80bb3dfe3ed64296dded109004b67786fdd6`, `8402b3c7d334551a8fb5319bd086f957afdc1d45`, `c6eefffb1ab16de2696a4710192fdacd9699f3ef`, `d33626e6f638e5a550e4ac9ccbaba57ffd902686`, `3a4e701e8dfec459863105c368d44283f0119139`, `8401365916df23dce08e403a21ff8036e797c3b3`. Verificación estática: seis fichas con seis apartados, 14 enlaces bibliográficos con retornos, 12 destinos bíblicos anteriores conservados, seis accesos al Atlas y 251 registros bibliográficos únicos. Sin referencias obsoletas a Controversia. **RT-03d cerrado editorialmente y validado estáticamente; 18/27 fichas RT-03 integradas.**

## RT-03e — Apertura

Revisión de Emitas, Filisteos, Horeos, Moabitas, Refaítas y Zuzitas. Se preparan las seis etimologías ausentes y se revisan las afirmaciones de identificación y cultura, distinguiendo testimonios bíblicos de evidencia histórica. No se modificarán los HTML ni la bibliografía del nuevo lote sin aprobación. Los controles visuales globales, Atlas, modales y reconstrucción quedan pendientes de sus fases.

## RT-03e — Cierre del lote

Aprobadas RT-03e.1–6 y seis altas bibliográficas el 06/12/2026. Integradas las seis fichas y la bibliografía HTML candidata (257 registros únicos); preservados accesos al Atlas y destinos bíblicos anteriores. Fuente del Louvre conservada como complemento, sin alta bibliográfica independiente. **RT-03e cerrado editorialmente; 24/27 fichas RT-03 integradas.** Controles estáticos de estructura, enlaces y unicidad; verificación visual y reconstrucción pendientes en fases posteriores.

## RT-03f — Apertura

Revisión de Caldeos, Elamitas y Sidonios, con especial atención a respaldo bibliográfico explícito, cronología y precisión histórica. Sin modificar estas fichas antes de aprobación.

## RT-03f — Cierre del lote

Aprobadas RT-03f.1–3 (Caldeos, Elamitas y Sidonios) y cuatro incorporaciones bibliográficas el 06/12/2026. Integradas las tres fichas y la bibliografía candidata (261 registros únicos). Se conservan las referencias bíblicas, los accesos al Atlas y la estructura aprobada. **RT-03f cerrado editorialmente; 27/27 fichas RT-03 integradas.** Pendiente control final de RT-03.

## RT-03 — Cierre editorial y control estático

Control completado sobre `3eba50832f430c26d19e46fb58fc6dd132f62e27`: 46 entradas de índice, 44 fichas principales con todos los apartados básicos y bibliografía de apoyo, 2 remisiones a Israelitas; 261 registros bibliográficos únicos y 359 enlaces bibliográficos con anclas y retornos recíprocos verificados, sin incidencias internas en dichos enlaces. Las 27 fichas RT-03 tienen acceso al Atlas. **RT-03 cerrado editorialmente y validado estáticamente.** Cotejo completo de otros enlaces y fuentes, control visual y reconstrucción quedan en RT-05–07.

## RT-04 — Candidato cartográfico preparado

Se conserva intacto el Atlas actual. Candidato separado: `rt04-atlas-candidato.geojson`, 44 registros, 37 con geometría, seis desconocidos y Levitas sin territorio compacto, 19 anclajes regionales P5 para 16 fichas. Sin nuevos polígonos; coordenadas P5 pendientes de aprobación explícita. Plan: `rt04-propuestas.md`. No se modifica la publicación ni se integra el visor hasta aprobación.

## RT-04d — Integración aprobada

Aprobadas RT-04a–c, incluidas las coordenadas de los 19 anclajes regionales. Integrado catálogo de 44 registros (37 representados), filtros temáticos, rótulos sin símbolos de asentamiento, tratamiento de Levitas, 37 iconos y enlaces de las 17 fichas P4. Commits `c1305b9c2b8f9c4c51b76bdd9829c853f7a60f73`, `ca72e949dca7d27dabc247cf095f42e09961f4f2`, `f07ea70f07733193da98bc62170bf05021bfe442`. Se incorpora control estático y visual específico de RT-04, y una capa de reconstrucción posterior a RT-03; no se declara reproducibilidad integral de la edición hasta RT-07. Pendiente resultado de los controles. Sin publicación.

### Incidencia detectada en el control de regresión RT-02

El control de destinos originales detectó ocho retornos bíblicos P6 perdidos durante RT-03e (cinco de Filisteos y tres de Horeos). Se restauran sus anclas y atributos originales dentro de Referencias, sin alterar la redacción aprobada. Se mantiene la comprobación de preservación de destinos y se repite el control.

## RT-04 — Cierre técnico y editorial

**Cerrada y validada el 06/12/2026.** Candidato controlado `4d200b1817268c8b314c3a12e68e2756142adab6`. Control específico [RT-04](https://github.com/alextorurdi/biblilu/actions/runs/47632422989), trabajo 146027781629, artefacto 15980546115: 44 registros, 37 representados, 19 anclajes P5 idénticos, 27 geometrías originales conservadas, 44 enlaces desde ficha, 37 iconos, paridad de recursos, sintaxis JS correcta. Chromium a 320/390/1280 px: búsqueda, filtros (31 asociados a Génesis y 14 posteriores, Israelitas en ambas), selección Dan/Israelitas, Levitas/Zuzitas, zoom y retorno a ficha; sin desbordamientos ni errores JS. Control [RT-01](https://github.com/alextorurdi/biblilu/actions/runs/47632309989) superado con 37 iconos. Control de regresión [RT-02](https://github.com/alextorurdi/biblilu/actions/runs/47632422953), trabajo 146027781447, artefacto 15979584256: 46 entradas y 44 títulos y Referencias uniformes en tres resoluciones, 272 destinos internos verificados, ninguna incidencia y ningún apartado básico ausente. Restaurados los ocho retornos P6 detectados durante la primera prueba. Capturas generadas por Chromium; no se declara inspección humana individual de las imágenes. La reconstrucción completa del sitio y la publicación quedan reservadas a RT-07. RT-05 es la siguiente fase, pendiente de apertura.

## RT-05 — Apertura y diagnóstico

Autorizado el inicio el 06/12/2026. Base `2a405d537114a920813b5c746f19bb40bb58a685`. Lectura de Referencias de las 44 fichas: 15 con párrafos adicionales que requieren consolidación o reordenación, residuo de borrador en Zabulón; preservar distinciones de referencias relacionadas y todos los enlaces P6. Bibliografía HTML 261, fuente APA7 223, 38 altas RT-03 no sincronizadas, catálogo legado 69. Primer cotejo de Marriner, Potts, Beaulieu y Sader. Propuestas `rt05-propuestas.md` e inventario `rt05-inventario.json`. Sin modificaciones a fichas o Atlas; pendiente aprobación de RT-05a.1–3 y RT-05b.1, y cotejo bibliográfico RT-05c.

## RT-05 — Aprobaciones

Aprobadas RT-05a.1–3, RT-05b.1, RT-05c.1–2 y RT-05d.1 el 06/12/2026. Se autoriza consolidar referencias sin eliminar destinos ni atributos P6, retirar los dos residuos en Zabulón, conservar referencias relacionadas, completar hipervínculos de Génesis, corregir Marriner y Potts y sincronizar las 38 altas. Se prepara integración reproducible con control de cobertura, destinos y paridad bibliográfica. No se modifica la rama de publicación.

## RT-05 — Integración inicial

Integración `65654de94ab1935b36aef56845d9408dade79079`, ejecución 47633993669 superada. 44 fichas, 1533 anclas reales de Génesis, 111→212 enlaces a versículos, destinos y atributos P6 preservados, 38 nuevas obras en JSON APA7 (261 en total). Eliminados residuos de Zabulón y corregidos Marriner/Potts. Las 25 diferencias previas HTML/JSON se deben únicamente al rótulo auxiliar Fuente bibliográfica. Las restantes 36 altas se sincronizan sin declarar cotejo académico exhaustivo. Se adaptan generador y controles bibliográficos; la reconstrucción con manifiesto T9 queda para RT-07, no modificar manifiestos históricos certificados. RT-05c/e: cotejo de fuentes y enlaces relacionados pendiente. Se retira el permiso de escritura del workflow tras la integración.

## RT-05 — Control de integración y continuación

Control independiente [47634172761](https://github.com/alextorurdi/biblilu/actions/runs/47634172761), trabajo 146033330142: success. 44 fichas, 212 enlaces a Génesis (111 conservados), 359 bibliográficos y retornos, 261 IDs APA7, ninguna incidencia interna, redacción fuera de Referencias idéntica, generación bibliográfica sin diferencias Git. RT-05a/b/d cerradas técnicamente en el alcance aprobado. El cotejo semántico completo de los pasajes y la reconstrucción general no se certifican. RT-05c: 23/38 obras cotejadas en metadatos fundamentales (incluye Marriner/Potts), 15 pendientes. RT-05e: 17 apartados existentes, 18 enlaces, primer lote propuesto de 12 fichas. Pendientes aprobación RT-05c.3 y RT-05e.1; ver `rt05c-cotejo-01.json` y `rt05-continuacion.md`. Sin publicar.

## RT-05c.3 y RT-05e.1 — Aprobaciones

Aprobadas el 06/12/2026. Se sustituye el enlace de Tanner en HTML, JSON APA7 y plantilla de reconstrucción, sin alterar ID, autor, título, año ni retornos. Se autoriza añadir las 28 relaciones de las 12 fichas del primer lote. Integración por lotes, sin publicación.

## RT-05c.3 / RT-05e.1 — Integración y continuación

Tanner integrado `ed7e4e47313141f4f2bd41d113008184f3661f80`; relaciones integradas `aaae4ec1b3764ac06aa6ec3dce2efb3f16d2179d` y `7183c0b7ea766133704757ccf92cf0729046ae74`. 29 fichas con relaciones, 46 enlaces previstos (28 nuevos). Control actualizado para admitir exclusivamente el enlace externo y las relaciones aprobadas. Cotejo de las 15 obras restantes completado en metadatos fundamentales; sumado al registro de 23 del lote anterior (no revalidado hoy), 38/38 con registro de contraste. Propuesta RT-05c.4: DOI oficial de Na’aman; RT-05e.2: 38 enlaces para las 15 fichas restantes. No se declaran verificadas todas las afirmaciones ni todos los pasajes bíblicos. Pendiente aprobación de ambas propuestas y resultado de control. Sin publicación.

### Control del primer lote de relaciones

Control RT-05 `47635138208` superado en `e7a99d133135cec3a4757d42a60535e82b36c649`, tras adaptar las invariantes a las dos decisiones aprobadas (Tanner y relaciones). RT-02 `47634870542` y RT-04 `47634870568` superados en el commit que completa las relaciones. No se altera producción. RT-05c.4 y RT-05e.2 pendientes de aprobación; comprobación semántica bíblica restante y cierre RT-05f pendientes.

## RT-05c.4 / RT-05e.2 — Aprobaciones

Aprobadas el 06/12/2026: sustitución del enlace de Na’aman (2014) por DOI oficial 10.2143/BIB.95.4.3186127, con conservación de ID, autor, año, título, páginas y retornos; 38 relaciones de las 15 fichas restantes. Integración en rama de revisión, sin publicación.

## RT-05c.4 / RT-05e.2 — Integración

DOI integrado en `26b76abe5a67398c7373302e704f0ebe0c400805`. Segundo lote integrado en `0319064fb1a8b54a2e2dab380e277a831ce08713` y `c93323b00733a5840db42de301aebe7ef1db4e9e`. Se amplía la invariancia de RT-05 exclusivamente a estas aprobaciones: 44 fichas con relaciones y 84 destinos, 261 obras y sus retornos preservados. Control pendiente de ejecución. Sin publicación.

## RT-05c.4 / RT-05e.2 — Control y continuación RT-05f

Control RT-05 [47635488617](https://github.com/alextorurdi/biblilu/actions/runs/47635488617) superado en `7a142fe331d799f7491de9de05ae1012ea79e3cb`, trabajo 146037542758; 44 fichas, 212 enlaces a Génesis, 359 bibliográficos, 84 relaciones. RT-02 47635456445 y RT-04 47635456449 superados. Se cierran las integraciones c.4 y e.2. Se sincronizan los estados de cotejo de 34 obras con los registros anteriores, conservando las reservas y las referencias APA. RT-05f: contraste léxico de 44 fichas contra los 1533 versículos de Génesis BES 2026, con propuestas de ampliación RT-05a.4 (gentilicios y genealogías) y RT-05a.5 (referencias geográficas relacionadas); todas las nuevas anclas comprobadas. Se mantienen pendientes la aprobación de propuestas y la revisión semántica integral de otros libros. No se afirma que la búsqueda léxica sea cotejo exhaustivo de todas las referencias. Sin publicación.

## RT-05f — Reanudación y complemento del cotejo

Verificado estado de la rama en `3067d555096f69afad4f4cfff28efcd92306ae4c`: RT-05c.4 y RT-05e.2 integradas y controles superados; no repetir cambios. Continúan pendientes a.4 y a.5. Segunda pasada de 31 gentilicios sobre 1533 versículos BES: se detectan cuatro menciones femeninas adicionales de Cananeos (Gn 28:1,6,8; 46:10), con anclas comprobadas. Propuesta RT-05a.6 registrada en `rt05f-cotejo-gentilicios.json` y `rt05f-propuestas.md`. No se modifica ninguna ficha. Se propone RT-05f.1, reserva explícita del cotejo semántico extragenésico para incorporación de los demás libros. Pendiente aprobación editorial de a.4–6 y alcance de cierre. No se publica.

## RT-06 — Prediagnóstico técnico mientras RT-05 espera aprobación

Verificada la rama en `95888a131081236df63ea5fff5e661852b15df40`: no constan aprobaciones adicionales de a.4–6 y f.1. Se adelanta diagnóstico estático sin alterar fichas, datos operativos ni recursos. 46 modales de Tribus (44 principales y 2 remisiones); 47 entradas de fuente y registro maestro debido a redirección histórica `tribus/amorreo`. 17 cuerpos con Markdown literal, 27 antiguos RT-03, cinco con residuos por patrón. Propuestas preliminares de homogeneización, identidad canónica, sincronización y controles en `rt06-prediagnostico.md` y `rt06-prediagnostico.json`. No se abre formalmente RT-06 ni se cierra RT-05; no se publica.

## RT-05a.4–6 / RT-05f.1 — Aprobación e integración

Aprobadas las cuatro decisiones. Se integran 20 nuevos destinos en ocho fichas, preservando todos los enlaces y atributos previos. Moabitas y Sidonios distinguen expresamente la referencia geográfica relacionada. Se aprueba la reserva de cotejo contextual extragenésico al incorporar cada libro; no se certifica lectura íntegra de las obras. Control final pendiente.

## RT-05 — Cierre definitivo de fase

Cerrada editorial y técnicamente el 06/12/2026, candidato `e0b1eeae674a395337aeba77fb05e2d82e31069c`. Aprobadas e integradas las decisiones a.4–6 y f.1: 20 nuevos destinos, total 232 enlaces a Génesis, 44 fichas, 261 obras sincronizadas, 359 enlaces bibliográficos y 84 relaciones. Controles RT-02 47648065053, RT-04 47648065038 y RT-05 47648065083 superados, regeneración bibliográfica sin diferencias, cero incidencias internas. Reserva extragenésica aprobada; no se declara lectura íntegra de las fuentes ni reconstrucción integral de la web. Sin publicación.

## RT-06 — Apertura

Autorizada tras cierre RT-05. Se adopta el inventario del prediagnóstico como punto de partida: 44 modales principales, 2 remisiones visibles y redirección histórica Amorreo; 597 registros modales globales. Se formalizan propuestas RT-06a–c de contenido, diseño, remisiones y sincronización, y control RT-06d. Pendientes de aprobación las propuestas de integración. No se alteran recursos operativos ni la edición pública.

## RT-06a–c — Aprobaciones

Aprobadas RT-06a, RT-06b y RT-06c. Se integra el modelo de introducción literal, título y transliteración, acceso a ficha y Atlas según estado real, remisiones canónicas y sincronización de fuentes y registro maestro. Se conservan las 47 rutas históricas y los 597 registros modales, así como las menciones preexistentes y las categorías ajenas a Tribus. Se distingue contenido íntegro de fuente de la introducción modal. Se prepara control estático y visual RT-06d. Sin publicación.

## RT-06a–c — Integración

Integración automatizada 47667212607 superada, commit `01d658a930eab50945f579b9c60362ae9808145b`. Actualizados datos modales, fuente íntegra y registro maestro; controlador JS idéntico en assets/docs. Se desactiva permiso de escritura del workflow. Se inicia RT-06d: control estático independiente, regresión RT-05 y pruebas Chromium de las 46 ventanas en tres resoluciones, disparadores reales donde existan y fixtures identificados para las entradas sin mención enlazada. Pendiente resultado.

## RT-06d — Control y cierre

RT-06 cerrada técnica y editorialmente en el alcance aprobado. Candidato controlado `b53301c3ad492dd93ebc4a1446b305de85c469e1`, integración `01d658a930eab50945f579b9c60362ae9808145b`, control [47667400864](https://github.com/alextorurdi/biblilu/actions/runs/47667400864), trabajo 146138423842, artefacto 15994777725. Control estático y regresión RT-05 superados; 44 modales principales, 2 remisiones visibles, 47 rutas fuente y registro, 597 modales totales, 232 enlaces de referencia y 84 relaciones. Chromium en 320/390/1280 px: 46 modales por tamaño, 36 disparadores reales y 10 enlaces de prueba inyectados solo en navegador; cierre/Escape/foco, acceso a ficha y Atlas, estado Levitas/Zuzitas, remisiones y regresión de Onomástico/Lugares correctos, sin errores JavaScript ni desbordamiento. Capturas automáticas, no inspeccionadas individualmente. Los diez registros sin disparador real en escenas se conservan; revisar cobertura en RT-07, sin confundir referencias con menciones ni modificar escenas sin decisión editorial. Reconstrucción integral y publicación pendientes de RT-07. No se publica.

## RT-07 — Apertura y candidato preliminar

Autorizada la preparación de RT-07. Base pública `48a0b5480fe36d775817e5957a9ab7b6c5ff307d`, candidato de revisión `11405a5ffda911b87250ca3aebedf6f645886694`, sin divergencias de main. Se preservan las escenas BES 2026 byte a byte; preparación de reconstrucción T9/PA-09a–e en worktree separado y aplicación del diff de docs entre commits inmutables. Se valida inventario de blobs completo, metadatos seleccionados y cobertura de enlaces reales, diferenciando incidencias nuevas/preexistentes. Se repiten controles RT-01,02,04,05,06. No se activa publicación ni se modifican escenas. Pendientes resultados y decisiones de cobertura.

### Primer ensayo de RT-07

Reconstrucción de 932 archivos superada en 47681723699, 52 archivos docs modificados (sin escenas), 7 metadatos comprobados. El auditor inicial confundió seis rutas históricas de redirección de capítulos con las 34 escenas; se corrige el recuento distinguiendo rutas con versículos y rutas sin versículos, sin modificar datos ni relajar controles de 1533 versículos/260 notas/261 llamadas. Se repite el control integral.

### Criterio preliminar de cobertura RT-07a

Se registra diagnóstico contextual de las diez ventanas sin disparador real y propuesta de conservar enlaces de personas y lugares, facilitar navegación relacionada y corregir el destino geográfico de Sidón en Gn 10:19. No se aplican cambios sin aprobación. Preparación de activación del constructor y verificador público reservada a candidato final de RT-07. Ver `rt07-cobertura-propuestas.md`.

## RT-07 — Control preliminar y propuestas

Control [47681851572](https://github.com/alextorurdi/biblilu/actions/runs/47681851572) superado en `c08dd0c91f4dc9c555a8aa38514bd0e9ce074c23`, trabajo 146184491601. Reconstrucción 932/932, 52 cambios docs, siete metadatos; 34 escenas y seis rutas históricas preservadas, 1533 versículos, 260 notas, 261 llamadas; 681 HTML y 22359 destinos estáticos comprobados, sin incidencias. Regresiones RT-01/02/04/05/06 superadas. Cotejo léxico: 13 gentilicios directos sin enlace y tres «caldeos» contenidos en enlace a Ur. Propuestas RT-07a.1 (13 enlaces), RT-07a.2 (Sidón geográfico Gn10:19), RT-07a.3 (11 accesos relacionados en modales). Aprobación pendiente. Se registra `rt07-control-preliminar.json`, reservas y propuestas; no se declara candidato final ni se publica. No inspección individual de capturas, enlaces externos no certificados. Constructor ordinario y verificador público necesitan adaptación al candidato definitivo.

## RT-07a — Aprobación editorial (06/12/2026)

Aprobadas RT-07a.1 (13 enlaces), RT-07a.2 (Sidón geográfico, Gn 10:19) y RT-07a.3 (11 accesos relacionados). Integración y controles definitivos pendientes. No se autoriza publicación. Mantener texto BES, notas y demás enlaces; conservar las tres menciones de Ur de los caldeos y las remisiones canónicas.

## RT-07 — Cierre de prepublicación (06/12/2026)

Integradas las 25 intervenciones aprobadas: 13 gentilicios, corrección geográfica de Sidón en Gn 10:19 y 11 accesos relacionados. Candidato de contenido b27536a6cd9036554279c5cada38067e65918e31; candidato técnico certificado fe441df979694b4e93e0e484064dc20e7b339472. Base pública 48a0b5480fe36d775817e5957a9ab7b6c5ff307d, sin divergencia. Control definitivo [47683966769](https://github.com/alextorurdi/biblilu/actions/runs/47683966769), trabajo 146191209251, artefacto 16002640454. Todos los pasos superados. Reconstrucción 932/932, 61 archivos web modificados, 7 metadatos; 34 escenas, 6 redirecciones, 1533 versículos, 260 notas, 261 llamadas, 681 HTML y 22372 destinos internos comprobados, cero incidencias y entradas sin resolver. Reversibilidad exacta de cambios de escenas. Únicas excepciones léxicas: Ur de los caldeos (Gn 11:28,31;15:7). Regresiones RT-01/02/04/05/06 superadas; 46 modales y 11 accesos relacionados reales comprobados a 320/390/1280 px, 33 pruebas de accesos, cero errores JS o desbordamientos registrados. Constructor ordinario comprobado, verificador público adaptado sin modificar manifiestos históricos; verificación real del despliegue pendiente de publicación. Capturas no inspeccionadas individualmente, disponibilidad de fuentes externas no certificada, cobertura limitada a patrones auditados. RT-07 cerrado en prepublicación; publicación NO autorizada. Mantener main intacta hasta autorización expresa.

## RT — Publicación y cierre definitivo (06/12/2026)

Publicación expresamente autorizada por el editor. Integración fast-forward en main de 1577519f9b70f3602a8ce7337bb107cbba0a856a, base anterior 48a0b5480fe36d775817e5957a9ab7b6c5ff307d. Correcciones exclusivamente de infraestructura: historial completo y dependencias Python 3.12, beautifulsoup4 4.13.4 y playwright 1.51.0 en workflows de producción; último commit técnico 429c5994ca311ae18605ef21e128f1cb313050f1. Validación consolidada [47684949163](https://github.com/alextorurdi/biblilu/actions/runs/47684949163) success. Verificación pública [47684954188](https://github.com/alextorurdi/biblilu/actions/runs/47684954188) success, trabajo 146194279311. HTTP: 795/795 archivos coincidentes por SHA-256, 681 HTML, 35 imágenes muestreadas, cero errores. Chromium público a 390 y 1280 px: 34 escenas, 1533 versículos, 260 notas, 261 llamadas, 34 barras flotantes, 100 enlaces de navegación, 44 páginas por resolución, cero errores HTTP/JS. La API Pages al inicio indicaba errored, aunque la entrega pública real posterior coincide con el candidato; no se certifica normalización administrativa del estado Pages. Se mantienen reservas de prepublicación sobre inspección individual de capturas, fuentes externas y alcance del cotejo léxico. RT queda cerrada editorialmente y con publicación efectiva comprobada en el alcance descrito. No se altera docs ni contenido editorial aprobado con este registro.
