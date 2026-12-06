# RT-04 — Candidato cartográfico

Estado: preparado para aprobación editorial; no integrado en el visor. Se interpreta «sigue» como autorización para preparar el candidato y completar RT-03, no como aprobación explícita de coordenadas que P5 dejó pendientes.

## RT-04a — Modalidades
Conservar las 27 geometrías actuales sin cambios; añadir rótulos regionales y distinguir «sin territorio compacto» (Levitas) de «localización desconocida». No generar polígonos nuevos.

## RT-04b — Candidato
44 registros únicos, 37 representados, seis sin localización determinada y uno sin territorio compacto. Se reutilizan 19 anclajes P5 para 16 fichas, con coordenadas idénticas a la propuesta original. Dan, Manasés e Israelitas tienen dos anclajes cada uno. Las otras 13 fichas con geometría tienen uno. Las remisiones Hebreos e Israel no generan geometrías duplicadas.

## RT-04c — Selector temático
Todos / Asociados a Génesis / Distribución tribal según Josué y tradiciones posteriores. La pertenencia a la colección Génesis indica asociación con los relatos, no fecha histórica del territorio. Israelitas se filtra por anclaje (Gosén / Canaán); Dan conserva dos etapas en la colección posterior. Mostrar contexto y referencias en los detalles. En el filtro posterior, Levitas conserva un registro sin territorio compacto. Los anclajes se dibujan como texto regional, no como puntos de asentamiento. Resolver colisiones de rótulos mediante zoom y visibilidad contextual; no desplazar coordenadas de origen sin registro.

## RT-04d — Integración técnica prevista
Actualizar las dos copias del GeoJSON, visor y CSS, catálogo e índice. Enlaces al Atlas en las 17 fichas incorporadas; iconos cartográficos solo para las 37 entradas con geometría. Mantener enlaces directos por #pueblo y dos remisiones. Modificar script de control para 44 registros, siete sin geometría, 19 anclajes nuevos, paridad de assets y navegación. Revisar la fuente de reconstrucción para evitar regenerar el catálogo anterior. Pruebas en 320, 390 y 1280 px, zoom, búsqueda, filtros, selección por enlace, retornos a ficha y legibilidad. No publicar antes de RT-07.
