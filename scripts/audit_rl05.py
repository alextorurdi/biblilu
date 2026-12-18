"""Cotejo RL-05 en memoria. Nunca genera ni modifica data, docs ni otros apéndices."""
import argparse
from rl05_evidencia import (ROOT,RL,F,OSHB,GEN_SHA,check,read,blob,load_html,by_id,
    scenes,old,backlinks,original,lexical,academic,references,number,tidy)
from collections import Counter, defaultdict
from pathlib import Path
from rl05_evidencia import external_support
import hashlib
import json
import re

L='lugares/'
CAVE=L+'cueva-de-macpela'
MAC=L+'macpela'
R=(L+'rehoboot','Gn 10:11')
EG={(L+'egipto','Gn 42:'+v) for v in ('5','6')}
BASE='8ab90fbc59b0c0caf712e65ab47f7cd2f8fb8528'
PENDING='propuesta_pendiente_de_aprobación'
TARGET=RL/'rl05'


def ordered(s):
    return sorted(s,key=lambda p:(p[0],number(p[1])))


def entry(i):
    return 'docs/apendices/'+i+'/index.html'


def classify(i,r,active):
    if (i,r)==R:
        return 'R','rĕḥōḇōṯ ʿîr recuperado expresamente en la nota aprobada. Solo en el candidato.'
    if (i,r) in EG:
        return 'C','BES explicita Egipto. Falta el nombre en el original. Conservar navegación contextual.'
    if (i,r) in active:
        if i==CAVE:
            return 'E','La cueva de la sepultura familiar. Referente explícito, distinto del nombre del campo.'
        if i==MAC:
            return 'E','Topónimo del terreno, con retorno propio aunque la expresión completa enlace a la cueva.'
        if (i,r)==(L+'canaan','Gn 50:11') or i==L+'adulam':
            return 'E','BES expresa la procedencia geográfica del gentilicio hebreo.'
        if i==L+'enoc':
            return 'E','Solo la segunda aparición, en la imposición del nombre a la ciudad.'
        if i==L+'galaad':
            return 'E','Región de Galaad, distinta del hito del pacto.'
        if i==L+'pacto-jacob-laban':
            return 'E','Denominación del hito del pacto. El objeto conserva su propio enlace.'
        if i==L+'edom':
            return 'E','Territorio, separado de Esaú y del colectivo.'
        return 'E','Expresión geográfica BES con respaldo léxico en el original.'
    slug=i[len(L):]
    if i==CAVE:
        return 'C','Tumba sin designación de la cueva.' if r=='Gn 50:5' else 'Otra cueva, la de Lot.'
    if slug=='egipto' and r=='Gn 15:18':
        return 'C','Parte del hidrónimo fronterizo. Sin mención independiente del país.'
    if slug=='nilo' and r=='Gn 15:18':
        return 'D','Identidad del río de Egipto discutida en la nota 107. No asignar al Nilo.'
    if slug=='eufrates':
        return 'C','«El río» no explicita el nombre Éufrates. Sin enlace automático.'
    if slug=='asiria' and r=='Gn 25:18' or slug=='adulam' or slug=='egipto' and r not in ['Gn 10:6','Gn 10:13']:
        return 'C','Evidencia hebrea sin topónimo expreso en BES ni recuperación explícita en nota.'
    if slug in ('cades','quiriat-arba','bela'):
        return 'C','Alias. Se computa en la ficha principal.'
    if slug in ('rehobot-pozo','rehobot-del-rio','save'):
        return 'C','Nombre parcial o compartido con otro lugar. Mantener el destino específico.'
    if slug in ('paran','el-paran','encina-de-more','montes-de-ararat'):
        return 'C','Retorno histórico ajeno al referente. Distinguir El-Parán y Parán.'
    if slug=='nilo':
        return 'C','BES emplea el nombre común río. Sin recuperación nominal.'
    if slug=='neguev':
        return 'C','Punto cardinal, sin designación del territorio.'
    if slug=='jehova-proveera':
        return 'C','Secuencia de sujeto y verbo sin función toponímica.'
    if slug=='edom' and r in ['Gn 36:9','Gn 36:43'] or slug=='canaan' and r.startswith('Gn 28:'):
        return 'C','Gentilicio o colectivo. Prevalece Tribus.'
    check(slug in {'asiria','canaan','cus','dan','edom','egipto','elam','enoc','havila','mamre',
                   'moab','sidon','siquem'},i,r)
    return 'C','Nombre personal, genealógico o colectivo sin mención geográfica independiente.'


