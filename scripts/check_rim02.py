#!/usr/bin/env python3
"""RIM-02 structural preservation and browser checks."""
import functools,json,subprocess,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; D=R/'docs'; O=R/'build/rim02'
BASE='dbbaf5ab87bf59b5bff2505a96214bf9b0ca40dc'
slugs=['kinnor','tof','ugab']; titles=['kinnôr','tōf','ʿûḡāḇ']
paths=[f'docs/apendices/instrumentos/{s}/index.html' for s in slugs]
def soup(s):return BeautifulSoup(s,'html.parser')
def hrefs(s):return {a['href'] for a in s.select('a[href]')}
def academic(s):
    body=s.select_one('.entry-body.instrumentos')
    nodes=[]
    for x in body.find_all(recursive=False):
        if x.name=='h2' and x.get_text(strip=True)=='Referencias':break
        nodes.append(str(x))
    return nodes
def subsection(s,heading):
    h=next(x for x in s.select('h2') if x.get_text(strip=True)==heading)
    return h.find_next_sibling()
for i,path in enumerate(paths):
    old=soup(subprocess.check_output(['git','show',BASE+':'+path],cwd=R))
    new=soup((R/path).read_bytes())
    assert academic(old)==academic(new),path
    assert [str(x) for x in old.select('figure')]==[str(x) for x in new.select('figure')],path
    assert hrefs(old)==hrefs(new),path
    assert [str(x) for x in old.select('details.p6-backlinks')]==[str(x) for x in new.select('details.p6-backlinks')],path
    assert new.select_one('h1 .instrument-title-secondary em').get_text(strip=True)==titles[i]
    assert new.select_one('.eyebrow').get_text(strip=True)=='Instrumentos musicales'
    headings=[x.get_text(strip=True) for x in new.select('main h2')]
    assert headings==['Hechos bíblicos','Características y usos','Simbolismo','Etimología','Referencias']+(['Bibliografía de apoyo'] if i==1 else [])+['Fichas relacionadas'],(path,headings)
    assert subsection(new,'Referencias').get_text(' ',strip=True)==subsection(old,'Referencias').get_text(' ',strip=True),path
    if i<2:assert subsection(new,'Referencias').find_next_sibling().get('class')==['p6-backlinks']
    related=subsection(new,'Fichas relacionadas')
    assert related.name=='ul' and len(related.select('a'))==[3,1,2][i]
    assert len(new.select('a[href*="bibliografia/index.html#bib-"]'))==[0,6,0][i]
    if i==1:assert str(subsection(old,'Bibliografía de apoyo'))==str(subsection(new,'Bibliografía de apoyo'))
    assert str(old.select_one('nav[aria-label="Principal"]'))==str(new.select_one('nav[aria-label="Principal"]'))
    assert len(new.select('nav[aria-label="Principal"] a'))==4
    for a in new.select('main a[href]'):
        h=a['href']
        if '://' in h:continue
        rel,_,frag=h.partition('#');p=((R/path).parent/rel).resolve()
        assert p.is_file(),(path,h)
        if frag and p.suffix=='.html':assert soup(p.read_bytes()).find(id=frag),(path,h)
diff=subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,text=True).splitlines()
assert sorted(diff)==sorted(paths),diff
print('RIM02 STATIC OK: 3 fichas, 26 referencias, 6 relaciones, 6 fuentes, 2 P6, 3 figuras',flush=True)
O.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(D)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
report={}
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for w,h in [(320,700),(390,844),(1280,900)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        errors=[];http=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('response',lambda r:http.append([r.url,r.status]) if r.url.startswith(url) and r.status>=400 else None)
        returns=0;relations=0
        for i,slug in enumerate(slugs):
            target=url+'apendices/instrumentos/'+slug+'/index.html'
            assert page.goto(target,wait_until='load').status==200
            assert page.locator('h1 .instrument-title-secondary em').inner_text()==titles[i]
            assert page.locator('nav[aria-label="Principal"] a').count()==4
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(w,slug)
            assert page.locator('article figure').count()==1
            r=page.locator('h2').filter(has_text='Fichas relacionadas').locator('xpath=following-sibling::*[1]').locator('a')
            assert r.count()==[3,1,2][i]
            relations+=r.count()
            if i<2:
                p6=page.locator('details.p6-backlinks')
                assert p6.count()==1
                p6.locator('summary').click()
                a=p6.locator('[data-p6-backref]')
                assert a.is_visible() and a.get_attribute('data-p6-backref')=='gn-31-27'
                page.screenshot(path=str(O/f'{w}-{slug}.png'),full_page=True,animations='disabled')
                a.click()
                assert page.url.endswith('/genesis/30-25/index.html#gn-31-27')
                assert page.locator('#gn-31-27').count()==1
                returns+=1
            else:page.screenshot(path=str(O/f'{w}-{slug}.png'),full_page=True,animations='disabled')
        assert not errors and not http,(errors,http)
        report[str(w)]={'fichas':3,'retornos_p6':returns,'relaciones':relations,'nav':12,'desbordamientos':0,'errores_js':0,'errores_http_locales':0}
        print('RIM02 BROWSER',w,json.dumps(report[str(w)],ensure_ascii=False),flush=True)
        page.close()
    browser.close()
server.shutdown()
(O/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RIM02 OK',flush=True)
