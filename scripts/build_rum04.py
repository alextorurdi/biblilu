#!/usr/bin/env python3
"""Build a graphics preview from approved RUM-03 text and RUM-02 site.
RUM-05 will reconcile biblical links, bibliography and related entries."""
import hashlib,json,shutil,subprocess,sys,io,urllib.request
from pathlib import Path
from bs4 import BeautifulSoup
import markdown
from PIL import Image
R=Path(__file__).resolve().parents[1]
E=R/'editorial/rum-medidas'
M=json.loads((E/'rum04c-recursos.json').read_text())
A=json.loads((E/'rum03d-matriz.json').read_text())
assert len(A['registros'])==8 and A['estado']=='cerrada_definitivamente'
subprocess.run([sys.executable,str(R/'scripts/build_rum02.py')],check=True)
B=R/'build/rum02/site'; O=R/'build/rum04/site'
if O.exists():shutil.rmtree(O)
shutil.copytree(B,O)
out=O/'assets/rum04-medidas';out.mkdir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'BIBLILU editorial project (Open Access)'})
    with urllib.request.urlopen(req,timeout=30) as resp:return resp.read(),resp.geturl()
report=[]
for rec in M['recursos']:
    rec=dict(rec); p=O/rec['archivo']
    if rec['id']=='C2':
        # Museum-donated Commons file: CC0 verified against the file page and Met accession.
        image,final=get(rec['imagen_fuente'])
        assert hashlib.sha1(image).hexdigest()==rec['sha1_original_esperado'],'unexpected original checksum'
        assert len(image)==rec['bytes_original_esperados'],'unexpected original length'
        im=Image.open(io.BytesIO(image));im.load();orig_size=im.size
        assert list(orig_size)==rec['dimensiones_original_esperadas']
        im.thumbnail((1400,1400));im.convert('RGB').save(p,'WEBP',quality=90)
        rec.update({'estado':'descargado_verificado','url_final':final,'sha1_original':hashlib.sha1(image).hexdigest(),'sha256_original':hashlib.sha256(image).hexdigest(),'dimensiones_original':orig_size,'dimensiones_local':im.size})
    elif 'origen' in rec:shutil.copyfile(R/rec['origen'],p)
    else:assert sha(p)==sha(R/'docs'/rec['archivo'])
    assert p.is_file()
    if rec.get('sha256_local'):assert sha(p)==rec['sha256_local'],('resource hash',rec['id'])
    rec.update({'sha256_local':sha(p),'bytes_local':p.stat().st_size})
    report.append(rec)
# Full approved academic text, with legacy returns/bibliography as provisional supplements.
# This preview is not the final link or modal model.
def figure(h,rec):
    f=h.new_tag('figure',attrs={'class':'measure-photo' if rec['ubicacion']=='principal' else 'measure-inline-figure','data-rum04':rec['id']})
    url='../../../'+rec['archivo']
    link=h.new_tag('a',href=url,target='_blank',rel='noopener noreferrer',attrs={'aria-label':'Ampliar imagen: '+rec['alt']})
    link.append(h.new_tag('img',src=url,alt=rec['alt'],loading='lazy',decoding='async'));f.append(link)
    cap=h.new_tag('figcaption');cap.string=rec['pie']
    if rec['id']=='C2':
        for label,url in [('Fuente',rec['fuente']),('Archivo original',rec['pagina_archivo']),('CC0','https://creativecommons.org/publicdomain/zero/1.0/')]:
            cap.append(' · ');tag=h.new_tag('a',href=url);tag.string=label;cap.append(tag)
    f.append(cap);return f
