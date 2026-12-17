"""Concilia identidades, cartografía e imágenes sin escribir en docs ni publicar.

Sin argumentos verifica el candidato. --out crea el conjunto en un directorio nuevo.
"""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import re
import unicodedata

from build_rl04f import ROOT, RL, FOLDER, read, key, check, blob, build as maps

B = RL/'cartografia/rl04b2'
E = RL/'cartografia/rl04e'
ATLAS = ROOT/'docs/assets/atlas/pentateuco.geojson'
OSM = ROOT/'docs/apendices/cartografia-detalle/rios-modernos-propuestos.geojson'
PAGES = ROOT/'docs/apendices'
PLACES = 'lugares/'


def normalize(s):
    folded = unicodedata.normalize("NFKD", s.casefold())
    return ' '.join(''.join('' if unicodedata.combining(ch) else
                   ch if ch.isalnum() else ' ' for ch in folded).split())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate_layers():
    check(blob(ATLAS)=='3a226a790d6c349144db8669d5d8dbf356541dda', 'Atlas de Pueblos')
    tribes = read(ATLAS)['features']
    check(len(tribes)==44 and all(f['properties']['id'].startswith('tribus/') for f in tribes), 'Tribus')
    check(blob(OSM)=='affac3be1c7f6b06766de3d000f3d952d56e6ac4', 'Zarqa')
    check([f['properties']['relacion_osm'] for f in read(OSM)['features']
           if f['properties']['id']=='lugares/jaboc']==[10323868], 'atribución')
    manifest = read(B/'consolidado/manifest.json')
    for layer in ['rivers', 'lakes']:
        check(blob(B/(layer+'.geojson'))==manifest['source_git_blobs'][layer], layer)
    for name, info in manifest['regions'].items():
        f = B/'consolidado'/(name+'-v3.webp')
        check(sha(f.read_bytes())==info['expected'][f.name],name)
    return dict(atlas=blob(ATLAS),jaboc=blob(OSM),fondos=blob(B/'consolidado/manifest.json'))


def validate_approval(protocol, d):
    signed = RL/'rl04e-aprobacion.json'
    act = read(signed)
    stage = protocol['subfases'][4]
    check(stage['estado']==act['estado']=='cerrada_definitivamente' and
          stage['avance']['acta']['sha']==blob(signed) and act['revision']==d['revision']==2 and
          not act['publicacion'] and not stage['avance']['decisiones_pendientes'],'acta')
    check(act['control']==d['control'] and act['custodia']['sha256']==d['archivo_originales']['sha256']
          and act['custodia']['ruta']=='BIBLILU WEB/'+d['archivo_originales']['nombre'],'custodia')
    for f in act['referencias']:
        check(blob(ROOT/f['path'])==f['sha'], 'documento aprobado', f['path'])
    groups = key(act['aprobaciones'])
    check(set(groups)=={f'RL-04e.{n}' for n in range(1,5)},'decisiones')
    for decision in d['decisiones']:
        k = decision['id']
        a = groups[k]
        chosen = ([f['recurso'] for x in d['registros'] for f in x['figuras']] if k=='RL-04e.4'
                  else [x['id'] for x in d['registros'] if x['grupo']==k])
        check(chosen==a['incluye'] and a['estado']=='aprobada' and a['alcance']==decision['alcance'], k)
        check(sum(m['id']==k and m['decision']=='aprobada' for m in protocol['aprobaciones'])==1,k)
    return blob(signed)


