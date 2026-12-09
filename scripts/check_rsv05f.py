#!/usr/bin/env python3
"""Independent read-only final RSV-05 audit; no publication."""
import json,re,subprocess,collections,hashlib,concurrent.futures,urllib.request,urllib.error
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/rsv-seres-vivos'
BASE='3b802238497ad85266d256486ec663e7f250c42b'
def read(p):return json.loads(p.read_text())
def save(name,x):(E/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def soup(s):return BeautifulSoup(s,'html.parser')
def old(p):return subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()],cwd=R,text=True)
checks=[]
def check(name,ok):checks.append({'control':name,'satisfactorio':bool(ok)});assert ok,name
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05f-auditoria.json'").replace('len(p6)==99','len(p6)==112')
exec(compile(audit,'rsv05f','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
j=read(E/'rsv05f-auditoria.json');prior=read(E/'rsv05e5-control.json')
check('Auditoría nueva coincide exactamente con candidato certificado',j==prior)
check('Cero incidencias, enlaces sin versículo, entradas sin retorno',not(j['incidencias'] or j['entrantes_sin_retorno'] or j['enlaces_sin_versiculo_asignado']))
m=read(E/'rsv05f-matriz-documental.json')
check('112 asociaciones exactas de matriz documental',set((x['ficha'],x['fuente']) for x in m['pares'])==set((x['ficha'],b) for x in j['fichas'] for b in x['fuentes']))
# Literal text and styling relative to frozen, certified RSV-05 base.
def literal(v):
    v=soup(str(v)).find(id=v['id'])
    for a in v.select('.fn-marker,.verse-num'):a.decompose()
    for a in v.select('a'):a.unwrap()
    v.smooth()
    return str(v)
verses={};notes=[];calls=[];p6=set();noteids=set();entryhits=[]
for rel in j['escenas']:
    p=R/rel;now=soup(p.read_text());before=soup(old(p))
    v1={v['id']:literal(v) for v in now.select('.verse-inline[id^="gn-"]')}
    v0={v['id']:literal(v) for v in before.select('.verse-inline[id^="gn-"]')}
    assert v1==v0,(rel,[k for k in v1 if v1[k]!=v0.get(k)])
    assert not(set(verses)&set(v1));verses.update(v1)
    ids=[x['id'] for x in now.select('[id]')];assert len(ids)==len(set(ids)),rel
    for v in now.select('.verse-inline[id^="gn-"]'):
        for a in v.select('a[data-entry^="animales/"]'):
            f=a['data-entry'].split('/')[1];assert (p.parent/a['href']).resolve()==D/'apendices/animales'/f/'index.html'
            entryhits.append((f,p.parent.name,v['id'],'texto'))
            if 'p6-entity' in a.get('class',[]):p6.add((f,p.parent.name,v['id']))
        for a in v.select('a.fn-link'):
            n=int(a['data-note']);calls.append(n);assert a['href']==f'#fn-{n}'
            li=now.find(id=f'fn-{n}');assert li and li.select_one('a[href="#'+a['id']+'"]')
            for x in li.select('a[data-entry^="animales/"]'):
                f=x['data-entry'].split('/')[1];assert (p.parent/x['href']).resolve()==D/'apendices/animales'/f/'index.html'
                entryhits.append((f,p.parent.name,v['id'],'nota'))
    notes.extend(int(n['id'][3:]) for n in now.select('li[id^="fn-"]'))
check('1533 versículos y marcado de discurso intactos frente a base RSV-05',len(verses)==1533)
src=[]
for path in ['genesis_1_24_bes.json','genesis_25_50_bes.json']:
    p=R/'data'/path;assert p.read_text()==old(p);src+=read(p)
check('JSON BES íntegros, cobertura de 1533 IDs',len(src)==1533 and set(verses)=={f'gn-{v["chapter"]}-{v["verse"]}' for v in src})
check('262 notas y 263 llamadas, secuencia sin saltos',sorted(notes)==list(range(1,263)) and len(calls)==263 and set(calls)==set(notes))
check('Disparadores de ficha y destinos coinciden',set(entryhits)==set(map(tuple,j['entrantes_bes'])))
check('112 retornos P6 corresponden a disparadores P6',p6==set(map(tuple,j['retornos_p6'])))
# Compare all relationships as undirected pairs; section labels do not change targets.
out={(x[0],x[1]) for x in j['relaciones_salientes']}
inc={tuple(x) for x in j['relaciones_entrantes']}
check('30 relaciones bidireccionales exactas',len(out|inc)==60 and all((b,a) in out|inc for a,b in out|inc))
catalog=read(R/'data/bibliography_apa7.json')['entries'];cards=soup((D/'bibliografia/index.html').read_text());used={x['id'] for x in j['fuentes']}
sources=[x for x in catalog if x['id'] in used]
check('47 fuentes y 325 registros únicos',len(sources)==47 and len(catalog)==len({x['id'] for x in catalog})==325)
access=[];missing=[]
for x in sources:
    card=cards.find(id=x['id']);assert card
    links={a['href'] for a in card.select('a[href]')}
    for url in x['enlaces_fuente']:
        if url not in links:missing.append((x['id'],url))
        assert urlsplit(url).scheme in ('https','http') and urlsplit(url).netloc,url
        access.append((x['id'],url))
check('Accesos del catálogo presentes en HTML',not missing)
# Remote status is diagnostic, not proof of content; do not remove a URL on HTTP denial.
def probe(url):
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; BIBLILU editorial link audit)'})
        with urllib.request.urlopen(req,timeout=7) as r:
            r.read(2048);return {'url':url,'estado':'respuesta_http','http':r.status,'destino':r.url}
    except urllib.error.HTTPError as e:return {'url':url,'estado':'respuesta_http','http':e.code,'destino':e.url}
    except Exception as e:return {'url':url,'estado':'no_verificado','detalle':str(e)[:250]}
urls=sorted(set(u for _,u in access))
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:probes=list(ex.map(probe,urls))
pmap={r['url']:r for r in probes}
coverage=[{'id':x['id'],'urls':len(x['enlaces_fuente']),'http_2xx':sum(200<=pmap[u].get('http',0)<300 for u in x['enlaces_fuente'])} for x in sources]
remote={'urls':len(urls),'asociaciones_url':len(access),'estados':dict(collections.Counter(str(x.get('http',x['estado'])) for x in probes)),'fuentes_con_2xx':sum(x['http_2xx']>0 for x in coverage),'fuentes_sin_2xx':[x['id'] for x in coverage if not x['http_2xx']],'cobertura':coverage,'resultados':probes,'limite':'HTTP 2xx no acredita pertinencia ni lectura completa; HTTP 403/429/timeout no prueba enlace roto; 404/410 requieren cotejo individual.'}
save('rsv05f-accesos.json',remote)
# Inventory only for phase 06: identify data/HTML divergence, preserve unrelated categories.
source={x['id']:x for x in read(R/'data/entries.json')};registry={x['id']:x for x in read(R/'data/registro_maestro.json')['entidades']};modal=read(D/'assets/entries.json')
inventory=[]
for f in j['fichas']:
    id='animales/'+f['ficha'];p=D/'apendices'/id/'index.html';s=soup(p.read_text());intro=[]
    for node in s.select_one('.entry-body.animales').children:
        if getattr(node,'name',None)=='h2':break
        if getattr(node,'name',None)=='p':intro.append(node.get_text().strip())
    h=s.h1;name=''.join(str(c) for c in h.contents if isinstance(c,str)).strip()
    assert id in source and id in registry
    inventory.append({'id':id,'nombre_html':name,'titulo_html':h.get_text(' ',strip=True),'titulo_modal':modal.get(id,{}).get('title'),'nombre_fuente':source[id].get('name'),'nombre_registro':registry[id].get('nombre'),'introduccion_html':intro,'cuerpo_modal':modal.get(id,{}).get('body'),'remision':f['remision'],'referencias':len([a for a in f['enlaces'] if a.get('ancla','').startswith('gn-')]),'bibliografia':len(f['fuentes']),'modal_existe':id in modal})
save('rsv06-inventario.json',{'base':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'estado':'inventario preliminar, sin cambios de datos','fichas':inventory,'totales':{'fichas':len(inventory),'modales_existentes':sum(x['modal_existe'] for x in inventory),'modales_totales':len(modal),'fuente_total':len(source),'registro_total':len(registry),'nombres_fuente_distintos':sum(x['nombre_html']!=x['nombre_fuente'] for x in inventory),'nombres_registro_distintos':sum(x['nombre_html']!=x['nombre_registro'] for x in inventory),'cuerpos_modal_distintos':sum('\n\n'.join(x['introduccion_html'])!=x['cuerpo_modal'] for x in inventory)}})
save('rsv05f-control-final.json',{'base':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'base_literal':BASE,'controles':checks,'resumen':j['resumen'],'accesos':{k:v for k,v in remote.items() if k not in ('resultados','cobertura')},'reservas':['Disponibilidad y contenido remoto no equivalentes','Conservar reservas y grados de acceso de matriz documental','Sincronización de generadores y modales, inspección visual en RSV-06']})
print('RSV05f',len(checks),'controles',remote['estados'])