def matrix(mt,q,pairs,backpairs,lkp,refs,caves):
    lex=lexical(mt)
    check(pairs-lex.keys()==EG|{(L+'canaan','Gn 50:11')},'ausencias léxicas')
    root,=[w for w in mt['Gn 50:11'][1] if '3669a' in w[1]]
    lex[L+'canaan','Gn 50:11']=[dict(lema='3669a',ids=[root[0]])]
    check({r for i,r in lex if i==CAVE}==set(caves)|{'Gn 19:30'},'cuevas')
    active=(pairs-EG)|{(CAVE,r) for r in caves}
    candidates=(lex.keys()|pairs|backpairs|lkp|{(CAVE,'Gn 50:5'),(L+'nilo','Gn 15:18'),
                (L+'eufrates','Gn 31:21'),(L+'eufrates','Gn 36:37')})
    inventory={i:[] for i in q}
    totals=Counter()
    for i,r in ordered(candidates):
        k=(i,r)
        cat,why=classify(i,r,active)
        totals[cat]+=1
        check((cat in ('E','R'))==(k in active) and (k not in active or lex.get(k)),i,r)
        record=dict(ref=r,clase=cat,motivo=why,base=k in pairs,apoyo=k in refs,
                    entrada_actual=k in lkp,retorno_actual=k in backpairs,OSHB=lex.get(k,[]))
        if mt[r][0]!=r:
            record['numeracion_MT']=mt[r][0]
        inventory[i].append(record)
    counts=dict(fichas=len(q),base=len(pairs),indicios=len(candidates),clases=dict(totals),
                computables=len(active),versiculos=len({r for i,r in active}),
                fichas_con_menciones=len({i for i,r in active}))
    check([totals['E'],totals['R'],len(active),counts['versiculos']]==[386,1,387,262],counts)
    check({r for i,r in active if i==L+'galaad'}=={'Gn 31:21','Gn 31:23','Gn 31:25','Gn 37:25'},'Galaad')
    check({r for i,r in active if i==L+'pacto-jacob-laban'}=={'Gn 31:47','Gn 31:48','Gn 31:49'},'hito')
    check({r for i,r in active if i==L+'edom'}=={'Gn 32:3','Gn 36:16','Gn 36:17','Gn 36:21','Gn 36:31','Gn 36:32'},'Edom')
    return dict(estado=PENDING,control=counts,fuente=dict(proyecto='Open Scriptures Hebrew Bible',
        version=OSHB,archivo='wlc/Gen.xml',blob=GEN_SHA,licencia='CC BY 4.0',
        url='https://github.com/openscriptures/morphhb/tree/'+OSHB,
        uso='Identificadores y lemas de palabras. Concordancia propia por referente y numeración BES.'),
        fichas=inventory),active


