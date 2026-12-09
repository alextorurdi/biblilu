# RSV-06b.2 — Cotejo individual y propuestas de sincronización

Estado: pendiente de aprobación explícita. Base congelada 954025656869e33ae52de395a5bfc3606d5e7576. Solo documentación, sin integración ni publicación.

## Diagnóstico

46 entradas cotejadas individualmente por ID en datos fuente, registro maestro, catálogo modal y modelo certificado de RSV-06a. 5 nombres y 35 títulos divergentes en cada registro; 31 títulos fuente con asteriscos. 46 modelos fuente ausentes y 46 modelos modales idénticos al modelo certificado. 45 transliteraciones no vacías y un calificador sobrenatural. Los 46 IDs/rutas y las diez remisiones (ocho destinos) concuerdan con el registro maestro, incluidas remisiones entrantes. 598 fuente/registro, 597 modales; la diferencia es tribus/amorreo, redirección histórica a Amorreos aprobada en RT-06 (editorial/rt-tribus/rt06-propuestas.md y docs/apendices/tribus/amorreo/index.html). No es incidencia de Seres Vivos.

## Propuestas para aprobación

### RSV-06b.2.1 — Nombres

Aplicar los cinco nombres aprobados a name/nombre; conservar 41 nombres, IDs, rutas y distinción entre las dos Serpientes mediante ID y título. No usar nombre como clave única.

### RSV-06b.2.2 — Títulos y transliteraciones

Sincronizar title/titulo con título plano del catálogo aprobado (35 cambios en cada registro, 11 iguales). Incorporar transliteration en fuente y transliteracion en registro (45 valores no vacíos; cadena vacía para Serpiente sobrenatural, cuyo calificador se registra aparte). Conservar el calificador como texto no hebreo; no introducir lemas.

### RSV-06b.2.3 — Modelo estructurado

Copiar living_modal aprobado a cada entrada fuente (46), incluida remisión explícita, y derivar modal_body de sus párrafos y texto Ver, siguiendo precedente de Objetos y Materiales. Mantener el modelo como autoridad del resumen; no usar body/text históricos para generar modales. El registro conserva metadatos de identidad y transliteración, no duplica párrafos. No añadir canonical plano ambiguo; living_modal.canonical sigue siendo ID propio, mientras ficha_principal conserva el destino de remisión. No modificar body ni text hasta RSV-06b.3. Catálogo docs/assets/entries.json ya coincide; no reescribir en esta subfase. Actualizar generador en RSV-06c.

### RSV-06b.2.4 — Identidad, remisiones y búsqueda

Conservar diez remisiones, ocho destinos, 46 rutas, remisiones entrantes y variantes aprobadas existentes. Los cinco nombres históricos se mantienen como términos de búsqueda, no como variantes léxicas nuevas ni equivalencias taxonómicas (especialmente Centáurea/Espino). Cotejar y normalizar data-search en RSV-06c; no cambiar enlaces ni añadir entradas.

### RSV-06b.2.5 — Control transversal y excepción histórica

Mantener 598 registros fuente y maestro y 597 modales; tribus/amorreo es redirección histórica a tribus/amorreos conforme a RT-06, no falta un modal. Preservar demás categorías, menciones, relaciones, referencias, fuentes, imágenes y cuerpos íntegros; conciliación de contenido/menciones/relaciones y Arena/Rocío en subfases posteriores. Comprobar cambios por campo, paridad de modelos, IDs y recuentos, sin publicar.

## Matriz individual (46)

Los valores actuales de nombre y título coinciden entre fuente y registro maestro. Cada fila propone el valor del catálogo modal certificado. Se añade el modelo living_modal a las 46 entradas fuente; el modelo del catálogo permanece intacto.

