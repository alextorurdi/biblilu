#!/usr/bin/env python3
"""RSV-04c.4 — consolidated read-only checks of the approved graphic integration."""
import hashlib,json,os,re,subprocess
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';E=R/'editorial/rsv-seres-vivos';OUT=R/'build/rsv04c4'
BASE='69cc1a05546dbfd6cef78afa643f0c2dc2ff0aa8'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()],cwd=R).decode()
def soup(s):return BeautifulSoup(s,'html.parser')
def strip(s):return re.sub(r'<figure\b[^>]*>[\s\S]*?</figure>','',s)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reports=[json.loads((E/f'rsv04c{i}-manifiesto.json').read_text()) for i in (1,2,3)]
ms=[m for r in reports for m in r['imagenes_detalle']]
assert len(ms)==36 and len({m['path'] for m in ms})==36
assert len({m['sha256'] for m in ms})==36
by_path={m['path']:m for m in ms}
alias={'almendra','asno-montes','becerro','burro','carnero','cordero','matorral','palomino','vaca','vina'}
expected_art={'angel-de-jehova':'A2','angeles':'B3','serpiente':'D2','arbol-de-la-ciencia-del-bien-y-del-mal':'D1','arbol-de-la-vida':'E3','querubin':'F1'}
assert {m['ficha']:m['id'] for m in reports[2]['imagenes_detalle']}==expected_art
idx=A/'index.html';oldidx=old(idx);rawidx=idx.read_text()
pat=r'<a class="entry-row animales" data-search="[^"]*" href="nefilim/index.html">[\s\S]*?</a>'
row=re.search(pat,oldidx)[0];removed=re.sub(r'<span class="living-index-mark[^"]*"[^>]*>[\s\S]*?</span>','',row,count=1)
assert rawidx==oldidx.replace(row,removed,1)
rows=soup(rawidx).select('a.entry-row.animales');assert len(rows)==46
assert len(soup(rawidx).select('.living-index-mark'))==45
assert {r['href'] for r in rows}=={p.parent.name+'/index.html' for p in A.glob('*/index.html')}
count=0;p6=0;illustrated=0;used=set();allrows=[]
for r in rows:
    p=A/r['href'];slug=p.parent.name;raw=p.read_text();baseline=old(p)
    assert strip(raw)==strip(baseline),(slug,'texto fuera de figuras')
    s=soup(raw);o=soup(baseline)
    assert [str(x) for x in s.select('details.p6-backlinks')]==[str(x) for x in o.select('details.p6-backlinks')],slug
    p6+=len(s.select('[data-p6-backref]'))
    assert len(s.select('nav[aria-label="Principal"] a'))==4
    imgs=s.select('article img')
    assert len(imgs)==(0 if slug in alias|{'nefilim'} else 2 if slug=='alamo' else 1),slug
    illustrated+=int(bool(imgs))
    for im in imgs:
        assert not re.match(r'^(https?:|//|data:)',im['src']),slug
        q=(p.parent/im['src']).resolve();assert q.is_file()
        path=q.relative_to(R).as_posix();m=by_path[path];assert m['ficha']==slug and sha(q)==m['sha256']
        with Image.open(q) as pic:
            pic.load();assert pic.format=='WEBP' and list(pic.size)==m['dimensions']
            assert [int(im['width']),int(im['height'])]==list(pic.size)
        assert im.get('alt') and im.get('loading')=='lazy' and im.find_parent('a')['href']==im['src']
        cap=im.find_parent('figure').find('figcaption')
        assert cap and cap.select_one('a[href="'+m['source']+'"]')
        assert m['caption'] in cap.get_text(' ',strip=True)
        assert q.stat().st_size==m['bytes'] and m['psnr_db']>=34
        if 'original' in m:assert sha(R/m['original'])==m['original_sha256']
        count+=1;used.add(path)
    allrows.append({'ficha':slug,'imagenes':len(imgs),'icono':bool(r.select_one('.living-index-mark'))})
assert count==36 and illustrated==35 and p6==99 and used==set(by_path)
assert {p.relative_to(R).as_posix() for p in (D/'assets/rsv04/animales').rglob('*.webp')}==used
diff=subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,text=True).splitlines()
allowed=used|{'docs/apendices/animales/index.html'}|{f'docs/apendices/animales/{m["ficha"]}/index.html' for m in ms}
assert set(diff)==allowed,(set(diff)-allowed,allowed-set(diff))
assert len(diff)==72
report={'lote':'RSV-04c.4','fichas':36,'remisiones':10,'rutas':46,'fichas_ilustradas':illustrated,'imagenes':count,'fotografias':30,'obras':6,'iconos':45,'nefilim_sin_icono':True,'nefilim_sin_imagen':True,'dependencias_remotas_img':0,'retornos_p6':p6,'bytes_total':sum(m['bytes'] for m in ms),'bytes_fotografias':sum(m['bytes'] for r in reports[:2] for m in r['imagenes_detalle']),'bytes_arte':sum(m['bytes'] for m in reports[2]['imagenes_detalle']),'psnr_min':min(m['psnr_db'] for m in ms),'archivos_contenido_modificados_o_nuevos':len(diff),'originales_p5_intactos':11,'reservas':['Inspección visual individual, correspondencia taxonómica y revisión de pies en RSV-04d.','Tissot: resolución nativa 364×750.','Licencias documentadas, no garantía jurídica independiente.'],'entradas':allrows}
OUT.mkdir(parents=True,exist_ok=True);(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV04C FINAL',json.dumps({k:v for k,v in report.items() if k!='entradas'},ensure_ascii=False),flush=True)