def footnotes(verses,notes):
    proposal=read(RL/'rl01c2-propuestas.json')['propuestas'][2]
    check(proposal['id']=='RL-01c.2c' and proposal['aprobada'] and
          proposal['nota_propuesta'].count('Rehobot-ir')==1,'nota RL-01')
    check(verses[R[1]]['notas']==['70'] and notes['70']['llamadas']==[R[1]] and 'Asur' in notes['70']['texto'],'Asur')
    check('Nilo' in notes['107']['texto'] and 'Gn 15:18' in notes['107']['llamadas'],'río de Egipto')
    seq=[]
    for r in sorted(verses,key=number):
        if r==R[1]:
            seq.append('nueva')
        seq.extend(verses[r]['notas'])
    mapping={n:i for i,n in enumerate(dict.fromkeys(seq),1)}
    check(len(mapping)==265 and len(seq)==266 and mapping['nueva']==70 and
          all(mapping[n]==int(n)+(int(n)>=70) for n in notes),'numeración')
    check(notes['214']['llamadas']==['Gn 37:5','Gn 37:8'] and mapping['214']==215,'nota compartida')
    nums=[]
    for n in sorted(notes,key=int):
        text=notes[n]['texto']
        check(text.startswith(n) and notes[n]['llamadas'],n)
        nums.append(dict(antes=int(n),despues=mapping[n],llamadas=notes[n]['llamadas'],
            sha256_texto_normalizado_sin_numero=hashlib.sha256(text[len(n):].encode()).hexdigest()))
    pos=verses[R[1]]['visible'].index('amplias calles')+len('amplias calles')
    return dict(estado=PENDING,control=dict(anteriores=len(notes),cambian=195,notas=len(mapping),llamadas=len(seq)),
                nueva=dict(ref=R[1],numero=70,ancla='amplias calles',despues_del_caracter=pos,
                           texto=proposal['nota_propuesta'],enlace='Rehobot-ir',destino=R[0]),equivalencias=nums)


def scan(verses,links,q):
    # Registrar también grafías completas sin enlace y variantes de búsqueda.
    terms={x['texto'] for group in links.values() for x in group if x['id'].startswith(L)}
    terms.update(v for rec in q.values() for v in rec['variantes'])
    regex=re.compile(r'(?<![\w-])(?:'+'|'.join(map(re.escape,sorted(terms,key=lambda t:(-len(t),t))))+r')(?![\w-])')
    found=[]
    for r in sorted(verses,key=number):
        text=verses[r]['visible']
        for x in links.get(r,[]):
            if x['capa']=='texto':
                start=x['inicio']
                end=start+len(x['texto'])
                check(text[start:end]==x['texto'],r,x)
                text=text[:start]+('#'*(end-start))+text[end:]
        found.extend((r,m[0]) for m in regex.finditer(text))
    check(found==[('Gn 14:17','Valle del Rey'),('Gn 15:18','Egipto'),('Gn 26:2','Egipto'),
                  ('Gn 35:1','Betel'),('Gn 46:3','Egipto'),('Gn 46:4','Egipto')],found)
    return found


