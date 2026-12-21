# RON-01a y RON-01b · Identidades y cobertura

21 de diciembre de 2026 · Rama de trabajo editorial · Sin publicación

## RON-01a · Cuatro acuerdos aprobados y fase cerrada

1. Mantener provisionalmente 322 principales y 3 remisiones. No personificar las jefaturas excluidas en P3.
2. Asignar Gn 23:8 al padre de Efrón. En la ficha del hijo de Simeón retirar solo el retorno y la mención computable. Conservar su explicación de los homónimos con la cita de contraste y Gn 46:10 como mención propia.
3. Enlazar asurim, letusim y leumim en Gn 25:3 sin recapitular sus menciones ni modificar mayúsculas.
4. Cotejar Amrafel/Amrafael, Asquenaz/Askenaz, Put/Fut, Pérez/Fares, Zimrán/Zimram y Zera/Zara. Mantener el tratamiento contextual de Zera en Gn 36:13,17,33, 38:30 y 46:10,12. La aprobación no conlleva cambios automáticos de título.

El candidato reproducible de RON-01a se aplica en memoria sobre 55e927d1037f1be7ce9a945cff46cfb7e5417c4a. Cubre dos escenas, una ficha, el catálogo, el registro y las ventanas modales. Se conserva el texto de ambas escenas. En cada JSON se elimina exclusivamente la mención de Gn 23:8 del hijo de Simeón. Las 2.114 referencias iniciales pasan a 2.113 en el candidato. Los enlaces personales de las escenas pasan de 2.001 a 2.004. Integración física y regeneración reservadas a RON-06. La matriz de RON-01a se conserva como evidencia previa.

## RON-01b · Resultado del cotejo

Las 325 entradas tienen textos diferentes tras normalizar espacios y Unicode. Los 24 nombres base repetidos agrupan 51 fichas y 31 parejas. Hay 22 grupos de dos, uno de tres (Uz) y uno de cuatro (Seba). La matriz detalla sus referencias, identificadores y vínculos genealógicos. La coincidencia de nombre por sí sola no acredita una duplicidad. Las 3 remisiones mantienen destino único.

Se cotejaron 326 nodos y las referencias internas de 141 familias. Los 270 nodos personales tienen ficha y retorno coherente de identificadores. De las 52 principales sin persona asociada, nueve coinciden con nodos colectivos. Las otras 43 requieren valorar la cobertura del visor en RON-04, sin presuponer que tengan que aparecer en él. Los 56 nodos sin ficha personal se distribuyen en 21 grupos anónimos, cuatro individuos sin nombre, 19 colectivos y 12 jefaturas. Sin altas automáticas.

## Propuestas pendientes

1. **RON-01b.1** Mantener las 322 principales y las 3 remisiones. Ninguna fusión ni alta está justificada por este cotejo. Examinar los 24 grupos en RON-01c. Mantener separadas mientras se estudian las dos Timna, los dos Zera de Edom y las identificaciones propuestas entre las esposas de Esaú (Ada y Basemat hija de Elón, Mahalat y Basemat hija de Ismael, Judit y Aholibama).
2. **RON-01b.2** En Gn 10:4 (Quitim y Dodanim) y 10:13–14 (Ludim, Anamim, Lehabim, Naftuhim, Patrusim, Casluhim y Caftorim), conservar las fichas y el carácter colectivo del nodo del visor. Proponer un acceso contextual entre ambos con explicación de su lugar en la genealogía, sin afirmar individualidad histórica. Estudiar en RON-01e y comprobar después en RON-04. Son casos distintos de los tres de Gn 25:3.
3. **RON-01b.3** Resolver por contexto los enlaces familiares. El primer párrafo familiar de Efrón contiene Zohar sin enlace explícito y el de Jobab rey de Edom contiene Zera. El diccionario familiares.json, aplicado por app.js, los dirige por defecto al hijo de Simeón y al hijo de Reuel. Proponer destinos explícitos zohar-heteo y zera-padre-de-jobab respectivamente, sin alterar los enlaces válidos de hermanos de la familia de Simeón ni descendientes de Reuel. Esta observación procede de la lectura del HTML y del algoritmo. Verificar en navegador al integrar.
4. **RON-01b.4** Alinear el rótulo del nodo hadar_i con «Hadad (hijo de Ismael)» de Gn 25:15 y conservar Hadar como variante de búsqueda. Distinguir al rey Hadad de Gn 36:35–36 y al rey Hadar de Gn 36:39. Mantener los identificadores históricos y comprobar las láminas y el buscador.

Reproducción desde la raíz con Node y la revisión de base disponible mediante `node editorial/ron-onomastico/ron01/ron01b.mjs`. La prueba no escribe en docs ni data. Los resultados detallados se encuentran en ron01b.json.