rows=[]
for x in A['registros']:
    k=x['id'].split('/')[1];path=O/'apendices/medidas'/k/'index.html';new=not path.exists()
    if new:path.parent.mkdir()
    h=BeautifulSoup((B/'apendices/medidas/codo/index.html').read_text() if new else path.read_text(),'html.parser')
    article=h.select_one('article'); body=article.select_one('div.entry-body.medidas')
    title=article.h1;title.clear();title.append(x['name']);s=h.new_tag('span',attrs={'class':'measure-title-secondary'});em=h.new_tag('em');em.string=x['transliteration'];s.append(em);title.append(s)
    h.title.string=x['name']+' · BIBLILU'
    # Capture existing bibliography, related and P6 without changing their targets.
    p6=[t.extract() for t in h.select('main details.p6-backlinks')] if not new else []
    extras=[]
    for head in list(body.select('h2')):
        if head.get_text(strip=True) in ('Bibliografía de apoyo','Fichas relacionadas'):
            seq=[head];node=head.find_next_sibling()
            while node and node.name!='h2':seq.append(node);node=node.find_next_sibling()
            if not new:extras.extend(t.extract() for t in seq)
    if new:
        for t in article.select('.backlinks'):t.decompose()
    body.clear()
    md=markdown.markdown(x['body'],extensions=['tables'])
    content=BeautifulSoup(md,'html.parser')
    for t in content.select('h3'):t.name='h2'
    for t in list(content.contents):body.append(t.extract())
    assert [t.get_text(strip=True) for t in body.select('h2')]==x['headings']
    refs=next(t for t in body.select('h2') if t.get_text(strip=True)=='Referencias')
    tail=refs.find_next_sibling()
    for t in p6:tail.insert_after(t);tail=t
    for t in extras:body.append(t)
    for rec in report:
        if rec['ficha']!=x['id']:continue
        f=figure(h,rec)
        if rec['ubicacion']=='principal':body.insert(0,f)
        elif rec['id']=='C3':
            head=next(t for t in body.select('h2') if t.get_text(strip=True)=='Hechos bíblicos');head.find_next_sibling().insert_after(f)
        else:
            head=next(t for t in body.select('h2') if t.get_text(strip=True)=='Características, equivalencias y usos');head.find_next_sibling().insert_after(f)
    assert len(body.select('figure'))==sum(r['ficha']==x['id'] for r in report)
    assert h.select_one('article h1 .measure-title-secondary').get_text()==x['transliteration']
    path.write_text(str(h))
    rows.append({'id':x['id'],'figures':len(body.select('figure'))})
# Update index for the new entry and approved transliterations. Search terms retained.
idx=O/'apendices/medidas/index.html';h=BeautifulSoup(idx.read_text(),'html.parser')
lst=h.select_one('.entry-list'); template=BeautifulSoup(str(lst.select_one('a[href="siclo/index.html"]')),'html.parser').a
template['href']='beka/index.html';template['data-search']='beka beqaʿ beqa medio siclo peso balanza';template.select_one('.measure-index-mark')['aria-label']='Peso: medio siclo';template.select_one('.measure-index-mark')['title']='Peso: medio siclo'
lst.insert(0,template)
for x in A['registros']:
    row=lst.select_one('a[href="'+x['id'].split('/')[1]+'/index.html"]')
    strong=row.strong;strong.clear();strong.append(x['name']+' ');small=h.new_tag('small',attrs={'class':'measure-index-original'});em=h.new_tag('em');em.string=x['transliteration'];small.append(em);strong.append(small)
    row['data-search']+=' '+x['transliteration']
h.select_one('.eyebrow').string='8 ENTRADAS';h.select_one('#result-count').string='8 entradas';idx.write_text(str(h))
css=O/'assets/style.css'
css.write_text(css.read_text()+'\n/* RUM-04 preview */\n.measure-photo,.measure-inline-figure{margin:1.5rem auto;max-width:640px;text-align:center}.measure-photo img,.measure-inline-figure img{display:block;width:100%;height:auto;border-radius:6px;margin:auto}.measure-photo figcaption,.measure-inline-figure figcaption{font-size:.84rem;line-height:1.45;color:var(--muted);margin-top:.6rem}.measure-photo a,.measure-inline-figure a{display:block}.measure-inline-figure figcaption a{display:inline}\n')
# No modification to scenes, existing assets or unrelated appendices.
allowed={'assets/style.css','apendices/medidas/index.html'}|{f'apendices/medidas/{x["id"].split("/")[1]}/index.html' for x in A['registros']}
for f in B.rglob('*'):
    if f.is_file() and f.relative_to(B).as_posix() not in allowed:assert sha(f)==sha(O/f.relative_to(B)),f
assert sum(x['figures'] for x in rows)==8
assert sum(x['figures']>0 for x in rows)==6
assert len(list(lst.select('a.entry-row')))==8
result={'recursos':report,'fichas':rows,'total_figuras':8,'sin_figura':2,'alcance':'vista gráfica con texto académico aprobado; reconciliación de menciones y modales pendiente RUM-05/06'}
(R/'build/rum04/report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('RUM-04 STATIC OK',json.dumps(result,ensure_ascii=False))
