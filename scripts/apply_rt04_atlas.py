"""Reaplica la navegación RT-04 sobre las fichas editoriales ya reconstruidas.
Ejecutar después de integrar las 44 fichas principales y el índice RT-01.
No sustituye ni regenera contenido académico.
"""
from pathlib import Path
from urllib.parse import quote
import re,json,shutil
R=Path(__file__).resolve().parents[1]
P=R/'docs/apendices'
A=R/'assets/atlas'
D=R/'docs/assets/atlas'
g=json.loads((A/'pentateuco.geojson').read_text())
features={f['properties']['id']:f for f in g['features']}
assert len(features)==44
index=P/'tribus/index.html'
s=index.read_text()
assert len(re.findall(r'<a class="entry-row tribus"',s))==46,'Reconstruir primero el índice RT-01'
for eid,f in features.items():
    p=P/eid/'index.html'
    assert p.is_file(),f'Reconstruir primero {eid}'
    h=p.read_text()
    if '#pueblo='+quote(eid,safe='') not in h:
        kind=f['properties']['kind']
        label={'rotulo':'Ver referencia regional','sin_territorio':'Consultar distribución sin territorio compacto','desconocida':'Consultar ubicación desconocida'}.get(kind,'Ver territorio o núcleo de referencia')
        panel='<div class="map-links"><strong>En el Atlas de Pueblos</strong><a href="../../../apendices/atlas-pueblos/index.html#pueblo='+quote(eid,safe='')+'">'+label+' ↗</a></div>'
        h,n=re.subn(r'(<div class="entry-body tribus">.*?</p>)',lambda m:m[0]+panel,h,count=1,flags=re.S)
        assert n==1,eid
        p.write_text(h)
mark=re.search(r'<span class="tribe-index-mark".*?</svg></span>',s,re.S)[0]
def row(m):
    text=m[0]; eid='tribus/'+m[1]
    if features.get(eid,{}).get('geometry') and 'tribe-index-mark' not in text:
        text=text.replace('<span class="entry-row-tail">','<span class="entry-row-tail">'+mark)
    return text
s=re.sub(r'<a class="entry-row tribus"[^>]*href="([^"]+)/index.html".*?</a>',row,s,flags=re.S)
s=s.replace('El icono de pueblo indica una localización representada en el Atlas.','El icono de pueblo indica una referencia geográfica representada en el Atlas (área, núcleo o rótulo regional).')
assert s.count('class="tribe-index-mark"')==37
index.write_text(s)
D.mkdir(parents=True,exist_ok=True)
for name in ('pentateuco.geojson','visor.js','atlas.css','relieve.webp'):
    shutil.copyfile(A/name,D/name)
(P/'atlas-pueblos').mkdir(parents=True,exist_ok=True)
shutil.copyfile(R/'editorial/rt-tribus/rt04-atlas-template.html',P/'atlas-pueblos/index.html')
print('RT-04: navegación reaplicada, sin regenerar las fichas.')
