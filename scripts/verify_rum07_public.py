#!/usr/bin/env python3
"""RUM-07d: verify public bytes only after explicit authorization."""
import concurrent.futures,hashlib,json,time,subprocess
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request,urlopen
R=Path(__file__).resolve().parents[1]; E=R/'editorial/rum-medidas'
m=json.loads((E/'rum06-reconstruction.json').read_text())
auth=json.loads((E/'rum07-autorizacion.json').read_text())
assert m['release_ready'] is True and auth['publicacion_autorizada'] is True
assert auth['inventory_sha256']==m['inventory_sha256']
assert auth['snapshot']==m['snapshot']
assert m['publication_authorization']==auth['authorization_text']
subprocess.run(['python3','scripts/build.py','--check'],cwd=R,check=True)
paths={p.relative_to(R/'docs').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'docs').rglob('*') if p.is_file()}
assert len(paths)==1004
assert hashlib.sha256((json.dumps(paths,sort_keys=True,indent=2)+'\n').encode()).hexdigest()==m['inventory_sha256']
paths.pop('.nojekyll',None)
base='https://alextorurdi.github.io/biblilu/'
def probe(p):
    try:
        req=Request(base+quote(p,safe='/')+'?rum='+paths[p][:16],headers={'User-Agent':'BIBLILU-RUM-verification','Cache-Control':'no-cache','Accept-Encoding':'identity'})
        with urlopen(req,timeout=25) as f:
            digest=hashlib.sha256(f.read()).hexdigest()
            return {'path':p,'status':f.status,'sha256':digest,'expected':paths[p],'ok':f.status==200 and digest==paths[p]}
    except Exception as e:return {'path':p,'ok':False,'error':str(e)}
def batch(items):
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:return list(pool.map(probe,items))
sentinels=['index.html','apendices/medidas/index.html','apendices/medidas/beka/index.html','genesis/24/index.html','genesis/27-41/index.html','assets/entries.json','bibliografia/index.html']
for i in range(24):
    rows=batch(sentinels)
    if all(r['ok'] for r in rows):break
    print('RUM propagation',i+1,sum(r['ok'] for r in rows),len(rows),flush=True)
    time.sleep(15)
else:raise RuntimeError('RUM public sentinels do not match')
rows=batch(sorted(paths))
bad=[r['path'] for r in rows if not r['ok']]
if bad:
    time.sleep(10)
    retry={r['path']:r for r in batch(bad)}
    rows=[retry.get(r['path'],r) for r in rows]
bad=[r['path'] for r in rows if not r['ok']]
out=R/'build/rum07-public';out.mkdir(parents=True,exist_ok=True)
report={'fase':'RUM-07d','inventory_sha256':m['inventory_sha256'],'total':len(rows),'matches':len(rows)-len(bad),'errors':bad,'results':rows}
(out/'http.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RUM PUBLIC HTTP',len(rows)-len(bad),'/',len(rows),flush=True)
assert not bad,bad[:10]
