#!/usr/bin/env python3
"""RIM-04c: integrate only approved museum images and captions."""
import hashlib,html,io,json,re,subprocess
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlparse
from PIL import Image,ImageOps
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
BASE='44b2e5368c60b8957a006a296a7001e0ba9fe7ea'
DIR=R/'editorial/rim-instrumentos'
D=R/'docs'
OUT=D/'assets/rim04-instrumentos'
assert subprocess.check_output(['git','branch','--show-current'],cwd=R,text=True).strip()=='revision-rim-instrumentos'
assert not subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data'],cwd=R,text=True).strip()
proposal=(DIR/'rim04b-propuestas.md').read_text()
registry=(DIR/'registro.md').read_text()
assert 'aprueba K0, K1, T0, T1, U0, U2' in registry
approved=['K0','K1','T0','T1','U0','U2']
records={}
for code in approved:
    line=next(x for x in proposal.splitlines() if x.startswith(code+' ('))
    records[code]={'id':code,'pie_aprobado':re.search(r'Pie: «(.*?)»',line).group(1),'alt':re.search(r'Alt: (.*?)(?:\.(?: No afirmar| Actualizar| No usar)|\.$|$)',line).group(1)}
    records[code]['alt']=records[code]['alt'].rstrip('.')
sources={
'K1':('kinnor','lira-egipcia','546960','1206390','16.10.504'),
'T1':('tof','percusionista-chipriota','241236','526936','74.51.1681'),
'U2':('ugab','relieve-neoasirio','889769','2229391','89.4.3498')
}
def digest(b):return hashlib.sha256(b).hexdigest()
def get(url):
    req=Request(url,headers={'User-Agent':'BIBLILU editorial archive (Open Access educational reuse)'})
    with urlopen(req,timeout=45) as response:
        assert urlparse(response.geturl()).hostname in {'collectionapi.metmuseum.org','images.metmuseum.org','www.metmuseum.org'},response.geturl()
        data=response.read(40*1024*1024+1)
        assert len(data)<=40*1024*1024
        return data,response.geturl(),response.headers.get('Content-Type','')
def esc(t):return html.escape(t,quote=True)
cc0='https://creativecommons.org/publicdomain/zero/1.0/'
for code,(slug,filename,obj,iiif,inv) in sources.items():
    record=records[code]
    page='https://www.metmuseum.org/art/collection/search/'+obj
    url='https://collectionapi.metmuseum.org/api/collection/v1/iiif/'+obj+'/'+iiif+'/main-image'
    raw,final,ctype=get(url)
    assert ctype.startswith('image/'),(code,ctype)
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        original=im.size
        original_format=im.format
        oriented=ImageOps.exif_transpose(im)
        orient=oriented.size
        rgb=oriented.convert('RGB')
        rgb.thumbnail((1600,1600),Image.Resampling.LANCZOS)
        assert max(rgb.size)<=1600 and rgb.width<=orient[0] and rgb.height<=orient[1]
        path=OUT/slug/(filename+'.webp')
        path.parent.mkdir(parents=True,exist_ok=True)
        rgb.save(path,'WEBP',quality=88,method=6)
        optimized=path.read_bytes()
        with Image.open(io.BytesIO(optimized)) as test:
            test.load()
            assert test.format=='WEBP' and test.size==rgb.size
        transform='Conversión a WebP'
        if rgb.size!=orient:transform+=' y reducción proporcional a '+str(rgb.width)+' × '+str(rgb.height)+' px'
        if original!=orient:transform+='; orientación EXIF aplicada'
        transform+='; sin recorte ni retoque.'
        record.update({'ficha':slug,'archivo':str(path.relative_to(R)),'institucion':'The Metropolitan Museum of Art','inventario':inv,'fuente':page,'imagen_fuente':url,'url_final':final,'licencia':'CC0','licencia_url':cc0,'formato_original':original_format,'dimensiones_original':list(original),'bytes_original':len(raw),'sha256_original':digest(raw),'dimensiones_local':list(rgb.size),'bytes_local':len(optimized),'sha256_local':digest(optimized),'transformacion':transform})
    print('RIM04C IMAGE',code,json.dumps(record,ensure_ascii=False),flush=True)
