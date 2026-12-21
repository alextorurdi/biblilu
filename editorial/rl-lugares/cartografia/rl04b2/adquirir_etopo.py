#!/usr/bin/env python3
"""RL-04b.2. Download only the six official ETOPO 2022 surface tiles.
Requires rasterio for validation. No downloads until --download is passed.
Usage: python adquirir_etopo.py --dest /path/to/local/cache [--download]
"""
import argparse, hashlib, json, os, shutil, urllib.request
from datetime import datetime, timezone
from pathlib import Path
BASE = "https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif/"
LICENSE = "https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.dem%3Aetopo_2022"
TILES = [(n,e) for n in (30,45) for e in (15,30,45)]
def filename(n,e):
    return f"ETOPO_2022_v1_15s_N{n:02d}E{e:03d}_surface.tif"
def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for buf in iter(lambda: f.read(1024*1024), b""):
            h.update(buf)
    return h.hexdigest()
def validate(path,n,e):
    import rasterio
    with rasterio.open(path) as ds:
        if ds.crs is None or ds.crs.to_epsg() != 4326:
            raise ValueError(f"{path}: CRS inesperado {ds.crs}")
        expected = (e,n-15,e+15,n)
        if max(abs(x-y) for x,y in zip(ds.bounds,expected)) > 1e-5:
            raise ValueError(f"{path}: límites inesperados {ds.bounds}")
        if (ds.width,ds.height)!=(3600,3600) or ds.count!=1:
            raise ValueError(f"{path}: dimensiones/bandas inesperadas")
        if max(abs(x-1/240) for x in ds.res)>1e-8:
            raise ValueError(f"{path}: resolución inesperada {ds.res}")
        return {"bounds":list(ds.bounds),"size":[ds.width,ds.height],
                "crs":str(ds.crs),"resolution":list(ds.res),"nodata":ds.nodata}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--dest",required=True,type=Path)
    p.add_argument("--download",action="store_true")
    args=p.parse_args()
    if not args.download:
        print(json.dumps([{"url":BASE+filename(n,e),"bounds":[e,n-15,e+15,n]}
                          for n,e in TILES],indent=2))
        return
    args.dest.mkdir(parents=True,exist_ok=True)
    records=[]
    for n,e in TILES:
        name=filename(n,e); path=args.dest/name; part=path.with_suffix(".tif.part")
        if not path.exists():
            req=urllib.request.Request(BASE+name,headers={"User-Agent":"BIBLILU-cartography/1"})
            try:
                with urllib.request.urlopen(req,timeout=60) as response, part.open("wb") as target:
                    shutil.copyfileobj(response,target,1024*1024)
                validate(part,n,e)
                os.replace(part,path)
            except Exception:
                part.unlink(missing_ok=True)
                raise
        info=validate(path,n,e)
        records.append({"file":name,"url":BASE+name,"sha256":digest(path),
                        "bytes":path.stat().st_size,**info})
    manifest={"source":"NOAA ETOPO 2022 v1 surface, 15 arc-seconds",
              "doi":"10.25921/fd45-gt74","license":"CC0-1.0","license_url":LICENSE,
              "verification_utc":datetime.now(timezone.utc).isoformat(),"tiles":records}
    target=args.dest/"manifest-etopo.json"; temp=target.with_suffix(".json.part")
    temp.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    os.replace(temp,target)
if __name__=="__main__":
    main()
