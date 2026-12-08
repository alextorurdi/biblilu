#!/usr/bin/env python3
"""RSV-04c.3 — the six specifically approved public-domain artworks and Nefilim exception."""
import hashlib,html,io,json,math,os,re,time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from PIL import Image,ImageChops,ImageStat,ImageOps,ImageDraw
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';E=R/'editorial/rsv-seres-vivos';OUT=R/'build/rsv04c3';OUT.mkdir(parents=True,exist_ok=True)
def fetch(url,limit=60_000_000):
    last=None
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':'BIBLILU editorial resources (https://github.com/alextorurdi/biblilu)'}),timeout=45) as r:
                raw=r.read(limit+1);assert len(raw)<=limit
                return raw
        except Exception as e:
            last=e;time.sleep(2**attempt)
    raise RuntimeError(f'{url}: {last}')
def clean(s):return BeautifulSoup(s or '','html.parser').get_text(' ',strip=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def esc(s):return html.escape(s,quote=True)
def soup(s):return BeautifulSoup(s,'html.parser')
def psnr(a,b):
    mse=sum(v*v for v in ImageStat.Stat(ImageChops.difference(a,b)).rms)/3
    return 99.0 if mse==0 else 10*math.log10(255**2/mse)
works=[
{'id':'A2','ficha':'angel-de-jehova','author':'Rembrandt van Rijn','title':'Agar sentada junto a la fuente','date':'1654–1655','credit':'National Gallery of Art, Widener Collection, 1942.9.662','source':'https://www.nga.gov/artworks/1840-hagar-seated-fountain','download':'https://api.nga.gov/iiif/471d81d2-a11b-4fdc-87dd-0f68a4ecddd8/full/full/0/default.jpg?attachment_filename=hagar_seated_at_the_fountain_1942.9.662.jpg','license':'Dominio público (NGA Open Access)','license_url':'https://www.nga.gov/open-access-images.html','caption':'Agar sentada junto a la fuente, Rembrandt (1654–1655). Representación artística del encuentro de Agar con el ángel de Jehová (Gn 16:7–13).','alt':'Dibujo de Rembrandt: Agar sentada ante un ángel'},
{'id':'B3','ficha':'angeles','author':'James Tissot','title':'El sueño de Jacob','date':'ca. 1896–1902','credit':'The Jewish Museum, Nueva York; reproducción Wikimedia Commons','source':'https://commons.wikimedia.org/wiki/File:Jacobs_Dream_James_Tissot.jpg','commons':'File:Jacobs Dream James Tissot.jpg','caption':'El sueño de Jacob, James Tissot (ca. 1896–1902). Representación artística de los ángeles de Gn 28:12.','alt':'Ilustración de Tissot del sueño de Jacob y los ángeles'},
{'id':'D2','ficha':'serpiente','author':'Alberto Durero','title':'La caída del hombre, Pequeña Pasión','date':'ca. 1510','credit':'The Metropolitan Museum of Art, Fletcher Fund, 1919; 19.73.171','source':'https://www.metmuseum.org/art/collection/search/387388','download':'https://collectionapi.metmuseum.org/api/collection/v1/iiif/387388/749233/main-image','license':'Dominio público (Met Open Access)','license_url':'https://www.metmuseum.org/policies/image-resources','caption':'La caída del hombre (Pequeña Pasión), Alberto Durero (ca. 1510). Interpretación artística de la serpiente y la tentación de Gn 3.','alt':'Grabado de Durero con Adán, Eva y la serpiente en el árbol'},
{'id':'D1','ficha':'arbol-de-la-ciencia-del-bien-y-del-mal','author':'Theodor de Bry, según Jodocus van Winghe','title':'Adán y Eva junto al Árbol del Conocimiento','date':'siglos XVI–XVII','credit':'Wellcome Collection, 15624i (V0034191)','source':'https://wellcomecollection.org/works/uxebuymj','download':'https://iiif.wellcomecollection.org/image/V0034191/full/full/0/default.jpg','license':'Dominio público (Public Domain Mark 1.0)','license_url':'https://creativecommons.org/publicdomain/mark/1.0/','caption':'Adán y Eva junto al Árbol del Conocimiento, grabado de Theodor de Bry según Jodocus van Winghe. Representación artística de Gn 3:1–6; la especie del árbol no se identifica en Génesis.','alt':'Grabado del Árbol del Conocimiento, con Adán, Eva y la serpiente'},
{'id':'E3','ficha':'arbol-de-la-vida','author':'Ignacio de Ries','title':'El Árbol de la Vida','date':'1653','credit':'Catedral de Segovia; reproducción Wikimedia Commons','source':'https://commons.wikimedia.org/wiki/File:El_%C3%81rbol_de_la_Vida,_Ignacio_de_Ries.jpg','commons':'File:El Árbol de la Vida, Ignacio de Ries.jpg','caption':'El Árbol de la Vida, Ignacio de Ries (1653). Catedral de Segovia. Alegoría cristiana de la fugacidad de la vida y la necesidad de conversión.','alt':'Pintura alegórica El Árbol de la Vida de Ignacio de Ries'},
{'id':'F1','ficha':'querubin','author':'Gustave Doré','title':'Adán y Eva expulsados del Edén','date':'1865','credit':'Grabado de la Biblia ilustrada; reproducción Wikimedia Commons','source':'https://commons.wikimedia.org/wiki/File:Adam_and_Eve_Driven_out_of_Eden.png','commons':'File:Adam and Eve Driven out of Eden.png','caption':'Adán y Eva expulsados del Edén, Gustave Doré (1865). Interpretación artística de Gn 3:24; la apariencia de los querubines no se describe en este pasaje.','alt':'Grabado de Doré sobre la expulsión de Adán y Eva del Edén'}
]
def commons_meta(w):
    params={'action':'query','format':'json','formatversion':2,'redirects':1,'prop':'imageinfo','iiprop':'url|size|sha1|mime|timestamp|extmetadata','titles':w['commons'],'iiextmetadatalanguage':'en'}
    d=json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+urlencode(params)));p=d['query']['pages'][0];info=p['imageinfo'][0];m=info['extmetadata']
    def val(k):return clean(m.get(k,{}).get('value',''))
    license=val('LicenseShortName')
    assert license.lower() in ('public domain','public domain mark','cc0','pd-art','pdm'),(w['id'],license)
    w.update(download=info['url'],license='Dominio público (Commons)',license_url=val('LicenseUrl') or 'https://creativecommons.org/publicdomain/mark/1.0/',original_sha1_expected=info['sha1'],original_bytes_expected=info['size'],original_dimensions_expected=[info['width'],info['height']],commons_license=license,commons_artist=val('Artist'),commons_credit=val('Credit'),commons_description=val('ImageDescription')[:500],commons_timestamp=info['timestamp'])
