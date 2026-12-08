#!/usr/bin/env python3
"""RSV-04c.1 — convert the 11 approved local photographs, without replacing originals."""
import hashlib,html,json,math,os,re,subprocess
from pathlib import Path
from PIL import Image,ImageChops,ImageStat,ImageOps,ImageDraw
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';E=R/'editorial/rsv-seres-vivos';OUT=R/'build/rsv04c1';OUT.mkdir(parents=True,exist_ok=True)
inv=json.loads((E/'rsv04a-inventario.json').read_text());sources=json.loads((E/'rsv04b-cotejo.json').read_text())['fuentes']
rows=[x for e in inv['entradas'] for x in e['imagenes'] if x['origen']=='local'];assert len(rows)==11
meta={(x['id'],x['n']):x for x in sources}
captions={('alamo',1):'Álamo blanco (Populus alba). Alternativa botánica, no identificación única.',('alamo',2):'Estoraque (Styrax officinalis). Alternativa botánica, no identificación única.',('almendro',1):'Frutos inmaduros de almendro (Prunus amygdalus, sin. P. dulcis).',('caballo',1):'Caballo doméstico (Equus caballus), ejemplar moderno de raza árabe; no identifica la raza bíblica.',('ciervo',1):'Ciervo común (Cervus elaphus), fotografiado en Suiza. Ejemplo ilustrativo.',('encina',1):'Encina de Palestina (Quercus coccifera, sin. Q. calliprinos), monte Carmelo.',('leon',1):'León asiático (Panthera leo leo; tradicionalmente P. l. persica), ejemplar actual.',('lobo',1):'Lobo árabe (Canis lupus arabs), desierto de Aravá. Ejemplo ilustrativo.',('mandragora',1):'Mandrágora otoñal (Mandragora autumnalis), ejemplo de identificación botánica.',('platano-oriental',1):'Frutos del plátano oriental (Platanus orientalis).',('trigo',1):'Trigo común (Triticum aestivum). Ejemplo de trigo cultivado.'}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def esc(s):return html.escape(s,quote=True)
def soup(s):return BeautifulSoup(s,'html.parser')
def stripfig(s):return re.sub(r'<figure\b[^>]*>[\s\S]*?</figure>','<FIGURE/>',s)
def psnr(a,b):
    mse=sum(v*v for v in ImageStat.Stat(ImageChops.difference(a,b)).rms)/3
    return 99.0 if mse==0 else 10*math.log10(255**2/mse)
def image_figure(rel,alt,caption,author,source,lic,licurl,dimensions,additional=''):
    w,h=dimensions
    source_link=f'<a href="{esc(source)}" rel="noopener noreferrer" target="_blank">Fuente</a>'
    lic_label='Dominio público' if lic=='Public domain' else lic
    license_html=f'<a href="{esc(licurl)}" rel="noopener noreferrer" target="_blank">{esc(lic_label)}</a>' if licurl else esc(lic_label)
    return f'<figure class="species-photo"><a aria-label="Ampliar fotografía: {esc(alt)}" href="{esc(rel)}"><img alt="{esc(alt)}" decoding="async" loading="lazy" src="{esc(rel)}" width="{w}" height="{h}"/></a><figcaption>{esc(caption)}<br/>{esc(author)} · {source_link} · {license_html}{additional}. Conversión a WebP de la versión P5; encuadre y dimensiones conservados.</figcaption></figure>'
