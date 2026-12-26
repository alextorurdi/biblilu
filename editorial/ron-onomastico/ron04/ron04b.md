# RON-04b · Parentescos y visor

26 de diciembre de 2026 · [Inventario anterior](ron04a.md) · [Matriz de comprobación](ron04b.json) · [Cronología](ron04c.md)

Se cotejaron 141 familias con 393 relaciones del modelo de partida, incluidas 352 directas, 13 de linaje y 28 de pareja. En la matriz, ab y ba indican dónde aparece el nombre del otro extremo, por orden de búsqueda en familia, inicio y hechos. «Sin ficha» significa que falta al menos un extremo cotejable en las dos direcciones (55 relaciones). De las 338 restantes, 337 tienen coincidencia nominal recíproca. En Gn 10:6 la ficha de Cam dice Fut y la de su hijo se titula Put. Se conserva el texto marcado X y se admite la búsqueda por ambas formas. La coincidencia nominal por sí sola no acredita el grado de parentesco ni resuelve homónimos.

## Propuestas para el candidato

- **RON-04b.1** Añadir a Aholibama, mujer de Esaú, el acceso a la lámina de los horeos entre la 11 y el árbol general. Señalar en Lotán que Timna es su hermana (Gn 36:22), como ya indica la ficha de detalle de Timna. Mantener separada a la concubina de Elifaz. Explicitar en el visor la deducción de la filiación de Sara (Gn 11:26–27 y 20:12).
- **RON-04b.2** Presentar a Asurim, Letusim y Leumim como colectivos de Dedán (Gn 25:3). Ofrecer el retorno «Consultar ficha del colectivo» para los nueve destinos contextuales de Gn 10 sin convertirlos en personas.
- **RON-04b.3** Ordenar la descendencia de Gad en el modelo, la lámina 16 y el árbol general según Gn 46:16. El orden es Zifión, Hagui, Suni, Ezbón, Eri, Arodi y Areli. Se conservan las posiciones gráficas y se sincronizan los identificadores, rótulos y aristas.
- **RON-04b.4** Mostrar Hadad (hijo de Ismael), Zimrán, Pérez y dos Zera (hijos de Judá y de Simeón). Mantener Hadar, Zimram, Fares, Zara y Zohar como variantes de búsqueda. Distinguir también al Zera hijo de Reuel. Mantener las rutas de los nodos y admitir las variantes del catálogo.
- **RON-04b.5** Mantener por ahora las 43 fichas sin acceso directo. Beeri, Elón, Súa y Potifera son padres externos a los árboles actuales. Otras 19 forman grupos independientes (hermanos de Mamre, familias de Efrón y Siquem y familias de reyes edomitas). Las otras 20 carecen de cadena propia representada. No asignar el nodo de un pariente ni convertir en filiaciones las sucesiones reales.

## Comprobaciones

El [módulo](ron04b.mjs) recibe el HTML original, la tabla de enlaces y las listas de catálogo y fichas de RON-03. Devuelve el visor y la modificación de accesos en memoria. Se mantiene intacto el sitio publicado.

Los 589 accesos tienen nodo único en su plantilla y destino en la tabla. Se comprobaron los siete rótulos, su posición horizontal y las aristas de Gad en ambas vistas. La ejecución del JavaScript con un DOM simulado dio 560 retornos personales, 18 contextuales y 11 de remisiones a Eva, Abraham y Sara. Se probaron ocho consultas, entre ellas Fut, Varona y Zera. La búsqueda parcial por Fares devuelve también a Hezrón por la variante «hijo de Fares».

Quedan para RON-04d las pruebas en navegador de las 21 vistas, la navegación desde escenas, las marcas, el ajuste de texto, los controles de zoom y la descarga de SVG en escritorio y móvil.
