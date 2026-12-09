#!/usr/bin/env python3
"""Independent RSV-07 prepublication checks. No tracked writes, no remote resource probes."""
import json,re,subprocess
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from stage_genesis_rsv import R,load,inventory,compare,tree
D=R/'docs';E=R/'editorial/rsv-seres-vivos';OUT=R/'build/rsv07-control'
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
    audit=read(E/'rsv05f-auditoria.json')
    matrix=read(E/'rsv06b5b-matriz.json')['filas']
    cert=read(E/'rsv05f-cierre.json')
    hits=set();p6=set();verses={};notes=[];calls=[];rows=[]
    for rel in audit['escenas']:
        p=R/rel;now=soup(p.read_bytes());slug=p.parent.name
        check(p.read_bytes()==old(cert['candidato_certificado'],rel),(rel,'changed since RSV05'))
        before=soup(old(cert['base_literal'],rel))
        public=soup(old(m['base_publica'],rel))
        n={v['id']:v for v in now.select('.verse-inline[id^="gn-"]')}
        b={v['id']:v for v in before.select('.verse-inline[id^="gn-"]')}
        u={v['id']:v for v in public.select('.verse-inline[id^="gn-"]')}
        check(n.keys()==b.keys()==u.keys(),(rel,'IDs'))
        check({k:literal(v) for k,v in n.items()}=={k:literal(v) for k,v in b.items()},(rel,'BES markup vs RSV05'))
        dif=[k for k,v in n.items() if plain(v)!=plain(u[k])]
        check(not dif,(rel,'BES text vs public',dif))
        check(not verses.keys()&n.keys(),(rel,'duplicate verse'))
        verses.update(n)
        ids=[x['id'] for x in now.select('[id]')];check(len(ids)==len(set(ids)),(rel,'duplicate ID'))
        prior=len(hits);priorp=len(p6)
        for id,v in n.items():
            for a in v.select('a[data-entry^="animales/"]'):
                f=a['data-entry'].split('/')[1]
                check((p.parent/a['href']).resolve()==D/'apendices/animales'/f/'index.html',(rel,id,f))
                hits.add((f,slug,id,'texto'))
                if 'p6-entity' in a.get('class',[]):p6.add((f,slug,id))
            for a in v.select('a.fn-link'):
                number=int(a['data-note']);calls.append(number)
                li=now.find(id=f'fn-{number}')
                check(a['href']==f'#fn-{number}' and li and li.select_one('a[href="#'+a['id']+'"]'),(rel,id,number))
                for x in li.select('a[data-entry^="animales/"]'):
                    f=x['data-entry'].split('/')[1]
                    check((p.parent/x['href']).resolve()==D/'apendices/animales'/f/'index.html',(rel,id,f))
                    hits.add((f,slug,id,'nota'))
        ns=[int(x['id'][3:]) for x in now.select('li[id^="fn-"]')];notes+=ns
        rows.append({'escena':rel,'versiculos':len(n),'notas':len(ns),'disparadores':len(hits)-prior,'p6':len(p6)-priorp})
    bes=read(R/'data/genesis_1_24_bes.json')+read(R/'data/genesis_25_50_bes.json')
    check(len(verses)==len(bes)==1533 and set(verses)=={f'gn-{v["chapter"]}-{v["verse"]}' for v in bes},'BES coverage')
    check(sorted(notes)==list(range(1,263)) and len(calls)==263 and set(calls)==set(notes),'notes')
    check(hits==set(map(tuple,audit['entrantes_bes'])),'approved triggers')
    check(p6==set(map(tuple,audit['retornos_p6'])),'approved P6')
    ret=set();retp=set();docpairs=set()
    for f in matrix:
        slug=f['id'].split('/')[1];p=D/'apendices'/f['id']/'index.html';doc=soup(p.read_bytes())
        for h in f['evidencia']['retornos_totales']:
            scene,anchor=h.split('#');ret.add((slug,scene.split('/')[1],anchor))
            check(any(a.get('href','').endswith(h) for a in doc.select('a[href]')),(slug,h))
        for a in doc.select('a[data-p6-backref]'):
            url=a['href'];scene=url.split('#')[0].split('/')[-2]
            retp.add((slug,scene,a['data-p6-backref']))
        for b in f['propuesta_fuente']['bibliography']:docpairs.add((slug,b))
    inp={x[:3] for x in hits}
    check(len(ret)==265 and len(inp)==234 and inp<=ret,'return coverage')
    check(ret-inp==set(map(tuple,audit['retornos_sin_entrante'])) and len(ret-inp)==31,'contextual exceptions')
    check(retp==p6 and len(p6)==112,'reciprocal P6')
    doc=read(E/'rsv05f-matriz-documental.json')
    check(docpairs=={(x['ficha'],x['fuente']) for x in doc['pares']} and len(docpairs)==112,'documentary pairs')
    print('RSV07 SCENES OK',json.dumps({'escenas':len(rows),'versiculos':len(verses),'notas':len(notes),'llamadas':len(calls),'texto':sum(x[3]=='texto' for x in hits),'nota':sum(x[3]=='nota' for x in hits),'contextuales':len(ret-inp),'retornos':len(ret),'p6':len(p6),'asociaciones':len(docpairs)},ensure_ascii=False),flush=True)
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
    print('RSV07 DESTINATIONS',json.dumps(result,ensure_ascii=False),flush=True)
    check(not broken and not skipped_absolute,broken[:20]+skipped_absolute[:20])
    return result
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    m,original,expected=load();compare(inventory(D),expected)
    compare(inventory(R/'build/rsv06c-site'),expected)
    r7=read(E/'rsv07-candidato.json')
    check(r7['candidato']==m['candidato'] and r7['base_publica']==m['base_publica'] and r7['sha256_patch']==m['sha256_patch'] and r7['metadatos']==m['metadatos'] and r7['modificados']==m['modificados'] and r7['nuevos']==m['nuevos'] and not r7['eliminados'],'manifest parity')
    check(r7['publicacion_autorizada'] is False,'authorization')
    mainref=subprocess.check_output(['git','rev-parse','refs/remotes/origin/main'],cwd=R,text=True).strip()
    check(mainref==m['base_publica'],('public base moved',mainref))
    for f in ('genesis_1_24_bes.json','genesis_25_50_bes.json','genesis_1_24_bes_formato.json','genesis_25_50_bes_formato.json'):
        check((R/'data'/f).read_bytes()==old(m['base_publica'],'data/'+f),f)
    rows=scenes(m);result=destinations()
    (OUT/'prepublicacion.json').write_text(json.dumps({'base':m['base_publica'],'candidato':m['candidato'],'escenas':rows,'destinos':result,'resultado':'success'},ensure_ascii=False,indent=2)+'\n')
    print('RSV07 PREPUBLICATION OK',flush=True)
if __name__=='__main__':main()