manifest=[];original_html={};sheet=Image.new('RGB',(960,11*235),'white');draw=ImageDraw.Draw(sheet)
for i,x in enumerate(rows):
    key=(x['id'],x['n']);m=meta[key];assert m['coincide'] and m['estado']=='metadatos_recuperados'
    old=R/x['ruta_local'];assert digest(old)==x['sha256']
    with Image.open(old) as im:
        im.load();assert im.format=='PNG' and list(im.size)==x['dimensiones']
        rgb=im.convert('RGB')
    dst=D/'assets/rsv04/animales'/x['id']/f"{x['n']:02}.webp";dst.parent.mkdir(parents=True,exist_ok=True)
    quality=90;rgb.save(dst,'WEBP',quality=quality,method=6)
    with Image.open(dst) as im:im.load();der=im.convert('RGB');assert im.format=='WEBP' and im.size==rgb.size
    score=psnr(rgb,der)
    if score<34:
        rgb.save(dst,'WEBP',lossless=True,method=6);quality='lossless'
        with Image.open(dst) as im:im.load();der=im.convert('RGB')
        score=psnr(rgb,der)
    assert score>=34 and dst.stat().st_size<old.stat().st_size,(key,score,dst.stat().st_size,old.stat().st_size)
    p=A/x['id']/'index.html';raw=p.read_text();original_html.setdefault(p,raw)
    figures=[f.group(0) for f in re.finditer(r'<figure\b[^>]*>[\s\S]*?</figure>',raw) if soup(f.group(0)).select_one('img[src="'+x['src']+'"]')]
    assert len(figures)==1,key
    author=m['autor'];additional=''
    if x['id']=='lobo':
        author='Plegadis (original); Mariomassone (recorte)'
        additional=' · <a href="https://commons.wikimedia.org/wiki/File:A_desert_wolf_by_Snoosmumrik.jpg" rel="noopener noreferrer" target="_blank">Original del recorte</a>'
    rel=os.path.relpath(dst,p.parent);caption=captions[key];alt=caption.split('. ')[0].rstrip('.')
    fig=image_figure(rel,alt,caption,author,m['fuente'],m['licencia'],m['licencia_url'],rgb.size,additional)
    p.write_text(raw.replace(figures[0],fig,1))
    manifest.append({'ficha':x['id'],'n':x['n'],'original':x['ruta_local'],'original_sha256':x['sha256'],'original_bytes':x['bytes'],'path':dst.relative_to(R).as_posix(),'sha256':digest(dst),'bytes':dst.stat().st_size,'dimensions':list(rgb.size),'quality':quality,'psnr_db':round(score,2),'source':m['fuente'],'author':author,'license':m['licencia'],'license_url':m['licencia_url'],'modificacion':'Conversión PNG P5 a WebP; mismas dimensiones y encuadre','caption':caption})
    draw.text((10,i*235+4),f"{x['id']} {x['n']} | PNG / WebP | PSNR {score:.1f} dB",fill='black')
    for j,image in enumerate((rgb,der)):
        tile=ImageOps.contain(image,(465,208));sheet.paste(tile,(j*480+(480-tile.width)//2,i*235+24))
for p,raw in original_html.items():
    new=p.read_text();assert stripfig(new)==stripfig(raw),p
    assert len(soup(new).select('figure'))==len(soup(raw).select('figure')),p
for m in manifest:
    assert digest(R/m['original'])==m['original_sha256']
    assert digest(R/m['path'])==m['sha256']
    p=A/m['ficha']/'index.html';s=soup(p.read_text());rel=os.path.relpath(R/m['path'],p.parent)
    im=s.select_one('img[src="'+rel+'"]');assert im and im.find_parent('a')['href']==rel
assert len(original_html)==10
before=sum(m['original_bytes'] for m in manifest);after=sum(m['bytes'] for m in manifest)
report={'lote':'RSV-04c.1','fichas':len(original_html),'imagenes':len(manifest),'bytes_antes':before,'bytes_despues':after,'ahorro_pct':round(100*(1-after/before),2),'psnr_min':min(m['psnr_db'] for m in manifest),'imagenes_detalle':manifest,'reserva':'PSNR y dimensiones verificadas; hoja comparativa generada, inspección visual humana pendiente.'}
(E/'rsv04c1-manifiesto.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
sheet.save(OUT/'comparativa.jpg',quality=90);(OUT/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV04C1',json.dumps({k:v for k,v in report.items() if k!='imagenes_detalle'},ensure_ascii=False),flush=True)
for m in manifest:print('RSV04C1 IMAGEN',json.dumps(m,ensure_ascii=False),flush=True)