def navigation(verses,links,q,active,caves,back,extra):
    found=scan(verses,links,q)
    before=defaultdict(list)
    plan=defaultdict(list)
    edits=[]
    for r in sorted(links,key=number):
        for x in links[r]:
            if x['capa']!='texto':
                check(not x['id'].startswith(L),r,'nota preexistente')
                continue
            if x['id'].startswith(L):
                check(x['ruta_correcta'] and x['id'] in q,r,x)
                before[r].append(x)
            plan[r].append((x['inicio'],x['texto'],x['id']))

    def edit(r,label,target,old_id=None,original=None,occurrence=0):
        s=verses[r]['visible']
        offset=[m.start() for m in re.finditer(re.escape(label),s)][occurrence]
        old=None
        if old_id:
            text=original or label
            old=(offset+label.index(text),text,old_id)
            plan[r].remove(old)
        new=(offset,label,target)
        check(target in q or target=='onomastico/enoc-i',target)
        plan[r].append(new)
        edits.append(dict(ref=r,antes=old,despues=new))

    edit('Gn 4:17','Enoc','onomastico/enoc-i',L+'enoc')
    edit('Gn 4:18','Enoc','onomastico/enoc-i',L+'enoc')
    edit('Gn 14:17','Valle del Rey',L+'save')
    for r in ['Gn 26:2','Gn 46:3','Gn 46:4']:
        edit(r,'Egipto',L+'egipto')
    edit('Gn 35:1','Betel',L+'bet-el')
    edit('Gn 35:27','Quiriat-arba',L+'hebron',L+'quiriat-arba')
    edit('Gn 36:37','Rehobot, junto al río',L+'rehobot-del-rio',L+'rehobot-del-rio','Rehobot')
    compound=set()
    for r in caves:
        phrase=re.search(r'cueva (?:de|del campo de) Macpela',verses[r]['visible'])
        if phrase:
            compound.add((MAC,r))
            old,=[x['texto'] for x in before[r] if x['id']==MAC]
            edit(r,phrase[0],CAVE,MAC,old)
        else:
            edit(r,'cueva',CAVE)
    check(len(compound)==5 and (MAC,'Gn 23:17') not in compound,'sintagmas')
    incoming=defaultdict(list)
    for r in sorted(plan,key=number):
        last=0
        for start,label,i in sorted(plan[r]):
            end=start+len(label)
            check(start>=last and verses[r]['visible'][start:end]==label,r,start,label)
            last=end
            if i.startswith(L):
                incoming[i,r].append([start,label])
    check(set(incoming)==(active-{R}-compound)|EG,'cobertura',set(incoming)^((active-{R}-compound)|EG))
    check(incoming[L+'enoc','Gn 4:17']==[[verses['Gn 4:17']['visible'].rindex('Enoc'),'Enoc']],'Enoc')
    for r,label,target in [('Gn 31:47','montón','objetos/majano'),('Gn 31:48','montón de piedras','objetos/majano'),
                           ('Gn 36:43','Edom','tribus/edomitas'),('Gn 23:20','hijos de Het','tribus/heteo'),
                           ('Gn 49:29','Efrón el hitita','onomastico/efron'),('Gn 26:22','Rehobot',L+'rehobot-pozo')]:
        check(any((x,i)==(label,target) for pos,x,i in plan[r]),r,label)
    bp=Counter((i,x['ref']) for i,ls in back.items() for x in ls)
    check(all(x['valido'] for d in (back,extra) for ls in d.values() for x in ls),'fragmentos')
    returns=defaultdict(list)
    for i,r in ordered(active|EG|bp.keys()):
        mode='computable' if (i,r) in active else 'contextual' if (i,r) in EG else 'retirar_del_recuento'
        dest=verses[r]['escena']+'#'+verses[r]['ancla']
        rec=dict(ref=r,destino=dest,previos=bp[i,r],propuesta=mode,
                 entrada_texto=incoming.get((i,r),[]))
        if (i,r) in compound:
            rec['entrada_compartida']=CAVE
        if (i,r)==R:
            rec['entrada_nota']=70
        returns[i].append(rec)
    stats=dict(entradas_actuales=sum(map(len,before.values())),ajustes=len(edits),
        entradas_BES_propuestas=sum(map(len,incoming.values())),entradas_en_nota=1,
        parejas_con_enlace_de_texto=len(incoming),expresiones_compartidas=len(compound),
        retornos_actuales=sum(bp.values()),retornos_distintos=len(bp),repeticiones=sum(bp.values())-len(bp),
        sin_computo_ni_retorno_propuesto=len(bp.keys()-active-EG),faltan_para_computo=len(active-bp.keys()),
        retornos_de_mencion=len(active),retornos_contextuales_Egipto=len(EG),citas_en_cuerpo=sum(map(len,extra.values())))
    check(list(stats.values())==[396,19,404,1,383,5,618,403,215,26,12,387,2,107],stats)
    return dict(estado=PENDING,control=stats,regla='Posición desde cero en BES con espacios normalizados. Cambios en formato [inicio, texto, ID]. Los contextos no incrementan el índice.',
        variantes_y_formas_sin_enlace=found,ajustes=sorted(edits,key=lambda x:number(x['ref'])),
        retornos=returns,citas_en_cuerpo={i:[x['ref'] for x in v] for i,v in extra.items()})


