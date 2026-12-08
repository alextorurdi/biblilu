#!/usr/bin/env python3
"""RSV-03g: inventory and cross-check the full academic revision."""
import json,re,subprocess,collections,unicodedata
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';OUT=R/'build/rsv03g'
BASE='2ca4a18ae4fa99a49f62473c534e8359d0da427d'
def soup(s):return BeautifulSoup(s,'html.parser')
def tx(t):return t.get_text(' ',strip=True)
def old(p):return soup(subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()],cwd=R))
def key(s):return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c))
idx=soup((A/'index.html').read_text());rows=idx.select('a.entry-row.animales');previous={r['href']:r for r in old(A/'index.html').select('a.entry-row.animales')}
assert len(rows)==len(previous)==46 and set(previous)=={r['href'] for r in rows}
assert {p.parent.name+'/index.html' for p in A.glob('*/index.html')}==set(previous)
assert [key(r.strong.contents[0].strip()) for r in rows]==sorted(key(r.strong.contents[0].strip()) for r in rows)
aliases={'almendra':'almendro','asno-montes':'onagro','becerro':'ganado-bovino','burro':'asno','carnero':'oveja','cordero':'oveja','matorral':'zarzal','palomino':'paloma','vaca':'ganado-bovino','vina':'vid'}
exceptions={'angel-de-jehova','angeles','nefilim','querubin','serpiente','arbol-de-la-ciencia-del-bien-y-del-mal','arbol-de-la-vida'}
bib=soup((D/'bibliografia/index.html').read_text());j=json.loads((R/'data/bibliography_apa7.json').read_text())
cards=bib.select('article.bib-item');ids=[c['id'] for c in cards]
assert len(ids)==len(set(ids))==len(j['entries'])==len({x['id'] for x in j['entries']})==325 and set(ids)=={x['id'] for x in j['entries']}
assert len(old(D/'bibliografia/index.html').select('article.bib-item'))==299
orig_ids={x['id'] for x in old(D/'bibliografia/index.html').select('article.bib-item')};assert orig_ids<=set(ids)
issues=[];rowsout=[];bibpairs=set();cache={};p6=0;figs=0;count=collections.Counter()
def destcheck(p,href):
    if re.match(r'^(https?:|mailto:|tel:|data:)',href):return
    rel,_,fragment=href.partition('#');dst=(p.parent/rel).resolve() if rel else p
    if dst.is_dir():dst=dst/'index.html'
    assert dst.is_file(),(str(p),href)
    if fragment:
        if dst not in cache:cache[dst]=soup(dst.read_text())
        assert cache[dst].find(id=fragment) or cache[dst].find('a',attrs={'name':fragment}),(str(p),href)
