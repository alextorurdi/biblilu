#!/usr/bin/env python3
"""RO-05c: inventory actual citation occurrences, without editing editorial content."""
import json,re
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs';DIR=DOCS/'apendices/objetos';OUT=ROOT/'build/ro05c-control'
OUT.mkdir(parents=True,exist_ok=True)
cat=json.loads((ROOT/'data/bibliography_apa7.json').read_text())
entries={e['id']:e for e in cat['entries']}
bib=BeautifulSoup((DOCS/'bibliografia/index.html').read_text(),'html.parser')
articles={a['id']:a for a in bib.select('article.bib-item[id]')}
assert set(entries)==set(articles) and len(entries)==297
def bibid(a):
    u=urlsplit(a.get('href',''))
    return u.fragment if u.path.endswith('bibliografia/index.html') and u.fragment.startswith('bib-') else None
def txt(el):return el.get_text(' ',strip=True)
rows=[]; occurrences=[]; supports=defaultdict(set); inline=defaultdict(set); missing=[]; uncited=[]; duplicate=[]; sourcegaps=[]
for p in sorted(DIR.glob('*/index.html')):
    n=p.parent.name;s=BeautifulSoup(p.read_text(),'html.parser')
    h=next(x for x in s.select('h2') if txt(x)=='Bibliografía de apoyo')
    ul=h.find_next_sibling('ul');assert ul
    ids=[bibid(a) for a in ul.select('a[href]')]
    assert all(k in entries for k in ids)
    if len(set(ids))!=len(ids):duplicate.append(n)
    for k in ids:
        supports[k].add(n)
        assert '../apendices/objetos/'+n+'/index.html' in {a['href'] for a in articles[k].select('details.bib-uses a[href]')}
    found=[]
    for a in s.select('a[href]'):
        k=bibid(a)
        if not k or ul in a.parents:continue
        sect=a.find_previous('h2')
        parent=a.find_parent(['p','li','figcaption','dd','td','blockquote']) or a.parent
        context=txt(parent)
        role='grafico' if a.find_parent('figure') else 'texto'
        rec={'ficha':n,'seccion':txt(sect) if sect else 'Introducción','id':k,'etiqueta':txt(a),'contexto':context,'tipo':role,'en_apoyo':k in ids}
        occurrences.append(rec)
        found.append(k)
        inline[k].add(n)
        if k not in entries or k not in ids:missing.append(rec)
    no=[k for k in ids if k not in found]
    uncited.extend({'ficha':n,'id':k} for k in no)
    # Capture textual paragraphs without an explicit linked citation for academic review,
    # not automatic assertion that every paragraph requires a citation.
    review=[]
    for p2 in s.select('.entry-body p'):
        sect=p2.find_previous('h2')
        if sect is None or txt(sect) not in ('Características y usos','Etimología'):continue
        if not any(bibid(a) for a in p2.select('a[href]')):
            review.append({'seccion':txt(sect),'texto':txt(p2)})
    rows.append({'ficha':n,'apoyo':ids,'citas_enlazadas':len(found),'sin_cita_explicita':no,'parrafos_para_revision':review})
assert len(rows)==36 and sum(len(r['apoyo']) for r in rows)==108 and len(supports)==47
for k in sorted(supports):
    e=entries[k]
    urls=set(e.get('enlaces_fuente',[]))
    visible={a['href'] for a in articles[k].select('.bib-reference a[href]')}
    if urls-visible:sourcegaps.append({'id':k,'declarados_no_visibles':sorted(urls-visible)})
sources=[{'id':k,'apa':entries[k]['apa'],'urls':entries[k].get('enlaces_fuente',[]),'apoyo_fichas':sorted(supports[k]),'cita_explicita_fichas':sorted(inline[k])} for k in sorted(supports)]
report={'fichas':36,'catalogo':297,'fuentes':len(supports),'apoyos':108,'citas_enlazadas':len(occurrences),'apoyos_sin_cita_explicita':len(uncited),'citas_fuera_apoyo':len(missing),'duplicados':duplicate,'enlaces_fuente_declarados_no_visibles':len(sourcegaps),'nota':'Inventario de enlaces y contextos; no certificación semántica. Apoyo sin cita expresa no es automáticamente error.'}
for name,value in [('resumen',report),('fichas',rows),('citas',occurrences),('fuentes',sources),('sin-cita-expresa',uncited),('citas-fuera-apoyo',missing),('enlaces-fuente',sourcegaps)]:
    (OUT/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
print('RO-05c INVENTARIO',json.dumps(report,ensure_ascii=False),flush=True)
for x in uncited:print('RO-05c APOYO',json.dumps(x,ensure_ascii=False),flush=True)
for x in missing:print('RO-05c INCIDENCIA',json.dumps(x,ensure_ascii=False),flush=True)