existing={'K0':('kinnor','docs/assets/instrumentos-kinnor.svg'), 'T0':('tof','docs/assets/p5-aprobadas/instrumentos/tof/44.png'),'U0':('ugab','docs/assets/instrumentos-ugab.svg')}
for code,(slug,path) in existing.items():
    raw=(R/path).read_bytes()
    record=records[code]
    record.update({'ficha':slug,'archivo':path,'sha256_local':digest(raw),'bytes_local':len(raw),'conservado_sin_cambios':True})
    if code=='T0':
        assert digest(raw)=='48249ad1a231188f0c86c850f87b5d8f342615aa4c9e909109d2507ca6f8bddf'
        record.update({'autor':'Nessma Elaassar','fuente':'https://commons.wikimedia.org/wiki/File:Music_in_Egypt.jpg','licencia':'CC BY-SA 4.0','licencia_url':'https://creativecommons.org/licenses/by-sa/4.0/','dimensiones_local':[800,600],'transformacion':'Conversión a PNG y reducción a 800 × 600 px acreditadas en RIM-04a; no se acredita ausencia de otras modificaciones.'})
    else:
        record.update({'autor':'BIBLILU','fuente':'docs/assets/instrumentos.svg','licencia':'Ilustración del proyecto; licencia pública individual no acreditada'})
def figure(code):
    x=records[code];src='../../../'+x['archivo'].removeprefix('docs/')
    cap=esc(x['pie_aprobado'])
    if code in sources or code=='T0':
        cap=cap.replace(esc(x['licencia']),'<a href="'+esc(x['licencia_url'])+'" target="_blank" rel="noopener noreferrer">'+esc(x['licencia'])+'</a>',1)
        cap+=' · <a href="'+esc(x['fuente'])+'" target="_blank" rel="noopener noreferrer">Fuente</a>'
        if code in sources:cap+=' · '+esc(x['transformacion'])
    else:
        cap+=' · <a href="../../../genesis/4/index.html#gn-4-21">Ver en la escena Crueldad</a>'
    size=''
    if 'dimensiones_local' in x:
        w,h=x['dimensiones_local'];size=f' width="{w}" height="{h}"'
    return f'<figure class="instrument-photo" data-rim04="{code}"><a class="instrument-photo-view" aria-label="Ampliar imagen: {esc(x["alt"])}" href="{src}" rel="noopener noreferrer" target="_blank"><img alt="{esc(x["alt"])}" decoding="async" loading="lazy" src="{src}"{size}/></a><figcaption>{cap}</figcaption></figure>'
def stripped(s):
    s=re.sub(r'<div class="p5-imagenes"[^>]*><figure\b[\s\S]*?</figure></div>','',s)
    return re.sub(r'<figure\b[\s\S]*?</figure>','',s)
for slug,main,extra,n in [('kinnor','K0','K1',2),('tof','T0','T1',3),('ugab','U0','U2',2)]:
    path=D/'apendices/instrumentos'/slug/'index.html'
    old=path.read_text()
    if slug=='tof':
        new,count=re.subn(r'<div class="p5-imagenes"[^>]*><figure\b[\s\S]*?</figure></div>','',old)
        assert count==1
        new=new.replace('<div class="entry-body instrumentos">','<div class="entry-body instrumentos">'+figure(main),1)
    else:
        new,count=re.subn(r'<figure\b[\s\S]*?</figure>',lambda m:figure(main),old,count=1)
        assert count==1
    marker='<h2>Características y usos</h2>'
    start=new.index(marker)+len(marker)
    paras=list(re.finditer(r'<p>[\s\S]*?</p>',new[start:new.index('<h2>Simbolismo</h2>',start)]))
    idx=start+paras[n-1].end()
    new=new[:idx]+figure(extra)+new[idx:]
    assert stripped(old)==stripped(new),slug
    soup=BeautifulSoup(new,'html.parser')
    assert [f['data-rim04'] for f in soup.select('article figure')]==[main,extra]
    for f in soup.select('article figure'):
        x=records[f['data-rim04']]
        assert f.img['alt']==x['alt']
        assert f.a['href']==f.img['src']
        assert x['pie_aprobado'] in f.figcaption.get_text()
        assert (path.parent/f.img['src']).resolve().is_file()
    path.write_text(new)
    print('RIM04C PAGE',slug,'2 figures; all non-graphic HTML preserved',flush=True)
manifest={'fase':'RIM-04c','estado':'integrado_pendiente_control_integral','seleccion':approved,'base':BASE,'licencia_verificada_en_fichas_met':'2026-12-09; Public Domain / Open Access CC0','politica':'https://www.metmuseum.org/policies/image-resources','recursos':[records[x] for x in approved],'limites':['Se utiliza la imagen IIIF enlazada directamente en la ficha institucional. Dimensiones de origen corresponden al archivo entregado por ese endpoint, no necesariamente al máximo original del museo.','Sin cambios en los bytes de los tres recursos existentes.','Pruebas de navegador y control visual integral corresponden a RIM-04d.'],'publicacion_autorizada':False}
(DIR/'rim04c-recursos.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('RIM04C OK',flush=True)