for row in rows:
    href=row['href'];p=A/href;slug=p.parent.name;s=soup(p.read_text());o=old(p)
    body=s.select_one('.entry-body.animales');assert body
    isalias=slug in aliases
    headings=[tx(h) for h in s.select('main h2')]
    assert not set(headings)&{'Menciones bíblicas','Referencias adicionales','Fuentes citadas','En la lectura disponible'},slug
    assert len(headings)==len(set(headings)),(slug,headings)
    count['remisiones' if isalias else 'principales']+=1
    assert len(s.select('nav[aria-label="Principal"] a'))==4,slug
    assert [str(x) for x in s.select('details.p6-backlinks,figure')]==[str(x) for x in o.select('details.p6-backlinks,figure')],slug
    assert {x['href'] for x in o.select('a[href]')}<={x['href'] for x in s.select('a[href]')},slug
    assert previous[href]['data-search'] in row['data-search'],slug
    assert row.select_one('.living-index-mark') and str(row.select_one('.living-index-mark'))==str(previous[href].select_one('.living-index-mark')),slug
    tr=row.select_one('.living-index-original em');htr=s.select_one('h1 .living-title-secondary em')
    if tr:assert htr and tx(tr)==tx(htr),slug;count['transliteraciones']+=1
    else:assert slug=='serpiente' and not htr,slug
    label=row.strong.contents[0].strip();assert s.h1.contents[0].strip()==label or slug=='serpiente',(slug,label,tx(s.h1))
    if isalias:
        assert 'Hechos bíblicos' not in headings,slug
        assert body.select_one(f'a[href="../../../apendices/animales/{aliases[slug]}/index.html"]'),slug
        assert 'Ver '+aliases[slug].replace('-',' ').casefold() in tx(body).casefold().replace('ver ','Ver ') or body.select_one(f'a[href="../../../apendices/animales/{aliases[slug]}/index.html"]'),slug
    else:
        for h in ['Hechos bíblicos','Identificación','Simbolismo','Etimología','Referencias','Bibliografía de apoyo']:
            if h not in headings:issues.append({'ficha':slug,'tipo':'apartado_ausente','detalle':h})
        if slug not in exceptions:assert headings.count('Características y usos')==1,slug
        else:assert 'Características y usos' not in headings,slug
    if 'Fichas relacionadas' in headings:assert headings[-1]=='Fichas relacionadas',slug
    for a in s.select('main a[href]'):
        h=a['href'];destcheck(p,h)
        if 'bibliografia/index.html#bib-' in h:
            ref=h.partition('#')[2];assert ref in ids
            bibpairs.add((slug,ref))
    n=len(s.select('[data-p6-backref]'));p6+=n;figs+=len(s.select('figure'))
    count['referencias']+=int('Referencias' in headings);count['bibliografia']+=int('Bibliografía de apoyo' in headings);count['caracteristicas']+=int('Características y usos' in headings)
    for h in s.select('main h2'):
        t=h.find_next_sibling()
        if t is None or t.name=='h2':issues.append({'ficha':slug,'tipo':'apartado_vacio','detalle':tx(h)})
    text=tx(body)
    if 'Borradores de Génesis' in text or 'Pendientes de aprobación de su redacción' in text:issues.append({'ficha':slug,'tipo':'residuo_editorial','detalle':'borrador'})
    if re.search(r'\bRVR60\b|Reina-Valera 1960',text):issues.append({'ficha':slug,'tipo':'cotejo_version','detalle':'mención de traducción anterior; revisar contexto'})
    rowsout.append({'id':slug,'titulo':label,'remision':isalias,'encabezados':headings,'p6':n,'figuras':len(s.select('figure')),'fuentes':sorted({ref for sl,ref in bibpairs if sl==slug})})
assert count['principales']==36 and count['remisiones']==10 and count['caracteristicas']==29 and count['transliteraciones']==45 and p6==99
for slug,ref in sorted(bibpairs):
    if not bib.select_one(f'article[id="{ref}"] a[href="../apendices/animales/{slug}/index.html"]'):
        issues.append({'ficha':slug,'tipo':'retorno_bibliografico_ausente','detalle':ref})
# No textual or asset modifications outside the approved scope.
diff=subprocess.check_output(['git','diff','--name-only',BASE,'--','docs','data','assets','scripts/build.py'],cwd=R,text=True).splitlines()
allowed={'docs/bibliografia/index.html','data/bibliography_apa7.json','docs/apendices/onomastico/adan/index.html','docs/apendices/onomastico/eva/index.html'}
assert all(x in allowed or re.fullmatch(r'docs/apendices/animales/(?:[^/]+/)?index.html',x) for x in diff),diff
for n in ('adan','eva'):
    p=D/f'apendices/onomastico/{n}/index.html'
    raw=subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()],cwd=R).decode()
    assert p.read_text()==raw.replace('Árbol de la Ciencia del Bien y del Mal','Árbol del Conocimiento del Bien y del Mal'),n
report={'resumen':dict(count)|{'retornos_p6':p6,'figuras':figs,'catalogo':len(ids),'fuentes_nuevas':len(set(ids)-orig_ids),'pares_bibliograficos':len(bibpairs),'rutas':len(rows),'archivos_modificados':len(diff),'incidencias':dict(collections.Counter(x['tipo'] for x in issues))},'fichas':rowsout,'incidencias':issues}
OUT.mkdir(parents=True,exist_ok=True);(OUT/'auditoria.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('RSV03G RESUMEN',json.dumps(report['resumen'],ensure_ascii=False),flush=True)
for row in rowsout:print('RSV03G FICHA',json.dumps(row,ensure_ascii=False),flush=True)
for issue in issues:print('RSV03G INCIDENCIA',json.dumps(issue,ensure_ascii=False),flush=True)
