# RT-07 — Cobertura de enlaces y preparación del cierre

Base pública 48a0b5480fe36d775817e5957a9ab7b6c5ff307d, candidato preliminar 11405a5ffda911b87250ca3aebedf6f645886694. No se publica. Reconstrucción de 932 archivos probada. Las escenas se mantienen intactas hasta aprobación de decisiones de enlace.

## RT-07a — Criterio de cobertura

- No exigir 46 disparadores textuales si el término no aparece como gentilicio o si existe una remisión canónica; no convertir nombres de personas ni lugares en tribus.
- Hebreos e Israel son remisiones: los seis usos de hebreo/hebreos de Gn 14:13; 39:14,17; 40:15; 41:12; 43:32 conducen ya a Israelitas. No duplicar modales ni crear enlaces artificiales.
- Caldeos: Gn 11:28,31; 15:7 contienen «Ur de los caldeos», enlace íntegro a Lugares. Preservarlo. Proponer enlace relacionado desde modal del lugar a Caldeos.
- Elamitas: Gn 10:22 se refiere al antepasado Elam y Gn 14:1,9 al territorio. Preservar ambos sentidos y ofrecer enlace relacionado a Elamitas en los modales correspondientes.
- Sidonios: Gn 10:15 se refiere al antepasado Sidón; Gn 10:19 y 49:13 son menciones geográficas. Gn 10:19 enlaza actualmente a Onomástico; proponer corrección a Lugares sin modificar texto. Ofrecer relación a Sidonios desde ambos modales.
- Efraín, Manasés, Rubén, Simeón y Leví: sus nombres son personales en numerosos versículos; conservar Onomástico y ofrecer relación a la tribu respectiva desde el modal. Especial interés Gn 48:5,20; 49:3–7 y genealogía 46. No crear un término «levitas» ausente de Génesis.
- Hijos de Israel (Gn 42:5;45:21;46:8): conservar la vinculación a Jacob en el nombre propio, ofrecer relación a Israelitas desde el modal de Jacob.

## RT-07b — Reproducibilidad y verificación

El script stage_genesis_rt.py verifica todos los blobs del candidato y reconstruye desde el commit público inmutable, pasando por T9/PA-09a–e; usa un diff binario de docs entre commits inmutables. Se debe repetir tras cualquier modificación aprobada. El candidato actual no está autorizado. Antes de publicar habrá que activar el constructor ordinario para la nueva edición y adaptar el verificador de despliegue (que hoy coteja solo T9 y PA-09a–e), sin sobrescribir manifiestos históricos. Mantener el requisito de autorización expresa antes de actualizar main. El control de publicación no se confunde con el control local del candidato.
