"""Verificación documental y descarga de miniaturas para la galería P5.
No declara aprobaciones visuales ni escribe en docs/, data/ o assets/.
"""
import argparse, hashlib, html, json, re, time
from pathlib import Path
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps
from io import BytesIO
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'editorial/p5-genesis-25-50'
UA='BIBLILU editorial review/1.0 (https://github.com/alextorurdi/biblilu)'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def fetch(url,limit=25000000):
    with urlopen(Request(url,headers={'User-Agent':UA}),timeout=25) as r:
        b=r.read(limit+1)
        if len(b)>limit: raise ValueError('Archivo excede límite')
        return b
def get(url): return json.loads(fetch(url))
def commons(q):
    return get('https://commons.wikimedia.org/w/api.php?'+urlencode({'action':'query','format':'json','formatversion':2,'prop':'imageinfo','iiprop':'url|extmetadata|size|mime','iiurlwidth':800,**q}))
def clean(s):return html.unescape(re.sub(r'<[^>]*>',' ',s or '')).strip()
def lic_ok(s):return s in ('CC0','Public domain') or bool(re.fullmatch(r'CC BY(?:-SA)? [1234]\.\d',s))
def meta(page):
    if page.get('missing') or not page.get('imageinfo'):raise ValueError('Archivo no encontrado')
    i=page['imageinfo'][0];m=i.get('extmetadata',{})
    v=lambda k:clean(m.get(k,{}).get('value',''))
    license=v('LicenseShortName')
    if not lic_ok(license):raise ValueError('Licencia no admitida: '+license)
    if license.startswith('CC BY') and (not v('Artist') or not v('LicenseUrl')):raise ValueError('Atribución incompleta')
    if i.get('mime') not in ('image/jpeg','image/png','image/webp'):raise ValueError('Formato no admitido')
    if min(i.get('width',0),i.get('height',0))<350:raise ValueError('Resolución insuficiente')
    restrictions=v('Restrictions')
    if restrictions:raise ValueError('Restricciones adicionales: '+restrictions)
    return dict(titulo=page['title'],fuente=i['descriptionurl'],autor=v('Artist') or v('Credit') or 'No consignado por la fuente',licencia=license,licencia_url=v('LicenseUrl'),descripcion=v('ImageDescription')[:1600],credito=v('Credit')[:500],fecha_fuente=v('DateTimeOriginal'),url_archivo=i['url'],url_revision=i.get('thumburl') or i['url'],dimensiones_original=[i['width'],i['height']],copyrighted=v('Copyrighted'),attribution_required=v('AttributionRequired'))
def verify(r):
    if r['proveedor']=='articulo':
        # Figura 39, Avner (2023), licencia CC BY 4.0 declarada en el artículo; sin crédito de terceros en el pie.
        return dict(titulo='Dos tipos de majanos del Néguev (figura 39)',fuente='https://doi.org/10.3390/rel14121472',autor='Uzi Avner',licencia='CC BY 4.0',licencia_url='https://creativecommons.org/licenses/by/4.0/',descripcion='Maaleh Deqalim y Maaleh Shaharut: dos montones de piedras de referencia; no el de Galaad.',fecha_fuente='2023',url_archivo='https://mdpi-res.com/religions/religions-14-01472/article_deploy/html/images/religions-14-01472-g039-550.jpg',url_revision='https://mdpi-res.com/religions/religions-14-01472/article_deploy/html/images/religions-14-01472-g039-550.jpg')
    if r['proveedor']=='met':
        oid=r['object_id'];x=get('https://collectionapi.metmuseum.org/public/collection/v1/objects/'+str(oid))
        if not x.get('isPublicDomain') or not x.get('primaryImageSmall'):raise ValueError('No consta Open Access de esta imagen')
        return dict(titulo=x['title'],fuente=x['objectURL'],autor='The Metropolitan Museum of Art, Open Access',licencia='CC0',licencia_url='https://www.metmuseum.org/policies/image-resources',descripcion=' · '.join(str(x.get(k) or '') for k in ('objectName','culture','medium','department')),fecha_fuente=x.get('objectDate'),inventario=x.get('accessionNumber'),url_archivo=x.get('primaryImage'),url_revision=x['primaryImageSmall'])
    pages=commons({'titles':r['archivo'],'redirects':1})['query']['pages']
    if len(pages)!=1:raise ValueError('Respuesta ambigua')
    return meta(pages[0])
