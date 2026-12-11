#!/usr/bin/env python3
"""Compare narrow-screen overflow against the immutable public site, without modifying it."""
import functools,json,subprocess,tempfile,threading,tarfile
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
M=json.loads((R/'editorial/hom-menciones/hom06c-candidato.json').read_text())
OUT=R/'build/hom06d/visual';OUT.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def serve(root):
    s=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=s.serve_forever,daemon=True).start()
    return s
def measure(page):
    return page.evaluate("""() => ({width:innerWidth,scroll:document.documentElement.scrollWidth,
      offenders:[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',text:e.innerText?.slice(0,80),left:Math.round(e.getBoundingClientRect().left),right:Math.round(e.getBoundingClientRect().right),width:Math.round(e.getBoundingClientRect().width)})).filter(e=>e.right>innerWidth+2&&e.width>0).slice(0,30)})""")
report={}
with tempfile.TemporaryDirectory(prefix='hom-visual-baseline-') as td:
    old=Path(td)/'old'
    old.mkdir()
    p=subprocess.Popen(['git','archive',M['base_publica'],'docs'],cwd=R,stdout=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdout,mode='r|') as t:t.extractall(old,filter='data')
    assert p.wait()==0
    servers=[serve(old/'docs'),serve(R/'docs')]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            for label,s in zip(('base','candidate'),servers):
                page=browser.new_page(viewport={'width':320,'height':700})
                base=f'http://127.0.0.1:{s.server_port}/'
                page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
                page.goto(base+'genesis/index.html',wait_until='domcontentloaded')
                report[label]=measure(page)
                page.screenshot(path=str(OUT/f'320-genesis-{label}.png'))
                if label=='candidate':
                    page.add_style_tag(content='@media(max-width:360px){.book-hero{grid-template-columns:1fr}.chapter-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}')
                    report['experimental_css']=measure(page)
                    page.screenshot(path=str(OUT/'320-genesis-experimental.png'))
                page.close()
            browser.close()
    finally:
        for s in servers:s.shutdown()
report['same_overflow']=report['base']['scroll']==report['candidate']['scroll']
(OUT/'overflow-diagnosis.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
assert report['same_overflow'],'Candidate has a different overflow from public baseline'