| ID | Nombre anterior → aprobado | Título actual (fuente/registro) | Título propuesto | Acción título | Remisión |
|---|---|---|---|---|---|
| animales/alamo | Álamo | Álamo (liḇneh) | Álamo (liḇneh) | Conservar | — |
| animales/almendra | Almendra | Almendra | Almendra (šāqēḏ) | Cambiar | animales/almendro |
| animales/almendro | Almendro | Almendro (lûz, šāqēḏ) | Almendro (lûz, šāqēḏ) | Conservar | — |
| animales/angel-de-jehova | Ángel de Jehová | Ángel de Jehová (\*malʾaḵ YHWH\*) | Ángel de Jehová (malʾaḵ YHWH) | Cambiar | — |
| animales/angeles | Ángeles | Ángeles (\*malʾāḵîm\*) | Ángeles (malʾāḵîm) | Cambiar | — |
| animales/arbol-de-la-vida | Árbol de la Vida | Árbol de la Vida (\*ʿēṣ haḥayyîm\*) | Árbol de la Vida (ʿēṣ haḥayyîm) | Cambiar | — |
| animales/arbol-de-la-ciencia-del-bien-y-del-mal | Árbol de la Ciencia del Bien y del Mal → Árbol del Conocimiento del Bien y del Mal | Árbol de la Ciencia del Bien y del Mal (\*ʿēṣ haddaʿaṯ ṭôḇ wārāʿ\*) | Árbol del Conocimiento del Bien y del Mal (ʿēṣ haddaʿaṯ ṭôḇ wārāʿ) | Cambiar | — |
| animales/zarzal | Zarzal → Arbustos | Zarzal (\*səḇāḵ\*) | Arbustos (səḇaḵ, śîaḥ) | Cambiar | — |
| animales/asno | Asno | Asno (\*ḥămôr\*) | Asno (ḥămôr) | Cambiar | — |
| animales/asno-montes | Asno montés | Asno montés (\*pereʾ\*) | Asno montés (pereʾ) | Cambiar | animales/onagro |
| animales/aves-de-rapina | Aves de rapiña | Aves de rapiña (\*ʿayiṭ\*) | Aves de rapiña (ʿayiṭ) | Cambiar | — |
| animales/becerro | Becerro | Becerro (\*ʿēḡel\*) | Becerro (ʿēḡel) | Cambiar | animales/ganado-bovino |
| animales/burro | Burro | Burro (\*ḥămôr\*) | Burro (ḥămôr) | Cambiar | animales/asno |
| animales/caballo | Caballo | Caballo (sûs) | Caballo (sûs) | Conservar | — |
| animales/cabra | Cabra | Cabra (\*ʿēz\*) | Cabra (ʿēz) | Cambiar | — |
| animales/camello | Camello | Camello (\*gāmāl\*) | Camello (gāmāl) | Cambiar | — |
| animales/cardo | Cardo | Cardo (\*dardar\*) | Cardo (dardar) | Cambiar | — |
| animales/carnero | Carnero | Carnero (ayil) | Carnero (ʾayil) | Cambiar | animales/oveja |
| animales/ciervo | Ciervo | Ciervo (ʾayyāl, ʾayyālāh) | Ciervo (ʾayyāl, ʾayyālāh) | Conservar | — |
| animales/cordero | Cordero | Cordero (\*śeh\*) | Cordero (śeh) | Cambiar | animales/oveja |
| animales/cuervo | Cuervo | Cuervo (\*ʿōrēḇ\*) | Cuervo (ʿōrēḇ) | Cambiar | — |
| animales/encina | Encina | Encina (ʾallôn, ʾēlôn) | Encina (ʾallôn, ʾēlôn) | Conservar | — |
| animales/centaurea | Centáurea → Espino | Centáurea (\*qôts\*) | Espino (qôṣ) | Cambiar | — |
| animales/ganado-bovino | Ganado Bovino | Ganado Bovino (\*bāqār\*) | Ganado Bovino (bāqār) | Cambiar | — |
| animales/higuera | Higuera | Higuera (\*təʾēnāh\*) | Higuera (təʾēnāh) | Cambiar | — |
| animales/lentejas | Lentejas | Lentejas (\*ʿădāšîm\*) | Lentejas (ʿădāšîm) | Cambiar | — |
| animales/leon | León | León (ʾaryēh, ʾărî) | León (ʾaryēh, ʾărî) | Conservar | — |
| animales/lobo | Lobo | Lobo (zəʾēḇ) | Lobo (zəʾēḇ) | Conservar | — |
| animales/mandragora | Mandrágora | Mandrágora (dûḏāʾîm) | Mandrágora (dûḏāʾîm) | Conservar | — |
| animales/matorral | Matorral | Matorral (sebak) | Matorral (səḇaḵ) | Cambiar | animales/zarzal |
| animales/nefilim | Nefilim | Nefilim (\*nəfîlîm\*) | Nefilim (nəfîlîm) | Cambiar | — |
| animales/olivo | Olivo | Olivo (\*zayiṯ\*) | Olivo (zayiṯ) | Cambiar | — |
| animales/onagro | Onagro | Onagro (\*pereʾ\*) | Onagro (pereʾ) | Cambiar | — |
| animales/oveja | Oveja | Oveja (\*ṣōʾn\*) | Oveja (ṣōʾn) | Cambiar | — |
| animales/paloma | Paloma | Paloma (\*yônāh\*) | Paloma (yônāh) | Cambiar | — |
| animales/palomino | Palomino → Pichón | Palomino (ben yonah) | Pichón (gôzāl, ben-yônāh) | Cambiar | animales/paloma |
| animales/platano-oriental | Plátano oriental | Plátano oriental (ʿarmôn) | Plátano oriental (ʿarmôn) | Conservar | — |
| animales/querubin | Querubín | Querubín (\*kərûḇ\*) | Querubín (kərûḇ) | Cambiar | — |
| animales/serpiente | Serpiente | Serpiente (ser sobrenatural) | Serpiente (ser sobrenatural) | Conservar | — |
| animales/serpiente-natural | Serpiente (animal) → Serpiente | Serpiente (\*nāḥāš\*) | Serpiente (nāḥāš) | Cambiar | — |
| animales/tamarisco | Tamarisco | Tamarisco (\*ʾēšel\*) | Tamarisco (ʾēšel) | Cambiar | — |
| animales/tortola | Tórtola | Tórtola (\*tôr\*) | Tórtola (tôr) | Cambiar | — |
| animales/trigo | Trigo | Trigo (ḥiṭṭāh) | Trigo (ḥiṭṭāh) | Conservar | — |
| animales/vaca | Vaca | Vaca (\*pārāh\*) | Vaca (pārāh) | Cambiar | animales/ganado-bovino |
| animales/vid | Vid | Vid (\*gefen\*) | Vid (gefen) | Cambiar | — |
| animales/vina | Viña | Viña (\*kerem\*) | Viña (kerem) | Cambiar | animales/vid |