def relations(q,items,t,links,articles,other,active,refs):
    entities=by_id(read('data/registro_maestro.json')['entidades'])
    destinations={}
    def verify(j):
        if j not in destinations:
            path=entry(j)
            check(entities[j]['ruta']==path,j)
            title,=load_html(path).xpath('//h1')
            destinations[j]=dict(ruta=path,titulo_actual=tidy(title.text_content()),sha=blob(path))
        return destinations[j]
    twins={tuple(p) for p in t['relaciones_reciprocas']}
    single={tuple(p) for p in t['relaciones_unidireccionales']}
    both=twins|{(j,i) for i,j in twins}
    internal=both|single
    check(internal=={(i,j)for i,x in items.items() for j in academic(x)[0]['relaciones_candidatas'] if j in q},
          'relaciones internas')
    check(len(internal)==480 and all(i!=j and i in q and j in q for i,j in internal),'destinos internos')
    transverse=set()
    for x in t['destinos_externos']:
        j=x['ruta_candidata']
        check(verify(j)['sha']==x['sha_html'],j)
        transverse.update((i,j) for i in x['origenes'])
    check(len(transverse)==52 and len(destinations)==38,'transversales')
    # Las entradas de Edén y Havila contienen varias entidades. Sur usa el ID shur.
    mapped={
        'ciudad-de-nacor':'abraham isaac milca laban',
        'eden':'animales/arbol-de-la-vida animales/arbol-de-la-ciencia-del-bien-y-del-mal adan eva cain',
        'elam':'abraham', 'elasar':'amrafael tidal', 'enoc':'cain', 'havila':'lugares/shur ismael',
        'hoba':'lugares/hamat', 'montes-de-ararat':'noe', 'nod':'cain', 'sinar':'amrafael',
        'ur-de-los-caldeos':'abraham tare sara lot haran tribus/caldeos'}
    pending=t['pendientes_de_identificacion']
    check({L+i for i in mapped}==set(pending) and sum(map(len,pending.values()))==20,'identificaciones')
    results=[]
    for slug,jobs in mapped.items():
        i=L+slug
        check(pending[i]==academic(items[i])[0]['relaciones_no_resueltas'],i)
        for label in jobs.split():
            j=label if '/' in label else 'onomastico/'+label
            if j==L+'hamat':
                check(j not in q and j not in entities and not (ROOT/entry(j)).exists(),j)
                state='sin_ficha_conservar_sin_enlace'
            else:
                verify(j)
                state='ruta_verificada'
            results.append(dict(origen=i,destino=j,estado=state))
    check(len(results)==25 and sum(x['estado']=='ruta_verificada' for x in results)==24,'rutas')
    for r,label,target in [('Gn 14:1','Amrafel','onomastico/amrafael'),('Gn 14:9','Amrafel','onomastico/amrafael'),
                           ('Gn 11:26','Harán','onomastico/haran'),('Gn 15:2','Eliezer','onomastico/eliezer'),
                           ('Gn 25:18','Sur',L+'shur')]:
        check(any(x['texto']==label and x['id']==target and x['ruta_correcta'] for x in links[r]),r,label)
    check('hijo de Caín' in verify('onomastico/enoc-i')['titulo_actual'],'homónimo')
    from_resolved={(x['origen'],x['destino']) for x in results if x['estado']=='ruta_verificada'}
    heritage=[]
    for i,ls in other.items():
        for rec in ls:
            j=rec['destino'].removeprefix('docs/apendices/').removesuffix('/index.html')
            check(verify(j)['ruta']==rec['destino'],j)
            status='conservar'
            if (i,j) in internal|transverse|from_resolved:
                status='ya_representada'
            if i==L+'tigris':
                check(j==L+'hidekel',j)
                status='redirección_aprobada_sin_autoenlace'
            heritage.append(dict(origen=i,destino=j,texto=rec['texto'],criterio=status))
    historic={(x['origen'],x['destino']) for x in heritage if x['criterio']=='conservar'}
    check(len(heritage)==53 and len(historic)==7,'heredadas',historic)
    article_links=[]
    for i,ls in articles.items():
        for x in ls:
            check('Próximamente' in load_html(x['destino']).text_content(),i,x)
            article_links.append(dict(origen=i,candidato=L+'hidekel' if i==L+'tigris' else i,
                                      destino=x['destino'],titulo=x['texto'],estado='Próximamente'))
    check(len(article_links)==8 and len({x['destino'] for x in article_links})==3,'artículos')
    # Indicios de relación. Separar coincidencia bíblica y cita de apoyo del juicio editorial.
    text={i:' '.join(p for s in academic(row)[0]['secciones'] for p in s['parrafos']).casefold()
           for i,row in items.items()}
    names={i:re.sub(r' \(.*$','',row['titulo']).casefold() for i,row in q.items()}
    def group(pairs):
        grouped=defaultdict(set)
        for i,r in pairs:
            grouped[i].add(r)
        return grouped
    hit=group(active)
    support=group(active|refs)
    def tag(i,j):
        a,b=i[8:],j[8:]
        if q[i]['principal']==j or q[j]['principal']==i:
            return 'remisión_por_especificidad' if CAVE in (i,j) else 'remisión_de_identidad'
        if {a,b}<={'rehoboot','rehobot-del-rio','rehobot-pozo'} or {a,b}=={'save','save-quiriataim'}:
            return 'distinguir_homónimos'
        if (a,b) in {('mesa','havila'),('sefar','havila')}:
            return 'revisar_persona_de_Gn_10_29_frente_a_región'
        if (a,b) in {('rehobot-del-rio','eufrates'),('rehobot-del-rio','neguev'),('salem','siquem'),
                     ('dinaba','moab'),('lasa','mar-salado'),('lasa','zoar')} or {a,b}=={'moriah','salem'}:
            return 'solo_hipótesis_sin_equiparar_sitios'
        if (a,b) in {('macpela','quiriat-arba'),('mamre','quiriat-arba'),
                     ('el-paran','cades'),('bered','cades'),('pozo-del-viviente-que-me-ve','cades')}:
            return 'conservar_variante_agrupar_por_principal'
        if (i,j)==(L+'gosen',L+'egipto'):
            return 'inversa_ya_existente_en_Egipto'
        return 'contexto'
    cross=[]
    for i,j in sorted(internal):
        direct=sorted(hit[i]&hit[j],key=number)
        broad=sorted(support[i]&support[j],key=number)
        named=[a for a,b in [(i,j),(j,i)] if names[b] in text[a]]
        cross.append(dict(origen=i,destino=j,inversa=(j,i) in internal,criterio=tag(i,j),
            menciones_comunes=direct,primer_apoyo_compartido=broad[0] if broad else None,
            coincidencia_literal_en=named))
    # Una explicación puede cubrir ambas direcciones de un par recíproco.
    reviewed={}
    for block in read(TARGET/'contextos.json'):
        for pair in block['pares']:
            i,j=[L+x for x in pair.split('>')]
            check((i,j) in internal and (i,j) not in reviewed and block['motivo'],pair)
            reviewed[i,j]=block['propuesta']
            if (j,i) in internal:
                reviewed[j,i]=block['propuesta']
    weak={(x['origen'],x['destino']) for x in cross if not x['primer_apoyo_compartido']
          and not x['coincidencia_literal_en']}
    check(reviewed.keys()==weak,'cobertura de relaciones indirectas',reviewed.keys()^weak)
    for x in cross:
        key=x['origen'],x['destino']
        if key in reviewed:
            x['revision_contextual']=reviewed[key]
        if x['criterio'].startswith('revisar_persona'):
            x['propuesta']='Vincular al hijo de Joctán en Gn 10:29. Excluir la inferencia de identidad con el territorio.'
            x['destino_alternativo']='onomastico/havila-ii'
            verify(x['destino_alternativo'])
    summary=dict(internas=len(internal),pares_reciprocos=len(twins),direcciones_individuales=len(single),
                 con_mencion_comun=sum(bool(x['menciones_comunes']) for x in cross),
                 sin_apoyo_comun_ni_coincidencia_literal=sum(not x['primer_apoyo_compartido'] and
                     not x['coincidencia_literal_en'] for x in cross),
                 externas=len(transverse),destinos_externos_previos=len(t['destinos_externos']),
                 pendientes_desglosados=len(results),rutas_resueltas=len(from_resolved),
                 enlaces_heredados=len(heritage),conservar_aparte=len(historic),articulos=len(article_links))
    summary['revision_contextual']=dict(Counter(reviewed.values()))
    return dict(estado=PENDING,control=summary,alcance='Los indicios ayudan a revisar el sentido de cada relación. No justifican por sí solos nuevas inversas ni ubicaciones.',
        internas=cross,externas=sorted(transverse),entradas=pending,resoluciones=results,
        heredadas=heritage,destinos=destinations,articulos=article_links)


