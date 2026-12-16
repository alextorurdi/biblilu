# Lugares de Génesis · Lectura de los 26 mapas

**16 de diciembre de 2026 · RL-04d · Propuestas para revisión**

Las 20 escenas remiten a 16 mapas vectoriales y 10 láminas. El control de los originales encontró que los nombres se hacen muy pequeños al encajar el mapa completo en un móvil. En la vista inicial de Cam, los nombres miden 2,32 píxeles CSS en una pantalla de 320 píxeles de ancho.

## Decisión sobre la lectura en móvil

**RL-04d.3** propone ofrecer «Leer un rótulo» junto al mapa. El nombre elegido se repite en texto de 17 píxeles, se centra en el mapa vectorial y se amplía cuando hace falta. Se puede recuperar la vista completa y volver a centrar el rótulo. El lector conserva los enlaces de la ficha y la escena. En las láminas y en Encina de More el selector conserva el contexto sin crear una localización.

La primera columna de resultados mide los 143 textos SVG en la vista completa. La segunda mide cada uno por separado al seleccionarlo. El umbral de 12 píxeles sirve para localizar dificultades de lectura, sin valor normativo.

| Ancho | Por debajo de 12 px al abrir | Por debajo de 12 px al elegir | Menor tamaño al elegir |
|---:|---:|---:|---:|
| 320 px | 142 de 143 | 0 de 143 | 17 px |
| 390 px | 141 de 143 | 0 de 143 | 17 px |
| 1440 px | 43 de 143 | 0 de 143 | 17 px |

