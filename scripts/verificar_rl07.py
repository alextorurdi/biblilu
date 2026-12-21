"""Control de solo lectura de la publicación de Lugares."""
import hashlib, json, time, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, Request
from urllib.parse import quote

root=Path('docs')
folder=Path('editorial/rl-lugares/rl07')
auth=json.loads((folder/'autorizacion.json').read_text())
package=json.loads((folder/'paquete.json').read_text())
assert auth['base']==package['base']
assert subprocess.check_output(['git','hash-object',str(folder/'paquete.json')],text=True).strip()==auth['inventario']
expected={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).digest() for p in root.rglob('*') if p.is_file() and p.name!='.nojekyll'}
assert len(expected)==1042,len(expected)
changed=[p[5:] for p in package['objetos'] if p.startswith('docs/')]
assert len(changed)==182
def check(p):
    try:
        req=Request('https://alextorurdi.github.io/biblilu/'+quote(p,safe='/')+'?rl='+expected[p].hex()[:16],headers={'Accept-Encoding':'identity','Cache-Control':'no-cache','User-Agent':'BIBLILU-release-check'})
        with urlopen(req,timeout=25) as f:
            return f.status==200 and hashlib.sha256(f.read()).digest()==expected[p]
    except OSError:
        return False

def verify(paths, attempts, delay):
    pending=list(paths)
    for i in range(attempts):
        if i:time.sleep(delay)
        with ThreadPoolExecutor(max_workers=8) as pool:
            pending=[p for p,ok in zip(pending,pool.map(check,pending)) if not ok]
        print('RL public',len(paths),'pendientes',len(pending),pending[:4],flush=True)
        if not pending:return
    raise RuntimeError(pending[:20])

verify(['apendices/lugares/index.html','apendices/mapas/index.html','genesis/10/index.html','assets/entries.json','apendices/lugares/tigris/index.html','assets/atlas-genesis/canaan-v3.webp'],24,15)
verify(sorted(expected),4,10)
print('RL-07d SHA256 OK',len(expected),'sitio completo, incluidos',len(changed),'archivos de la entrega')
