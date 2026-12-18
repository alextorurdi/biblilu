"""Contraste de citas. Solo se leen los datos del testigo, nunca se ejecuta SQL."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from rl05_evidencia import RL, ROOT, BOOKS, academic, blob, by_id, check, read, verse, expand, bible
from audit_rl05 import formatted

DIR=RL/'rl05'
SOURCE='https://github.com/iglesianazaret/biblia-reina-valera-1909-base-datos-sql/blob/d1fa3028898867483501e04a55b226fa76987bbe/data.sql'
FINGERPRINT='aa18dd14c402ed87e3854a354eb2eed364e423f6'
AB=('Gn Éx Lv Nm Dt Jos Jue Rt 1S 2S 1R 2R 1Cr 2Cr Esd Neh Est Job Sal Pr Ec Cnt Is Jer Lm Ez Dn '
    'Os Jl Am Abd Jon Miq Nah Hab Sof Hag Zac Mal Mt Mr Lc Jn Hch Ro 1Co 2Co Gá Ef Fil Col 1Ts 2Ts '
    '1Ti 2Ti Tit Flm Heb Stg 1P 2P 1Jn 2Jn 3Jn Jud Ap').split()
NAMES={**BOOKS,'Job':'Job','Gn':'Gen'}
INDEX={code:AB.index(short.replace(' ',''))+1 for short,code in NAMES.items() if short not in ('Ex','Rut','Abdías','1 Mac')}
INDEX['Obad']=31
LONG={'Génesis':'Gn','Éxodo':'Éx','Números':'Nm','Deuteronomio':'Dt','Josué':'Jos','Jueces':'Jue',
    'Isaías':'Is','Jeremías':'Jer','Ezequiel':'Ez','Primera de Reyes':'1 R','Segunda de Reyes':'2 R',
    'Primera de Crónicas':'1 Cr','Segunda de Crónicas':'2 Cr','Primera de Samuel':'1 S','Segunda de Samuel':'2 S',
    'Hechos':'Hch','Oseas':'Os','Mateo':'Mt','Marcos':'Mr','Lucas':'Lc','Juan':'Jn','Cantar de los Cantares':'Cnt',
    'Habacuc':'Hab','Miqueas':'Miq','Zacarías':'Zac','Amós':'Am','Salmo':'Sal','Joel':'Jl','Daniel':'Dn',
    'Apocalipsis':'Ap','Proverbios':'Pr','Hebreos':'Heb','Primera de Macabeos':'1 Mac','Nehemías':'Neh'}
PART=r'\d+:\d+(?:[–-](?:\d+:)?\d+)?(?:,\d+(?:[–-]\d+)?)*'
CITES=re.compile(r'(?<!\w)('+'|'.join(map(re.escape,NAMES))+r')\s+('+PART+'(?:; '+PART+')*)')
FULL=re.compile(r'\b('+'|'.join(map(re.escape,LONG))+r')\b')


def endpoints(text):
    """Citas explícitas con nombre y capítulo. No inferir el libro en alusiones sin nombre."""
    for name,allrefs in CITES.findall(FULL.sub(lambda m:LONG[m[0]],text)):
        for p in allrefs.split('; '):
            c,b=p.split(':',1)
            for span in b.split(','):
                a,_,v=span.replace('–','-').partition('-')
                yield name,int(c),int(a)
                if v:
                    d,w=v.split(':') if ':' in v else (c,v)
                    yield name,int(d),int(w)


def parse_point(label):
    name,cv=label.split(' ')
    c,v=cv.split(':')
    return AB.index(name)+1,int(c),int(v)


def audit(path):
    bes=bible()
    check(blob(path)==FINGERPRINT,'testigo RV 1909')
    raw=(ROOT/path).read_text(encoding='utf-8')
    data={(int(i),int(c),int(v)):s for i,c,v,s in
          re.findall(r"^\s*\((\d+), (\d+), (\d+), '(.*)'\)[,;]",raw,re.M)}
    check(len(data)==31102,'testigo de contraste incompleto')
    lengths=Counter((b,c) for b,c,v in data)
    refs=read(DIR/'referencias.json')
    matrix=read(DIR/'menciones.json')['fichas']
    covered=defaultdict(set)
    non_gen=[]
    passages=set()
    for i,rs in refs['referencias'].items():
        for rec in matrix[i]:
            if rec['clase'] in ['E','R']:
                covered[i].add(('Gen',*map(int,rec['ref'][3:].split(':'))))
        for y in rs:
            if y['tipo']=='Gn':
                covered[i].update(('Gen',*map(int,p.split(':'))) for p in y['versiculos'])
                continue
            if y['tipo']=='recepción':
                continue
            code=y['libro_osis']
            out=dict(ficha=i,cita=y['cita'])
            if code=='1Macc':
                check(i=='lugares/hebron' and y['cita']=='1 Mac 5:65','testigo complementario')
                out.update(testigo='Conferencia Episcopal Española',url='https://www.conferenciaepiscopal.es/biblia/1-macabeos/',
                           control='Cotejo editorial de 5:65, toma de Hebrón y de sus aldeas.')
                covered[i].add((code,5,65))
            else:
                book=INDEX[code]
                segment=[]
                for span in y['intervalos']:
                    c,v,d,w=map(int,re.split('[:-]',span))
                    for chapter in range(c,d+1):
                        for n in range(v if c==chapter else 1,(w if d==chapter else lengths[book,chapter])+1):
                            key=(book,chapter,n)
                            check(data.get(key),i,y['cita'],key)
                            covered[i].add((code,chapter,n))
                            passages.add(key)
                            segment.append(data[key])
                check(segment,i,y)
                out.update(testigo='RV 1909',cantidad=len(segment),
                           sha256=hashlib.sha256('\n'.join(segment).encode()).hexdigest())
            non_gen.append(out)
    check(len(non_gen)==250 and len(passages)==1620 and sum(y.get('cantidad',0)for y in non_gen)==1831,
          'cobertura externa')
    census=by_id(read(RL/'rl03n4-candidato-consolidado.json')['registros'])
    candidates=set()
    priority=set()
    gaps=defaultdict(set)
    all_units={}
    total=0
    for i,row in census.items():
        rec,table=academic(row)
        flags=refs['fuentes'][i]['indicios_de_acceso_limitado_RL03']
        for u in rec['matriz_trazabilidad']:
            uid=u['id'].removeprefix('lugares/')
            all_units[uid]=u
            if any(table[k]['url']=='https://www.biblegateway.com/' for k in u['fuentes']):
                candidates.add(uid)
                if set(u['fuentes'])<=set(flags):
                    priority.add(uid)
            for name,c,v in endpoints(u['texto']):
                total+=1
                code=NAMES[name]
                if (code,c,v) not in covered[i]:
                    if code=='Gen':
                        check(verse(c,v) in bes,i,c,v)
                    else:
                        check((INDEX[code],c,v) in data,i,c,v)
                    gaps[uid].add(f'{name} {c}:{v}')
    check(set(gaps)=={'bosra-R5','egipto-R8','gihon-R5','nilo-R2','nilo-R3','padan-aram-R6','rameses-R2'},gaps)
    check(len(candidates)==67 and len(priority)==29,'muestra')
    with (DIR/'apoyos-prioritarios.tsv').open(encoding='utf-8') as f:
        choices=list(csv.DictReader(f,delimiter='\t'))
    check(len(choices)==len(priority) and {x['unidad'] for x in choices}==priority,'expedientes')
    with (DIR/'apoyos-complementarios.tsv').open(encoding='utf-8') as f:
        extra=list(csv.DictReader(f,delimiter='\t'))
    check(len(extra)==38 and {x['unidad'] for x in extra}==candidates-priority,'complemento')
    choices+=extra
    pending=set()
    counts=Counter()
    for row in choices:
        uid=row['unidad']
        i='lugares/'+uid.rsplit('-R',1)[0]
        check(row['observacion'] and row['criterio'],uid)
        for label in row['pasajes_de_control'].split('|'):
            b,c,v=parse_point(label)
            if b==1:
                check(verse(c,v) in bes,label)
            else:
                check(data.get((b,c,v)),label)
            counts[label]+=1
            if not any((code,c,v) in covered[i] for code,book in INDEX.items() if b==book):
                pending.add((i,label))
    check(pending=={('lugares/bosra','Jer 48:24'),('lugares/en-mispat','Nm 13:3'),
          ('lugares/jordan','Mt 3:1'),('lugares/jordan','Mt 3:2'),('lugares/jordan','Mt 3:6'),
          ('lugares/moab','Dt 1:5'),('lugares/moab','Dt 29:1')},pending)
    suggestions=[
        ('gaza-R3','Los profetas mencionan Gaza entre las ciudades filisteas y denuncian, entre otras acciones, la deportación y venta de poblaciones (Am 1:6–8).',
         'Amós denuncia que Gaza deportó a comunidades enteras para entregarlas a Edom (Am 1:6–8).'),
        ('en-mispat-R3','Desde Cades los exploradores regresan al campamento con noticias de Canaán (Nm 13:26).',
         'Los exploradores regresaron a Cades, en el desierto de Parán, y allí informaron a Moisés, a Aarón y a la comunidad sobre la tierra de Canaán (Nm 13:3,26).'),
        ('jaboc-R3','Jefté lo menciona al recordar la historia de la región (Jue 11:13,22).',
         'El rey de los amonitas mencionó el Jaboc al reclamar el territorio, y Jefté volvió a citarlo en su respuesta (Jue 11:13–22).')]
    changes=[]
    for uid,before,after in suggestions:
        check(all_units[uid]['texto'].count(before)==1,uid)
        changes.append(dict(id='lugares/'+uid,antes=before,despues=after))
    supplements={'nilo':'Gn 41:1–7,17–57','padan-aram':'Gn 24:10','rameses':'Gn 47:1–6,11,27'}
    additions={k:[p for p in expand(v,bes) if ('Gen',*map(int,p[3:].split(':'))) not in covered['lugares/'+k]]
               for k,v in supplements.items()}
    return dict(estado='propuesta_sin_integrar',fuente=SOURCE,blob=FINGERPRINT,
        alcance='Ningún texto de contraste sustituye a BES. Una huella verifica la recuperación del pasaje. El cotejo semántico de las unidades con URL genérica consta en los dos archivos TSV.',
        control=dict(registros_fuera_de_Genesis=len(non_gen),versiculos_distintos_RV1909=len(passages),
                     extremos_con_nombre_de_libro=total,unidades_con_discrepancia=len(gaps),
                     unidades_con_url_generica=len(candidates),priorizadas=len(priority),complementarias=len(extra),
                     localizadores_de_control=sum(counts.values()),pasajes_de_control_distintos=len(counts)),
        referencias=non_gen,extremos_no_cubiertos={k:sorted(v) for k,v in gaps.items()},
        ampliar_apoyos_de_Genesis=additions,apoyo_externo_adicional_de_control=sorted(pending),
        propuestas_de_redaccion=changes,unidades_del_segundo_lote=sorted(candidates-priority))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rv',type=Path,required=True)
    parser.add_argument('--generar',action='store_true')
    args=parser.parse_args()
    result=audit(args.rv)
    content=(formatted(result)+'\n').encode()
    file='cotejo-apoyos.json'
    if args.generar:
        dest=ROOT/'build/rl05'
        dest.mkdir(exist_ok=True,parents=True)
        check(dest.resolve()==dest and not (dest/file).is_symlink(),dest)
        (dest/file).write_bytes(content)
    else:
        check((DIR/file).read_bytes()==content,'diferencia en apoyos')
    print(json.dumps(result['control'],ensure_ascii=False))
