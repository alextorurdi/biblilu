#!/usr/bin/env python3
"""Independent RIM-07 prepublication checks. No tracked writes, no remote resource probes."""
import json,re,subprocess
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from stage_genesis_rim import R,load,inventory,compare,tree
D=R/'docs';E=R/'editorial/rim-instrumentos';OUT=R/'build/rim07-control'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def old(commit,path):return subprocess.check_output(['git','show',commit+':'+path],cwd=R)
def soup(s):return BeautifulSoup(s,'html.parser')
def check(ok,detail):assert ok,detail
def literal(v):
    node=soup(str(v)).find(id=v['id'])
    for a in node.select('.fn-marker,.verse-num'):a.decompose()
    for a in node.select('a'):a.unwrap()
    node.smooth()
    return str(node)
def plain(v):
    node=soup(str(v)).find(id=v['id'])
    for a in node.select('.verse-num,.fn-marker,sup:has(a[data-note]),a[data-note]'):a.decompose()
    return ' '.join(node.get_text().split())
def scenes(m):
    audit=read(R/'editorial/rsv-seres-vivos/rsv05f-auditoria.json')
    matrix=read(E/'rim06b5-propuestas.json')['filas']
    active=read(E/'rim06c-notas-activas.json')['notas']['Gn 31:27']
    hits=set();verses={};notes=[];calls=[];rows=[]
    for rel in audit['escenas']:
        p=R/rel;raw=p.read_bytes();base=old(m['base_publica'],rel)
        now=soup(raw);public=soup(base);slug=p.parent.name
        if rel==active['ruta']:
            pattern=rb'<li id="fn-192">[\s\S]*?</li>'
            check(len(re.findall(pattern,raw))==1 and len(re.findall(pattern,base))==1,rel)
            check(re.sub(pattern,b'NOTE',raw)==re.sub(pattern,b'NOTE',base),'only note 192')
            check(re.search(pattern,raw).group().decode()==active['html'],'active note')
        else:check(raw==base,(rel,'changed scene'))
        n={v['id']:v for v in now.select('.verse-inline[id^="gn-"]')}
        u={v['id']:v for v in public.select('.verse-inline[id^="gn-"]')}
        check(n.keys()==u.keys() and all(literal(v)==literal(u[k]) for k,v in n.items()),(rel,'BES markup'))
        check(not verses.keys()&n.keys(),(rel,'duplicate verse'))
        verses.update(n)
        ids=[x['id'] for x in now.select('[id]')];check(len(ids)==len(set(ids)),(rel,'duplicate ID'))
        prior=len(hits)
        for id,v in n.items():
            for a in v.select('a[data-entry^="instrumentos/"]'):
                f=a['data-entry']
                check((p.parent/a['href']).resolve()==D/'apendices'/f/'index.html',(rel,id,f))
                hits.add((f,slug,id,'texto'))
            for a in v.select('a.fn-link'):
                number=int(a['data-note']);calls.append(number)
                li=now.find(id=f'fn-{number}')
                check(a['href']==f'#fn-{number}' and li and li.select_one('a[href="#'+a['id']+'"]'),(rel,id,number))
                for x in li.select('a[data-entry^="instrumentos/"]'):
                    f=x['data-entry']
                    check((p.parent/x['href']).resolve()==D/'apendices'/f/'index.html',(rel,id,f))
                    hits.add((f,slug,id,'nota'))
        ns=[int(x['id'][3:]) for x in now.select('li[id^="fn-"]')];notes+=ns
        rows.append({'escena':rel,'versiculos':len(n),'notas':len(ns),'disparadores':len(hits)-prior})
    bes=read(R/'data/genesis_1_24_bes.json')+read(R/'data/genesis_25_50_bes.json')
    check(len(rows)==34 and len(verses)==len(bes)==1533 and set(verses)=={f'gn-{v["chapter"]}-{v["verse"]}' for v in bes},'BES coverage')
    check(sorted(notes)==list(range(1,263)) and len(calls)==263 and set(calls)==set(notes),'notes')
    want={
        ('instrumentos/kinnor','4','gn-4-21','texto'),('instrumentos/ugab','4','gn-4-21','texto'),
        ('instrumentos/kinnor','4','gn-4-21','nota'),('instrumentos/ugab','4','gn-4-21','nota'),
        ('instrumentos/kinnor','30-25','gn-31-27','nota'),('instrumentos/tof','30-25','gn-31-27','nota')}
    check(hits==want,('triggers',hits))
    ret=set();p6=set();docpairs=set()
    for f in matrix:
        id=f['id'];doc=soup((D/'apendices'/id/'index.html').read_bytes())
        for h in f['propuesta_fuente']['reference_links']:
            scene,anchor=h.split('#');ret.add((id,scene.split('/')[1],anchor))
            check(any(a.get('href','').endswith(h) for a in doc.select('a[href]')),(id,h))
        for a in doc.select('a[data-p6-backref]'):
            p6.add((id,a['href'].split('#')[0].split('/')[-2],a['data-p6-backref']))
        for b in f['propuesta_fuente']['bibliography']:docpairs.add((id,b))
    check(ret=={x[:3] for x in hits} and len(ret)==4,'return coverage')
    check(p6=={('instrumentos/kinnor','30-25','gn-31-27'),('instrumentos/tof','30-25','gn-31-27')},'P6')
    check(len(docpairs)==18,'documentary pairs')
    lexical=read(E/'rim05d-matriz.json')
    check(sum(len(x['unidades']) for x in lexical['filas'])==32,'academic units')
    check(all(set(x['menciones_aprobadas'])=={'Gn '+h[2].removeprefix('gn-').replace('-',':') for h in hits if h[0]==x['id']} for x in lexical['filas']),'model C')
    print('RIM07 SCENES OK',json.dumps({'escenas':len(rows),'versiculos':len(verses),'notas':len(notes),'llamadas':len(calls),'texto':2,'nota':4,'retornos':len(ret),'p6':len(p6),'asociaciones':len(docpairs),'unidades_academicas':32},ensure_ascii=False),flush=True)
    return rows
