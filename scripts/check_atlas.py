"""RT-04: control estático del Atlas y sus enlaces."""
from pathlib import Path
from urllib.parse import quote
import json,re,subprocess
R=Path(__file__).resolve().parents[1]
A=R/'assets/atlas'
D=R/'docs/assets/atlas'
P=R/'docs/apendices'
for name in ['pentateuco.geojson','visor.js','atlas.css','relieve.webp']:
    assert (A/name).read_bytes()==(D/name).read_bytes(),name
g=json.loads((A/'pentateuco.geojson').read_text())
f=g['features']; ids={x['properties']['id']:x for x in f}
assert len(f)==len(ids)==44
assert sum(x['geometry'] is not None for x in f)==37
assert sum(x['properties']['kind']=='desconocida' and x['geometry'] is None for x in f)==6
assert ids['tribus/levitas']['geometry'] is None and ids['tribus/levitas']['properties']['kind']=='sin_territorio'
old=json.loads(subprocess.check_output(['git','show','3d33a24398db9ac17ed5fd8640ee0c0a534f5c12:assets/atlas/pentateuco.geojson']))
assert len(old['features'])==27
for x in old['features']:
    y=ids[x['properties']['id']]
    assert x['geometry']==y['geometry']
    assert all(y['properties'][k]==v for k,v in x['properties'].items())
p5=json.loads((R/'editorial/p5-genesis-25-50/tribus-rotulos-propuestos.geojson').read_text())
anchors={(x['properties']['id'],a['ordinal']):a for x in f for a in x['properties'].get('anclajes',[])}
assert len(anchors)==len(p5['features'])==19
for x in p5['features']:
    p=x['properties']; a=anchors[(p['id'],p['ordinal'])]
    assert a['coordinates']==x['geometry']['coordinates'] and a['rotulo']==p['rotulo']
for x in f:
    p=x['properties']; geom=x['geometry']
    assert p['colecciones'] and set(p['colecciones'])<={'genesis','posterior'}
    if p['kind']=='rotulo':
        assert geom['type'] in ('Point','MultiPoint')
        assert p['estado_coordenadas']=='aprobadas_RT04b'
        assert (geom['coordinates'] if geom['type']=='MultiPoint' else [geom['coordinates']])==[a['coordinates'] for a in p['anclajes']]
    s=(P/p['id']/'index.html').read_text()
    assert s.count('#pueblo='+quote(p['id'],safe=''))==1,p['id']
idx=(P/'tribus/index.html').read_text()
rows=re.findall(r'<a class="entry-row tribus"[^>]*href="([^"]+)"[^>]*>.*?</a>',idx)
assert len(rows)==len(set(rows))==46
for m in re.finditer(r'<a class="entry-row tribus"[^>]*href="([^"]+)"[^>]*>.*?</a>',idx):
    eid='tribus/'+m[1].split('/')[0]
    assert ('tribe-index-mark' in m[0])==bool(ids.get(eid,{}).get('geometry')),eid
assert set(ids)=={'tribus/'+r.split('/')[0] for r in rows}-{'tribus/hebreos','tribus/israel'}
print('RT-04 estático: 44 registros, 37 representados, 19 anclajes, 27 geometrías conservadas, 44 enlaces, 37 iconos; paridad de recursos.')
