"""Prepara una lámina cartográfica P5 aislada, con rótulos regionales y fuentes fluviales modernas.
Uso: python scripts/build_genesis_p5_cartografia.py --output /tmp/p5-cartografia
No publica ni modifica las fuentes de la web.
"""
import argparse, html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'editorial/p5-genesis-25-50'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def fetch(url,timeout=45):
    with urlopen(Request(url,headers={'User-Agent':'BIBLILU editorial cartography/1.0 (https://github.com/alextorurdi/biblilu)'}),timeout=timeout) as r:
        return json.load(r)
def save(p,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def clip_segment(a,b,box):
    # Liang–Barsky; preserve line/box intersections, never join separate reaches.
    x,y=a[:2]; dx,dy=b[0]-x,b[1]-y
    lo,hi=0.,1.
    for p,q in [(-dx,x-box[0]),(dx,box[2]-x),(-dy,y-box[1]),(dy,box[3]-y)]:
        if p==0:
            if q<0:return None
        elif p<0:lo=max(lo,q/p)
        else:hi=min(hi,q/p)
        if lo>hi:return None
    return [[round(x+t*dx,6),round(y+t*dy,6)] for t in (lo,hi)]
def clip(lines,box):
    out=[]
    for line in lines:
        cur=[]
        for a,b in zip(line,line[1:]):
            pair=clip_segment(a,b,box)
            if pair is None:
                if len(cur)>1:out.append(cur)
                cur=[]
            elif cur and cur[-1]==pair[0]:cur.append(pair[1])
            else:
                if len(cur)>1:out.append(cur)
                cur=pair
        if len(cur)>1:out.append(cur)
    return out
def get_rivers(out):
    features=[]; errors=[]
    url='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_rivers_lake_centerlines.geojson'
    try:
        lines=[]
        for f in fetch(url)['features']:
            if str(f['properties'].get('name_en') or f['properties'].get('name','')).lower()!='nile':continue
            g=f['geometry']
            lines.extend(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']])
        reaches=clip(lines,[24,22,36,32])
        if not reaches:raise ValueError('No Egyptian Nile segments')
        features.append({'type':'Feature','properties':{'id':'lugares/nilo','nombre':'Nilo','fuente':url,'licencia':'Natural Earth, public domain','nota':'Curso moderno en Egipto; no reconstruye el delta antiguo.'},'geometry':{'type':'MultiLineString','coordinates':reaches}})
        print('RIO NILO',len(reaches),sum(map(len,reaches)),flush=True)
    except Exception as e:errors.append({'id':'lugares/nilo','error':str(e)})
    query='[out:json][timeout:35];(way["waterway"="river"]["name:en"~"^(Zarqa|Az Zarqa|Jabbok|Zarka)( River)?$",i](31.9,35.45,32.45,36.35);way["waterway"="river"]["name"~"^(Zarqa|Az Zarqa|Jabbok|Zarka)( River)?$",i](31.9,35.45,32.45,36.35);way["waterway"="river"]["name"~"الزرقاء"](31.9,35.45,32.45,36.35););out geom;'
    for endpoint in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']:
        try:
            result=fetch(endpoint+'?'+urlencode({'data':query}),50)
            ways={e['id']:e for e in result.get('elements',[]) if e.get('type')=='way' and len(e.get('geometry',[]))>=2}
            if not ways:raise ValueError('No named river ways')
            lines=[[[round(x['lon'],6),round(x['lat'],6)] for x in e['geometry']] for e in ways.values()]
            features.append({'type':'Feature','properties':{'id':'lugares/jaboc','nombre':'Jaboc / Zarqa','fuente':endpoint,'licencia':'ODbL 1.0; © OpenStreetMap contributors','atribucion':'https://www.openstreetmap.org/copyright','ids_osm':sorted(ways),'consulta':query,'nota':'Tramos modernos etiquetados como río Zarqa; no identifica el vado ni garantiza continuidad.'},'geometry':{'type':'MultiLineString','coordinates':lines}})
            print('RIO JABOC',len(lines),sum(map(len,lines)),flush=True)
            break
        except Exception as e:errors.append({'id':'lugares/jaboc','endpoint':endpoint,'error':str(e)})
    print('FUENTES FLUVIALES',len(features),'errores registrados',len(errors),flush=True)
    save(out/'rios-modernos-propuestos.geojson',{'type':'FeatureCollection','features':features,'errores':errors,'estado':'propuesta_pendiente_revision'})
    return features
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();out=args.output.resolve()
    if out.exists() or out==ROOT or ROOT in out.parents:parser.error('Directorio externo inexistente obligatorio')
    out.mkdir(parents=True)
    places=read(P/'lugares.json')['registros']; tribes=read(P/'tribus-rotulos-propuestos.geojson')
    assert len(places)==31 and len(tribes['features'])==19
    assert len({f['properties']['id'] for f in tribes['features']})==16
    assert tribes['sin_rotulo'][0]['id']=='tribus/levitas'
    rivers=get_rivers(out)
    shutil.copy2(ROOT/'docs/assets/atlas/relieve.webp',out/'relieve.webp')
    esc=html.escape
    def xy(c):return ((c[0]-24)*40,(44-c[1])*40)
    def point(c):
        x,y=xy(c);return f'{x:.2f},{y:.2f}'
    def link(id):return '../biblilu-p5-review/apendices/'+quote(id,safe='/')+'/index.html'
    def marker(c,label,colour,ref,id,kind):
        x,y=xy(c)
        return f'<g class="{kind}"><title>{esc(label+" — "+ref)}</title><circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="{colour}" stroke="#fff" stroke-width=".6"/><text x="{x+5:.2f}" y="{y-4:.2f}" fill="{colour}" font-size="8" paint-order="stroke" stroke="#fff" stroke-width="1.7">{esc(label)}</text></g>'
    paths=[]
    for f in rivers:
        for l in f['geometry']['coordinates']:
            paths.append('<path d="M'+' L'.join(map(point,l))+'" stroke="#197ca7" stroke-width="1.7" fill="none"/>')
    loc=[];rows=[]
    for p in places:
        coords=p.get('coordenadas')
        if coords is not None:
            loc.append(marker(coords,p['nombre'],'#9b511b',p['representacion'],p['id'],'lugar'))
        rows.append(f'<tr><td><a href="{link(p["id"])}">{esc(p["nombre"])}</a></td><td>{esc(p["representacion"])}</td></tr>')
    reg=[]
    for f in tribes['features']:
        p=f['properties']
        reg.append(marker(f['geometry']['coordinates'],p['rotulo'],'#285d4a',p['referencia'],p['id'],'tribu'))
    trows=[]
    for f in tribes['features']:
        p=f['properties']
        trows.append(f'<tr><td><a href="{link(p["id"])}">{esc(p["nombre"])}</a></td><td>{esc(p["rotulo"])}</td><td>{esc(p["referencia"])}</td></tr>')
    trows.append('<tr><td>Levitas</td><td>Sin territorio propio</td><td>Jos 21; Nm 35:1–8</td></tr>')
    body='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BIBLILU · Propuesta cartográfica P5</title><style>
body{font:16px Arial,sans-serif;color:#27392e;background:#f7f5ef;max-width:1200px;margin:auto;padding:24px}h1,h2{font-family:Georgia,serif}svg{width:100%;height:auto;background:#dce6e6;border:1px solid #bbb}table{border-collapse:collapse;width:100%;margin:12px 0}td,th{padding:7px;text-align:left;border-bottom:1px solid #ccc}a{color:#285d4a}button{padding:8px;margin:4px}small{line-height:1.5}.off{display:none}</style><h1>Cartografía P5 · propuesta de revisión</h1><p>Los rótulos tribales son anclajes regionales, no fronteras ni reconstrucciones de asentamientos patriarcales. Los ríos son trazados modernos; las localizaciones hipotéticas siguen siendo hipótesis.</p><p>''' + ''.join('<button type="button" data-view="'+v+'">'+label+'</button>' for v,label in [('0 0 1280 920','Oriente Próximo'),('398 403 130 133','Canaán y Transjordania'),('225 490 280 400','Egipto')]) + '''<button id="toggletribus">Mostrar/ocultar tribus</button><button id="togglelugares">Mostrar/ocultar lugares</button></p><svg id="mapa" viewBox="0 0 1280 920" role="img" aria-label="Mapa de revisión"><image href="relieve.webp" width="1280" height="920" preserveAspectRatio="none"/>''' + ''.join(paths) + '<g id="lugares">'+''.join(loc)+'</g><g id="tribus">'+''.join(reg)+'</g></svg><p><small>Relieve: recurso histórico del Atlas BIBLILU. Hidrografía: Natural Earth (dominio público); si hay trazados del Jaboc, © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, ODbL 1.0. Datos modernos, no reconstrucción histórica.</small></p><h2>Lugares</h2><table><tr><th>Ficha</th><th>Representación</th></tr>'+''.join(rows)+'</table><h2>Tribus</h2><table><tr><th>Ficha</th><th>Región</th><th>Referencia</th></tr>'+''.join(trows)+'</table><script>document.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>document.getElementById("mapa").setAttribute("viewBox",b.dataset.view));for(const x of ["tribus","lugares"])document.getElementById("toggle"+x).onclick=()=>document.getElementById(x).classList.toggle("off");</script></html>'
    (out/'index.html').write_text(body,encoding='utf-8')
    print('CARTOGRAFIA',len(loc),'puntos',len(reg),'rotulos de 16 tribus, 1 sin territorio',len(rivers),'rios',flush=True)
if __name__=='__main__':main()
