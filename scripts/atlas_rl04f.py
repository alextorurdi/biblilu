"""Compone la maqueta sin dependencias de red. Nunca modifica el sitio ni los expedientes."""
from argparse import ArgumentParser
from base64 import b64encode
import hashlib
import json
from pathlib import Path
import re

from build_rl04f import check, read, key, RL, ROOT, FOLDER, READ
from consolidate_rl04f import B, OSM, bundle

ADAPT = {
    'MarMediterráneo':'Mar Mediterráneo','NÉGUEV':'Neguev','SUR':'Desierto de Sur',
    'Sodoma (zona discutida)':'Sodoma (?)','Sodoma y Gomorra':'Sodoma y Gomorra (?)',
    'Brazo oriental':'Brazo oriental del Nilo','Wadi el-Arish':'Uadi el-Arish',
    'Cades*':'Cades','Beerseba*':'Beerseba','Gerar*':'Gerar (?)','Gerar':'Gerar (?)',
    'SINAÍ':'Sinaí','SINÁI':'Sinaí','CANAÁN':'Canaán','MAR MEDITERRÁNEO':'Mar Mediterráneo',
    'DESIERTO DE SIRIA':'Desierto de Siria','ALTA MESOPOTAMIA':'Alta Mesopotamia',
    'MESOPOTAMIA':'Mesopotamia','TRANSJORDANIA':'Transjordania','EGIPTO':'Egipto'
}
UNCERTAIN = {'Ur','Dan','Mahanaim','Peniel','Sucot de Jacob'}


def webp(path):
    return 'data:image/webp;base64,'+b64encode(path.read_bytes()).decode('ascii')


def prepare():
    data = bundle()
    check(read(FOLDER/'integracion.json')==data, 'Integración')
    plates = read(FOLDER/'composiciones.json')
    catalogue = key(read(READ/'catalogo-candidato.json'))
    master = key(read(RL/'rl04a4-protocolo-revision-individual.json')['registros'])
    entries = key(data['registros'])
    spatial = key(read(FOLDER/'fichas.json')['registros'])
    points = key(read(FOLDER/'puntos.geojson')['features'])
    bases = read(B/'consolidado/manifest.json')['regions']
    for name,obj in bases.items():
        obj['img']=webp(B/'consolidado'/(name+'-v3.webp'))
    frames = plates['marcos']
    maps = plates['mapas']
    check(len(maps)==26 and list(key(maps))==list(catalogue) and not plates['publicacion'], 'catálogo')
    for k,f in frames.items():
        x,y,X,Y = bases[f['fondo']]['bbox']
        a,b,c,d = f['bbox']
        check(x<=a<c<=X and y<=b<d<=Y, 'fuera del relieve',k)
    pairs = set()
    for m in maps:
        j=m['id']
        source=catalogue[j]
        m['escena']='Gn '+source['scene'].replace('-',',')
        m['lamina']=source.get('kind')=='raster'
        choices={}
        for q in source['labels']:
            n=q['index']
            label=q['label']
            if j=='promesas' and n==10:
                check(label=='del Nilo' and not q['entries'],j)
                choices[9]['indices'].append(n)
                continue
            name=ADAPT.get(label,label+' (?)' if label in UNCERTAIN else label)
            choices[n]=dict(n=n,nombre=name,ids=q['entries'],indices=[n])
        for q in source.get('contextos',[]):
            choices[-1]=dict(n=-1,nombre=q['label'],ids=[q['id']],indices=[],
                             nota=q['texto'].replace('; no','. No'))
        m['opciones']=list(choices.values())
        for q in choices.values():
            for i in q['ids']:
                link, = [a for a in spatial[i]['mapas'] if a['mapa']==j]
                check(set(q['indices'])<=set(link['indices']), i,j)
                pairs.add((i,j))
        for view in m['vistas']:
            if 'grupo' in view:
                check(view['marco']=='jaboc' and view['grupo']==[0,2]
                      and [choices[n]['ids'] for n in view['grupo']]==[['lugares/mahanaim'],['lugares/peniel']],
                      'montículos')
            seen=set()
            check(view['marco'] in frames,j)
            for n,x,y in view['rotulos']+view['orientacion']:
                check(n not in seen and (isinstance(n,str) or n in choices) and 0<x<100 and 0<y<100,j,n)
                seen.add(n)
    check(len(pairs)==127 and pairs=={(i,s['mapa']) for i,a in spatial.items() for s in a['mapas']},'vínculos')
    check(sum(len(m['vistas']) for m in maps)==35 and sum(len(m['opciones']) for m in maps)==174,
          'vistas y opciones')
    for i,r in entries.items():
        book = read(ROOT/master[i]['fuente_academica']['archivo'])
        source, = [s for s in book.get('registros',[book]) if s.get('id_ficha',s.get('id'))==i]
        sections=source['secciones']
        text = sections[0]['parrafos'][0]
        if i=='lugares/egipto':
            text='La ficha de Egipto conserva su edición actual. Aquí se muestran sus mapas relacionados.'
        r['descripcion']=re.sub(r'\[\[[^|]+[|]([^]]+)\]\]',r'\1',text)
        check('[[' not in r['descripcion'],i)
        r['mapas']=spatial[i]['mapas']
        if i in points:
            point=points[i]
            x,y=point['geometry']['coordinates']
            base='delta-nilo' if i=='lugares/on' else 'canaan'
            a,b,c,d=bases[base]['bbox']
            check(a<x<c and b<y<d,i)
            r['detalle']=dict(fondo=base,x=(x-a)/(c-a)*100,y=(d-y)/(d-b)*100,
                              **point['properties'])
        for fig in r['figuras']:
            info=fig['anclaje']
            sec,=[s for s in sections if s['titulo']==info['apartado']]
            fig['parrafo']=sec['parrafos'][info['despues_de_parrafo']-1]
    for r in data['recursos'].values():
        r['img']=webp(ROOT/r['ruta'])
        check(r['fuente'].startswith('https://') and r['licencia_url'].startswith(('http://','https://')),r['archivo'])
    river,=[f for f in read(OSM)['features'] if f['properties']['id']=='lugares/jaboc']
    check(river['geometry']['type']=='MultiLineString' and river['properties']['relacion_osm']==10323868,'Jaboc')
    return dict(mapas=maps,marcos=frames,bases=bases,lugares=entries,fotos=data['recursos'],
                alias=data['redirecciones'],zarqa=river,atribucion=spatial['lugares/jaboc']['capa_actual'])


def render():
    model=prepare()
    template=(FOLDER/'plantilla.html').read_text(encoding='utf-8')
    check(template.count('@@DATOS@@')==1,'plantilla')
    encoded=json.dumps(model,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    return template.replace('@@DATOS@@',encoded).encode()


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--out',required=True,type=Path)
    target=cli.parse_args().out.resolve()
    check(not any(target.is_relative_to(ROOT/q) for q in ('docs','editorial','scripts','.github'))
          and target.suffix=='.html','destino')
    target.parent.mkdir(parents=True,exist_ok=True)
    artifact=render()
    target.write_bytes(artifact)
    print(target.name,len(artifact),hashlib.sha256(artifact).hexdigest())
