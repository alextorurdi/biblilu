# HOM-MENCIONES — Registro editorial

## HOM-00 — Apertura e inventario (2026-12-09)

Base pública RIM cerrada 3e6be65; rama revision-hom-menciones. Acuerdo opción C RIM-05d.4 recuperado literalmente. Inventario individual de 156 registros (143 principales, 13 remisiones, 155 modales), paridad de listas fuente/maestro/modal; 774 valores históricos (671 exactos Gn, 16 complejos Gn, 87 extragenésicos), 850 retornos de catálogo. Lectura directa de 34 escenas, 1533 versículos y 262 notas: 720 enlaces de texto, 35 enlaces de nota asociados, 700 pares entrantes; 44 sin mención exacta y 15 menciones exactas sin entrante. Sin IDs desconocidos ni notas con enlaces sin anclaje. Cotejo semántico y original, HTML individual y decisiones pendientes. HOM-00.1–7 propuestas para aprobación, no cambios de contenido ni publicación.

## HOM-00 — Cierre definitivo (2026-12-09)

Aprobación expresa HOM-00.1–7 íntegra; plan y criterios cerrados, sin propuestas pendientes. Se abre HOM-01 para matriz unificada y cotejo individual de 156 registros. Criterios E/R/C/A/X/D y conservación íntegra del contenido aprobado. Sin publicación.

## HOM-01a/b — Matriz base y cotejo documental (2026-12-09)

Matriz hom01-matriz-base.json: unión de 156 registros y 861 parejas ficha–versículo (RT 234, RM 151, RO 218, RSV 258), más 16 referencias históricas complejas y 87 extragenésicas separadas. Sin clasificación E/R/C/D automática ni cambios operativos. HOM01b: script check_hom01.py y workflow hom01-control.yml de solo lectura, ejecución 48352297905 sobre 41989cb. Coteja 156 HTML por blob, 34 escenas, BES, notas, retornos y fuente OSHB/WLC fijada al commit 6a5db284c715c18b239422e57bb89684e6a19f00 y blob dcc8be362134981d3054e9b64d3a465d08492a33 (Original work of the Open Scriptures Hebrew Bible available at https://github.com/openscriptures/morphhb; CC BY 4.0 para lemas/morfología). Coincidencias candidatas no equivalen a menciones; validación semántica y concordancias individuales pendientes.

## HOM-01a/b — Control documental completado (2026-12-09)

Primera ejecución 48352297905 detecta divergencia de numeración MT/BES Gn 31:55–32:32; corregida conservando ambas referencias y comprobando las 33 anotaciones del OSHB en 0e6a752. Ejecución 48352567645, job 148476845062, artefacto 16307158277: success. Cotejo de 156 HTML por blob, 1533 versículos BES y OSHB alineados, 262 notas, 263 llamadas, 1096 ocurrencias de retornos HTML sin destino inválido; 13 fichas con diferencias de conjuntos retorno. Matriz base 861 pares ampliada a 7202 candidatos mediante referencias, búsqueda BES y semillas hebreas automáticas (140 fichas con semillas, 16 sin ellas). No son menciones certificadas; candidatos amplios, homónimos y palabras comunes necesitan depuración. Se registran cuatro ejemplos preliminares y antecedentes en hom01ab-control.json. HOM-01c abierta; falta validación semántica individual y cobertura de concordancias, luego HOM-01d. Sin cambios operativos ni publicación.
