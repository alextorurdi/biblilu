#!/usr/bin/env python3
"""RO-04b.5: download approved Commons originals, convert to WebP without crop."""
import json, hashlib, io, re, urllib.request
from pathlib import Path
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
OUT=DOCS/'assets/ro04-objetos'
OUT.mkdir(parents=True,exist_ok=True)
names=['altar','arco-iris','espada-encendida','puerta','tienda','torre-de-babel']
report=[]
for name in names:
    p=DOCS/'apendices/objetos'/name/'index.html'
    h=p.read_text()
    m=re.search(r'<img\b[^>]*\bsrc="(https://commons\.wikimedia\.org/wiki/Special:FilePath/[^"]+)"',h)
    if not m: raise ValueError(f'{name}: missing original source')
    url=m.group(1)
    req=urllib.request.Request(url,headers={'User-Agent':'BIBLILU editorial image preparation (https://github.com/alextorurdi/biblilu)'})
    with urllib.request.urlopen(req,timeout=60) as r: raw=r.read()
    im=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
    original=im.size
    im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
    dest=OUT/(name+'.webp')
    im.save(dest,'WEBP',quality=88,method=6)
    with Image.open(dest) as check: check.load(); assert check.size==im.size
    assert max(im.size)<=1600 and all(a<=b for a,b in zip(im.size,original))
    report.append({'ficha':name,'source':url,'original_dimensions':original,'original_bytes':len(raw),'original_sha256':hashlib.sha256(raw).hexdigest(),'dimensions':im.size,'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'path':str(dest.relative_to(ROOT))})
    h=h.replace('src="'+url+'"','src="../../../assets/ro04-objetos/'+name+'.webp"',1)
    h=h.replace('</figcaption>',' · Copia local optimizada: conversión a WebP y reducción de tamaño cuando procede; sin recorte.</figcaption>',1)
    p.write_text(h)
(ROOT/'editorial/ro-objetos/ro04b5-manifiesto.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False))
