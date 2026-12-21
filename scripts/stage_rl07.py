"""Reconstrucción aislada de Lugares. No escribe en docs, data ni en las ramas."""
import hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT=Path(__file__).resolve().parents[1]
def require(ok, message):
    if not ok: raise RuntimeError(str(message))
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)
def blob(p):
    data=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
class Page(HTMLParser):
    def __init__(self,p):
        super().__init__()
        self.ids=set();self.links=[];self.meta=set();self.title=False
        self.feed(p.read_text(encoding='utf8'))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            require(a['id'] not in self.ids,('id duplicado',a['id']))
            self.ids.add(a['id'])
        if tag=='meta' and a.get('content'):self.meta.add(a.get('name'))
        if tag=='title':self.title=True
        for key in ('href','src'):
            if a.get(key):self.links.append(a[key])
def verify(w,paths):
    pages={};errors=[];count=0
    def page(p):
        if p not in pages:pages[p]=Page(p)
        return pages[p]
    for path in paths:
        if not path.endswith('.html'):continue
        p=w/path; a=page(p)
        require(a.title, path)
        if '/lugares/' in path and '/tigris/' not in path:
            require({'viewport','description'}<=a.meta,path)
        for link in a.links:
            u=urlsplit(link)
            if u.scheme or u.netloc:continue
            q=(p.parent/unquote(u.path)).resolve() if u.path else p
            if q.is_dir():q=q/'index.html'
            count+=1
            if not q.is_relative_to(w/'docs') or not q.is_file():
                errors.append([path,link]);continue
            if u.fragment and '=' not in u.fragment and q.suffix=='.html' and unquote(u.fragment) not in page(q).ids:
                errors.append([path,link])
    print('Enlaces locales',count,'incidencias',len(errors),flush=True)
    require(not errors,errors[:15])
def con_cabecera(objetos):
    # Corrección posterior a la publicación. Conservar intacto el inventario RL-07.
    atlas='docs/apendices/mapas/index.html'
    cambio=json.loads((ROOT/'editorial/rl-lugares/rl07/cabecera.json').read_text(encoding='utf8'))
    require(cambio['archivo']==atlas and cambio['anterior']==objetos[atlas],'Origen del atlas')
    require(git('rev-parse',cambio['base']+':'+atlas).decode().strip()==objetos[atlas],'Base del atlas')
    return {**objetos,atlas:cambio['nuevo']}

def main():
    m=json.loads((ROOT/'editorial/rl-lugares/rl07/paquete.json').read_text(encoding='utf8'))
    base=m['base']; expected=con_cabecera(m['objetos'])
    require(len(expected)==184 and len(m['recursos'])==39,'Inventario')
    with tempfile.TemporaryDirectory(prefix='rl07-') as tmp:
        w=Path(tmp).resolve()
        index=dict(os.environ,GIT_INDEX_FILE=str(w/'index'))
        subprocess.run(['git','read-tree',base],cwd=ROOT,env=index,check=True)
        entries=git('ls-tree','-r','--name-only','-z',base,'docs','data')
        subprocess.run(['git','-c','core.autocrlf=false','checkout-index','--prefix='+w.as_posix()+'/','--stdin','-z'],cwd=ROOT,env=index,input=entries,check=True)
        shutil.copytree(ROOT/'editorial/rl-lugares',w/'editorial/rl-lugares')
        for k,src in m['recursos'].items():
            require(k.startswith('docs/assets/atlas-genesis/') and (w/k).resolve().is_relative_to(w/'docs') and not (w/k).exists(),k)
            require((w/src).resolve().is_relative_to(w/'editorial/rl-lugares/cartografia'),src)
            (w/k).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(w/src,w/k)
        for name in ('escenas','generar','registro'):
            subprocess.run(['node','editorial/rl-lugares/rl06/'+name+'.mjs','--escribir'],cwd=w,check=True)
        bad=[k for k,h in expected.items() if not (w/k).is_file() or blob(w/k)!=h or blob(ROOT/k)!=h]
        if bad:
            for k in bad[:5]:
                if (w/k).suffix in ('.html','.json','.js','.css') and (w/k).exists():
                    a=(ROOT/k).read_text(encoding='utf8'); b=(w/k).read_text(encoding='utf8')
                    pos=next((i for i,(l,r) in enumerate(zip(a,b)) if l!=r),min(len(a),len(b)))
                    print(k,'primera diferencia',pos,repr(a[pos:pos+90]),repr(b[pos:pos+90]),flush=True)
        require(not bad,('Diferencias',len(bad),bad[:10]))
        original={s.decode() for s in entries.split(b'\0') if s}
        require({p.relative_to(w).as_posix() for d in ['docs','data'] for p in (w/d).rglob('*') if p.is_file()}==original|set(expected),'Rutas')
        baseline={row.split('\t',1)[1]:row.split()[2] for row in git('ls-tree','-r','-z',base,'docs','data').decode().rstrip('\0').split('\0')}
        require(all(blob(w/k)==sha for k,sha in baseline.items() if k not in expected),'Cambio fuera de alcance')
        verify(w,expected)
        print('RL-07 OK',len(expected),'archivos reproducidos. Sin publicación.')
if __name__=='__main__':main()
