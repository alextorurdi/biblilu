# RSV-06b.5a — Relaciones y remisiones: propuestas

Estado: pendiente de aprobación explícita. Matriz: [rsv06b5a-matriz.json](rsv06b5a-matriz.json). Base operativa 268401c052656f165a3170c4e79a10ff4ba68ba9; matriz registrada en 697f8c25169000e1977e231324864670dab37529. 46/46 fichas, 49 enlaces salientes exactos respecto al HTML documentado y body consolidado, 11 retornos externos comprobados directamente; 30 pares recíprocos (10 remisión, 9 temáticos internos, 11 entre categorías). Cinco controles por ficha satisfechos. No se han vuelto a descargar los 46 HTML individuales en esta ejecución; validar sus hashes contra las matrices antes de integrar.

## RSV-06b.5a.1 — Relaciones estructuradas
Adoptar related en data/entries.json y relaciones_fichas en maestro, orden de aparición HTML y destinos únicos. Incorporar 44 altas fuente y 40 maestro de las 46 fichas, conservar las existentes; 12 listas vacías explícitas. Incluir los 10 pares de remisión y retorno como enlaces navegables sin confundir su tipo con relaciones temáticas. No agregar relaciones nuevas ajenas a RSV-05f. No generar automáticamente un segundo bloque visible de Fichas relacionadas si ya hay enlaces en prosa; preservar HTML.

## RSV-06b.5a.2 — Identidad y remisión
Incorporar canonical propio a las 46 entradas fuente, igual que living_modal.canonical y los modelos RM/RO para páginas individuales. Las diez remisiones son fichas accesibles y no redirecciones técnicas; destino explícito en living_modal.referral, maestro ficha_principal/es_remision y remisiones_entrantes (ocho destinos). No modificar esos campos existentes, ni convertir los enlaces de escenas a fichas principales. Mantener rutas históricas y desambiguación de las dos Serpientes. En RSV-06c verificar semántica de canonical en generadores antes de ejecutar regeneración; no aplicar regla de alias de RT a estas páginas distintas.

## RSV-06b.5a.3 — Arena y Rocío
Retirar únicamente animales/trigo de related y relaciones_fichas de materiales/arena y materiales/rocio, conforme a HTML aprobado. Preservar el resto de relaciones, cuerpo, referencias, P6, citas y recursos. No crear relación inversa artificial desde Trigo.

## RSV-06b.5a.4 — Encina de More: excepción explícita
El HTML de lugares/encina-de-more y maestro ya contienen animales/encina, la fuente no. Autorizar exclusivamente el alta de ese destino en related de lugares/encina-de-more, conservando el resto de campos y relaciones del maestro y sin tocar otros lugares. Su relación con Siquem permanece fuera del alcance. Los diez restantes retornos externos certificados están presentes en ambos catálogos y deben conservarse.

## RSV-06b.5a.5 — Invariantes y control posterior
Releer 46+11 HTML y comprobar hashes, comparar fuente/maestro con los 60 enlaces certificados, 30 pares recíprocos, 10 remisiones y 8 principales; ningún destino adicional hacia RSV, 46 canonical propios, 12 listas vacías y modales intactos (blob efc4c8d7343a65ebffeaccda26be6cae25bae178). Preservar 206 menciones activas, 28 pares de notas, 31 contextuales, 112 P6, 265 retornos, todos los cuerpos, nombres, bibliografía y recursos; sin tocar 549 registros ajenos a las 46 fichas y tres excepciones en fuente, ni 550 ajenos a las 46 fichas y dos excepciones en maestro. Los campos references/reference_links/bibliography y equivalentes maestro se cotejarán separadamente en RSV-06b.5; no dar por sincronizados. Sin regeneración ni publicación.

## Matriz individual
| Ficha | Destinos propuestos (orden HTML) | Altas fuente | Altas maestro | Remisión |
|---|---|---:|---:|---|
| Álamo | — | 0 | 0 | — |
| Almendro | animales/almendra | 1 | 1 | — |
| Ángel de Jehová | animales/angeles | 1 | 1 | — |
| Ángeles | animales/angel-de-jehova; animales/querubin | 2 | 2 | — |
| Árbol de la Vida | animales/arbol-de-la-ciencia-del-bien-y-del-mal; animales/querubin; objetos/espada-encendida | 2 | 2 | — |
| Árbol del Conocimiento del Bien y del Mal | animales/arbol-de-la-vida; animales/serpiente | 2 | 2 | — |
| Arbustos | animales/matorral | 1 | 1 | — |
| Asno | animales/burro; animales/onagro | 2 | 2 | — |
| Aves de rapiña | — | 0 | 0 | — |
| Caballo | objetos/carro | 1 | 0 | — |
| Cabra | materiales/sangre; materiales/leche | 2 | 2 | — |
| Camello | objetos/abrevadero | 0 | 0 | — |
| Cardo | animales/centaurea | 1 | 1 | — |
| Ciervo | — | 0 | 0 | — |
| Cuervo | objetos/arca-de-noe | 0 | 0 | — |
| Encina | lugares/encina-de-more | 1 | 0 | — |
| Espino | animales/cardo | 1 | 1 | — |
| Ganado Bovino | animales/vaca; animales/becerro | 2 | 2 | — |
| Higuera | — | 0 | 0 | — |
| Lentejas | — | 0 | 0 | — |
| León | — | 0 | 0 | — |
| Lobo | — | 0 | 0 | — |
| Mandrágora | — | 0 | 0 | — |
| Nefilim | — | 0 | 0 | — |
| Olivo | materiales/aceite | 1 | 0 | — |
| Onagro | animales/asno; animales/asno-montes | 2 | 2 | — |
| Oveja | animales/cordero; animales/carnero | 2 | 2 | — |
| Paloma | animales/palomino; animales/tortola; objetos/arca-de-noe | 2 | 2 | — |
| Plátano oriental | — | 0 | 0 | — |
| Querubín | animales/arbol-de-la-vida; animales/angeles; objetos/espada-encendida | 2 | 2 | — |
| Serpiente (sobrenatural) | animales/arbol-de-la-ciencia-del-bien-y-del-mal; animales/serpiente-natural | 2 | 2 | — |
| Serpiente (animal) | animales/serpiente | 1 | 1 | — |
| Tamarisco | — | 0 | 0 | — |
| Tórtola | animales/paloma | 1 | 1 | — |
| Trigo | — | 0 | 0 | — |
| Vid | animales/vina; materiales/vino | 2 | 1 | — |
| Almendra | animales/almendro | 1 | 1 | animales/almendro |
| Asno montés | animales/onagro | 1 | 1 | animales/onagro |
| Becerro | animales/ganado-bovino | 1 | 1 | animales/ganado-bovino |
| Burro | animales/asno | 1 | 1 | animales/asno |
| Carnero | animales/oveja | 1 | 1 | animales/oveja |
| Cordero | animales/oveja | 1 | 1 | animales/oveja |
| Matorral | animales/zarzal | 1 | 1 | animales/zarzal |
| Pichón | animales/paloma | 1 | 1 | animales/paloma |
| Vaca | animales/ganado-bovino | 1 | 1 | animales/ganado-bovino |
| Viña | animales/vid | 1 | 1 | animales/vid |
