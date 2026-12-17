"""Consolidar únicamente las decisiones aprobadas de RL-04c y RL-04d.

Sin argumentos comprueba el candidato, con --out DIR lo genera fuera de docs.
No escribe en el catálogo, las páginas, el Atlas ni la geometría histórica P5.
"""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs

ROOT = Path(__file__).resolve().parents[1]
RL = ROOT/'editorial/rl-lugares'
READ = RL/'cartografia/rl04c'
FOLDER = RL/'cartografia/rl04f'


def check(ok, *msg):
    if not ok:
        raise ValueError(msg)


def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def key(items):
    result = {x["id"]:x for x in items}
    check(len(result)==len(items), "ID repetido")
    return result


def build():
    approval = read(RL/"rl04cd-aprobacion.json")
    protocol = read(RL/"rl04a4-protocolo-revision-individual.json")
    records = key(protocol["registros"])
    decisions = key(read(RL/"rl04c-propuestas.json")['registros'])
    plans = key(read(RL/"rl04d-propuestas.json")['registros'])
    flags = {r['id']:r['icono'] for r in read(RL/"rl04c-indice-candidato.json")['filas']}
    maps = key(read(READ/"catalogo-candidato.json"))
    links = read(READ/"control.json")['retornos']
    check(approval["estado"]=='cierre_editorial_aprobado' and not approval['publicacion'] and
          not protocol['publicacion'], "alcance")
    for item in approval["referencias"]:
        check(blob(ROOT/item['path'])==item['sha'],item['path'])
    for stage in protocol['subfases'][2:4]:
        check(stage['avance']['acta']['sha']==blob(RL/"rl04cd-aprobacion.json"), "acta")
    codes = [k for a in approval['aprobaciones'] for k in a['incluye']]
    check(len(codes)==139 and set(codes)=={v['propuesta'] for v in decisions.values()} |
          {v['propuesta'] for v in plans.values()} | {f'RL-04c.N{i}' for i in range(1,7)} |
          {'RL-04d.3'},"alcance de la aprobación")
    check(len(records)==106 and records.keys()==decisions.keys()==flags.keys(), "fichas")
    check(len(plans)==26 and maps.keys()==plans.keys(), "mapas")
    routes, markers, rows = set(), [], []
    for i,rec in records.items():
        d = decisions[i]
        check(rec['titulo']==d['titulo'] and rec['principal']==d['destino'] and
              rec['decision_geometria']['propuesta']==d['propuesta'] and
              rec['decision_geometria']['estado']=='aprobada', i)
        homes=[]
        for mid,m in maps.items():
            idx = [l['index'] for l in m['labels'] if i in l['entries']]
            context = any(z['id']==i for z in m.get('contextos',[]))
            if not idx and not context:
                continue
            check(not (context and idx),i,mid)
            back = [l for l in links if l['ficha']==i and l['mapa']==mid and l['accion']!='retirar']
            check(len(back)==1,i,mid)
            link=back[0]
            check(parse_qs(link['ancla'][1:])=={'mapa':[mid],('contexto' if context else 'lugar'):[i]}, i,mid)
            homes.append(dict(mapa=mid,indices=idx,vuelta=link['ancla'],externa=link['modulo_externo'],
                              clase='contexto' if context else 'lamina' if m.get('kind')=='raster' else 'rotulo'))
            routes.add((i,mid))
        check(flags[i]==any(m['indices'] for m in homes),i,"icono")
        entry = dict(id=i,titulo=d['titulo'],destino=d['destino'],icono=flags[i],
                     aprobacion=d['propuesta'],representacion=d['representacion'],mapas=homes)
        if d['capa_fisica']:
            entry['capa_actual']=d['capa_fisica']
        if rec['detalle']:
            entry['detalle']={'referencia':d['justificacion'],'simbolo':'sin_punto'}
        if d['geometria']:
            tr=d['detalle_P5']['tratamiento']
            probable=tr=='indicar_hipotesis'
            check(tr in ('indicar_hipotesis','conservar_referencia') and
                  d['geometria']==dict(type='Point',coordinates=d['detalle_P5']['coordenadas']) and
                  i==d['destino'],i,"punto")
            props={'id':i,'nombre':d['titulo'],'rotulo':d['titulo']+(' (?)' if probable else ''),
                   'tipo':'candidato' if probable else 'referencia','origen':d['detalle_P5']['origen'],
                   'nota':d['justificacion'],'aprobacion':d['propuesta']}
            markers.append(dict(type='Feature',id=i,properties=props,geometry=d['geometria']))
            entry['detalle']['simbolo']=props['tipo']
        rows.append(entry)
    check(routes=={(r['ficha'],r['mapa']) for r in links if r['accion']!='retirar'} and len(routes)==127,
          "navegación")
    check(sum(flags.values())==67 and len({i for i,mid in routes})==68, "iconos")
    check({(i,m) for i,m in routes if i=='lugares/save'}==set() and ('lugares/save-quiriataim','guerra-2') in routes,
          "Save")
    check({x['id'][8:] for x in markers if x['properties']['tipo']=='candidato'}=={'adulam','mahanaim','peniel'},
          "hipótesis")
    check({x['id'][8:] for x in markers if x['properties']['tipo']=='referencia'}=={'belen','dotan','bosra','on'},
          "referencias")
    check(sum('detalle' in r for r in rows)==31 and sum('capa_actual' in r for r in rows)==6 and
          sum(r['id']!=r['destino'] for r in rows)==4,"detalle o remisiones")
    check(sum(d['detalle_P5'] is not None and d['geometria'] is None for d in decisions.values())==13,
          'puntos sustituidos')
    check({(r['id'],m['mapa']) for r in rows for m in r['mapas'] if m['externa']}==
          {('lugares/egipto','p6-27-2'),('lugares/egipto','p6-30-7')},"Egipto")
    bundle={'fase':'RL-04f','estado':'base_cartografica_sin_integrar','publicacion':False,
            'aprobacion':blob(RL/'rl04cd-aprobacion.json'),
            'alias':{'lugares/tigris':'lugares/hidekel'},
            'alcance':'Datos para integración posterior. Ningún punto representa el lugar exacto de un episodio. No se alteran los originales P5 ni el Atlas.',
            'registros':rows}
    return {'fichas.json':bundle,'puntos.geojson':{'type':'FeatureCollection','features':markers}}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path)
    folder=cli.parse_args().out
    built=build()
    if folder:
        folder=folder.resolve()
        check(not folder.is_relative_to(ROOT/'docs'),"ruta de salida")
        folder.mkdir(parents=True,exist_ok=False)
    for name,obj in built.items():
        data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
        if folder:
            (folder/name).write_bytes(data)
        else:
            check(data==(FOLDER/name).read_bytes(),name)
    print("106 fichas, 127 parejas, 67 iconos, 31 referencias de detalle y 7 puntos")
