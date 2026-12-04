#!/usr/bin/env python3
"""Generar índice maestro P9 a partir del catálogo aprobado y relaciones reales.
Conserva el esquema histórico y añade procedencia de la revisión. No copia cuerpos.
"""
import argparse, collections, json, re
from pathlib import Path
from urllib.parse import urlsplit, unquote
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('site',type=Path);a.add_argument('output',type=Path);args=a.parse_args()
    site=args.site.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    snapshot=ROOT/'editorial/p9-genesis-25-50/historico/registro_maestro.json'
    old=read(snapshot if snapshot.is_file() else ROOT/'data/registro_maestro.json')
    p4=read(ROOT/'editorial/p4-genesis-25-50/catalogo.json')
    cat=read(site/'assets/entries.json')
    genealogy=read(site/'assets/genealogias/enlaces.json')
    maps=read(site/'assets/mapas/catalogo.json')
    atlas=read(site/'assets/atlas/pentateuco.geojson')['features']
    old_by={e['id']:e for e in old['entidades']}
    new_by={e['id']:e for e in p4['entries']+p4['remissions']}
    updates={e['id']:e for e in p4['existing_updates']}
    all_ids=set(cat)
    # Incluye las rutas históricas que se preservan sin una entrada modal propia.
    all_ids.update(e['id'] for e in old['entidades'] if e['es_remision'] and (site/e['ruta'].removeprefix('docs/')).is_file())
    rem={e['id']:e['ficha_principal'] for e in old['entidades'] if e['es_remision']}
    rem.update({e['id']:e['redirect_to'] for e in p4['remissions']})
    def canonical(id):
        seen=set()
        while id in rem:
            assert id not in seen,id
            seen.add(id);id=rem[id]
        assert id in all_ids,id
        return id
    incoming=collections.defaultdict(list)
    for id in rem:
        assert id in all_ids,id
        incoming[canonical(id)].append(id)
    maps_by=collections.defaultdict(list)
    for m in maps:
        for label in m['labels']:
            for id in label['entries']:
                assert id in all_ids,(m['id'],id)
                maps_by[id].append({'mapa':m['id'],'escena':m['scene'],'rotulo':label['label']})
    atlas_by={f['properties']['id']:f for f in atlas}
    entities=[]
    for id in sorted(all_ids):
        h=old_by.get(id,{});n=new_by.get(id,{});c=cat.get(id,{})
        assert h or n,(id,'sin origen editorial')
        assert (site/'apendices'/id/'index.html').is_file(),id
        category=id.split('/')[0]
        person=genealogy['entry_to_person'].get(id.split('/')[1]) if category=='onomastico' else None
        feature=atlas_by.get(id)
        related=sorted(set(h.get('relaciones_fichas',[])+n.get('related',[])+updates.get(id,{}).get('add_related',[])))
        assert set(related)<=all_ids,(id,related)
        sources=list(h.get('fuentes',[]))
        if n or id in updates:sources.append('editorial/p4-genesis-25-50/catalogo.json')
        if id=='onomastico/tiras':sources.append('editorial/p8-genesis-25-50/cotejo-bibliografico-lote-05-20261204.json')
        ent={'id':id,'categoria':category,'nombre':n.get('name',h.get('nombre',c.get('title'))),'titulo':c.get('title',h.get('titulo',n.get('title'))),'ficha_principal':canonical(id),'es_remision':id in rem,'remisiones_entrantes':sorted(incoming[id]),'variantes_aprobadas':sorted(set(h.get('variantes_aprobadas',[])+n.get('aliases',[])+p4.get('variants_existing',{}).get(id,[]))),'ruta':'docs/apendices/'+id+'/index.html','fuentes':sorted(set(sources)),'menciones_registradas':c.get('mentions',h.get('menciones_registradas',[])),'relaciones_fichas':related,'genealogias':{'persona_visor':person,'laminas':genealogy['person_to_sheets'].get(person,[])} if person else None,'mapas':maps_by[id],'atlas_pueblos':{'id':id,'delimitacion':feature['properties'].get('kind'),'representacion_geografica':bool(feature['geometry']),'fuente':'docs/assets/atlas/pentateuco.geojson'} if feature else None}
        entities.append(ent)
    for slug,person in genealogy['entry_to_person'].items():assert 'onomastico/'+slug in all_ids,(slug,person)
    assert set(atlas_by)<=all_ids
    by_cat=dict(collections.Counter(e['categoria'] for e in entities))
    result={'version_esquema':1,'proposito':old['proposito'],'libro':'Génesis','cobertura_texto':{'capitulos_disponibles':list(range(1,51)),'versiculos':1533,'capitulos_pendientes':[],'traducciones':{'1–24':'RVR60','25–50':'BES 2026'}},'fuentes':['editorial/p9-genesis-25-50/historico/registro_maestro.json (instantánea histórica generada)','editorial/p4-genesis-25-50/catalogo.json','editorial/p8-genesis-25-50/manifest.json','docs/assets/entries.json','docs/assets/genealogias/enlaces.json','docs/assets/mapas/catalogo.json','docs/assets/atlas/pentateuco.geojson'],'totales':{'rutas_registradas':len(entities),'fichas_principales':sum(not e['es_remision'] for e in entities),'remisiones':len(rem),'por_categoria':by_cat,'mapas':len(maps),'arboles_svg':len(list((site/'assets/genealogias').glob('*.svg'))),'entradas_con_menciones':sum(bool(e['menciones_registradas']) for e in entities)},'diagnostico':{'incidencias':[],'identidades_no_fusionadas':old['diagnostico']['identidades_no_fusionadas']},'entidades':entities}
    write(out/'registro_maestro.json',result)
    print('P9 registro maestro',json.dumps(result['totales'],ensure_ascii=False))
if __name__=='__main__':main()