def corrections(items,verses,links):
    # Ninguna sustitución se aplica en los originales aprobados.
    changes=[]
    for slug,uid,old_text,new_text in [
        ('galaad','R2','cruzó el río Éufrates y se encaminó hacia Galaad',
         'cruzó el río y se encaminó hacia Galaad'),
        ('rehobot-pozo','R3','Rehoboth-Ir de Génesis 10:11 ni con Rehobot del Río de Génesis 36:37',
         'Rehobot-ir de Génesis 10:11 ni con Rehobot junto al río de Génesis 36:37')]:
        i=L+slug
        rec,_=academic(items[i])
        unit,=[x for x in rec['matriz_trazabilidad'] if x['id']==i+'-'+uid]
        section,=[s for s in rec['secciones'] if s['titulo']==unit['seccion']]
        check(unit['texto'] in section['parrafos'] and unit['texto'].count(old_text)==1,i)
        changes.append(dict(id=unit['id'],seccion=unit['seccion'],antes=old_text,despues=new_text))
    check('cruzó el río' in verses['Gn 31:21']['BES'] and
          not any(x['id']==L+'eufrates' for r in ['Gn 31:21','Gn 36:37'] for x in links[r]),'río')
    profiles=by_id(read(F/'fichas.json')['registros'])
    well=profiles[L+'rehobot-pozo']
    check(well['mapas'][0]['mapa']=='p6-17-3' and well['detalle']['simbolo']=='sin_punto' and
          well['representacion']=='contexto' and
          all(not profiles[L+slug]['mapas'] for slug in ['rehoboot','rehobot-del-rio']),'Rehobot')
    check([m['mapa'] for m in profiles[L+'egipto']['mapas'] if m['externa']]==['p6-27-2','p6-30-7'],'vueltas Egipto')
    check(any(x['id']=='onomastico/havila-ii' for x in links['Gn 10:29']),'Havila de Joctán')
    lex={'beerseba':884,'esec':6230,'gaza':5804,'gerar':1642,'rehobot-pozo':7344,'seba-pozo':7656,'sitna':7856}
    locators={}
    for slug,n in lex.items():
        i=L+slug
        rec,table=academic(items[i])
        check('BDB' in rec['bibliografia'] and table['BDB']['url'].endswith('/hebrew/'),i)
        locators[i]=dict(clave='BDB',url=f'https://biblehub.com/hebrew/{n}.htm',
                         seccion='Brown-Driver-Briggs',entrada=n)
    return dict(estado=PENDING,fecha='2026-12-18',base=BASE,publicacion=False,
                control=dict(ajustes_de_redaccion=len(changes),localizadores_BDB=len(locators)),
                redaccion=changes,localizadores=locators,
                pozo='Mantener el contexto de la lámina p6-17-3 sin fijar un punto para Gn 26:22.',
                reservas='Conservar las reservas de acceso de cada expediente salvo la precisión indicada para las siete entradas BDB.')


