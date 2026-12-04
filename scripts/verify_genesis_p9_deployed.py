#!/usr/bin/env python3
"""Verificar el despliegue real de Génesis, sin modificar la web."""
import argparse, concurrent.futures, hashlib, json, os, time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base');p.add_argument('report',type=Path);a=p.parse_args()
    base=a.base.rstrip('/')+'/'
    manifest=json.loads((ROOT/'editorial/p9-genesis-25-50/release-manifest.json').read_text(encoding='utf-8'))['sha256_sitio']
    def fetch(path):
        url=base+quote(path,safe='/')+'?p9='+manifest[path][:16]
        try:
            with urlopen(Request(url,headers={'User-Agent':'BIBLILU-P9-verification','Cache-Control':'no-cache','Accept-Encoding':'identity'}),timeout=30) as r:
                body=r.read()
                digest=hashlib.sha256(body).hexdigest()
                return {'ruta':path,'status':r.status,'sha256':digest,'coincide':r.status==200 and digest==manifest[path]}
        except Exception as e:return {'ruta':path,'coincide':False,'error':str(e)}
    sentinels=['index.html','genesis/index.html','genesis/24/index.html','genesis/25/index.html','genesis/50/index.html','bibliografia/index.html','assets/entries.json','sobre/index.html']
    for attempt in range(24):
        checks=[fetch(k) for k in sentinels]
        if all(r['coincide'] for r in checks):break
        print('P9 despliegue todavía no coincide, intento',attempt+1,[(r['ruta'],r['coincide']) for r in checks],flush=True)
        time.sleep(15)
    else:raise RuntimeError('No se confirmó la versión pública esperada')
    # Todos los HTML y archivos JSON, JS, CSS y SVG; comprobar también recursos
    # gráficos referenciados por una muestra representativa de escenas y apéndices.
    paths=sorted(k for k in manifest if k.endswith(('.html','.json','.js','.css','.svg','.geojson')))
    images=sorted(k for k in manifest if k.endswith(('.webp','.png','.jpg','.jpeg')))
    sample=images[::max(1,len(images)//32)]
    paths=sorted(set(paths+sample))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(fetch,paths))
    failed=[x for x in results if not x['coincide']]
    # Reintento limitado ante propagación CDN o errores transitorios.
    if failed:
        time.sleep(10)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:retry={r['ruta']:r for r in pool.map(fetch,[x['ruta'] for x in failed])}
        results=[retry.get(r['ruta'],r) for r in results]
    failed=[r for r in results if not r['coincide']]
    report={'url':base,'commit':os.getenv('GITHUB_SHA'),'paginas_html':sum(k.endswith('.html') for k in paths),'archivos_comprobados':len(paths),'imagenes_muestreadas':len(sample),'coincidencias':len(paths)-len(failed),'errores':failed,'resultados':results}
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('P9 HTTP PUBLICO',json.dumps({k:v for k,v in report.items() if k!='resultados'},ensure_ascii=False),flush=True)
    assert not failed,failed[:10]
if __name__=='__main__':main()
