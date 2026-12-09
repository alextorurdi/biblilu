# RIM-06c.3 — Propuestas para aprobación

Fecha: 2026-12-09. Base de contenido 0dafc43d04f73545d7b6ee605b3100c33af75887; base pública RSV dd65f0018e8c5acdde1c3a752192bdf93c5b03e3, ancestro confirmado. Inventario y cotejo RIM-06c.1–2 documentados. No cambios operativos.

## RIM-06c.3.1 — Manifiesto y reconstrucción aislada
Crear scripts/stage_genesis_rim.py y editorial/rim-instrumentos/rim06c-candidato.json, siguiendo RSV. Fijar base pública inmutable y commit de contenido posterior a sincronizar override y fuente de nota, no HEAD mutable. Inventariar rutas, modos y blobs de docs, congelar metadatos y cuatro fuentes BES. Delta esperado 989→992, nueve modificaciones, tres WebP nuevos, cero eliminados. Reconstruir RSV en worktree detached, verificar árbol base, aplicar diff binario limitado a docs con git apply --check y cotejar árbol completo con candidato. Fijar SHA-256 del parche tras ejecución; salida build/rim06c-site y reportes separados. No ejecutar generadores históricos ni descargar imágenes.

## RIM-06c.3.2 — Selectores seguros y registro maestro
En build.py y build_registry.mjs, anteponer RIM a RSV. Manifiesto inválido o ausente con plan RIM presente: abortar antes de escribir, sin fallback. Admitir exclusivamente modo ordinario y --check, registro independiente con copia verificable en build. No reemplazar docs, registro o salida divergentes; restaurar solo destino inexistente o idéntico. Mantener intactos scripts y manifiestos de RT/RM/RO/RSV y snapshots anteriores. No refactorizar renderizador compartido.

## RIM-06c.3.3 — Override y contrato de datos
Sincronizar data/instrumentos_revision.json para Kinnor, Tof y Ugab desde data/entries.json y decisiones aprobadas: titles, revised (body, mentions y campos estructurados pertinentes) y related, conservar forma histórica de claves consumidas por scripts; incluir Tof sin crear entrada nueva. Mantener body/text académico y modal_body/instrument_modal por separado, cuatro menciones C, 32 unidades académicas, cuatro destinos, 18 asociaciones/11 IDs, seis relaciones dirigidas. Conservar 598/598/597 y contrato 15/19/5. Mantener las seis figuras y pies exactos mediante manifiesto gráfico RIM04c; en images histórico, actualizar solo metadatos de figura principal de cada instrumento en formato compatible, con referencia explícita al manifiesto de dos figuras por ficha. No inferir variantes ni nuevas relaciones, no aplicar override a todo el catálogo. Validar que sus datos coinciden con la fuente certificada; el override no sustituye al snapshot.

## RIM-06c.3.4 — Fuente activa de nota 192
Crear registro editorial activo específico (por ejemplo rim06c-notas-activas.json) indexado por Gn 31:27 y escena Salario; conservar número actual 192, literal y HTML aprobados, dos enlaces a Tof/Kinnor, referencia histórica P6 número 194 y blobs de escena. Incluir en manifiesto y verificar paridad con HTML, marcador, ancla y retornos. No modificar notas-traspaso, lote-02 ni overlay P8 históricos; no reescribir texto BES, otras notas o escenas. No usar número histórico como clave de regeneración.

## RIM-06c.3.5 — Índice, bibliografía y recursos
Preservar tres filas, orden, búsquedas, títulos, rutas, seis figuras, seis disparadores (dos texto y cuatro nota), cuatro retornos y dos P6, 330 IDs APA7, 18 retornos recíprocos y seis relaciones dirigidas sin nuevos retornos de Jubal. Conservar PA09b y JS idéntico, CSS distintos aditivos. Verificar 1533 versículos, 34 escenas, navegación y enlaces relativos; comprobar que únicamente nota 192 cambia respecto a RSV dentro de Salario y que el resto de escenas y apéndices se mantienen por blob. No regenerar índices desde constructor histórico.

## RIM-06c.3.6 — Certificación y CI
Crear control independiente y workflow de revisión RIM con permisos de lectura, checkout historial completo, dependencias fijadas y validación de sintaxis JS. Ejecutar doble reconstrucción aislada, build.py --check, build_registry.mjs --check y modo copia de registro, pruebas negativas de manifiesto ausente/inválido, archivo alterado/extra y metadatos divergentes, comprobar conservación de archivos y git diff limpio. Adaptar filtro de workflow principal para manifiesto RIM, mantener solo main y --check, no desplegar. Verificar regresiones RT/RM/RO/RSV mediante base inmutable y delta certificado; no ejecutar controles históricos contra datos RIM cuando exigen estados antiguos. Navegador en RIM06d. Reproducibilidad se certifica solo con ejecuciones satisfactorias, no por análisis.

## Límites
Estas propuestas no constituyen una nueva generación semántica de HTML desde datos; reproducen snapshots aprobados. No se ha ejecutado ningún generador. El README tiene declaraciones históricas desactualizadas; su corrección transversal se registra fuera de este lote. HOM-MENCIONES permanece pendiente. Sin publicación.

## Aprobación

El editor aprueba RIM-06c.3.1–6 (2026-12-09). Integración y certificación en RIM-06c.4.
