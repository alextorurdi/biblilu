# Génesis · Entrega definitiva P4 · 30/11/2026

**137 fichas definitivas y un alta adicional (Zera) implementadas en la versión editorial; control integral superado; publicación pendiente de P9.**

[Estado y acta de cierre del lote](../fase4-genesis-plan-y-seguimiento.md) · [Registro maestro](../p4-registro-maestro-altas-genesis-25-50.md) · [Bibliografía](bibliografia.md) · [Siguiente fase](traspaso-p5-p6.md).

## Fuentes y datos

- `fuentes.json`: documentos definitivos aportados por el editor y sus huellas SHA-256.
- `alta-zera.json`: redacción adicional por encargo editorial, fuera del Word original.
- `fichas.json`: importación de las 137 fichas más Zera, con párrafos fuente y aprobación de la entrega.
- `catalogo.json`: fichas consolidadas, tres remisiones y actualizaciones de metadatos de 139 fichas existentes. Es la versión que debe consumir la integración futura.
- `menciones-resueltas.json`: conserva las 1.973 menciones de P3 y registra por separado el ID anterior y su resolución P4.
- `retrospectiva-genesis-1-24.json`: revisión de Materiales y Objetos sobre la RVR1960 existente, con falsos positivos conservados como controles.
- `bibliografia.json`: referencias y correspondencias del documento aportado; `complemento-bibliografico.json`: identificación de citas adicionales y decisión Elitzur; `bibliografia-consolidada.json`: resultado, con las 69 referencias históricas intactas.
- `coordenadas.json`: datos aportados, grados de certeza y tratamiento previsto en P5. Belén/Efrata comparten ficha; Esec/Sitna no reciben coordenadas inventadas.
- `notas-para-p6.json`: notas y enlaces separados de las fichas; `ajustes-de-importacion.json`: cambios mecánicos trazables.
- `fichas/*.md` y `bibliografia.md`: documentos de lectura generados desde los datos anteriores.
- `control-integracion.json`, `control-citas.json` y `control-validacion.json`: resultados de las comprobaciones.

## Validación final

[GitHub Actions 46372215585](https://github.com/alextorurdi/biblilu/actions/runs/46372215585): consolidación, constructor de revisión, validación de fichas y enlaces, y comprobación de no modificación de data/docs completadas correctamente. Informe generado: [control-validacion.json](control-validacion.json).

## Reproducción

La importación desde los tres documentos originales necesita `python-docx`. La consolidación, los documentos de lectura, la vista HTML y su control utilizan únicamente la biblioteca estándar de Python.

```bash
python scripts/import_genesis_p4.py fichas.docx bibliografia.docx coordenadas.docx
python scripts/consolidate_genesis_p4.py
python scripts/build_genesis_p4.py --dossiers --output /tmp/biblilu-p4-review
python scripts/check_genesis_p4.py --preview /tmp/biblilu-p4-review --write
```

Si se parte del repositorio, los datos importados y el alta adicional ya están presentes: comenzar por la consolidación. La salida HTML debe ser un directorio inexistente fuera del repositorio. El constructor rechaza escribir en `docs/` o sobrescribir una salida anterior. No ejecutar el generador público sobre estos datos hasta completar la integración P8–P9.

La vista de revisión conserva las páginas existentes, añade las nuevas fichas, sus remisiones, índices, catálogo emergente y enlaces bibliográficos. Las referencias a escenas aún inéditas se mantienen como texto. No incluye los recursos gráficos futuros de P5 ni sustituye la revisión visual general de P8.


**Actualización posterior P5-GEN-01 (30/11/2026):** el editor autorizó el alta independiente de Disón (hijo de Aná), con ID `onomastico/dison-hijo-de-ana`, y la reasignación de Gn 36:25. Disón (hijo de Seir) conserva título e ID histórico; Gn 36:26 y los cuatro hijos Hemdán, Esbán, Itrán y Querán permanecen asociados a él. El catálogo editorial vigente contiene 139 fichas (34 onomásticas); las 138 del cierre original P4 siguen siendo el hito histórico de aquella validación. Control integral de esta rectificación superado, sin publicación web.

**Validación P5-GEN-01:** [GitHub Actions 46376082061](https://github.com/alextorurdi/biblilu/actions/runs/46376082061) — OK, 139 fichas, 142 páginas, 3.233 enlaces locales y 29 nodos SVG; sin cambios en data/, docs/ ni assets/.
