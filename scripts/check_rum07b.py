#!/usr/bin/env python3
"""RUM-07b preflight: validate the certified candidate, not the public deployment."""
import json,hashlib,subprocess,sys,threading,functools,http.server,re
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; E=R/'editorial/rum-medidas'
m=json.loads((E/'rum06-reconstruction.json').read_text())
assert not m['release_ready'] and not (E/'rum07-autorizacion.json').exists()
assert subprocess.check_output(['git','rev-parse','refs/remotes/origin/main'],cwd=R,text=True).strip()==m['base_publica']
subprocess.run([sys.executable,'scripts/build.py'],cwd=R,check=True)
O=R/'build/rum-reconstruction/site'
ip=O.parent/'inventory.json'
assert hashlib.sha256(ip.read_bytes()).hexdigest()==m['inventory_sha256']
C=json.loads((E/'rum05c-matriz.json').read_text())
A={x['id']:x for x in json.loads((E/'rum06-candidato-editorial.json').read_text())['registros']}
paths=['index.html','apendices/index.html','apendices/medidas/index.html','bibliografia/index.html','genesis/24/index.html','genesis/27-41/index.html','apendices/objetos/aretes/index.html']+['apendices/'+k+'/index.html' for k in A]
notes=[x for x in C['entrantes_proyectados'] if x.get('nota')]
assert len(notes)==5
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(O)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
results=[]
try:
 with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (320,390,1440):
      p=browser.new_page(viewport={'width':width,'height':900})
      errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
      p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
      for path in paths:
        response=p.goto(base+path,wait_until='domcontentloaded')
        assert response and response.ok,path
        assert p.locator('nav[aria-label="Principal"] a').count()==4,path
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,path)
      for x in notes:
        p.goto(base+'genesis/'+x['scene']+'/index.html')
        p.locator('a[data-note="'+str(x['nota'])+'"]').first.click()
        nd=p.locator('#note-dialog');nd.wait_for(state='visible')
        link=nd.locator('a[data-entry="'+x['id']+'"]').filter(has_text=re.compile('^'+re.escape(x['label'])+'$'))
        link.click()
        d=p.locator('#entry-dialog');d.wait_for(state='visible')
        assert d.locator('#dialog-title').inner_text()==A[x['id']]['title'],x
        assert d.locator('a.button').evaluate('(a)=>a.href')==base+'apendices/'+x['id']+'/index.html'
        d.locator('.close').click()
        nd.locator('.close').click()
      assert not errors,errors
      results.append({'width':width,'pages':len(paths),'notes':len(notes),'errors':errors})
      p.close()
    browser.close()
finally:server.shutdown()
out=R/'build/rum07b';out.mkdir(parents=True,exist_ok=True)
report={'fase':'RUM-07b','inventory_sha256':m['inventory_sha256'],'pages':len(paths)*3,'note_modal_flows':len(notes)*3,'results':results,'publicacion':False}
(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print('RUM-07b PREFLIGHT OK',report['pages'],report['note_modal_flows'])