def build(oshb,bcv):
    check(blob(F/'fichas.json')=='f59ac3551b056d9d1ae03b7d53826644fbde4d37' and
          blob(RL/'rl04f-aprobacion.json')=='6296550bdac648c5c71e90a26ce99c388d38d9ac' and
          blob(F/'integracion.json')=='7870edd42be286c3197e1e60fb5df5295d4ac917' and
          blob(F/'entrega-rl05.json')=='5f2e6ee8cc901e5637653fec0d8881734b074246','base aprobada')
    t=read(F/'entrega-rl05.json')
    q=by_id(read(F/'integracion.json')['registros'])
    items=by_id(read(RL/'rl03n4-candidato-consolidado.json')['registros'])
    check(q.keys()==items.keys() and len(q)==106 and len(t['incidencias'])==9,'censo')
    verses,notes,links=scenes()
    mt=original(oshb)
    check(mt.keys()==verses.keys() and sum(r!=a for r,(a,_) in mt.items())==33,'numeración hebrea')
    check(all(v['visible']==tidy(v['BES']) for v in verses.values()),'integridad BES')
    src,master,modals=old()
    check(master.keys()==src.keys()==modals.keys()==q.keys()|{L+'tigris'},'catálogos')
    for i,x in master.items():
        check(set(x['menciones_registradas'])==set(src[i]['mentions'])==set(modals[i]['mentions']),i)
    legacy={(i,r) for i,x in master.items() for r in x['menciones_registradas']}
    pairs={(i,r) for i,x in q.items() for r in x['menciones_base_RL05']}
    check(len(pairs)==379 and pairs=={(i,r) for r,ids in t['por_versiculo'].items() for i in ids},'parejas')
    check(legacy-pairs=={(L+'enoc','Gn 4:18'),(L+'quiriat-arba','Gn 35:27')}
          and pairs-legacy=={(L+'sidon','Gn 10:19'),R},'delta')
    cave=read(RL/'rl01b-decisiones.json')['macpela']
    check(t['reservas']['cueva']==cave['cueva_candidatos'] and
          set(cave['macpela'])=={r for i,r in pairs if i==MAC},'Macpela')
    back,extra,articles,other=backlinks(master,verses)
    bp={(i,x['ref']) for i,ls in back.items() for x in ls}
    lkp={(x['id'],r) for r,li in links.items() for x in li if x['id'].startswith(L)}
    check(len(lkp)==376 and len(bp)==403,'navegación anterior')
    refs,covered=references(items,verses)
    external_support(refs,bcv,verses)
    mentions,active=matrix(mt,q,pairs,bp,lkp,covered,cave['cueva_candidatos'])
    moves=navigation(verses,links,q,active,cave['cueva_candidatos'],back,extra)
    rel=relations(q,items,t,links,articles,other,active,covered)
    return dict(menciones=mentions,referencias=refs,notas=footnotes(verses,notes),navegacion=moves,
                relaciones=rel,propuestas=corrections(items,verses,links))


