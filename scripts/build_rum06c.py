#!/usr/bin/env python3
"""RUM-06c: approved scene links, canonical returns, and deterministic candidate."""
import json,re,subprocess,sys,hashlib
from pathlib import Path
from collections import Counter
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
E=R/'editorial/rum-medidas'; O=R/'build/rum06b/site'
subprocess.run([sys.executable,str(R/'scripts/build_rum06b_bibliography.py')],check=True)
C=json.loads((E/'rum05c-matriz.json').read_text())
A=json.loads((E/'rum06-candidato-editorial.json').read_text())
def require(ok,detail):
    if not ok:raise RuntimeError(str(detail))
def soup(p):return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replace_once(s,a,b):
    require(s.count(a)==1,('replacement count',a,s.count(a)))
    return s.replace(a,b,1)
p=O/'genesis/24/index.html';s=p.read_text()
old='medio <a class="entry-link term medidas" data-entry="medidas/siclo" data-inicio="104" data-ref="24:22" href="../../apendices/medidas/siclo/index.html">siclo</a>'
new='<a class="entry-link term medidas" data-entry="medidas/beka" data-inicio="99" data-ref="24:22" href="../../apendices/medidas/beka/index.html">medio siclo</a>'
p.write_text(replace_once(s,old,new),encoding='utf-8')
p=O/'genesis/27-41/index.html';s=p.read_text()
old='te daré la décima parte<span class="p2-quote-omitted"'
new='te daré la <a class="term p6-entity medidas" data-entry="medidas/diezmo" href="../../apendices/medidas/diezmo/index.html">décima parte</a><span class="p2-quote-omitted"'
p.write_text(replace_once(s,old,new),encoding='utf-8')
# Canonical returns are distinct from academic citations and narrative hyperlinks.
for x in A['registros']:
    p=O/'apendices'/x['id']/'index.html';h=soup(p);article=h.select_one('article')
    body=article.select_one('.entry-body.medidas')
    for t in list(h.select('main .backlinks, main details.p6-backlinks')):t.decompose()
    refs=[r for r in C['retornos_canonicos'] if r['id']==x['id']]
    hd=next(t for t in body.select('h2') if t.get_text(strip=True)=='Referencias')
    paragraph=hd.find_next_sibling('p')
    require(paragraph is not None,x['id'])
    # Link the first explicit reference to each relevant passage in the reference prose
    # only when matching it exactly would not alter the academic wording.
    for r in refs:
        path,anchor=r['href'].split('#')
        dest=(p.parent/path).resolve()
        require(dest.is_file() and soup(dest).find(id=anchor),r)
    block=h.new_tag('div',attrs={'class':'backlinks','data-rum-canonical':'true'})
    title=h.new_tag('h2');title.string='Menciones bíblicas';block.append(title)
    line=h.new_tag('p')
    for i,r in enumerate(refs):
        if i:line.append(' · ')
        a=h.new_tag('a',href=r['href']);a.string=r['ref'];line.append(a)
    block.append(line);article.append(block)
    p.write_text(str(h),encoding='utf-8')
    require([(a['href'],a.get_text()) for a in block.select('a')]==[(r['href'],r['ref']) for r in refs],x['id'])
# Check exact multiset of scene links, including editorial notes.
actual=Counter();notes=0;verses=0;scenes=0
for p in sorted((O/'genesis').glob('*/index.html')):
    base=R/'docs'/p.relative_to(O)
    if not base.is_file():continue
    h=soup(p);old=soup(base)
    vv=h.select('[id^="gn-"]')
    if not vv:continue
    scenes+=1
    require(h.get_text()==old.get_text(),('visible text',p))
    require([a['id'] for a in h.select('[id]')]==[a['id'] for a in old.select('[id]')],('anchors',p))
    require([str(a) for a in h.select('[id^="fn-"]')]==[str(a) for a in old.select('[id^="fn-"]')],('notes',p))
    require(not h.select('a a'),('nested links',p))
    notes+=len(h.select('[id^="fn-"]'));verses+=len(vv)
    for a in h.select('a[data-entry^="medidas/"]'):
        anchor=a.find_parent(id=re.compile(r'^(gn-|fn-)'))
        require(anchor is not None,(p,a))
        require((p.parent/a['href']).resolve().is_file(),a['href'])
        actual[(a['data-entry'],p.parent.name,anchor['id'],a.get_text())]+=1
expected=Counter((a['id'],a['scene'],a['anchor'],a['label']) for a in C['entrantes_proyectados'])
require(actual==expected,{'missing':list((expected-actual).items()),'extra':list((actual-expected).items())})
require((scenes,verses,notes)==(34,1533,264),(scenes,verses,notes))
require(sum(len(soup(O/'apendices'/x['id']/'index.html').select('[data-rum-canonical] a')) for x in A['registros'])==18,'returns')
# Full candidate inventory and strict modification allowlist.
basefiles={p.relative_to(R/'docs').as_posix():sha(p) for p in (R/'docs').rglob('*') if p.is_file()}
files={p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()}
changed=sorted(k for k in basefiles.keys()&files.keys() if basefiles[k]!=files[k])
added=sorted(files.keys()-basefiles.keys())
require(not basefiles.keys()-files.keys(),'deleted files')
allowed={'index.html','apendices/index.html','assets/style.css','assets/entries.json','apendices/medidas/index.html','bibliografia/index.html','apendices/objetos/aretes/index.html','genesis/24/index.html','genesis/27-41/index.html'}|{'apendices/'+x['id']+'/index.html' for x in A['registros']}
require(set(changed)<=allowed,('unexpected delta',set(changed)-allowed))
require(all(k=='apendices/medidas/beka/index.html' or k.startswith('assets/rum04-medidas/') for k in added),added)
report={'fase':'RUM-06c','escenas':scenes,'versiculos':verses,'notas':notes,'entrantes':sum(actual.values()),'retornos':18,'modificados':changed,'nuevos':added,'inventario_sha256':files,'publicacion':False}
(R/'build/rum06b/integration-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='inventario_sha256'},ensure_ascii=False))
