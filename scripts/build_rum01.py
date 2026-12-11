#!/usr/bin/env python3
"""Build a read-only RUM-01 preview from the approved index model."""
import json,re,html,shutil,hashlib
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
P=R/'editorial/rum-medidas/rum01-propuestas.json'
M=json.loads(P.read_text())
assert len(M['aprobacion']['ids'])==5
D=R/'docs'; O=R/'build/rum01/site'
if O.exists(): shutil.rmtree(O)
shutil.copytree(D,O)
old='Pesos, medidas y monedas'; new='Unidades y medidas'
def rename(s):return s.replace(old,new).replace('Medidas y Unidades',new).replace('Medidas y unidades',new)
# Only presentation labels; never replace biblical text or academic prose.
index=O/'apendices/medidas/index.html'
s=rename(index.read_text())
icons={
'codo':('Longitud: codo','<rect x="2" y="7" width="20" height="10" rx="1.5"/><path d="M6 7v4M10 7v6M14 7v4M18 7v6"/>'),
'kibra':('Distancia de longitud desconocida','<rect x="2" y="7" width="20" height="10" rx="1.5"/><path d="M6 7v4M10 7v6M14 7v4M18 7v6"/>'),
'diezmo':('Proporción: décima parte','<circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/><path d="M5 19 19 5"/>'),
'quinto':('Proporción: quinta parte','<circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/><path d="M5 19 19 5"/>'),
'qesita':('Unidad de valor de equivalencia desconocida','<path d="M3 4h9l9 9-8 8-10-10Z"/><circle cx="7.5" cy="8" r="1"/>'),
'sea':('Capacidad: recipiente de medida','<path d="M5 4h14l-2 16H7Z M6 8h5M7 12h4M7 16h4"/>'),
'siclo':('Peso: balanza','<path d="M12 3v18M6 21h12M3 7h18M5 7 1 15h8L5 7M19 7l-4 8h8l-4-8"/>')}
def esc(x):return html.escape(x,quote=True)
rows=[]
for f in M['filas']:
    k=f['id']; original=f.get('original') or f.get('original_pendiente') or ''
    search=' '.join(dict.fromkeys([f['name'],k,original,*f['search']])).strip().lower()
    secondary=f' <small class="measure-index-original"><em>{esc(original)}</em></small>' if original else ''
    label,svg=icons[k]
    rows.append(f'<a class="entry-row medidas" data-search="{esc(search)}" href="{k}/index.html"><strong>{esc(f["name"])}{secondary}</strong><span class="entry-row-tail"><span class="measure-index-mark" role="img" aria-label="{esc(label)}" title="{esc(label)}"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{svg}</svg></span><span aria-hidden="true">↗</span></span></a>')
s,n=re.subn(r'(<div class="entry-list">).*?(</div></section>)',lambda m:m[1]+''.join(rows)+m[2],s,flags=re.S)
assert n==1
index.write_text(s)
# The general card and home card (where present) are labels only.
for rel in ['index.html','apendices/index.html']:
    p=O/rel; v=p.read_text()
    p.write_text(re.sub(r'<a\b[^>]*href="[^"]*apendices/medidas/index\.html"[^>]*>.*?</a>',lambda m:rename(m[0]),v,flags=re.S))
# Labels in the seven full cards: scope to crumb/category, preserving content.
for f in M['filas']:
    p=O/'apendices/medidas'/f['id']/'index.html'; v=p.read_text()
    v=re.sub(r'<(?:p|span|a)\b[^>]*(?:class="[^"]*(?:crumb|eyebrow|category)[^"]*"|href="\.\./index\.html")[^>]*>.*?</(?:p|span|a)>',lambda m:rename(m[0]),v,flags=re.S)
    p.write_text(v)
# Category in generic modal data, not body, mentions or IDs.
j=O/'assets/entries.json'; d=json.loads(j.read_text())
for k in d:
    if k.startswith('medidas/'):d[k]['category']=new
j.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
changed=[p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file() and sha(p)!=sha(D/p.relative_to(O))]
allowed={'index.html','apendices/index.html','apendices/medidas/index.html','assets/entries.json'}|{f'apendices/medidas/{x["id"]}/index.html' for x in M['filas']}
assert set(changed)<=allowed,changed
assert len(list(p for p in O.rglob('*') if p.is_file()))==996
base=json.loads((D/'assets/entries.json').read_text())
for k in d:
    expected=dict(base[k])
    if k.startswith('medidas/'):expected['category']=new
    assert d[k]==expected,k
h=BeautifulSoup(index.read_text(),'html.parser')
assert h.h1.get_text(strip=True)==new
assert len(h.select('.entry-row.medidas'))==7
for row,f in zip(h.select('.entry-row.medidas'),M['filas']):
    assert row['href']==f['id']+'/index.html' and (index.parent/row['href']).is_file()
    assert row.select_one('.measure-index-mark[aria-label] svg[aria-hidden="true"]')
    assert row.select_one('.entry-row-tail')
report={'changed':sorted(changed),'entries':7,'icons':7,'provisional_originals':['kibra','qesita'],'scope':'isolated preview; no docs changes'}
(R/'build/rum01/static.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False))
