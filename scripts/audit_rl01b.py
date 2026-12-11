#!/usr/bin/env python3
"""RL-01b: inventory all public HTML and verify identities and remissions, read-only."""
from pathlib import Path
import json,re,subprocess
from urllib.parse import urlsplit,unquote
from collections import Counter
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
E=R/'editorial/rl-lugares'; D=R/'docs'
source=json.loads((E/'rl01a-inventario.json').read_text())
records=source['registros']; ids={x['id'] for x in records}
assert len(records)==len(ids)==107
rows=[]
def local(p,href):
    u=urlsplit(href)
    if u.scheme or u.netloc:return None
    return (p.parent/unquote(u.path)).resolve() if u.path else p
for r in records:
    p=R/r['ruta']; assert p.is_file(),r['id']
    soup=BeautifulSoup(p.read_text(),'html.parser')
    article=soup.select_one('article.entry'); assert article,r['id']
    body=article.select_one('.entry-body'); assert body,r['id']
    h=article.select_one('h1'); assert h,r['id']
    targets=[]; broken=[]; returns=[]; maplinks=[]
    for a in article.select('a[href]'):
        href=a['href']; t=local(p,href)
        if t is not None and not t.exists():broken.append(href)
        if t is not None and t.is_relative_to(D/'apendices/lugares') and t.name=='index.html':
            targets.append('lugares/'+t.parent.name)
        if t is not None and t.is_relative_to(D/'genesis') and urlsplit(href).fragment:
            returns.append({'ref':a.get_text(' ',strip=True),'href':href,'canonical':bool(a.find_parent(class_='backlinks') or a.find_parent(class_='p6-backlinks'))})
        if 'mapas/index.html' in href or 'cartografia-detalle/index.html' in href:maplinks.append(href)
    ref_targets=[]
    if r['remision']:
        for a in body.select('p a[href]'):
            t=local(p,a['href'])
            if t is not None and t.is_relative_to(D/'apendices/lugares') and t.name=='index.html':ref_targets.append('lugares/'+t.parent.name)
    rows.append({'id':r['id'],'titulo_html':h.get_text(' ',strip=True),'titulo_esperado':r['titulo'],'remision':r['remision'],'principal':r['principal'],'destinos_remision':ref_targets,'enlaces_lugares':targets,'retornos':returns,'mapas_html':maplinks,'encabezados':[x.get_text(' ',strip=True) for x in body.select('h2,h3,h4')],'enlaces_rotos':broken})
redirects=[]
for i in source['redirecciones_historicas']:
    p=D/'apendices'/i/'index.html'; s=BeautifulSoup(p.read_text(),'html.parser')
    meta=s.find('meta',attrs={'http-equiv':re.compile('refresh',re.I)})
    href=meta.get('content','').split('=',1)[-1].strip() if meta else ''
    target=local(p,href)
    redirects.append({'id':i,'href':href,'destino':str(target.relative_to(D)) if target and target.is_relative_to(D) else None,'existe':bool(target and target.is_file()),'enlaces':[a['href'] for a in s.select('a[href]')]})
issues={'titulos':[r['id'] for r in rows if r['titulo_html']!=r['titulo_esperado']], 'remisiones':[r['id'] for r in rows if r['remision'] and set(r['destinos_remision'])!={r['principal']}], 'rotos':[{'id':r['id'],'href':h} for r in rows for h in r['enlaces_rotos']], 'mapas_sin_enlace':[r['id'] for r in rows if next(x for x in records if x['id']==r['id'])['mapas_catalogo'] and not r['mapas_html']]}
report={'fase':'RL-01b','base':source['base'],'registros':rows,'redirecciones':redirects,'incidencias':issues,'resumen':{'paginas':len(rows),'remisiones':sum(x['remision'] for x in rows),'retornos_html':sum(len(x['retornos']) for x in rows),'encabezados':dict(Counter(h for x in rows for h in x['encabezados']))}}
out=R/'build/rl01b';out.mkdir(parents=True,exist_ok=True)
(out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RL01B INVENTORY',json.dumps({'resumen':report['resumen'],'incidencias':issues,'redirecciones':redirects,'remisiones':[{'id':x['id'],'destinos':x['destinos_remision']} for x in rows if x['remision']]},ensure_ascii=False))
assert len(rows)==107 and len(redirects)==2
assert not subprocess.check_output(['git','diff','--','docs','data'],cwd=R)
