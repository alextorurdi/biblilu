"""Recoger originales y metadatos de Commons para su examen, sin editar el sitio.

Uso editorial. Guarda la descarga en build/rl04e, fuera del árbol publicado.
"""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from bs4 import BeautifulSoup
from PIL import Image, ImageOps, JpegImagePlugin

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT/'editorial/rl-lugares/cartografia/rl04e'
OUT = ROOT/'build/rl04e'
LIMIT = 48*1024*1024
BASE = 'https://commons.wikimedia.org/w/api.php?'
UA = 'BIBLILU-Editorial/1.0 (https://github.com/alextorurdi/biblilu) graphic sources review'


class Direct(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(url, limit, attempt=2):
    if urlsplit(url).netloc not in ('commons.wikimedia.org', 'upload.wikimedia.org') or not url.startswith('https://'):
        raise ValueError("origen")
    for n in range(attempt):
        try:
            time.sleep(.6)
            with build_opener(Direct).open(Request(url,headers={'User-Agent':UA}),timeout=30) as resp:
                data = resp.read(limit+1)
                if len(data)>limit:
                    raise ValueError('límite binario')
                return data
        except OSError as error:
            if n==attempt-1 or getattr(error,'code',0) in (400,403,404):
                raise
            time.sleep(6)


def extract(group):
    params=dict(action='query',format='json',formatversion=2,redirects=1,prop='imageinfo',
                iiprop='url|size|sha1|mime|timestamp|extmetadata',
                titles='|'.join('File:'+r['archivo'] for r in group),
                iiextmetadatalanguage='en',maxlag=5)
    result=json.loads(fetch(BASE+urlencode(params),3000000))
    query=result['query']
    pages={q['title']:q for q in query['pages']}
    changes={item['from']:item['to'] for k in ('normalized','redirects') for item in query.get(k,[])}
    for row in group:
        title='File:'+row['archivo']
        for _ in range(5):
            if title not in changes:
                break
            title=changes[title]
        p=pages.get(title,{})
        if not p.get('imageinfo'):
            row['error']='sin fichero'
            continue
        meta=p['imageinfo'][0]
        def field(k):
            html=meta['extmetadata'].get(k,{}).get('value','')
            return ' '.join(BeautifulSoup(html,'html.parser').stripped_strings)
        row.update(pagina_id=p['pageid'],titulo=title,fuente=meta['descriptionurl'],url=meta['url'],
                   pixeles=[meta['width'],meta['height']],bytes=meta['size'],sha1=meta['sha1'],
                   revision=meta['timestamp'],tipo=meta['mime'],autor=field('Artist'),credito=field('Credit'),
                   licencia=field('LicenseShortName'),licencia_url=field('LicenseUrl'),
                   condiciones=field('UsageTerms'),restricciones=field('Restrictions'),
                   atribucion=field('Attribution'),descripcion=field('ImageDescription')[:550])


def download(row):
    if not row.get('licencia') or row.get('tipo') not in ('image/jpeg','image/png') or not row.get('autor'):
        raise ValueError('metadatos insuficientes')
    by_pl = (row['licencia']=='CC BY 3.0 pl' and
             row['licencia_url'].removesuffix('deed.en')=='https://creativecommons.org/licenses/by/3.0/pl/')
    if not by_pl and not re.fullmatch(r'CC BY(-SA)? [1-4]\.[05]|CC0(?: 1.0)?|Public domain',row['licencia'],re.I):
        raise ValueError('licencia pendiente de revisión')
    if row['bytes'] > LIMIT or row['pixeles'][0]*row['pixeles'][1]>70000000:
        raise ValueError('dimensiones')
    data=fetch(row['url'],row['bytes'])
    if len(data)!=row['bytes'] or hashlib.sha1(data).hexdigest()!=row['sha1']:
        raise ValueError('original divergente')
    with Image.open(BytesIO(data)) as original:
        # En JPEG con índice MPF se utiliza la vista principal del original.
        original.seek(0)
        original.load()
        row['formato_pillow']=original.format
        row['vistas']=getattr(original,'n_frames',1)
        if row['tipo']=='image/jpeg':
            if not isinstance(original,JpegImagePlugin.JpegImageFile) or original.format not in ('JPEG','MPO'):
                raise ValueError(f'Codificación JPEG inesperada {original.format}')
        elif original.format!='PNG':
            raise ValueError(f'Codificación PNG inesperada {original.format}')
        corrected=ImageOps.exif_transpose(original)
        row['pixeles_codificados']=list(original.size)
        row['orientacion_exif']=int(original.getexif().get(274,1))
        if list(corrected.size)!=row['pixeles']:
            raise ValueError(f'Tamaño divergente tras orientar {corrected.size}')
        web=corrected.convert('RGB' if not corrected.has_transparency_data else 'RGBA')
        web.thumbnail((1600,1600),Image.Resampling.LANCZOS)
        webpath=OUT/'muestras'/(row['id']+'.webp')
        web.save(webpath,format='WEBP',method=6,quality=88)
        row['copia']={'nombre':webpath.name,'bytes':webpath.stat().st_size,'pixeles':list(web.size),
                      'sha256':hashlib.sha256(webpath.read_bytes()).hexdigest()}
    name=row['id']+('.jpg' if row['tipo']=='image/jpeg' else '.png')
    (OUT/'originales'/name).write_bytes(data)
    row.update(original=name,sha256=hashlib.sha256(data).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',nargs='+',help='Limitar el lote a estos identificadores')
    parser.add_argument('--hidrografia',action='store_true',help='Solo las seis vistas naturales sugeridas')
    args=parser.parse_args()
    only=args.only
    verified={r['id']:r for r in json.loads((FOLDER/'hidrografia.json').read_text(encoding="utf-8"))}
    rows=json.loads((FOLDER/'fuentes.json').read_text(encoding="utf-8"))
    if args.hidrografia:
        rows=[dict(id=k,archivo=r['archivo']) for k,r in verified.items()]
    if not all(re.fullmatch('[a-z0-9-]+',r['id']) for r in rows) or len({r['id'] for r in rows})!=len(rows):
        raise ValueError("IDs inválidos")
    if only:
        rows=[r for r in rows if r['id'] in only]
        if len(only)!=len(rows):
            raise ValueError('IDs desconocidos o repetidos')
    for sub in ['muestras','originales']:
        (OUT/sub).mkdir(parents=True,exist_ok=True)
    for start in range(0,len(rows),5):
        group=rows[start:start+5]
        try:
            extract(group)
        except Exception as error:
            for r in group:
                r['error']=str(error)[:150]
        for r in group:
            if not r.get('error'):
                try:
                    v=verified.get(r['id'])
                    if v:
                        if r['titulo']!='File:'+v['archivo'] or r['licencia']!=v['licencia']:
                            raise ValueError('Revisar el archivo y la licencia con la ficha original')
                        # Los créditos de dos descripciones antiguas figuran en texto libre.
                        r['autor']=r['autor'] or v['credito']
                    download(r)
                except Exception as error:
                    r['error']=str(error)[:150]
            print('RL04E '+json.dumps(r,ensure_ascii=False),flush=True)
    (OUT/'fuentes-cotejadas.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print("Cotejadas",len(rows),"Descargadas",sum('sha256' in r for r in rows))
    if any('error' in r for r in rows):
        raise SystemExit('Quedan recursos por comprobar')


if __name__=='__main__':
    main()
