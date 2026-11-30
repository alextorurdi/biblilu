# BIBLILU · Génesis 25–50 · P5: recursos documentales y gráficos

**Estado 30/11/2026: cerrada editorial y técnicamente en versión de revisión; no publicada.** Base validada P4: `13f3236305e75cbc4206073789ceb17cb00dedc1`. No se modifica data/, assets/ ni docs/; los recursos definitivos y su publicación se reservan a la integración aprobada.

## Inventario y primer lote

| Lote | Alcance | Resultado de arranque |
|---|---:|---|
| P5.1 Genealogías | 34 altas personales | 1 lámina horea; 2 descartadas; visor generado y validado por Actions; revisión visual pendiente |
| P5.2 Lugares | 31 | 20 puntos; 2 sin punto por decisión; 6 sin punto propuesto; 1 región y 2 ríos pendientes de geometría |
| P5.3 Tribus | 17 | 17 criterios regionales documentados; sin geometrías aprobadas |
| P5.4 Imágenes | 53 | inventario de candidatas; selección y licencias pendientes |

Datos: [inventario](p5-genesis-25-50/inventario.json), [genealogías](p5-genesis-25-50/genealogias-propuestas.json), [lugares](p5-genesis-25-50/lugares.json), [GeoJSON](p5-genesis-25-50/lugares.geojson), [tribus](p5-genesis-25-50/tribus.json), [imágenes](p5-genesis-25-50/imagenes.json).

## Criterios

- Decisión del editor 30/11/2026: descartar las láminas de los Reyes de Edom y de las Familias vinculadas a los patriarcas. Conservar solo [Seir y los horeos](p5-genesis-25-50/horeos.svg) como recurso complementario; no conectar a Adán. Las fichas y relaciones textuales permanecen intactas.
- No fusionar Zera padre de Jobab con Zera hijo de Reuel ni Potifera con Potifar. La sucesión política no constituye filiación. P5-GEN-01 resuelta por el editor el 30/11/2026: alta Disón (hijo de Aná), conservar título e ID Disón (hijo de Seir), reasignar Gn 36:25 al nuevo ID y atribuir Gn 36:26 al hijo de Seir. Se mantienen ambas identidades independientes y los cuatro hijos enlazados al hijo de Seir. Se amplía el catálogo P4 a 139 fichas sin reabrir las demás decisiones; control integral de la rectificación superado.
- Los 17 puntos P4 reproducen las coordenadas entregadas, en orden longitud/latitud; las 20 filas originales corresponden a 19 IDs. Belén/Efrata comparten marcador. Esec y Sitna carecen de punto. Hipótesis y referencias regionales deben distinguirse visualmente; no son fronteras ni ubicaciones exactas. Se añaden tres propuestas documentadas P5 para Bosra, Dotán y Ramesés, diferenciadas de lo aportado en P4; las nueve fichas restantes cuentan con propuesta documentada: seis sin marcador puntual, Edom regional y dos cursos fluviales pendientes de geometría.
- Mantener separado el Atlas de Pueblos histórico (27 pueblos) de las futuras 17 fichas. No convertir ubicaciones regionales en polígonos ni asignar territorio compacto a Leví. Las propuestas tribales requieren fuentes y revisión.
- Preferir imágenes CC0 cuando existan; verificar autor, licencia, fuente, especie/identificación y archivo, sin reutilizar imágenes de terceros sin permiso. Las recreaciones deben rotularse. No se incorporan imágenes de seres sobrenaturales. Tof: tambor de marco sin sonajas necesarias. La Escalera de Jacob requiere tratamiento de visión, no de objeto arqueológico.
- Imágenes narrativas y distribución por escenas: P6. Mantener ambos visores y recursos históricos intactos.

## Reanudación

Ejecutar el nuevo generador de revisión P5 y los controles integrales P4/P5; extraer y verificar geometrías del Jaboc y del Nilo, resolver representación regional de Edom y preparar la capa tribal conforme a sus criterios; seleccionar recursos visuales con licencia comprobada. Integrar en visores de revisión y ejecutar pruebas antes de declarar P5 cerrada. La estructura de esta matriz es una propuesta de trabajo, no una aprobación gráfica.

