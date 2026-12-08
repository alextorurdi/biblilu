#!/usr/bin/env python3
"""Read-only RSV-04a inventory. Declared credit/license is not verification."""
import collections,hashlib,json,re,subprocess
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';OUT=R/'build/rsv04a'
BASE='69cc1a05546dbfd6cef78afa643f0c2dc2ff0aa8'
def parse(s):return BeautifulSoup(s,'html.parser')
def tx(t):return t.get_text(' ',strip=True) if t else ''
aliases={'almendra','asno-montes','becerro','burro','carnero','cordero','matorral','palomino','vaca','vina'}
idx=parse((A/'index.html').read_text());rows=idx.select('a.entry-row.animales');assert len(rows)==46
assert {r['href'] for r in rows}=={p.parent.name+'/index.html' for p in A.glob('*/index.html')}
files=subprocess.check_output(['git','ls-files'],cwd=R,text=True).splitlines()
manifest_paths=[f for f in files if re.search(r'(manifest|manifiesto|licen[cs]|atribuci|p5.*(aprob|propu|invent|recur)|p6.*(aprob|manifiesto))',f,re.I) and not f.startswith('docs/') and Path(f).suffix.lower() in ('.md','.json','.csv','.txt','.tsv','.yml','.yaml')]
manifest_text={f:(R/f).read_text(errors='replace') for f in manifest_paths if (R/f).stat().st_size<5_000_000}
items=[];all_images=[];issues=[]
for row in rows:
    p=A/row['href'];slug=p.parent.name;s=parse(p.read_text());art=s.select_one('article')
    assert art and s.h1
    entry={'id':slug,'titulo':row.strong.contents[0].strip(),'remision':slug in aliases,'icono':row.select_one('.living-index-mark').get('aria-label'),'imagenes':[]}
    for i,im in enumerate(art.select('img'),1):
        f=im.find_parent('figure');cap=f.find('figcaption') if f else None
        src=im.get('src','');u=urlsplit(src);local=not bool(u.scheme or u.netloc)
        links=[a.get('href') for a in cap.select('a[href]')] if cap else []
        caption=tx(cap);alt=im.get('alt','')
        lic=re.findall(r'CC\s*(?:BY(?:-SA|-NC(?:-SA)?)?|0)(?:\s*[0-9.]+)?|Dominio público(?:\s*\([^)]*\))?|Public domain|PD[- ](?:self|old|art)|BIBLILU',caption,re.I)
        explicit=[x for x in links if 'creativecommons.org/' in x or 'publicdomain' in x]
        sources=[x for x in links if x not in explicit]
        x={'id':slug,'n':i,'src':src,'origen':'local' if local else 'remoto','alt':alt,'pie':caption,'enlaces_fuente':sources,'licencias_declaradas':lic,'enlaces_licencia':explicit,'fuente_documentada':bool(sources),'licencia_declarada':bool(lic or explicit),'figure':bool(f),'loading':im.get('loading'),'width_attr':im.get('width'),'height_attr':im.get('height')}
        tokens=[unquote(u.path.rsplit('/',1)[-1])]+[unquote(urlsplit(z).path.rsplit('/',1)[-1]).removeprefix('File:') for z in sources]
        if local:
            path=(p.parent/unquote(u.path)).resolve();x['ruta_local']=path.relative_to(R).as_posix()
            x['existe']=path.is_file()
            if path.is_file():
                raw=path.read_bytes();x['bytes']=len(raw);x['sha256']=hashlib.sha256(raw).hexdigest()
                with Image.open(path) as a:
                    x['formato']=a.format;x['dimensiones']=list(a.size);a.verify()
                tokens.append(x['ruta_local'])
            else:issues.append([slug,i,'archivo_local_ausente'])
        else:x['host']=u.netloc;x['esquema']=u.scheme
        # Look for specific file names/URLs in provenance documents; exclude generic numeric filenames.
        tokens=[t for t in tokens if len(t)>8 and not re.fullmatch(r'\d+\.[a-z]+',t,re.I)]
        x['documentos_coincidentes']=[f for f,t in manifest_text.items() if any(q in t or q.replace(' ','_') in t for q in tokens)]
        if not alt:issues.append([slug,i,'alt_ausente'])
        if not caption:issues.append([slug,i,'pie_ausente'])
        if not sources:issues.append([slug,i,'fuente_no_enlazada'])
        if not x['licencia_declarada']:issues.append([slug,i,'licencia_no_declarada'])
        if not local:issues.append([slug,i,'dependencia_remota'])
        entry['imagenes'].append(x);all_images.append(x)
    items.append(entry)
local=[x for x in all_images if x['origen']=='local'];remote=[x for x in all_images if x['origen']=='remoto']
hashes=collections.defaultdict(list)
for x in local:
    if 'sha256' in x:hashes[x['sha256']].append([x['id'],x['n']])
srcs=collections.defaultdict(list)
for x in all_images:srcs[x.get('ruta_local',x['src'])].append([x['id'],x['n']])
primary=[x for x in items if not x['remision']]
summary={'entradas':len(items),'principales':len(primary),'remisiones':len(items)-len(primary),'iconos':dict(collections.Counter(x['icono'] for x in items)),'fichas_ilustradas':sum(bool(x['imagenes']) for x in primary),'remisiones_ilustradas':sum(bool(x['imagenes']) for x in items if x['remision']),'sin_ilustracion':[x['id'] for x in primary if not x['imagenes']],'imagenes':len(all_images),'locales':len(local),'remotas':len(remote),'locales_existentes':sum(x['existe'] for x in local),'bytes_locales':sum(x.get('bytes',0) for x in local),'formatos_locales':dict(collections.Counter(x.get('formato','ausente') for x in local)),'fuente_enlazada':sum(x['fuente_documentada'] for x in all_images),'licencia_declarada':sum(x['licencia_declarada'] for x in all_images),'coincidencias_documentales':sum(bool(x['documentos_coincidentes']) for x in all_images),'hosts_remotos':dict(collections.Counter(x['host'] for x in remote)),'duplicados_sha256':[v for v in hashes.values() if len(v)>1],'duplicados_ruta':[v for v in srcs.values() if len(v)>1],'incidencias':dict(collections.Counter(x[2] for x in issues))}
assert (summary['principales'],summary['remisiones'],summary['imagenes'])==(36,10,30)
subprocess.run(['git','diff','--exit-code',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,check=True)
OUT.mkdir(parents=True,exist_ok=True)
report={'resumen':summary,'entradas':items,'incidencias':issues,'documentos_busqueda':manifest_paths,'limites':'Licencias y especies declaradas, no verificadas en la fuente original; recursos remotos no descargados; sin inspección visual individual.'}
(OUT/'inventario.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV04A RESUMEN',json.dumps(summary,ensure_ascii=False),flush=True)
for x in items:
    print('RSV04A FICHA',json.dumps({'id':x['id'],'titulo':x['titulo'],'remision':x['remision'],'icono':x['icono'],'imagenes':len(x['imagenes'])},ensure_ascii=False),flush=True)
for x in all_images:print('RSV04A IMAGEN',json.dumps(x,ensure_ascii=False),flush=True)
