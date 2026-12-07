#!/usr/bin/env python3
"""RO-04c: integrate only four approved graphical proposals."""
import io,json,hashlib,re,urllib.request,urllib.parse,html
from pathlib import Path
from PIL import Image,ImageOps
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
OUT=DOCS/'assets/ro04-objetos'
OUT.mkdir(exist_ok=True,parents=True)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'BIBLILU editorial image preparation (https://github.com/alextorurdi/biblilu)'})
    with urllib.request.urlopen(req,timeout=60) as r:return r.read()
def commons(title):
    params=urllib.parse.urlencode({'action':'query','titles':'File:'+title,'prop':'imageinfo','iiprop':'url|extmetadata','format':'json'})
    data=json.loads(get('https://commons.wikimedia.org/w/api.php?'+params))
    page=next(iter(data['query']['pages'].values()))
    assert 'missing' not in page,page
    info=page['imageinfo'][0]
    return info['url'],info['extmetadata']
a,am=commons('Feeding or water trough from Megiddo - Rockefeller Museum.jpeg')
v,vm=commons('Veiled Woman (1906) - TIMEA.jpg')
def meta(m,k):return BeautifulSoup(m.get(k,{}).get('value',''),'html.parser').get_text(' ',strip=True)
assert ('CC0' in meta(am,'LicenseShortName') or (meta(am,'LicenseShortName')=='Public domain' and 'CC-Zero' in meta(am,'Categories').split('|') and meta(am,'Copyrighted').lower()=='false' and 'Marsupium' in meta(am,'Artist'))),am
assert 'CC BY-SA 2.5' in meta(vm,'LicenseShortName'),vm
met=json.loads(get('https://collectionapi.metmuseum.org/public/collection/v1/objects/545151'))
assert met['isPublicDomain'] and 'bracelet' in met['title'].lower(),met
assert '34.1.156' in met['accessionNumber'],met
assert met['primaryImage'],met
records=[]
specs=[
 ('abrevadero',a,'https://commons.wikimedia.org/wiki/File:Feeding_or_water_trough_from_Megiddo_-_Rockefeller_Museum.jpeg','https://creativecommons.org/publicdomain/zero/1.0/','CC0 1.0','Marsupium','Recipiente de piedra caliza procedente de Meguido, siglo IX a. C., conservado en el Museo Rockefeller; posible comedero o abrevadero. Ejemplo posterior a los patriarcas. Fotografía arqueológica.','Recipiente antiguo de piedra caliza entre dos pilares'),
 ('brazalete',met['primaryImage'],'https://www.metmuseum.org/art/collection/search/545151','https://creativecommons.org/publicdomain/zero/1.0/','CC0','Metropolitan Museum of Art, Rogers Fund, 1934','Brazalete de Hepy, de oro y lapislázuli, Egipto, XII dinastía, ca. 1950–1885 a. C. Ejemplo comparativo, no identificado con el brazalete de Rebeca. Fotografía de pieza de museo.','Brazalete egipcio de oro y lapislázuli'),
 ('velo',v,'https://commons.wikimedia.org/wiki/File:Veiled_Woman_(1906)_-_TIMEA.jpg','https://creativecommons.org/licenses/by-sa/2.5/','CC BY-SA 2.5','Autor desconocido; archivo TIMEA','Imagen histórica publicada en New Egypt (1906). Analogía histórica, no representación de Rebeca o Tamar.','Mujer con velo en una imagen histórica publicada en 1906')]
def insert(n,figure):
    p=DOCS/'apendices/objetos'/n/'index.html'
    h=p.read_text()
    if n=='velo':
        h,num=re.subn(r'<figure\b[\s\S]*?</figure>',lambda _:figure,h,count=1)
        assert num==1
    else:
        marker='<div class="entry-body objetos">'
        assert h.count(marker)==1 and '<figure' not in h
        h=h.replace(marker,marker+figure,1)
    p.write_text(h)
for n,url,source,lic,liclabel,credit,caption,alt in specs:
    raw=get(url)
    im=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
    original=im.size
    im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
    dest=OUT/(n+'.webp')
    im.save(dest,'WEBP',quality=88,method=6)
    with Image.open(dest) as check:check.load();assert check.size==im.size
    assert max(im.size)<=1600 and all(x<=y for x,y in zip(im.size,original))
    e=html.escape
    figure=f'<figure class="object-photo"><img alt="{e(alt)}" loading="lazy" decoding="async" src="../../../assets/ro04-objetos/{n}.webp"/><figcaption>{e(caption)} · {e(credit)} · <a href="{e(source)}">Fuente</a> · <a href="{e(lic)}">{e(liclabel)}</a> · Copia local optimizada: conversión a WebP y reducción de tamaño cuando procede; sin recorte.</figcaption></figure>'
    insert(n,figure)
    records.append({'ficha':n,'source':source,'download':url,'license':liclabel,'credit':credit,'original_dimensions':original,'dimensions':im.size,'original_sha256':hashlib.sha256(raw).hexdigest(),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'bytes':dest.stat().st_size})
n='escalera-de-jacob'
p=DOCS/'assets/p6-final/19-2.webp'
assert p.is_file() and (DOCS/'assets/p6-final/19-2.png').is_file()
scene=DOCS/'genesis/27-41/index.html'
assert '19-2.webp' in scene.read_text()
with Image.open(p) as im:im.load();dims=im.size
insert(n,'<figure class="object-photo"><a href="../../../assets/p6-final/19-2.png"><img alt="Jacob dormido sobre la piedra y la escalera con los ángeles al fondo" loading="lazy" decoding="async" src="../../../assets/p6-final/19-2.webp"/></a><figcaption>El sueño de Jacob: representación artística, no reconstrucción de un objeto material. · BIBLILU, ilustración original del proyecto · <a href="../../../genesis/27-41/index.html#gn-28-12">Fuente: Génesis 28:12</a>.</figcaption></figure>')
records.append({'ficha':n,'source':'docs/genesis/27-41/index.html#gn-28-12','path':str(p.relative_to(ROOT)),'dimensions':dims,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'credit':'BIBLILU','reused':True})
(ROOT/'editorial/ro-objetos/ro04c-manifiesto.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print('RO-04c MANIFEST',json.dumps(records,ensure_ascii=False),flush=True)