def destinations():
    htmls=sorted(D.rglob('*.html')); docs={p.resolve():soup(p.read_bytes()) for p in htmls}
    ids={p:{x['id'] for x in doc.select('[id]')} for p,doc in docs.items()}
    counters=Counter();broken=[];external=0;skipped_absolute=[]
    def visit(p,h,kind):
        nonlocal external
        h=h.strip()
        if not h:return
        u=urlsplit(h)
        if u.scheme or u.netloc:external+=1;return
        if u.path.startswith('/biblilu/'):q=D/unquote(u.path.removeprefix('/biblilu/'))
        elif u.path.startswith('/'):skipped_absolute.append([str(p.relative_to(D)),h]);return
        else:q=(p.parent/unquote(u.path)).resolve() if u.path else p
        q=q.resolve()
        if q.is_dir():q=q/'index.html'
        counters[kind]+=1
        if not q.is_relative_to(D.resolve()) or not q.is_file():
            broken.append([str(p.relative_to(D)),h,'file']);return
        if u.fragment and q in ids and '=' not in u.fragment and unquote(u.fragment) not in ids[q]:
            broken.append([str(p.relative_to(D)),h,'fragment'])
    for p,doc in docs.items():
        for a in doc.find_all(['a','img','script','link','source','iframe','video','audio']):
            h=a.get('href') or a.get('src')
            if h:visit(p,h,a.name)
            if a.get('poster'):visit(p,a['poster'],'poster')
            # srcset resources in ordinary (non-data) responsive image lists.
            if a.get('srcset') and not a['srcset'].lstrip().startswith('data:'):
                for item in a['srcset'].split(','):
                    if item.strip():visit(p,item.strip().split()[0],'srcset')
    for p in D.rglob('*.css'):
        for h in re.findall(r'url\(\s*["\']?([^)"\']+)["\']?\s*\)',p.read_text(encoding='utf-8')):
            visit(p,h,'css_url')
    result={'html':len(htmls),'destinos':sum(counters.values()),'por_tipo':dict(counters),'externos_no_sondeados':external,'absolutos_fuera_prefijo':skipped_absolute,'incidencias':broken}
    (OUT/'destinos.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('RIM07 DESTINATIONS',json.dumps(result,ensure_ascii=False),flush=True)
    check(not broken and not skipped_absolute,broken[:20]+skipped_absolute[:20])
    return result
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    m,original,expected=load();compare(inventory(D),expected)
    compare(inventory(R/'build/rim06c-site'),expected)
    r7=read(E/'rim07-candidato.json')
    check(r7['candidato']==m['candidato'] and r7['base_publica']==m['base_publica'] and r7['sha256_patch']==m['sha256_patch'] and r7['metadatos']==m['metadatos'] and r7['modificados']==m['modificados'] and r7['nuevos']==m['nuevos'] and not r7['eliminados'],'manifest parity')
    check(r7['publicacion_autorizada'] is False,'authorization')
    mainref=subprocess.check_output(['git','rev-parse','refs/remotes/origin/main'],cwd=R,text=True).strip()
    check(mainref==m['base_publica'],('public base moved',mainref))
    for f in ('genesis_1_24_bes.json','genesis_25_50_bes.json','genesis_1_24_bes_formato.json','genesis_25_50_bes_formato.json'):
        check((R/'data'/f).read_bytes()==old(m['base_publica'],'data/'+f),f)
    rows=scenes(m);result=destinations()
    (OUT/'prepublicacion.json').write_text(json.dumps({'base':m['base_publica'],'candidato':m['candidato'],'escenas':rows,'destinos':result,'resultado':'success'},ensure_ascii=False,indent=2)+'\n')
    print('RIM07 PREPUBLICATION OK',flush=True)
if __name__=='__main__':main()