**Validación P5-GEN-01:** [GitHub Actions 46376082061](https://github.com/alextorurdi/biblilu/actions/runs/46376082061) — OK, 139 fichas, 142 páginas, 3.233 enlaces locales y 29 nodos SVG; sin cambios en data/, docs/ ni assets/.

**Redacción definitiva P4-ALT-139 (30/11/2026):** el editor sustituye la redacción de Disón (hijo de Aná), con las citas de Strong y Brown et al. Se mantiene el ID y la resolución genealógica P5-GEN-01; nueva validación textual superada mediante Actions 46379090001.

## Continuación 30/11/2026

- P5.1: `scripts/build_genesis_p5.py` incorpora la lámina al visor copiado de P4; 29 nodos, 28 nuevos y Aholibama reutilizada, 27 filiaciones, 1 relación de hermandad no convertida en filiación. Comprobados datos de origen y ausencia de colisiones por inspección programática del repositorio. Ejecución Python y nueva validación P4 superadas en Actions 46379090001; revisión de navegador pendiente.
- P5.2: documentados los 9 registros restantes; 20 puntos anteriores intactos. Seis propuestas sin punto, una representación regional y dos cursos fluviales pendientes. Fuente nueva propuesta: MacDonald (2000), pp. 187–191; no altera la bibliografía consolidada P4.
- P5.3: 17 criterios geográficos y cronológicos registrados en tribus.json, sin adoptar fronteras ni coordenadas nuevas como aprobadas. La distribución de Josué no se presenta como contemporánea a Génesis.
- P5.4: 53 candidatas aún pendientes de selección y licencias. No se publica contenido ni se altera la web histórica.

## Control automatizado P5.1 y P4-ALT-139

[Actions 46379090001](https://github.com/alextorurdi/biblilu/actions/runs/46379090001) — resultado success. Base b052a0a, rama 435e859, merge de prueba 7071b65. 139 fichas, 142 páginas, 3.236 enlaces locales, 29 nodos en lámina (28 nuevos), 31 lugares y 17 criterios tribales comprobados. [Visor ZIP](https://github.com/alextorurdi/biblilu/actions/runs/46379090001/artifacts/15357542033), caduca el 07/12/2026. No se modificaron data/, docs/ ni assets/. La validación técnica no equivale a aprobación visual ni cartográfica; siguen pendientes geometrías, imágenes y revisión de navegador.

## Recursos documentales mediante Actions — 30/11/2026

[Actions 46379495369](https://github.com/alextorurdi/biblilu/actions/runs/46379495369), PR #40: 18 búsquedas taxonómicas para 10 fichas, 0 errores de consulta, 54 candidatos con metadatos de licencia en [artefacto](https://github.com/alextorurdi/biblilu/actions/runs/46379495369/artifacts/15357482789); 36 transcritos del log en [registro durable](p5-genesis-25-50/candidatos-biologicos-actions.json). Resultados de búsqueda no equivalen a identificación o selección; hay coincidencias irrelevantes. Quedan 43 fichas sin preselección y las 53 sin selección final. Natural Earth devolvió 12 elementos del sistema fluvial del Nilo, incluidos dos MultiLineString denominados Nile; no devolvió el Jaboc por nombre. No se adopta geometría hasta recortar y revisar el Nilo y obtener una fuente alternativa para el Jaboc. No se modificaron data/, docs/ ni assets/. Las dos PR de revisión permanecen abiertas, no se han fusionado ni publicado. El acceso a Actions y a las fuentes externas consultadas quedó comprobado.


## Continuación aprobada — revisión cartográfica y selección documental (30/11/2026)

- P5.1: navegador Chromium OK; 29 nodos en la lámina horea y navegación a fichas comprobada, incluida la de Disón hijo de Aná. No equivale a inspección visual editorial.
- P5.2: 20 puntos conservados; 2 ausencias de marcador decididas, 6 propuestas sin punto, Edom como rótulo regional, 2 cursos modernos propuestos. Nilo: Natural Earth, 2 tramos y 418 vértices; Jaboc: relación OSM 10323868, 13 tramos y 1.357 vértices, ODbL 1.0. Los fallos Overpass (502 y timeout) se resolvieron por API oficial. El generador reproducible se conserva en scripts/build_genesis_p5_cartografia.py; la geometría resultante está en el artefacto, no en main. No inferir vados ni cauces antiguos.
- P5.3: 19 anclajes de rótulo regional de 16 tribus; Leví sin territorio compacto. No son fronteras o lugares arqueológicos. Fuente de revisión: [tribus-rotulos-propuestos.geojson](p5-genesis-25-50/tribus-rotulos-propuestos.geojson). No se modifican los recursos publicados.
- P5.4: Actions 46380421056, 45 consultas, 93 candidatos en artefacto, 31 de 42 fichas con coincidencias; Actions 46381482261, 45 consultas completadas, 109 candidatos (58 Commons y 51 Met), 32 fichas. Los resultados de los tres lotes automáticos abarcan 51 IDs distintos, pero incluyen coincidencias irrelevantes. Error 410 del Met resuelto migrando la búsqueda a v1.1; un 403 para perfume (alternativas Commons disponibles). Registro de candidatos conservado. [Preselección documental específica](p5-genesis-25-50/propuesta-imagenes.json): 51 imágenes concretas para 49 fichas, incluidas propuestas alternativas de identificación o complementarias. Cilicio: tejido de pelo de cabra de Timna como analogía, no prenda de duelo demostrada. Pendientes de propuesta pertinente: Piel animal, Sangre, Majano; Escalera de Jacob se propone reservar a P6 por ser visión. 0 imágenes aprobadas o integradas; verificar archivo, autor, licencia, fecha, identidad, pertinencia y calidad visual individualmente.
- Cartografía: [Actions 46381889044](https://github.com/alextorurdi/biblilu/actions/runs/46381889044) success tras sustituir un falso positivo del control de enlaces por análisis HTML; pruebas de navegador, estructura y conservación de la web publicada OK. [ZIP de revisión cartográfica](https://github.com/alextorurdi/biblilu/actions/runs/46381889044/artifacts/15358847973). [Galería de candidatos](https://github.com/alextorurdi/biblilu/actions/runs/46381482261/artifacts/15359530645): galeria.html y metadatos; miniaturas remotas, no es la galería definitiva de la preselección. Artefactos temporales hasta 07/12/2026. PR #41, #42, #43 de revisión no fusionadas en esta intervención; generador y GeoJSON de rótulos copiados a main como fuentes editoriales.
- Reanudar: comprobar individualmente las 51 propuestas, completar tres fichas sin candidato adecuado, decidir la reserva de Escalera de Jacob, materializar galería y fuentes finales; revisar visualmente genealogía y mapa (incluida geometría de ríos y etiquetas) y resolver aprobaciones editoriales antes de declarar P5 cerrada. P9 permanece reservada. Ningún cambio en data/, docs/ ni assets/.


## Consolidación de la propuesta P5 — 30/11/2026

- **P5.1:** lámina horea, 29 nodos, 27 filiaciones. Se corrigieron los colores conforme a la leyenda y el contraste de selección. [Actions 46396746977](https://github.com/alextorurdi/biblilu/actions/runs/46396746977): OK; fuentes corregidas en main, sin modificar la web pública.
- **P5.2 y P5.3:** 20 puntos, Edom regional, 2 ríos modernos de referencia y 19 rótulos para 16 tribus; Leví sin territorio compacto. [Instantánea fluvial con licencias y procedencia](p5-genesis-25-50/rios-modernos-propuestos.geojson) incorporada a main. Los controles del mapa y enlaces en Chromium han pasado en Actions 46396746977. [Actions 46402243469](https://github.com/alextorurdi/biblilu/actions/runs/46402243469) obtiene además costas y lagos vectoriales de Natural Earth (dominio público), sin altimetría, para lectura de detalle.
- **P5.4:** [selección visual propuesta](p5-genesis-25-50/seleccion-visual-propuesta.json) de 54 imágenes para 52 fichas, no aprobadas definitivamente. Se mantienen los bytes inspeccionados de 50 propuestas iniciales (cinco descargas posteriores tenían diferente SHA-256), y se añaden Piel animal, Sangre, Majano y Polvo. Majano: Avner, U. (2023). Prehistoric cult sites along the desert roads. Religions, 14(12), 1472, figura 39. https://doi.org/10.3390/rel14121472, CC BY 4.0. Escalera de Jacob: propuesta de reserva narrativa a P6. Las imágenes no se identifican con objetos particulares de Génesis; distinguir ejemplos modernos, analogías y reconstrucciones. En la tercera galería se descargaron 98 de 99 candidatos; la incidencia HTTP 429 de una alternativa de Polvo queda superada por el nuevo candidato verificado (Kevin Jones, CC BY 2.0).
- **Paquete de revisión local**: BIBLILU_P5_revision_consolidada.zip, 792 archivos, SHA-256 1151436df8360c4a330cf8f74b2f6e09d5c74e5c98a1135fc747793ca92bb980; incluye las 54 miniaturas con integridad verificada, galería con fuentes, visores y base vectorial alternativa. El índice y los enlaces a las 52 fichas están comprobados. La nueva conmutación relieve/contornos del ZIP no ha podido ejecutarse en Chromium local por restricción administrativa (ERR_BLOCKED_BY_ADMINISTRATOR); los visores de origen sí pasaron Chromium en Actions. No confundir contornos vectoriales con relieve de alta resolución. Las imágenes originales de revisión se conservan en los artefactos 15360220884, 15368215689 y 15370736124, de disponibilidad temporal; el registro de fuentes y hashes es permanente.
- **Estado:** propuesta consolidada pendiente de aprobación editorial de los cuatro lotes y de la excepción Escalera de Jacob. P5 sigue abierta, no se inicia P6 ni se publica. Ningún cambio en data/, docs/ ni assets/ de la web publicada. Las PR de revisión no se fusionaron; se conservaron las fuentes editoriales validadas en main.

## Aprobación editorial expresa — 30/11/2026

El editor aprueba P5-AP-01 a P5-AP-05: lámina horea, Lugares, representación regional de tribus, 54 imágenes para 52 fichas y reserva de Escalera de Jacob para P6. [Acta](p5-genesis-25-50/aprobaciones.json). No quedan decisiones editoriales P5 pendientes. La integración reproducible de los bytes aprobados y los enlaces comunes se comprueba en una salida de revisión; no se publica. P6 se inicia con los recursos y cortes aprobados, sin reabrirlos. El cierre técnico se registra por separado.

## Cierre P5 — 30/11/2026

Las cinco decisiones están aprobadas. [Actions 46407740783](https://github.com/alextorurdi/biblilu/actions/runs/46407740783) comprueba la integración aislada: 54 imágenes con SHA-256 exacto en 52 fichas, 48 enlaces de Lugares/Tribus a la cartografía común de revisión, visor genealógico aprobado y 874 anclas BES. [Archivo permanente](https://github.com/alextorurdi/biblilu/tree/f080395e434c04d698aaff0730785c8a2fbc4de8/editorial/p5-genesis-25-50/archivo-aprobado): 54 PNG y atribuciones, commit f080395e434c04d698aaff0730785c8a2fbc4de8, rama editorial independiente; [control de archivo](https://github.com/alextorurdi/biblilu/actions/runs/46407927271) correcto. No depende de la caducidad de los artefactos. P5 cerrada en versión de revisión, sin publicación ni alteraciones en data/, docs/ o assets/ de main; la integración en el pipeline definitivo y el despliegue se reservan a P8–P9. [Continuar P6](fase6-genesis-plan-y-seguimiento.md).
