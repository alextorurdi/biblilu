# RON-02b y RON-02c · Plantillas y consolidación estructural

21 de diciembre de 2026. Aplicadas al candidato las cuatro decisiones aprobadas de RON-02a. La web pública permanece intacta.

## RON-02b · Dos plantillas

Las 322 principales conservan el título y muestran la transliteración en cursiva. El texto inicial conserva sin encabezado la presentación personal heredada. Los apartados con contenido siguen el orden Relaciones familiares, acceso al árbol, Hechos bíblicos, Identificación (solo para el origen de pueblos o tribus), Etimología, referencias de apoyo, bibliografía y fichas relacionadas cuando existen. Menciones bíblicas cierra la ficha. Las tres remisiones conservan su enlace principal, el árbol y los accesos de lectura sin contabilizar menciones propias.

El índice y los modelos modales incluyen las 325 transliteraciones. Se conservan las 22 cronologías visibles hasta RON-04. Hay 254 indicadores de árbol, incluidos los nueve colectivos aprobados. En las 251 principales con árbol el acceso sigue inmediatamente al bloque familiar. En Abram, Sarai y Varona sigue a la remisión. Se mantienen los rechazos RON-01c.3, RON-01e.3 y RON-01e.4. No se incorporan Historia y contexto cultural ni Simbología.

La [directriz de Identificación](../ron00/README.md#modelo-de-ficha) se aplica desde el 21 de diciembre de 2026. En RON-03 se evaluará la pertinencia individual del apartado. Cuando proceda este apartado, mencionar brevemente en la propia introducción la identificación más aceptada del pueblo o la tribu. Si no hay una identificación clara, integrar la expresión «identificación incierta» en la redacción. El modal reproduce la introducción tal como está escrita. El generador admite el campo opcional `identificacionPueblo` con el texto revisado en la ficha principal del candidato. La ausencia del campo conserva los modelos de base. La etiqueta de control «identificación inicial» en el inventario histórico se refiere al texto introductorio sin rótulo.

## RON-02c · Control de la consolidación

| Comprobación | Resultado |
|---|---:|
| Fichas verificadas y filas únicas en el índice | 325 |
| Anclas de Génesis localizadas | 1533 |
| Enlaces originales de retorno | 2306 |
| Destinos distintos por ficha, sumados | 1975 |
| Repeticiones eliminadas | 331 |
| Destinos adicionales procedentes de referencias textuales en 44 fichas | 65 |
| Enlaces finales de retorno | 2040 |
| Destinos originales perdidos | 0 |
| Títulos de escena distintos conservados | 19 |
| Referencias a otros libros conservadas como texto | 14 |
| Menciones del catálogo sin cambios | 2113 |

Las 331 repeticiones incluyen las 246 coincidencias entre bloques. Si un versículo y un intervalo comienzan en la misma ancla, se conserva el segundo rótulo junto al enlace único. Los recuentos de navegación y menciones responden a criterios diferentes.

El segundo control contrasta el HTML generado con el catálogo y los modelos. Comprueba el título, la transliteración, la unicidad de la fila, los indicadores, la posición del árbol, los destinos de las remisiones, los encabezados excluidos y el orden estricto de las anclas. Los controles de estructura en memoria permiten cerrar RON-02. El ensayo visual, la navegación real y la integración quedan para RON-06.

### Reproducción

Desde la raíz del repositorio con historial completo, ejecutar `node editorial/ron-onomastico/ron02/ron02b.mjs`. El generador reconstruye en memoria el candidato desde 8627e60017729f4d07130ab46cbd0bb4ec377411, sin escribir en docs. Compara los modelos con ron02b-modelos.json y el informe con ron02b.json. Este último incluye la lista individual de pendientes y el detalle de retornos. En esta revisión se ejecutaron las funciones JavaScript en memoria y se comprobó la sintaxis de la aplicación candidata. No se ejecutó el comando de Node en un clon local.

## RON-03a · Decisiones aprobadas para la revisión individual

El 21 de diciembre de 2026 el editor aprobó RON-03a.1, RON-03a.2 y RON-03a.3. Se cierra RON-03a y se abre [RON-03b.1](../ron03/ron03b1.md). La aprobación del método y del lote no supone la aprobación de las nuevas redacciones.

1. **RON-03a.1** Revisar las 322 principales y las tres remisiones por familias narrativas. Evaluar por separado el posible vínculo del nombre con el origen de un pueblo o tribu según RON-00. En las 166 principales señaladas, comprobar la necesidad de identificación inicial (149), relaciones familiares (17) y etimología (83). Los conjuntos se solapan. Evitar duplicar la primera frase del apartado familiar y omitir los apartados sin respaldo.
2. **RON-03a.2** Contrastar cada afirmación con BES 2026, separar lo expreso de las inferencias y distinguir el juego de palabras narrativo de la etimología documentada. Presentar juntos el texto íntegro propuesto, sus referencias y los cambios de criterio. Reservar la revisión sistemática de fechas y láminas para RON-04.
3. **RON-03a.3** Comenzar con Adán, Eva, la remisión Varona, Caín y Abel. El lote reúne 52 menciones del catálogo y 48 enlaces de lectura. Comprobar especialmente el uso de Adán como nombre, la relación entre Eva y Varona, las motivaciones atribuidas a Caín y las hipótesis sobre el nombre de Abel.
