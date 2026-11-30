# Génesis · Traspaso de P4 a P5–P6

P4 cerrada técnicamente el 30/11/2026. [Control integral superado](control-validacion.json); 138 fichas, 141 páginas nuevas y 3.213 enlaces locales verificados. Sin publicación web.

## P5 · Recursos

1. Preparar imágenes de las nuevas fichas de seres naturales, materiales, objetos e instrumentos, con procedencia y licencias. No ilustrar seres sobrenaturales por defecto. Para Tof, respetar la evidencia organológica y no añadir sonajas como rasgo necesario.
2. Incorporar los lugares al visor común usando `coordenadas.json`. Mantener grados de certeza, referencias regionales y localizaciones hipotéticas. No crear puntos para Esec y Sitna ni duplicar Belén/Efrata. Las otras doce fichas nuevas de Lugares no tienen coordenadas aportadas en este documento; documentarlas en P5 sin rellenarlas automáticamente.
3. Preparar la representación de las 17 nuevas fichas tribales. El documento aportado contiene coordenadas de lugares, no territorios tribales; no derivar polígonos de puntos ni asignar a Leví un territorio compacto.
4. Ampliar y verificar las genealogías con los 33 IDs personales ya fijados, preservando homónimos y enlaces a todas las láminas pertinentes.

## P6 · Texto, notas y enlaces

| Pasaje o tarea | Estado y acción pendiente |
|---|---|
| Gn 31:27 · Tof/Kinnor | Nota aportada separada en `notas-para-p6.json`; conservar su texto literal, incluida la reiteración «traducido como traducido», conforme al acuerdo P3. Enlazar los instrumentos desde la nota; no sustituir «cantos y música» ni enlazar «música» a dos fichas. |
| Gn 35:16 y 48:7 · Kibrá | Texto aprobado en [Medidas P3](../p3-medidas-y-unidades-decisiones-genesis-25-50.md). Mantener la distancia indeterminada y enlazar la ficha desde la nota. |
| Gn 37:28 y 45:22 · Plata/Siclo | Conservar las notas literales aprobadas en Medidas P3; no atribuir una aparición explícita de «siclo» a la BES. |
| Gn 33:19 · Qesitá | Destino `medidas/qesita`; no añadir enlaces a Plata/Siclo ni equivalencias modernas. |
| Gn 37:24 · Cisterna/Pozo | Contenido conceptual aprobado; [borrador literal](../p3-objetos-decisiones-genesis-25-50.md) todavía pendiente de validación con la escena. Las dos fichas ya existen en la versión editorial. |
| Gn 37:34 · Cilicio | Nota contextual y enlace a Objetos; preservar el literal BES «tela áspera». |
| Gn 1–24 · revisión retrospectiva | Aplicar las menciones válidas de `retrospectiva-genesis-1-24.json`; preservar el texto RVR1960 y los enlaces específicos a lugares/objetos existentes. Agua: 52 apariciones en 42 versículos. Rocío: ninguna. |
| Controles negativos | Mar Salado no enlaza a Sal; «vino» verbal y «sal» imperativo no enlazan a materiales; Mesa topónimo no es mobiliario; arco iris y espada de fuego conservan sus fichas propias. |
| Gn 25–50 · enlaces | Consumir `menciones-resueltas.json`; conservar contextos, exclusiones, homónimos y relaciones persona/tribu/lugar de P3. No repetir la extracción ni resolver nombres por coincidencia simple. |

## P7–P9 · Integración y publicación

- P7: revisión general de documentación y metadatos bibliográficos. La bibliografía de apoyo no se presenta como cita explícita ni como prueba de consulta íntegra.
- P8: incorporar esta capa editorial al generador definitivo, adaptar los conteos fijos de los controles antiguos y comprobar mapas, árboles, escenas, buscadores, enlaces y diseño en escritorio/móvil. El constructor de revisión P4 es una comprobación aislada, no un sustituto de esta integración.
- P9: regenerar y publicar solo después de los controles y aprobaciones correspondientes. Hasta entonces se preservan `data/`, `docs/`, los recursos y el pipeline público.

## Alta adicional y exclusiones conservadas

Zera (padre de Jobab), Gn 36:33, se incorpora por encargo del editor como P4-ALT-138. En P6 consumir su destino contextual `onomastico/zera-padre-de-jobab`; en P5 mantener separada su ficha de la del hijo de Reuel. Las jefaturas edomitas sin identidad personal, árbol/hierba genéricos y Cadena conservan los acuerdos y estados de P3.


**Actualización posterior P5-GEN-01 (30/11/2026):** el editor autorizó el alta independiente de Disón (hijo de Aná), con ID `onomastico/dison-hijo-de-ana`, y la reasignación de Gn 36:25. Disón (hijo de Seir) conserva título e ID histórico; Gn 36:26 y los cuatro hijos Hemdán, Esbán, Itrán y Querán permanecen asociados a él. El catálogo editorial vigente contiene 139 fichas (34 onomásticas); las 138 del cierre original P4 siguen siendo el hito histórico de aquella validación. Control integral de esta rectificación superado, sin publicación web.

**Validación P5-GEN-01:** [GitHub Actions 46376082061](https://github.com/alextorurdi/biblilu/actions/runs/46376082061) — OK, 139 fichas, 142 páginas, 3.233 enlaces locales y 29 nodos SVG; sin cambios en data/, docs/ ni assets/.