def bundle():
    protocol = read(RL/'rl04a4-protocolo-revision-individual.json')
    graphic = read(RL/'rl04e-propuestas.json')
    approval = validate_approval(protocol, graphic)
    layers = validate_layers()
    pre = read(RL/'rl01c5-candidato-consolidado.json')
    structure = read(RL/'rl02c-candidato-consolidado.json')
    ident = key(pre['registros'])
    headings = key(structure['registros'])
    text = key(read(RL/'rl03n4-candidato-consolidado.json')['registros'])
    spatial = key(read(RL/'rl04c-propuestas.json')['registros'])
    master = key(protocol['registros'])
    images = key(graphic['registros'])
    validated = maps()
    for name, content in validated.items():
        check(content==read(FOLDER/name), name)
    locations = key(validated['fichas.json']['registros'])
    check(len(master)==106 and all(t.keys()==master.keys() for t in
          (ident,headings,text,spatial,images,locations)), 'IDs de las seis etapas')
    aliases = {}
    for link in structure['redirecciones']:
        i, target = link['origen'],link['destino_propuesto']
        check(i not in master and target in master and i not in aliases and
              blob(PAGES/i/'index.html')==link['sha_original'],i)
        aliases[i]=target
    check(aliases=={'lugares/gerar-2':'lugares/gerar','lugares/bela-2':'lugares/bela',
                    'lugares/tigris':'lugares/hidekel'},'redirecciones')
    check({s if isinstance(s,str) else s['origen'] for s in pre['redirecciones']}==set(aliases),'RL-01')
    approved_media = {r['id']:r for r in graphic['fuentes'] if r['uso']=='propuesto'}
    places, new_names, used, pairs = [], {}, [], set()
    for i, base in master.items():
        t,h,c,g,l = text[i],headings[i],spatial[i],images[i],locations[i]
        check(t['titulo']==h['titulo']==base['titulo']==c['titulo']==g['titulo']==l['titulo'] and
              t['principal']==l['destino']==g['destino']==ident[i]['principal']==h['principal']==base['principal']
              and text[t['principal']]['principal']==t['principal'],i,'identidad')
        check(set(h['variantes'])<=set(t['variantes']),i,'pérdida de variantes')
        extra = [v for v in t['variantes'] if v not in h['variantes']]
        if extra:
            new_names[i]=extra
        check(h['indice']['ruta']==i.split('/')[1]+'/index.html',i,'ruta')
        if i=='lugares/egipto':
            check(blob(PAGES/i/'index.html')==h['html_heredado']['html_sha']
                  and t['preservacion_aprobada'] and not g['figuras'],i,'excepción')
        src = ROOT/t['redaccion']['archivo']
        check(blob(src)==t['redaccion']['sha']==base['fuente_academica']['sha'],i,'anclaje de fuente')
        book = read(src)
        item, = [v for v in book.get('registros',[book]) if v.get('id_ficha',v.get('id'))==i]
        refs=t['menciones_BES']
        check(refs==ident[i]['menciones_proyectadas']==h['menciones_proyectadas']==c['menciones_BES']
              ==item['referencias']['menciones_BES'] and len(refs)==len(set(refs)),i,'cambios BES')
        check(all(re.fullmatch(r'Gn [1-9]\d?:[1-9]\d*',v) for v in refs),i,'formato')
        pairs.update((i,v) for v in refs)
        for ref in item['referencias'].get('retornos_a_consolidar_en_principal',[]):
            check(ref in text[t['principal']]['menciones_BES'],i,ref)
        dec=base['decision_grafica']
        check(dec['estado']=='aprobada' and dec['revision']==2 and dec['propuesta']==g['grupo']
              and dec['decision']==g['propuesta'] and dec['recursos']==[f['recurso'] for f in g['figuras']],i)
        for fig in g['figuras']:
            a=fig['anclaje']
            sec, = [s for s in item['secciones'] if s['titulo']==a['apartado']]
            k=a['despues_de_parrafo']
            check(1<=k<=len(sec['parrafos']) and sha(sec['parrafos'][k-1].encode())==a['sha256'],i,'párrafo')
            rid=fig['recurso']
            check(approved_media[rid]['ficha']==i==t['principal'],rid)
            used.append(rid)
        form=[t['titulo'],*t['variantes'],t['transliteracion'],t['forma_original'],t['subtitulo_historico']]
        terms=list(dict.fromkeys(normalize(q) for q in form if q and normalize(q)))
        places.append(dict(id=i,titulo=t['titulo'],principal=t['principal'],orden=h['indice']['orden'],
                           transliteracion=t['transliteracion'],original=t['forma_original'],
                           variantes=t['variantes'],busqueda=terms,icono=l['icono'],fuente=t['redaccion']['sha'],
                           menciones_base_RL05=refs,regimen=t['regimen'],figuras=g['figuras'],
                           decision=g['grupo'],presentacion=g.get('composicion')))
    check(len(pairs)==379 and len({v for _,v in pairs})==259,'menciones o versos')
    check(len(used)==36 and set(used)==set(approved_media),'imágenes')
    check(new_names=={'lugares/on':['Heliópolis','Iunu'],'lugares/pau':['Pai'],'lugares/peniel':['Penuel'],
                      'lugares/rameses':['Pi-Ramsés','Pi-Ramesse','Ramsés']}, 'variantes académicas')
    check(sorted(x['orden'] for x in places)==list(range(1,107)), 'orden')
    check('hidekel' in key(places)['lugares/hidekel']['busqueda'], 'variante del Tigris')
    files = {}
    for rid in used:
        v=approved_media[rid]
        copy=v['copia']
        path=E/'muestras'/(rid+'.webp')
        check(path.name==copy['nombre'] and sha(path.read_bytes())==copy['sha256'],rid)
        files[rid]={k:v[k] for k in ('archivo','credito','fuente','licencia','licencia_url',
                                      'cambios','condicion_copia','nota_de_credito','sha256','copia')}
        files[rid]['ruta']=path.relative_to(ROOT).as_posix()
    stats=dict(fichas=len(places),principales=sum(q['id']==q['principal'] for q in places),
               remisiones=sum(q['id']!=q['principal'] for q in places),redirecciones=len(aliases),
               transliteraciones=sum(bool(q['transliteracion']) for q in places),
               variantes=sum(len(q['variantes']) for q in places),menciones_para_cotejo=len(pairs),
               versiculos=len({v for _,v in pairs}),imagenes=len(used),
               fichas_ilustradas=sum(bool(q['figuras']) for q in places),
               iconos=sum(q['icono'] for q in places),parejas=sum(len(r['mapas']) for r in locations.values()))
    check(list(stats.values())==[106,102,4,3,105,55,379,259,36,32,67,127],stats)
    return dict(fase='RL-04f',estado='candidato_de_integracion',publicacion=False,
                actas=[validated['fichas.json']['aprobacion'],approval],capas=layers,control=stats,
                redirecciones=aliases,variantes_de_RL03=new_names,
                recursos=files,registros=places)


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path)
    folder=cli.parse_args().out
    obj=bundle()
    data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
    name='integracion.json'
    if folder:
        folder=folder.resolve()
        check(not folder.is_relative_to(ROOT/'docs'),'salida')
        folder.mkdir(parents=True,exist_ok=False)
        (folder/name).write_bytes(data)
    else:
        check((FOLDER/name).read_bytes()==data, 'Candidato divergente')
    print(obj['control'])