El [control de partida](https://github.com/alextorurdi/biblilu/actions/runs/49798558975) comprobó 78 combinaciones de mapa y ancho, con ampliación de hasta ocho aumentos, movimiento por teclado y restauración. En cada ancho del [ensayo del selector](https://github.com/alextorurdi/biblilu/actions/runs/49799544550) se recorrieron 142 opciones vectoriales para 143 textos, 31 opciones de las láminas y la referencia contextual de Encina de More. En total, 522 selecciones.

«Brazo oriental del Nilo» ocupa dos líneas en Promesas. En el ensayo inicial, la segunda selección a 390 píxeles cambiaba el encuadre. El cálculo se realiza ahora en coordenadas del SVG después de ajustar el texto explicativo. Se conservan los dos índices del catálogo. La etiqueta de lectura también separa las palabras de «Mar Mediterráneo» en Legado y Cumplimiento.

El prototipo mejora la lectura individual. Queda por resolver la composición de los mapas completos. Las mediciones corresponden a Chromium con densidad 1 y altura de 920 píxeles. La tipografía de las imágenes WebP está integrada en los píxeles y se revisó visualmente, sin atribuirle medidas del SVG.

## Base gráfica propuesta

Se propone conservar las versiones de la edición como referencia para las correcciones. Seis SVG coinciden con la fuente. En los nueve que difieren se preservan las correcciones de nombres o las notas incorporadas. El SVG de Ararat carece de una copia independiente en la carpeta de fuentes. En las diez láminas se verificaron las huellas SHA-256 de los PNG del expediente y las dimensiones de los WebP.

El redibujo debe separar la base física, las referencias de orientación y la interpretación histórica. Se mantienen los nombres dudosos como tales y se evitan las fronteras modernas por defecto. Los trazados y rótulos existentes carecen de valor probatorio para una coordenada. Sigue pendiente acreditar la procedencia de los fondos heredados antes de reutilizarlos en nuevas composiciones. La revisión conserva la edición actual y sus originales.

## RL-04d.1 · Mapas vectoriales

| Código y mapa | Observación | Propuesta |
|---|---|---|
| RL-04d.1.1 · [Diluvio · Montes de Ararat (región)](../../docs/assets/mapa-ararat.svg) | Conservar Urartu como región. Los lagos esquemáticos se confunden con signos puntuales. | Reemplazar esos signos por contornos del fondo físico y relieve. Mantener el Cáucaso solo en el encuadre pertinente. Ningún marcador para el arca. |
| RL-04d.1.2 · [Dispersión · Jafet](../../docs/assets/mapas/jafet.svg) | La escala amplia y la densidad de nombres en el Egeo dificultan la lectura. No hay asociación directa de Lugares. | Mantener costas y relieve general. Separar rótulos al ampliar y evitar la sobrecarga de una red fluvial local. Conservar Tribus. |
| RL-04d.1.3 · [Dispersión · Cam](../../docs/assets/mapas/cam.svg) | El recuadro de Canaán reúne Sidón, Gaza y las ciudades de la llanura. El contexto mesopotámico necesita orientación. | Separar en el detalle Galilea, Jordán y mar Muerto. Dar continuidad al Tigris y el Éufrates en la vista amplia y al Nilo en el sector egipcio. Mantener interrogaciones y nombres dobles. |
| RL-04d.1.4 · [Dispersión · Sem](../../docs/assets/mapas/sem.svg) | Asur se lee como territorio y «Séfar?» conserva la hipótesis. No transferir la Havila de Sem a Gn 2. | Incluir Tigris y Éufrates, sin punto en Arabia ni fronteras del territorio de Asiria. Respetar «Séfar?» y el título de ficha Sefar. |
| RL-04d.1.5 · [De Noé a Abram · Ur y Harán](../../docs/assets/mapa-ur-haran-v05.svg) | Los colores nacionales y la ruta pueden leerse como límites e itinerario históricos. | Reemplazar fronteras modernas por el sistema Tigris–Éufrates. Distinguir yacimiento de Ur, identificación probable y alternativa septentrional. Rotular la ruta como esquema. |
| RL-04d.1.6 · [Viaje · Llegada a Canaán](../../docs/assets/mapa-viaje-1.svg) | La ampliación publicada añade la nota de Encina de More. Cerca de Siquem se acumulan rótulos. | Conservar la nota y el enlace contextual. Ordenar Betel y Siquem sobre el relieve central con Mediterráneo, Galilea, Jordán y mar Muerto según escala. |
| RL-04d.1.7 · [Viaje · Egipto y regreso](../../docs/assets/mapa-viaje-2.svg) | El recorrido entre Canaán y Egipto se apoya en fronteras contemporáneas. Néguev designa una región. | Orientar con costa, valle y delta del Nilo, Jordán y mar Muerto. Evitar el punto único de entrada en Egipto y la apariencia de trazado reconstruido. |
| RL-04d.1.8 · [Viaje · Separación de Abram y Lot](../../docs/assets/mapa-viaje-3.svg) | El círculo de Sodoma puede pesar más que la indicación de duda. | Figurar la llanura con área abierta y rótulo discutido. Hacer visible la relación Jordán–mar Muerto y el relieve hacia Hebrón, sin fijar una ciudad. |
| RL-04d.1.9 · [Guerra · Coalición de los reyes](../../docs/assets/mapa-guerra-1.svg) | Los signos de Elasar y Goim dan aspecto de localidad a referentes discutidos. | Separar los dos nombres en una lista de la coalición. Rotular Elam y Sinar por áreas con Tigris y Éufrates como referencia. |
| RL-04d.1.10 · [Guerra · Campaña de Quedorlaomer](../../docs/assets/mapa-guerra-2.svg) | El índice 3 corresponde a la llanura de Gn 14,5. El añadido publicado de El-Parán conserva dos hipótesis. | Conservar Save Quiriataim como destino único. Mantener la nota de El-Parán, abrir la ruta hacia la Arabá y orientar con mar Muerto, Jordán y relieve de Seir. |
| RL-04d.1.11 · [Guerra · Rescate de Lot](../../docs/assets/mapa-guerra-3.svg) | El extremo Hoba queda al norte de Damasco, con sitio desconocido. Dan necesita distinguirse del personaje y la tribu. | Conservar Hoba con interrogación y final de ruta abierto. Usar Galilea, Jordán y relieve del norte dentro del recorte. Diferenciar la candidatura de Tel Dan. |
| RL-04d.1.12 · [Promesas · La tierra prometida](../../docs/assets/mapa-promesas-v07.svg) | El «río de Egipto» admite alternativas. El fondo no debe resolverlas por su trazo. | Representar Nilo y delta, Tigris y Éufrates en la escala amplia. Distinguir la hipótesis del uadi el-Arish del curso actual. Conservar la orientación de Canaán. |
| RL-04d.1.13 · [Legado · El camino de Agar](../../docs/assets/legado-mapa.svg) | La versión pública usa Sur. La ruta de Agar es orientativa y el pozo no tiene emplazamiento cierto. | Rotular «desierto de Sur» sin confundirlo con el punto cardinal. Usar costa del Sinaí y delta si entra en cuadro, señalando el trayecto esquemático. |
| RL-04d.1.14 · [Perdición · El entorno del mar Muerto](../../docs/assets/perdicion-mapa.svg) | El Jordán y el mar Muerto ya orientan. Las ciudades se presentan en grupo y Zoar como hipótesis. | Conservar el grupo y la identificación incierta. Presentar Mamre en el entorno de Hebrón. Evitar extrapolar la orilla actual a la época del relato. |
| RL-04d.1.15 · [Cumplimiento · El sur de Canaán](../../docs/assets/cumplimiento-mapa.svg) | Moria queda marcada como debatida. Gerar y Beerseba requieren distinguir valle, ciudad y pozos. | Mantener las notas y el contexto de la cueva junto a Hebrón. Reforzar las tierras altas y el mar Muerto. Evitar posición exacta del monte o de un pozo patriarcal. |
| RL-04d.1.16 · [Familia · El viaje del criado](../../docs/assets/familia-mapa.svg) | Hay dos rótulos legítimos de Canaán y una entrada duplicada para Tigris. La ciudad de Nacor sigue incierta. | Conservar ambos rótulos con una sola vuelta. Mantener el sistema fluvial y el destino único de Tigris. Usar la región del alto Balij para la ciudad de Nacor. |

## RL-04d.2 · Láminas ilustradas

Los enlaces de Bosra y Beerseba se ensayan como parte de RL-04c.N3 y N4. En la presentación ilustrada se puede abrir la ficha sin superponer un punto al dibujo.

| Código y mapa | Observación | Propuesta |
|---|---|---|
| RL-04d.2.1 · [Isaac](../../docs/assets/p6-final/17-3.webp) | La lámina distingue Gerar y Beerseba. Rehobot aparece vinculado a una identificación concreta que exige revisión. | Conservar la lámina como testimonio. Remitir Rehobot a RL-05 y mantener en el valle la incertidumbre de los pozos. Escala local con relieve y cauces, sin forzar grandes hitos. |
| RL-04d.2.2 · [Piedra](../../docs/assets/p6-final/19-1.webp) | La ruta Beerseba–Betel–Harán une ciudades, sin identificar un pozo o santuario. | Orientar Canaán por el sistema del Jordán y la llegada por el Éufrates. Mantener el movimiento esquemático y el trayecto abierto entre estaciones. |
| RL-04d.2.3 · [Salario](../../docs/assets/p6-final/22-1.webp) | Harán y Galaad acotan el desplazamiento. Un punto intermedio no identificaría el majano. | Mostrar el descenso del alto Balij hacia Galaad con relieve y Jordán cuando entren en cuadro. Evitar el lugar preciso del pacto. |
| RL-04d.2.4 · [Luchas](../../docs/assets/p6-final/23-1.webp) | Mahanaim y Peniel están muy próximos. Sucot es discutida. El recuadro de Seir tiene otra escala. | Diferenciar los dos montículos hipotéticos por nombre y posición relativa. Conservar Jaboc y Jordán, sin vado. Mantener la atribución OSM si se reutiliza el Zarqa. Diferenciar el recuadro. |
| RL-04d.2.5 · [Horror](../../docs/assets/p6-final/24-2.webp) | El tema central es Siquem. Betel y Hebrón sirven de orientación. | Conservar la asociación de Siquem, sin convertir todas las guías en destinos. Priorizar el relieve central y el Jordán en el borde, según el encuadre. |
| RL-04d.2.6 · [Despedidas](../../docs/assets/p6-final/25-1.webp) | Belén orienta la llegada. El mapa no demuestra la ubicación de la sepultura, del árbol ni de Migdal-eder. | Conservar el eje Siquem–Betel–Belén–Hebrón como esquema y distinguir el valle del Jordán de la montaña. Mantener los hitos narrativos sin coordenada. |
| RL-04d.2.7 · [Edom](../../docs/assets/p6-final/26-1.webp) | El nombre «Bosra / Busayra» es visible en el margen derecho, sin entrada de catálogo. | Proponer la vuelta de Bosra. Mantener separados Edom y Seir y usar la Arabá, el mar Muerto y el relieve. Evitar límites estatales proyectados al pasado. |
| RL-04d.2.8 · [Venta](../../docs/assets/p6-final/27-2.webp) | Dotán orienta el relato de José. La dirección hacia Egipto se prolonga fuera del encuadre. | Diferenciar el tell de la cisterna. Conservar el relieve del valle y la flecha de destino. No ampliar el lienzo hasta el delta para mostrar el Nilo. |
| RL-04d.2.9 · [Hambre](../../docs/assets/p6-final/30-7.webp) | Las flechas de ida y vuelta representan desplazamientos entre Canaán y Egipto. | Reforzar el litoral y el delta del Nilo. Mantener el recorrido como orientación y enlazar desde el módulo externo de Egipto. |
| RL-04d.2.10 · [Reencuentro](../../docs/assets/p6-final/31-10.webp) | Beerseba es una parada expresa de Gn 46 y está rotulada. Gosén representa una región. | Añadir la vuelta de Beerseba. Orientar por el delta oriental y el Wadi Tumilat, sin límites cerrados de Gosén ni proyección de los dos brazos modernos al pasado. |

## Zonas que conviene comprobar en el redibujo

A 320 y 390 píxeles aparecen doce intersecciones entre cajas de texto, repartidas en siete mapas. A 1440 píxeles aparecen once. Una intersección puede afectar solo al espacio alrededor de las letras. En Promesas se trata de las dos líneas del mismo nombre.

| Mapa | Pares señalados en el control |
|---|---|
| Dispersión · Jafet | Elisa (Chipre) / Rodas? · Elisa (Chipre) / Quitim (Chipre) |
| Dispersión · Cam | Babel / Acad? · Nínive / Cala · Jebuseos / Heteos? · Gerar? / Sodoma? · Gomorra? · Sodoma? · Gomorra? / Lasa? |
| Viaje · Llegada a Canaán | Betel / Canaán |
| Guerra · Campaña de Quedorlaomer | Save Quiriataim (?) / Hazezon-tamar (?) |
| Promesas · La tierra prometida | Brazo oriental / del Nilo |
| Cumplimiento · El sur de Canaán | CANAÁN / Moria (?) |
| Familia · El viaje del criado | Mar Mediterráneo / Chipre |

## Alcance de la decisión

Se pueden aprobar los criterios por lote y exceptuar cualquier mapa mediante su código. La decisión sobre el selector es independiente del redibujo. Quedan fuera de esta aprobación la compra de recursos, el uso de fondos de procedencia incierta, la edición de los textos bíblicos y la publicación.

- [Propuestas por ficha y navegación](rl04c-revision.md)
- [Desglose de los 26 mapas y sus pruebas](rl04d-propuestas.json)
- [Datos de los textos y diferencias entre versiones](cartografia/rl04c/control.json)

El prototipo se ejecuta en una copia de la rama de revisión. Para la prueba automática se requieren Pillow, Playwright y Chromium.

```sh
python scripts/audit_rl04d.py
python scripts/measure_rl04d.py
python scripts/preview_rl04d.py --test
python scripts/preview_rl04d.py
```
