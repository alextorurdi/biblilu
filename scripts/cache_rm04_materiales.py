#!/usr/bin/env python3
"""RM-04: cache only the twelve approved Commons resources; preserve source and licence."""
import hashlib, json, re, time
from pathlib import Path
from urllib.parse import quote, unquote, urlencode
from urllib.request import Request, urlopen
from io import BytesIO
from PIL import Image, ImageOps
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
OUT=DOCS/'assets/rm04-materiales'
MANIFEST=ROOT/'editorial/rm-materiales/rm04-imagenes-locales.json'
SLUGS='arena asfalto bedelio brea bronce gofer hierro ladrillo onice oro piedra plata'.split()
UA='BIBLILU editorial review/1.0 (https://github.com/alextorurdi/biblilu)'
def fetch(url,limit=50000000):
    with urlopen(Request(url,headers={'User-Agent':UA,'Accept':'*/*'}),timeout=30) as r:
        data=r.read(limit+1)
        if len(data)>limit: raise ValueError('Archivo demasiado grande')
        return data
def get_original(name):
    h=hashlib.md5(name.encode('utf-8')).hexdigest()
    direct=f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{quote(name)}'
    try:
        return direct,fetch(direct)
    except Exception as e:
        print('DIRECT',name,str(e),flush=True)
    api='https://commons.wikimedia.org/w/api.php?'+urlencode({'action':'query','format':'json','formatversion':2,'titles':'File:'+name,'prop':'imageinfo','iiprop':'url|size|mime','redirects':1})
    obj=json.loads(fetch(api,2000000))
    p=obj['query']['pages'][0]
    info=p['imageinfo'][0]
    url=info['url']
    assert url.startswith('https://upload.wikimedia.org/wikipedia/commons/'),url
    return url,fetch(url)
def main():
    if MANIFEST.exists(): raise ValueError('Existing manifest: do not overwrite approved assets')
    prepared=[]
    for slug in SLUGS:
        path=DOCS/'apendices/materiales'/slug/'index.html'
        html=path.read_text(encoding='utf-8')
        match=re.search(r'<figure\b[^>]*data-rm04="[^"]+"[\s\S]*?</figure>',html)
        assert match,slug
        fig=BeautifulSoup(match.group(),'html.parser').figure
        src=fig.img['src']; source=fig.select_one('a.material-photo-view')['href']
        assert src.startswith('https://commons.wikimedia.org/wiki/Special:FilePath/')
        name=unquote(source.split('/wiki/File:')[1]).replace(' ','_')
        assert unquote(src.split('Special:FilePath/')[1]).replace(' ','_')==name
        error=None
        for attempt in range(2):
            try:
                url,data=get_original(name);error=None;break
            except Exception as e:
                error=e;print('DOWNLOAD ERROR',slug,str(e),flush=True);time.sleep(2)
        if error: raise error
        with Image.open(BytesIO(data)) as check:
            check.verify()
        im=Image.open(BytesIO(data))
        original_size=list(im.size)
        if slug=='onice':
            assert original_size==[400,193],original_size
        im=ImageOps.exif_transpose(im)
        im.thumbnail((1200,1200))
        if im.mode not in ('RGB','RGBA'): im=im.convert('RGBA' if 'transparency' in im.info else 'RGB')
        buf=BytesIO();im.save(buf,format='PNG');payload=buf.getvalue()
        local=f'../../../assets/rm04-materiales/{slug}.png'
        replacement=match.group().replace('src="'+src+'"','src="'+local+'"').replace('</figcaption>',' · Copia local: conversión PNG, orientación EXIF y redimensionado proporcional sin recorte ni ampliación.</figcaption>')
        assert replacement!=match.group()
        prepared.append((path,html.replace(match.group(),replacement),slug,payload,{'slug':slug,'source':source,'download_url':url,'previous_src':src,'file':f'docs/assets/rm04-materiales/{slug}.png','original_sha256':hashlib.sha256(data).hexdigest(),'sha256':hashlib.sha256(payload).hexdigest(),'original_size':original_size,'local_size':list(im.size),'transformation':'EXIF transpose, thumbnail max 1200 × 1200, PNG, no crop or upscale','license':fig.figcaption.select('a[href]')[-1].get_text(),'license_url':fig.figcaption.select('a[href]')[-1]['href']}))
        print('RM-04 DOWNLOADED',slug,original_size,list(im.size),flush=True)
        time.sleep(.5)
    OUT.mkdir(parents=True,exist_ok=True)
    for path,html,slug,payload,_ in prepared:
        (OUT/f'{slug}.png').write_bytes(payload)
        path.write_text(html,encoding='utf-8')
    MANIFEST.write_text(json.dumps({'version':1,'records':[x[-1] for x in prepared]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('RM-04 CACHE READY',len(prepared),flush=True)
if __name__=='__main__': main()
