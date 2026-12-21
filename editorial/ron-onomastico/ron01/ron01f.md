# RON-01f · Hebreo, transliteración y ortografía

21 de diciembre de 2026 · Candidato documental pendiente de aprobación · Sin publicación

## Resultado

Se asignó a cada uno de los 325 identificadores un pasaje de control de Génesis, un código léxico, la grafía observada en ese pasaje, el lema y una transliteración latina propuesta. Se usan 148 versículos de control y 300 códigos distintos. Los 325 registros incluyen 322 principales y tres remisiones. Se registran por separado Israel, Edom, Benoni y Zafnat-panea. Los nombres españoles incorporan las decisiones de RON-01c y RON-01d. Siguen vigentes Timna (hija de Seir) y Timna (concubina de Elifaz). No se toca la navegación de las jefaturas.

En la base hay 38 cuerpos con caracteres hebreos y 239 con la palabra «Etimología». Ninguna de las 325 entradas tiene transliteration cumplimentado en el catálogo fuente. La presencia de hebreo dentro de la prosa no demuestra que sea el nombre de la ficha. Puede tratarse de una raíz, una comparación o una forma distinta.

La verificación coteja la presencia del código en el versículo, la forma del diccionario, los identificadores, la normalización Unicode y las coincidencias de búsqueda. No certifica todas las vocalizaciones, etimologías ni todas las apariciones del nombre en el libro. El control filológico individual de RON-03 y el control de menciones de RON-05 siguen pendientes.

## Criterios propuestos

1. **RON-01f.1** Aplicar el modelo de Lugares RL-01e.6. Preservar el título español y sus descriptores. Mostrar la transliteración en cursiva y tamaño secundario en el índice y como subtítulo en ficha y modal. Reservar la grafía hebrea vocalizada para Etimología cuando corresponda. En remisiones, usar la forma de la voz remitida. Varona corresponde al sustantivo común de Gn 2:23, no a un segundo nombre propio de Eva. Faraón es título.
2. **RON-01f.2** Adoptar la matriz como base de trabajo. Usar minúsculas, Unicode NFC y distinciones como ʾ/ʿ, ḥ/ḵ, š/ś, ṣ y ṭ. Mantener la diferencia entre forma léxica y forma contextual. Para los doce colectivos de Gn 10 y 25:3 usar la forma plural atestiguada. Para Fúa, Sabta y Débora se ha priorizado la grafía del pasaje. Revisar la vocalización individualmente en RON-03. Las formas alternativas se buscarán junto a la principal sin crear nuevas fichas.
3. **RON-01f.3** Conservar los resultados múltiples y prioritariamente mostrar coincidencias exactas. Admitir en el buscador la forma académica y una clave tolerante a diacríticos, ʾ, ʿ, guiones y espacios, con ə → e. Las 300 transliteraciones distintas generan 20 grupos con repetición exacta y 23 con la clave simplificada. No fusionar por coincidencia ni cambiar los identificadores. Mantener homónimos diferenciados por familia.
4. **RON-01f.4** Corregir Acán hijo de Ezer (Gn 36:27). La ficha usa עָכָן, con kaf. El pasaje tiene עֲקָן y el lema H6130 es עָקָן, con qof. Proponer *ʿāqān* como subtítulo, conservar Acán y retirar de esta ficha la asociación con «turbación» hasta que tenga respaldo para este nombre.
5. **RON-01f.5** Corregir Disón hijo de Aná. La ficha emplea דִּישָׁן, que corresponde a Disán. En Gn 36:25 se atestigua דִּשֹׁן, H1787, con lema דִּישׁוֹן, *dīšōn*. Reservar *dīšān* para Disán. En 36:26 el testimonio consultado presenta דִישָׁן, H1789. La BES y P5-GEN-01 atribuyen los cuatro hijos a Disón hijo de Seir. Documentar la divergencia, conservar esa decisión y no reasignar filiaciones ni enlaces.

## Casos que requieren preservar la distinción

| Entrada | Forma de referencia | Propuesta | Gn |
|---|---|---|---|
| Zera hijo de Simeón | צֹחַר | ṣōḥar | 46:10 |
| Zera hijo de Judá | זֶרַח | zeraḥ | 38:30 y 46:12 |
| Zera hijo de Reuel y Zera padre de Jobab | זֶרַח | zeraḥ | 36:13 y 36:33 |
| Seba hijo de Cus | סְבָא | səḇāʾ | 10:7, primera mención |
| Seba hijo de Raama | שְׁבָא | šəḇāʾ | 10:7, segunda mención |
| Hadad hijo de Ismael | חֲדַד | ḥăḏaḏ | 25:15 |
| Hadad rey de Edom | הֲדַד | hăḏaḏ | 36:35 |
| Heber hijo de Sala | עֵבֵר | ʿēḇer | 10:21 |
| Heber hijo de Bería | חֶבֶר | ḥeḇer | 46:17 |

## Fuentes y reproducción

Se reutilizan las revisiones fijadas en HOM-01c.1. [Open Scriptures Hebrew Bible, Génesis](https://github.com/openscriptures/morphhb/blob/6a5db284c715c18b239422e57bb89684e6a19f00/wlc/Gen.xml) y [HebrewLexicon, HebrewStrong](https://github.com/openscriptures/HebrewLexicon/blob/21c9add13bc727d3a951361778e97e3ff7afd1ce/HebrewStrong.xml). El texto WLC es de dominio público. El etiquetado de Open Scriptures se atribuye a sus colaboradores bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Se han seleccionado formas, separado prefijos y retirado acentos de cantilación y signos auxiliares. La matriz conserva las diferencias de vocalización del pasaje y el lema. Las transliteraciones son propuestas editoriales.

Contrastes complementarios en Bible Hub, [Gn 10:7](https://biblehub.com/text/genesis/10-7.htm), [36:25](https://biblehub.com/text/genesis/36-25.htm), [36:26](https://biblehub.com/text/genesis/36-26.htm), [36:27](https://biblehub.com/text/genesis/36-27.htm), [46:10](https://biblehub.com/text/genesis/46-10.htm) y [46:12](https://biblehub.com/text/genesis/46-12.htm).

La matriz ron01f.json contiene una fila por ficha. El informe ron01f-control.json enumera las coincidencias de búsqueda. Con Node 20 o posterior y el historial de Git disponible, ejecutar `node editorial/ron-onomastico/ron01/ron01f.mjs`. Para usar copias locales exactas, añadir como argumentos Gen.xml y HebrewStrong.xml, en ese orden. El verificador no escribe en el sitio.