def formatted(obj,level=0):
    """Un registro por línea para que las diferencias se puedan revisar en Git."""
    compact=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',': '))
    if len(compact)<340 or not isinstance(obj,(dict,list)):
        return compact
    indent='  '*level
    delim=',\n'+indent+'  '
    if isinstance(obj,dict):
        body=delim.join(json.dumps(k,ensure_ascii=False)+': '+formatted(obj[k],level+1) for k in sorted(obj))
        return '{\n'+indent+'  '+body+'\n'+indent+'}'
    return '[\n'+indent+'  '+delim.join(formatted(v,level+1) for v in obj)+'\n'+indent+']'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--oshb',type=Path,required=True)
    parser.add_argument('--bcv',type=Path,required=True)
    parser.add_argument('--generar',action='store_true',help='Escribe únicamente en build/rl05')
    args=parser.parse_args()
    outputs=build(args.oshb,args.bcv)
    for name,obj in outputs.items():
        data=(formatted(obj)+'\n').encode()
        if args.generar:
            folder=ROOT/'build/rl05'
            folder.mkdir(parents=True,exist_ok=True)
            check(folder.resolve()==folder and not (folder/(name+'.json')).is_symlink(),folder)
            (folder/(name+'.json')).write_bytes(data)
        else:
            check((TARGET/(name+'.json')).read_bytes()==data,'diferencia',name)
        print(name,json.dumps(obj['control'],ensure_ascii=False))
    print('RL-05 · 34 escenas y 1533 versículos. Propuesta sin integración ni publicación.')


if __name__=='__main__':
    main()
