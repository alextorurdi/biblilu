"""RL-04b.2d.15. Reproduce approved V3 from pinned sources, offline."""
import argparse, hashlib, json, math
from contextlib import ExitStack
from pathlib import Path
import numpy as np
import rasterio
from rasterio.merge import merge
from rasterio.enums import Resampling
from rasterio.features import rasterize
from PIL import Image, ImageDraw
from matplotlib.colors import LightSource
import shapely
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def check(ok,msg):
    if not ok: raise ValueError(msg)

def line_mask(paths,wh,width=1,dash=False):
    im=Image.new('1',wh); d=ImageDraw.Draw(im)
    for i,pts in paths:
        if len(set(pts))<2: continue
        if not dash: d.line(pts,fill=1,width=width); continue
        dist=0
        for a,b in zip(pts,pts[1:]):
            dx=b[0]-a[0]; dy=b[1]-a[1]; l=math.hypot(dx,dy)
            if l==0: continue
            s=0
            while s<l:
                phase=dist%7; step=min(l-s,(4-phase) if phase<4 else (7-phase))
                if step<=1e-8: dist+=1e-7; continue
                if phase<4: d.line([(a[0]+dx*s/l,a[1]+dy*s/l),(a[0]+dx*(s+step)/l,a[1]+dy*(s+step)/l)],fill=1,width=width)
                s+=step; dist+=step
    return np.array(im,bool)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--etopo',type=Path,required=True); ap.add_argument('--geojson',type=Path,required=True); ap.add_argument('--out',type=Path,required=True); ap.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json')); args=ap.parse_args()
    m=json.loads(args.manifest.read_text()); args.out.mkdir(parents=True,exist_ok=True)
    original={}
    for n,s in m['source_git_blobs'].items():
        raw=(args.geojson/(n+'.geojson')).read_bytes(); check(hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==s,n+' blob mismatch'); original[n]=json.loads(raw)['features']
    invalid=[(n,i) for n,fs in original.items() for i,f in enumerate(fs) if not shape(f['geometry']).is_valid]
    check(invalid==[('land',0)],'unexpected topology: '+str(invalid))
    repair=shapely.make_valid(shape(original['land'][0]['geometry']),method='structure',keep_collapsed=False)
    check(repair.is_valid and repair.geom_type=='MultiPolygon','repair failed'); original['land'][0]['geometry']=mapping(repair)
    check(all(shape(f['geometry']).is_valid for fs in original.values() for f in fs),'invalid derivative'); check(unary_union([shape(f['geometry']) for f in original['land']]).is_valid,'invalid land union')
    landfile=args.out/'land-reparado.geojson'; landfile.write_text(json.dumps({'type':'FeatureCollection','features':original['land']},ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8'); check(digest(landfile)==m['land_repaired_sha256'],'repair differs from approved bytes')
    files=[args.etopo/n for n in sorted(m['etopo_sha256'])]
    for f in files: check(digest(f)==m['etopo_sha256'][f.name],f.name+' SHA256 mismatch')
    lakes={int(i):v for i,v in m['lakes'].items()}; rivers={int(i):v for i,v in m['rivers'].items()}; check(len(lakes)==20 and len(rivers)==43,'matrix incomplete')
    results=[]
    for name,r in m['regions'].items():
        b=r['bbox']; w,h=r['size']; wh=(w,h)
        with ExitStack() as stack:
            ds=[stack.enter_context(rasterio.open(f)) for f in files]
            a,t=merge(ds,bounds=b,res=((b[2]-b[0])/w,(b[3]-b[1])/h),resampling=Resampling.average)
        z=a[0]; check(z.shape==(h,w) and np.isfinite(z).all(),'DEM invalid'); width=2 if name=='oriente-proximo' else 1
        def rmask(fs): return rasterize([(f['geometry'],1) for f in fs],out_shape=(h,w),transform=t,fill=0,dtype='uint8').astype(bool) if fs else np.zeros((h,w),bool)
        land=rmask(original['land']); ref=rmask([f for i,f in enumerate(original['lakes']) if lakes[i]=='referencia']); hide=rmask([f for i,f in enumerate(original['lakes']) if lakes[i]=='ocultar']); review=rmask([f for i,f in enumerate(original['lakes']) if lakes[i]=='revisar'])
        def lines(sel): return [(i,[tuple((~t)*(x,y)) for x,y in line]) for i,f in enumerate(original['rivers']) if sel(i) for line in f['geometry']['coordinates']]
        regular=lines(lambda i:rivers[i]=='referencia'); aux=lines(lambda i:rivers[i]=='auxiliar' and i!=13); water=(~land)|ref
        regular=[(i,p) for i,p in regular if not (i==14 and all(y>(b[3]-31.34)*h/(b[3]-b[1]) for x,y in p))]
        river=line_mask(regular,wh,width)&~water; auxline=line_mask(aux,wh,width,dash=True)&~water&hide
        stops=[-500,0,100,300,700,1500,3000,6000]; palette=np.array([[209,209,176],[225,222,193],[224,221,192],[210,207,172],[195,188,153],[178,160,132],[160,145,131],[241,240,232]])/255
        rgb=np.stack([np.interp(z,stops,palette[:,i]) for i in range(3)],axis=-1)
        dx=111320*np.cos(np.deg2rad((b[1]+b[3])/2))*t.a; dy=111320*abs(t.e)
        shade=LightSource(azdeg=315,altdeg=45).hillshade(z,vert_exag=2,dx=dx,dy=dy); rgb=np.clip(rgb*(.82+.32*shade[...,None]),0,1)
        arr=np.round(rgb*255).astype('uint8'); arr[water]=[184,208,218]; arr[river]=[112,160,181]
        diagnostic=np.zeros((h,w,4),np.uint8); diagnostic[(hide|review)&land&~ref]=[211,149,58,100]; diagnostic[auxline]=[66,113,139,255]
        img=Image.fromarray(arr); overlay=Image.fromarray(diagnostic)
        img.save(args.out/(name+'-v3.png'),optimize=True); overlay.save(args.out/(name+'-incertidumbre.png'),optimize=True)
        Image.alpha_composite(img.convert('RGBA'),overlay).convert('RGB').save(args.out/(name+'-diagnostico.png'),optimize=True)
        img.save(args.out/(name+'-v3.webp'),lossless=True,method=6)
        for f,s in r['expected'].items():
            p=args.out/f; actual=digest(p); results.append({'file':f,'bytes':p.stat().st_size,'sha256':actual,'match':actual==s})
    (args.out/'reproducibilidad.json').write_text(json.dumps(results,indent=2)+'\n'); check(all(r['match'] for r in results),'derived bytes differ; see reproducibilidad.json'); print(f'{len(results)}/{len(results)} exact matches; land repair exact')

if __name__=='__main__': main()