manifest=[];sheet=Image.new('RGB',(960,6*275),'white');draw=ImageDraw.Draw(sheet)
for i,w in enumerate(works):
    if 'commons' in w:commons_meta(w)
    b=fetch(w['download']);sha1=hashlib.sha1(b).hexdigest()
    if 'original_sha1_expected' in w:
        assert sha1==w['original_sha1_expected'] and len(b)==w['original_bytes_expected'],w['id']
    with Image.open(io.BytesIO(b)) as im:
        im.load();orig_size=list(im.size);fmt=im.format;rgb=ImageOps.exif_transpose(im).convert('RGB')
    if 'original_dimensions_expected' in w:assert orig_size==w['original_dimensions_expected'],w['id']
    assert fmt in ('JPEG','PNG','TIFF','WEBP'),(w['id'],fmt)
    target=rgb.copy();target.thumbnail((1600,1600),Image.Resampling.LANCZOS)
    dst=D/'assets/rsv04/animales'/w['ficha']/'01.webp';dst.parent.mkdir(parents=True,exist_ok=True)
    quality=90;target.save(dst,'WEBP',quality=quality,method=6)
    with Image.open(dst) as im:im.load();der=im.convert('RGB');assert im.format=='WEBP' and im.size==target.size
    score=psnr(target,der)
    if score<34:
        target.save(dst,'WEBP',lossless=True,method=6);quality='lossless'
        with Image.open(dst) as im:im.load();der=im.convert('RGB')
        score=psnr(target,der)
    assert score>=34 and max(target.size)<=1600
    p=A/w['ficha']/'index.html';raw=p.read_text();assert not soup(raw).select('article img'),w['ficha']
    rel=os.path.relpath(dst,p.parent);ww,hh=target.size
    license_html=f'<a href="{esc(w["license_url"])}" target="_blank" rel="noopener noreferrer">{esc(w["license"])}</a>'
    fig=f'<figure class="species-photo"><a href="{esc(rel)}" aria-label="Ampliar ilustración: {esc(w["alt"])}"><img alt="{esc(w["alt"])}" src="{esc(rel)}" width="{ww}" height="{hh}" decoding="async" loading="lazy"/></a><figcaption>{esc(w["caption"])}<br/>{esc(w["credit"])} · <a href="{esc(w["source"])}" target="_blank" rel="noopener noreferrer">Fuente</a> · {license_html}. Conversión a WebP, sin recorte adicional.</figcaption></figure>'
    marker='<div class="entry-body animales">';assert raw.count(marker)==1
    new=raw.replace(marker,marker+fig,1);assert new.replace(fig,'',1)==raw
    p.write_text(new)
    m=w|{'original_sha1':sha1,'original_sha256':digest(b),'original_bytes':len(b),'original_dimensions':orig_size,'path':dst.relative_to(R).as_posix(),'sha256':digest(dst.read_bytes()),'bytes':dst.stat().st_size,'dimensions':list(target.size),'quality':quality,'psnr_db':round(score,2),'modificacion':'Conversión a WebP, lado mayor hasta 1600 px, sin recorte adicional; sin ampliación artificial'}
    if min(orig_size)<600:m['reserva_resolucion']='Fuente seleccionada de resolución modesta; no se amplió.'
    manifest.append(m)
    draw.text((10,i*275+4),f"{w['id']} | {w['ficha']} | fuente / WebP | PSNR {score:.1f} dB",fill='black')
    for j,image in enumerate((rgb,der)):
        tile=ImageOps.contain(image,(465,248));sheet.paste(tile,(j*480+(480-tile.width)//2,i*275+24))
    print('RSV04C3 OBRA',json.dumps(m,ensure_ascii=False),flush=True)
    time.sleep(.5)
idx=A/'index.html';raw=idx.read_text()
pat=r'<a class="entry-row animales" data-search="[^"]*" href="nefilim/index.html">[\s\S]*?</a>'
matches=list(re.finditer(pat,raw));assert len(matches)==1
row=matches[0][0];marks=list(re.finditer(r'<span class="living-index-mark[^"]*"[^>]*>[\s\S]*?</span>',row));assert len(marks)==1
newrow=row.replace(marks[0][0],'',1);new=raw.replace(row,newrow,1)
a=soup(raw);b=soup(new);assert len(b.select('a.entry-row.animales'))==46 and len(b.select('.living-index-mark'))==45
assert not b.select_one('a[href="nefilim/index.html"] .living-index-mark')
assert a.select_one('a[href="nefilim/index.html"]')['data-search']==b.select_one('a[href="nefilim/index.html"]')['data-search']
assert [str(x) for x in a.select('a.entry-row.animales') if x['href']!='nefilim/index.html']==[str(x) for x in b.select('a.entry-row.animales') if x['href']!='nefilim/index.html']
assert not soup((A/'nefilim/index.html').read_text()).select('article img')
idx.write_text(new)
report={'lote':'RSV-04c.3','obras':len(manifest),'iconos_indice':45,'nefilim_sin_icono':True,'nefilim_sin_imagen':True,'bytes_antes':sum(m['original_bytes'] for m in manifest),'bytes_despues':sum(m['bytes'] for m in manifest),'psnr_min':min(m['psnr_db'] for m in manifest),'imagenes_detalle':manifest,'reserva':'Licencia institucional/Commons cotejada; originales Commons verificados por SHA1, otros por URL exacta y huella de descarga; comparativa generada. Inspección visual individual de todos los archivos finales pendiente.'}
(E/'rsv04c3-manifiesto.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');sheet.save(OUT/'comparativa.jpg',quality=90);(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV04C3',json.dumps({k:v for k,v in report.items() if k!='imagenes_detalle'},ensure_ascii=False),flush=True)
