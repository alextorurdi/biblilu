#!/usr/bin/env python3
"""Produce a web derivative without modifying either supplied original."""
from pathlib import Path
from PIL import Image, ImageOps
import hashlib, json
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'docs/assets/rm04-materiales'
src=folder/'ladano-complementaria-cistus-creticus.jpg'
dst=folder/'ladano-complementaria-cistus-creticus-web.jpg'
with Image.open(src) as im:
    assert im.format=='MPO', im.format
    original_size=im.size
    frames=getattr(im,'n_frames',1)
    im.seek(0)
    web=ImageOps.exif_transpose(im).convert('RGB')
    web.thumbnail((1200,1200),Image.Resampling.LANCZOS)
    web.save(dst,'JPEG',quality=88,optimize=True,progressive=True)
with Image.open(dst) as im:
    assert im.format=='JPEG' and max(im.size)<=1200
    size=im.size
    im.verify()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
print(json.dumps({'source':str(src.relative_to(ROOT)),'source_format':'MPO','source_frames':frames,'source_size':original_size,'source_sha256':digest(src),'derivative':str(dst.relative_to(ROOT)),'derivative_size':size,'derivative_sha256':digest(dst),'derivative_bytes':dst.stat().st_size,'transformation':'Primary frame, EXIF orientation, proportional reduction to 1200 px, JPEG quality 88; no crop or upscale'},indent=2))
