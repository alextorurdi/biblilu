#!/usr/bin/env python3
"""RSV-04c.2 — localize approved Commons photographs, verifying original bytes."""
import hashlib,html,io,json,math,os,re,time,subprocess
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
from PIL import Image,ImageChops,ImageStat,ImageOps,ImageDraw
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';E=R/'editorial/rsv-seres-vivos';OUT=R/'build/rsv04c2';OUT.mkdir(parents=True,exist_ok=True)
inv=json.loads((E/'rsv04a-inventario.json').read_text());sources=json.loads((E/'rsv04b-cotejo.json').read_text())['fuentes']
rows=[x for e in inv['entradas'] for x in e['imagenes'] if x['origen']=='remoto'];assert len(rows)==19
meta={(x['id'],x['n']):x for x in sources}
def fetch(url,limit=35_000_000):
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
def stripfig(s):return re.sub(r'<figure\b[^>]*>[\s\S]*?</figure>','<FIGURE/>',s)
def psnr(a,b):
    mse=sum(v*v for v in ImageStat.Stat(ImageChops.difference(a,b)).rms)/3
    return 99.0 if mse==0 else 10*math.log10(255**2/mse)
q={'action':'query','format':'json','formatversion':2,'redirects':1,'prop':'imageinfo','iiprop':'url|size|sha1|mime|timestamp|extmetadata','titles':'File:Choresh 1.JPG','iiextmetadatalanguage':'en'}
d=json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+urlencode(q)));p=d['query']['pages'][0];info=p['imageinfo'][0];em=info['extmetadata']
def val(k):return clean(em.get(k,{}).get('value',''))
assert val('LicenseShortName')=='CC BY 3.0' and ('Pisanty' in val('Artist') or 'Gidip' in val('Artist')),em
replacement={'id':'zarzal','n':1,'coincide':True,'estado':'metadatos_recuperados','autor':val('Artist'),'licencia':val('LicenseShortName'),'licencia_url':val('LicenseUrl'),'archivo':info['url'],'fuente':info['descriptionurl'],'bytes':info['size'],'dimensiones':[info['width'],info['height']],'sha1':info['sha1'],'titulo_resuelto':p['title'],'mime':info['mime']}
captions={'zarzal':'Matorral mediterráneo del monte Carmelo (Israel). Ejemplo de espesura vegetal, no identificación de los arbustos de Gn 22:13.','asno':'Asno doméstico (Equus africanus asinus), ejemplar moderno.','aves-de-rapina':'Buitre leonado (Gyps fulvus). Ejemplo de ave de rapiña.','cabra':'Cabras domésticas (Capra hircus).','camello':'Dromedario (Camelus dromedarius), ejemplar moderno.','cardo':'Cardo mariano (Silybum marianum). Ejemplo de cardo.','cuervo':'Cuervo grande (Corvus corax), ejemplar moderno.','centaurea':'Centaurea solstitialis. Ejemplo de planta espinosa, no identificación inequívoca de Gn 3:18.','ganado-bovino':'Vaca y ternero (Bos taurus), ejemplares modernos.','higuera':'Higuera común (Ficus carica).','lentejas':'Flores de la lenteja (Vicia lens, sin. Lens culinaris).','olivo':'Olivo (Olea europaea), aceitunas en el árbol.','onagro':'Onagro (Equus hemionus), fotografía histórica de 1965, zoológico Artis; ejemplo ilustrativo.','oveja':'Ovejas domésticas (Ovis aries), rebaño con crías.','paloma':'Paloma bravía (Columba livia), ejemplar moderno.','serpiente-natural':'Culebra de collar europea. Ejemplo ilustrativo de serpiente, no identificación de Gn 49:17.','tamarisco':'Tamarisco (Tamarix aphylla), ejemplar fotografiado en California.','tortola':'Tórtola común (Streptopelia turtur).','vid':'Vid (Vitis vinifera), planta asilvestrada.'}
manifest=[];sheet=Image.new('RGB',(960,19*235),'white');draw=ImageDraw.Draw(sheet)
for i,x in enumerate(rows):
    slug=x['id'];m=replacement if slug=='zarzal' else meta[(slug,x['n'])]
    assert m['coincide'] and m['estado']=='metadatos_recuperados'
    b=fetch(m['archivo']);assert len(b)==m['bytes'],(slug,len(b),m['bytes'])
    assert hashlib.sha1(b).hexdigest()==m['sha1'],(slug,'sha1')
    with Image.open(io.BytesIO(b)) as im:
        im.load();assert list(im.size)==m['dimensiones'],(slug,im.size,m['dimensiones'])
        rgb=ImageOps.exif_transpose(im).convert('RGB');fmt=im.format
    assert fmt in ('JPEG','PNG','TIFF','WEBP'),(slug,fmt)
    target=rgb.copy();target.thumbnail((1600,1600),Image.Resampling.LANCZOS)
    dst=D/'assets/rsv04/animales'/slug/'01.webp';dst.parent.mkdir(parents=True,exist_ok=True)
    quality=90;target.save(dst,'WEBP',quality=quality,method=6)
    with Image.open(dst) as im:im.load();der=im.convert('RGB');assert im.format=='WEBP' and im.size==target.size
    score=psnr(target,der)
    if score<34:
        target.save(dst,'WEBP',lossless=True,method=6);quality='lossless'
        with Image.open(dst) as im:im.load();der=im.convert('RGB')
        score=psnr(target,der)
    assert score>=34 and max(target.size)<=1600
    p=A/slug/'index.html';raw=p.read_text()
    figures=[f.group(0) for f in re.finditer(r'<figure\b[^>]*>[\s\S]*?</figure>',raw) if soup(f.group(0)).select_one('img[src="'+x['src']+'"]')]
    assert len(figures)==1,slug
    author=m['autor'];additional=''
    if slug=='camello':author='Trisha Shears (Ltshears; atribución de la descripción original)'
    if slug=='onagro':author='Jack de Nijs / Anefo, Nationaal Archief'
    if slug=='tortola':
        author='Zrno (Wikipedia serbia)'
        additional=' · <a href="https://commons.wikimedia.org/wiki/File:Streptopelia_turtur_Grlica0036.jpg" target="_blank" rel="noopener noreferrer">Original del recorte</a>'
    if slug=='centaurea':author='Peggy Greb / USDA-ARS'
    lic=m['licencia'];label='Dominio público' if lic=='Public domain' else lic
    lh=f'<a href="{esc(m["licencia_url"])}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>' if m['licencia_url'] else esc(label)
    rel=os.path.relpath(dst,p.parent);w,h=target.size;caption=captions[slug];alt=caption.split('. ')[0].rstrip('.')
    fig=f'<figure class="species-photo"><a aria-label="Ampliar fotografía: {esc(alt)}" href="{esc(rel)}"><img alt="{esc(alt)}" decoding="async" loading="lazy" src="{esc(rel)}" width="{w}" height="{h}"/></a><figcaption>{esc(caption)}<br/>{esc(author)} · <a href="{esc(m["fuente"])}" rel="noopener noreferrer" target="_blank">Fuente</a> · {lh}{additional}. Conversión a WebP y ajuste de tamaño, sin recorte adicional.</figcaption></figure>'
    new=raw.replace(figures[0],fig,1);assert stripfig(raw)==stripfig(new)
    p.write_text(new)
    manifest.append({'ficha':slug,'n':1,'source':m['fuente'],'author':author,'license':lic,'license_url':m['licencia_url'],'download':m['archivo'],'original_sha1':m['sha1'],'original_sha256':digest(b),'original_bytes':len(b),'original_dimensions':m['dimensiones'],'path':dst.relative_to(R).as_posix(),'sha256':digest(dst.read_bytes()),'bytes':dst.stat().st_size,'dimensions':list(target.size),'quality':quality,'psnr_db':round(score,2),'caption':caption,'modificacion':'Conversión a WebP, lado mayor hasta 1600 px, sin recorte adicional','sustituye':x['enlaces_fuente'][0] if slug=='zarzal' else None})
    draw.text((10,i*235+4),f"{slug} | fuente / WebP | PSNR {score:.1f} dB",fill='black')
    for j,image in enumerate((rgb,der)):
        tile=ImageOps.contain(image,(465,208));sheet.paste(tile,(j*480+(480-tile.width)//2,i*235+24))
    print('RSV04C2 IMAGEN',json.dumps(manifest[-1],ensure_ascii=False),flush=True)
    time.sleep(.5)
assert len(manifest)==19 and len({m['ficha'] for m in manifest})==19
before=sum(m['original_bytes'] for m in manifest);after=sum(m['bytes'] for m in manifest)
report={'lote':'RSV-04c.2','fichas':19,'imagenes':19,'sustituciones':1,'bytes_antes':before,'bytes_despues':after,'ahorro_pct':round(100*(1-after/before),2),'psnr_min':min(m['psnr_db'] for m in manifest),'imagenes_detalle':manifest,'reserva':'Originales verificados contra SHA1 y bytes de Commons; comparativa generada. Inspección visual y taxonómica individual pendiente.'}
(E/'rsv04c2-manifiesto.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');sheet.save(OUT/'comparativa.jpg',quality=90);(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV04C2',json.dumps({k:v for k,v in report.items() if k!='imagenes_detalle'},ensure_ascii=False),flush=True)