## Esquema y separación de responsabilidades

- Fuente: name, title, transliteration, modal_body (derivado), living_modal (modelo aprobado completo); conservar body/text, mentions y demás campos. No introducir canonical plano con semántica distinta entre categorías.
- Registro: nombre, titulo, transliteracion y calificador cuando proceda; conservar ficha_principal, es_remision, remisiones_entrantes, ruta, variantes, menciones, relaciones y fuentes. Los párrafos pertenecen a los datos fuente, no al registro maestro.
- Catálogo modal: ya coincide, sin cambios en RSV-06b.2. Generadores y búsqueda en RSV-06c. El cuerpo extenso de fuente requiere revisión separada RSV-06b.3.
- Doble nombre Serpiente: animales/serpiente-natural (nāḥāš) y animales/serpiente (ser sobrenatural), sin colisión de IDs ni de títulos. No desambiguar con cambio de nombre contrario a RSV-06a.
- Alias históricos: mantener en búsqueda, no convertirlos en sinónimos científicos o equivalencias léxicas. Se conservan variantes existentes Almendra/Almendras de Almendro y Cierva de Ciervo.

La matriz JSON incluye valores exactos de cada campo propuesto, párrafos, destinos, comprobaciones y hashes de base. No se ejecutan pruebas en navegador en esta subfase.
