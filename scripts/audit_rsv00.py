#!/usr/bin/env python3
"""RSV-00: read-only inventory of published living-being index, pages and data."""
import json,re,collections,subprocess
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]; D=R/'docs'; A=D/'apendices/animales'; O=R/'build/rsv00'
BASE='262826d5809d36c06beac9950fb55c8f111e0c30'
def soup(p):return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def txt(x):return x.get_text(' ',strip=True) if x else ''
def counts(xs):return dict(collections.Counter(xs))
def load(p):return json.loads(p.read_text(encoding='utf-8'))
index=soup(A/'index.html'); rows=index.select('a.entry-row.animales')
modal=load(D/'assets/entries.json'); source={x['id']:x for x in load(R/'data/entries.json')}; master={x['id']:x for x in load(R/'data/registro_maestro.json')['entidades']}
items=[]
for row in rows:
    id='animales/'+row['href'].split('/')[0]
    p=A/row['href']; assert p.is_file(),p
    s=soup(p); h=s.select_one('h1'); mark=row.select_one('.living-index-mark'); art=s.select_one('article'); body=s.select_one('.entry-body.animales')
    assert h and body and art,p
    ps=body.find_all('p',recursive=False)
    alias=None
    if len(ps)==1 and not body.find('h2') and txt(ps[0]).startswith('Ver ') and ps[0].find('a'):
        alias=ps[0].find('a')['href']
    imgs=[]
    for im in art.select('img'):
        f=im.find_parent('figure');cap=f.find('figcaption') if f else None
        src=im.get('src','');local=not bool(urlsplit(src).scheme or urlsplit(src).netloc)
        imgs.append({'src':src,'local':local,'local_existe':(p.parent/urlsplit(src).path).is_file() if local else None,'alt':im.get('alt'),'pie':txt(cap),'enlaces_pie':[a.get('href') for a in cap.select('a[href]')] if cap else []})
    headings=[txt(x) for x in s.select('main h2')]
    v=modal.get(id);q=source.get(id);reg=master.get(id)
    assert len(s.select('nav[aria-label="Principal"] a'))==4,p
    items.append({'id':id,'ruta':p.relative_to(D).as_posix(),'indice':txt(row.select_one('strong')),'busqueda':row.get('data-search'),'secundario_indice':txt(row.select_one('.living-index-original')),'icono':mark.get('aria-label') if mark else None,'h1':txt(h),'secundario_h1':txt(h.select_one('.living-title-secondary')),'remision':alias,'encabezados':headings,'imagenes':imgs,'retornos_p6':len(s.select('[data-p6-backref]')),'enlaces_bibliograficos':len(s.select('main a[href*="bibliografia/index.html#bib-"]')),'modal_presente':v is not None,'modal_palabras':len(v.get('body','').split()) if v else None,'modal_markdown':bool(re.search(r'###|\*\*|\[[^\]]+\]\(|\*[^*]+\*',v.get('body',''))) if v else None,'fuente_presente':q is not None,'maestro_presente':reg is not None})
ids={x['id'] for x in items};assert len(ids)==len(items)==46
files={p.relative_to(A).as_posix() for p in A.glob('*/index.html')}
assert files=={r['href'] for r in rows}
assert all(x['modal_presente'] and x['fuente_presente'] and x['maestro_presente'] for x in items)
primary=[x for x in items if not x['remision']]
images=[i for x in items for i in x['imagenes']]
report={'base':BASE,'entradas':len(items),'fichas_principales':len(primary),'remisiones':{x['id']:x['remision'] for x in items if x['remision']},'secundarios_indice':sum(bool(x['secundario_indice']) for x in items),'secundarios_h1':sum(bool(x['secundario_h1']) for x in items),'iconos':counts(x['icono'] or 'Sin icono' for x in items),'encabezados':counts(h for x in primary for h in x['encabezados']),'fichas_con_imagen':sum(bool(x['imagenes']) for x in primary),'imagenes':len(images),'imagenes_locales':sum(x['local'] for x in images),'imagenes_remotas':sum(not x['local'] for x in images),'imagenes_locales_faltantes':[x['src'] for x in images if x['local'] and not x['local_existe']],'fichas_p6':sum(bool(x['retornos_p6']) for x in items),'retornos_p6':sum(x['retornos_p6'] for x in items),'fichas_bibliografia':sum('Bibliografía de apoyo' in x['encabezados'] for x in primary),'modales_markdown':sum(bool(x['modal_markdown']) for x in items),'modales':len([k for k in modal if k.startswith('animales/')]),'fuente':len([k for k in source if k.startswith('animales/')]),'maestro':len([k for k in master if k.startswith('animales/')]),'nav_correcta':len(items)+1}
O.mkdir(parents=True,exist_ok=True)
(O/'inventario.json').write_text(json.dumps({'resumen':report,'entradas':items},ensure_ascii=False,indent=2)+'\n')
print('RSV00 INVENTARIO',json.dumps(report,ensure_ascii=False),flush=True)
for x in items:
    print('RSV00 FICHA',json.dumps({k:v for k,v in x.items() if k not in ('busqueda','imagenes')},ensure_ascii=False),flush=True)
subprocess.run(['git','diff','--exit-code',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,check=True)
