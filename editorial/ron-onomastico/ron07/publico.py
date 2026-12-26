import json, hashlib, time
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
base=Path('entrega')
rows=json.loads(Path(__file__).with_name('manifiesto.json').read_text())['filas']
assert len(rows)==340
for name,size,digest in rows:
    raw=(base/name).read_bytes()
    assert len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,name
expected={p.relative_to(base/'docs').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (base/'docs').rglob('*') if p.is_file() and p.name!='.nojekyll'}
assert len(expected)==1042
print('Manifiesto OK 340 archivos. Verificando 1042 URL de Pages.',flush=True)
def check(p):
    try:
        req=Request('https://alextorurdi.github.io/biblilu/'+quote(p,safe='/')+'?ron='+expected[p][:16],headers={'Accept-Encoding':'identity','Cache-Control':'no-cache','User-Agent':'BIBLILU-release-check'})
        with urlopen(req,timeout=25) as f:
            return f.status==200 and hashlib.sha256(f.read()).hexdigest()==expected[p]
    except OSError:
        return False
def verify(paths, attempts, delay):
    pending=list(paths)
    for i in range(attempts):
        if i:time.sleep(delay)
        with ThreadPoolExecutor(max_workers=8) as pool:
            pending=[p for p,ok in zip(pending,pool.map(check,pending)) if not ok]
        print('RON',len(paths),'pendientes',len(pending),pending[:5],flush=True)
        if not pending:return
    raise RuntimeError(pending[:20])
verify(['apendices/onomastico/index.html','assets/entries.json','apendices/onomastico/jabal/index.html'],15,12)
verify(sorted(expected),4,10)
print('RON-07d SHA256 OK 1042')
