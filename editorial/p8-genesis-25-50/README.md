# P8 · Integración de Génesis 25–50 (04/12/2026)

Estado: revisión local P8 reconstruida y validada; integración remota iniciada, sin publicar.
Se mantienen los 13 artículos con «Próximamente». El editor ha aprobado los seis lotes de P6; no se reabre su revisión editorial.

Base oficial: commit 4f1c35da82784c789ba87dc9ae4d96af88a0d617, Actions 47001611347, artefacto 15670431845 (SHA-256 e735e3f0bbcabf04c2458c92d3f8e490fff22c358d64d56eaf88004cc7faab3e). La rama de integración parte de main dcfe0d0801b13e10bb1786cdb04e325ea6182f5f.

La revisión final se reproduce a partir de los 821 archivos del sitio base, mediante 106 reemplazos y 102 archivos nuevos; total 923. Sin eliminaciones. El paquete local contiene overlay/ y manifest.json con hashes de cada archivo de la base y del resultado. La prueba local de reconstrucción fue correcta. Servidor HTTP local: 923 archivos + 675 rutas de directorio = 1598 peticiones correctas, bytes idénticos. Chromium bloquea la navegación HTTP en el entorno local; la prueba en Actions está preparada, no ejecutada.

## Continuación
1. Incorporar el contenido de editorial/p8-genesis-25-50/ del ZIP BIBLILU_P8_paquete_integracion.zip a esta rama. No copiar a docs/ ni a main. Incluir todos los archivos del overlay, sin normalizar finales de línea.
2. El flujo revision-p8-integracion.yml se ejecuta al subir el manifiesto o los recursos. Recupera la base exacta, reconstruye la revisión mediante scripts/integrar_genesis_p8.py y comprueba HTTP real con Chromium. No despliega.
3. Revisar resultados, corregir incidencias. Conservar permanentemente la base P6 (el artefacto caduca el 02/01/2027) y la capa P8; integrar el proceso con el generador oficial a partir de fuentes verificadas antes de P9. El constructor acepta una carpeta base ya generada o el ZIP exacto.
4. Completar el cotejo bibliográfico externo (18 entradas cotejadas selectivamente en P7) y la armonización cartográfica. Las imágenes de P6 proceden de los recursos incrustados en dosieres aprobados, no de maestros independientes verificados. No publicar ni cerrar P8 hasta superar las comprobaciones pendientes.

No se ha cambiado main ni el sitio publicado. Este registro no afirma que el paquete ya se haya subido.
