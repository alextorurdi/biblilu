# RON-06a · Integración en la rama editorial

26 de diciembre de 2026 · [RON-05 cerrado](../ron05/ron05e.md). El [generador](ron06a.mjs) reúne los acuerdos sin modificar el directorio público. Los archivos generados se pueden reproducir a partir de los datos de la rama.

## Controles de integración

Se ejecutó dos veces la generación en memoria sobre los mismos originales. Coincidieron los 340 contenidos, incluidos el catálogo, el registro maestro, las páginas, el índice, los modelos modales, el visor, la bibliografía y las escenas afectadas.

- 325 fichas con transliteración en el índice y el título. 322 principales y tres remisiones. Las 325 ventanas modales toman el texto íntegro de la introducción. Se retira el marcado tipográfico del texto plano.
- 121 apartados de Identificación, incluidas las siete excepciones aprobadas. Sin el epígrafe en Jabal ni en Noé. Se comprobó el orden de los apartados presentes.
- 282 indicadores. Los 589 destinos siguen a Relaciones familiares o a la remisión. Se evita que el código antiguo reemplace los enlaces ya integrados.
- 1984 retornos de lectura. Las 58 rutas distintas a fichas internas detectadas en los enlaces de apéndices con ruta desde la raíz de docs tienen identificador en el registro.
- Sin cambios en los 273 modelos modales de otros apéndices ni en sus entradas del catálogo y registro maestro.

## Prueba de navegación en Edge

Se cargaron en memoria el índice, cinco fichas, tres escenas, el JavaScript común, los estilos y los datos necesarios para los casos probados. Se usaron ventanas de 390, 768 y 1440 píxeles de ancho y 900 de alto. Los tres recorridos terminaron sin errores de aplicación registrados ni desbordamiento de página en las vistas probadas.

Se buscaron Fut, Fares, Zimram e Israel. Se abrieron Adán, Jabal, Aholibama, Varona y Javán. En cada ancho se activaron los cinco enlaces aprobados de Jacob e Israel y los tres de Gn 25:3. Se comprobaron el texto y subtítulo modal, los accesos a los árboles, el cierre y la herencia del rojo en las palabras divinas.

## Reproducción

Desde la raíz, con Node, ejecutar `node editorial/ron-onomastico/ron06/ejecutar.mjs`. La opción `--exportar` escribe solo los archivos modificados en la carpeta local del candidato. A continuación `node editorial/ron-onomastico/ron06/prueba.cjs` usa Playwright y Edge para repetir la muestra. La prueba realizada usó el mismo cuerpo de prueba con los recursos de la muestra inyectados. El comando de exportación no se ejecutó en un clon.

El siguiente control, RON-06b, debe servir el sitio integrado con los recursos restantes, comprobar los enlaces internos y la regresión de los otros repertorios y verificar el proceso de generación en el entorno de despliegue. La muestra aislada no cubre todos los scripts de las escenas. No se ha publicado.