def candidates(id,term):
    try:
        pages=commons({'generator':'search','gsrsearch':term+' filetype:bitmap','gsrnamespace':6,'gsrlimit':12}).get('query',{}).get('pages',[])
        options=[]
        for p in pages:
            try: options.append(meta(p))
            except Exception: pass
        print('BUSQUEDA',id,len(options),flush=True)
        return options[:5]
    except Exception as e:
        print('ERROR_BUSQUEDA',id,str(e),flush=True);return []
def main():
    a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args()
    out=args.output.resolve()
    if out.exists() or out==ROOT or ROOT in out.parents:a.error('Salida externa inexistente requerida')
    out.mkdir();(out/'imagenes').mkdir()
    proposal=read(P/'propuesta-imagenes.json')
    # Propuestas adicionales: no se dan por existentes antes de consulta.
    extra=[
        dict(id='materiales/piel-animal',proveedor='commons',archivo='File:Cow hide stretched and pegged to the ground for drying in Mpambire drum-making workshop.jpg',nota='Piel bovina sin curtir, secado tradicional en Uganda (2026); analogía técnica moderna.'),
        dict(id='materiales/sangre',proveedor='commons',archivo='File:Blood.jpg',nota='Gotas de sangre humana; fotografía del material, sin contexto narrativo.'),
        dict(id='objetos/majano',proveedor='articulo',nota='Avner, U. (2023). Prehistoric cult sites along the desert roads. Religions, 14(12), 1472, fig. 39. No identificar con el de Galaad.'),
        dict(id='materiales/polvo',proveedor='commons',archivo='File:Dry sowing near Junee to east.jpg',nota='Polvo de tierra en suspensión durante labores agrícolas modernas; no reconstrucción antigua.'),
    ]
    rows=[]
    for i,r in enumerate(proposal['registros']+extra,1):
        try:
            m=verify(r); rec={**r,**m,'estado':'metadatos_admitidos_pendiente_visual','numero':i}
        except Exception as e: rec={**r,'numero':i,'estado':'incidencia_documental','error':str(e)}
        rows.append(rec)
        print('FICHA',i,r['id'],rec['estado'],rec.get('licencia',''),rec.get('error',''),flush=True)
        time.sleep(.15)
    # Búsquedas complementarias solo para incidencias y tres carencias.
    terms={
        'animales/caballo':'intitle:Arabian intitle:horse',
        'materiales/leche':'intitle:milk glass',
        'materiales/madera':'intitle:wood intitle:grain',
        'materiales/mirra':'intitle:myrrh intitle:resin',
        'materiales/polvo':'intitle:soil intitle:dry',
        'materiales/sal':'intitle:salt "Dead Sea"',
        'materiales/piel-animal':'intitle:rawhide OR intitle:"animal hide"',
        'materiales/sangre':'intitle:"blood sample" OR intitle:"blood smear"',
        'objetos/aretes':'intitle:earrings "Middle Kingdom"',
        'objetos/cilicio':'intitle:"goat hair" textile',
        'objetos/cisterna':'intitle:cistern Negev',
        'objetos/pozo':'intitle:well Beersheba',
        'objetos/tunica':'intitle:tunic "Egyptian Museum"',
        'objetos/velo':'intitle:veiled woman Palestine',
        'objetos/majano':'intitle:cairn Negev OR intitle:cairn Sinai',
        'instrumentos/tof':'intitle:"frame drum" Egypt',
    }
    for id,term in terms.items():
        for x in candidates(id,term):
            if any(r.get('fuente')==x['fuente'] and r['id']==id for r in rows):continue
            rows.append(dict(id=id,proveedor='commons',nota='Alternativa de búsqueda; pertinencia por revisar.',numero=len(rows)+1,estado='alternativa_pendiente_visual',**x))
        time.sleep(.2)
    def download(r):
        if 'url_revision' not in r:return r
        try:
            data=fetch(r['url_revision'])
            img=Image.open(BytesIO(data))
            img.verify()
            img=ImageOps.exif_transpose(Image.open(BytesIO(data)))
            img.thumbnail((800,800))
            # PNG evita recortes y compresión adicional; miniatura de revisión, no original.
            file='imagenes/%03d.png'%r['numero']
            if img.mode not in ('RGB','RGBA'):img=img.convert('RGBA' if 'transparency' in img.info else 'RGB')
            img.save(out/file)
            r.update(archivo_revision=file,dimensiones_revision=list(img.size),sha256_revision=hashlib.sha256((out/file).read_bytes()).hexdigest())
        except Exception as e:r['error_descarga']=str(e);r['estado']='incidencia_descarga'
        return r
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(download,rows))
    expected=read(P/'imagenes.json')['registros'];byid={x['id']:[] for x in expected}
    for r in rows:byid[r['id']].append(r)
    report=[]
    for x in expected:
        rr=byid[x['id']];available=[r for r in rr if r.get('archivo_revision')]
        report.append(dict(id=x['id'],nombre=x['nombre'],candidatos_descargados=len(available),estado='revision_visual_pendiente' if available else ('reserva_P6_propuesta' if x['id']=='objetos/escalera-de-jacob' else 'sin_imagen_verificada')))
        print('COBERTURA',x['id'],len(available),flush=True)
    for r in rows:
        print('REGISTRO',json.dumps({k:r.get(k) for k in ('numero','id','titulo','fuente','autor','licencia','licencia_url','fecha_fuente','inventario','archivo_revision','dimensiones_revision','sha256_revision','estado','error','error_descarga')},ensure_ascii=False),flush=True)
    result=dict(estado='revision_documental_no_aprobacion_visual',registros=rows,cobertura=report)
    (out/'verificacion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    e=lambda t:html.escape(str(t or ''),quote=True)
    blocks=[]
    for x in expected:
        cards=[]
        for r in byid[x['id']]:
            if not r.get('archivo_revision'):continue
            cards.append('<figure><img src="'+e(r['archivo_revision'])+'" alt="'+e(r['titulo'])+'" loading="lazy"><figcaption><b>'+e(r['titulo'])+'</b><p>'+e(r['nota'])+'</p><p>'+e(r.get('fecha_fuente'))+' · '+e(r.get('inventario'))+'</p><p>'+e(r['autor'])+' · <a href="'+e(r.get('licencia_url') or r['fuente'])+'">'+e(r['licencia'])+'</a> · <a href="'+e(r['fuente'])+'">Fuente</a></p><small>'+e(r.get('descripcion'))+'</small></figcaption></figure>')
        blocks.append('<section><h2>'+e(x['nombre'])+' <small>'+e(x['id'])+'</small></h2><div class="grid">'+(''.join(cards) if cards else '<p>Sin imagen recuperada; revisión pendiente.</p>')+'</div></section>')
    (out/'index.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>BIBLILU · Revisión visual P5</title><style>body{font:16px system-ui;background:#f7f5ef;color:#25382f;max-width:1200px;margin:auto;padding:24px}h1,h2{font-family:Georgia,serif}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}figure{margin:0;padding:12px;background:white;border:1px solid #d6d1c3}img{width:100%;height:250px;object-fit:contain}figcaption{overflow-wrap:anywhere}section{margin:36px 0}small{font-size:12px}a{color:#285d4a}</style><h1>Galería de revisión P5</h1><p>Miniaturas locales y metadatos de fuente. Candidatos no aprobados; ninguna imagen acredita que un objeto sea el mencionado en Génesis. Miniaturas reducidas sin recorte; respetar licencia y atribución al reutilizar.</p>'+''.join(blocks)+'</html>',encoding='utf-8')
    print('RESUMEN',len(rows),'candidatos',sum(bool(r.get('archivo_revision')) for r in rows),'descargados',sum(x['candidatos_descargados']>0 for x in report),'fichas cubiertas de',len(report),flush=True)
if __name__=='__main__':main()
