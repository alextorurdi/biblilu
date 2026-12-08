#!/usr/bin/env python3
"""Integrate approved RSV-03b; preserve IDs, prior search terms and biblical text."""
import json,re,html,collections
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';J=R/'data/bibliography_apa7.json'
def soup(s):return BeautifulSoup(s,'html.parser')
def cite(i,l):return f'<a href="../../../bibliografia/index.html#{i}">{l}</a>'
def rep(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b,1)
def before(s,a,b):return rep(s,a,b+a)
L='bib-lanfer-2012-remembering-eden';M='bib-mettinger-2007-eden-narrative';Y='bib-yadin-israel-2023-temptation-transformed';G='bib-gordon-c-1997-6';D13='bib-day-j-2013-69';REY='bib-rey-j-s-2017-70'
K='arbol-de-la-ciencia-del-bien-y-del-mal';V='arbol-de-la-vida';oldname='Árbol de la Ciencia del Bien y del Mal';name='Árbol del Conocimiento del Bien y del Mal'
names={K:name,V:'Árbol de la Vida'}
items={K:[(D13,'Day (2013)'),(G,'Gordon y Rendsburg (1997)'),(M,'Mettinger (2007)'),(REY,'Rey (2017)'),(Y,'Yadin-Israel (2023)')],V:[(L,'Lanfer (2012)'),(M,'Mettinger (2007)')]}
def support(s,slug):
    block='<h2>Bibliografía de apoyo</h2><ul>'+''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug])+'</ul>'
    if '<h2>Fichas relacionadas</h2>' in s:return before(s,'<h2>Fichas relacionadas</h2>',block)
    h=s.index('<h2>Referencias</h2>');end=s.index('</div>',h)
    return s[:end]+block+s[end:]
for slug in (K,V):
    p=A/slug/'index.html';old=p.read_text();s=old.replace(oldname,name)
    if slug==K:
        s=rep(s,'serían como Dios, conocedores','serían como dioses, conocedores')
        s=rep(s,'No existe información bíblica que permita identificar este árbol con una especie vegetal determinada. Las propuestas de especies concretas proceden de tradiciones e interpretaciones posteriores.',f'El relato bíblico no identifica la especie del árbol ni del fruto prohibido. En las tradiciones interpretativas judías y cristianas se han propuesto distintos frutos, entre ellos el higo y la uva. La identificación con la manzana se consolidó posteriormente en la tradición occidental y no procede de una descripción botánica de Génesis ({cite(Y,"Yadin-Israel, 2023")}).')
        s=rep(s,'[Gordon, 1997]','[Gordon y Rendsburg, 1997]')
        s=before(s,'<h2>Etimología</h2>',f'<p>Además de las interpretaciones relativas al conocimiento y al discernimiento moral, el árbol desempeña una función narrativa como prueba de obediencia al mandato divino. {cite(M,"Mettinger (2007)")} relaciona esta función con la del Árbol de la Vida, entendido como una posible recompensa por la obediencia.</p>')
    else:
        s=rep(s,'una espada encendida para guardar', 'una espada de fuego para guardar')
        s=before(s,'<h2>Simbolismo</h2>',f'<p>Aunque en el antiguo Oriente Próximo existieron representaciones de árboles sagrados vinculados a la vida, la fertilidad y el orden divino, las semejanzas iconográficas o temáticas no permiten identificar el Árbol de la Vida de Génesis con una especie determinada ni establecer automáticamente una dependencia directa entre esas tradiciones ({cite(L,"Lanfer, 2012")}).</p>')
        s=before(s,'<h2>Etimología</h2>',f'<p>En Génesis, el acceso al Árbol de la Vida está relacionado expresamente con la posibilidad de vivir para siempre (Gn 3:22). En Apocalipsis 2:7 y 22:1-2, 14, el motivo reaparece asociado a la restauración del acceso a la vida en presencia de Dios. Esta relación entre la pérdida del acceso al Edén y la esperanza de su recuperación ha sido estudiada por {cite(L,"Lanfer (2012)")}.</p>')
    s=support(s,slug)
    a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')}
    assert [str(x) for x in a.select('details.p6-backlinks,figure')]==[str(x) for x in b.select('details.p6-backlinks,figure')]
    p.write_text(s)
# Update presentation in appendices only; do not touch the biblical scenes or notes.
renamed=[]
for p in sorted((D/'apendices').rglob('index.html')):
    if p in [A/K/'index.html',A/V/'index.html']:continue
    old=p.read_text();s=old.replace(oldname,name)
    if p==A/'index.html':
        m=re.search(r'<a class="entry-row animales" data-search="([^"]*)" href="'+K+r'/index.html">',s)
        assert m
        prev=m[1];s=s[:m.start(1)]+prev+' '+name.lower()+s[m.end(1):]
        assert len(soup(s).select('a.entry-row.animales'))==46
        assert prev in soup(s).select_one(f'a[href="{K}/index.html"]')['data-search']
    if old!=s:
        assert {a['href'] for a in soup(old).select('a[href]')}=={a['href'] for a in soup(s).select('a[href]')}
        p.write_text(s);renamed.append(p.relative_to(R).as_posix())
records=[
(L,'Lanfer, P. T. (2012). *Remembering Eden: The reception history of Genesis 3:22–24*. Oxford University Press. https://doi.org/10.1093/acprof:oso/9780199926749.001.0001','Lanfer, 2012',['https://doi.org/10.1093/acprof:oso/9780199926749.001.0001']),
(M,'Mettinger, T. N. D. (2007). *The Eden narrative: A literary and religio-historical study of Genesis 2–3*. Eisenbrauns.','Mettinger, 2007',['https://www.eisenbrauns.org/books/titles/978-1-57506-141-2.html','https://www.jstor.org/stable/10.5325/j.ctv1bxh48b']),
(Y,'Yadin-Israel, A. (2023). *Temptation transformed: The story of how the forbidden fruit became an apple*. University of Chicago Press. https://doi.org/10.7208/chicago/9780226822129.001.0001','Yadin-Israel, 2023',['https://doi.org/10.7208/chicago/9780226822129.001.0001'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==302
for i,apa,label,urls in records:
    if i==L:
        existing=next(x for x in j['entries'] if x['id']==L)
        assert existing['apa']==apa
        if 'Seres Vivos' not in existing['categories']:existing['categories'].append('Seres Vivos')
        continue
    assert i not in ids
    j['entries'].append(dict(id=i,apa=apa,categories=['Estudios bíblicos','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03b aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==304;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text().replace(oldname,name);assert len(soup(s).select('article.bib-item'))==302
for i,apa,label,urls in records:
    if i==L:continue
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];link=f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url if url in escaped else "Fuente bibliográfica"}</a>'
    escaped=escaped.replace(url,link) if url in escaped else escaped+' '+link
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Estudios bíblicos|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start()
    s=s[:start]+card+s[start:]
# Existing sources must already contain reciprocal returns, or add one without disturbing existing uses.
for i in [G,D13,REY,L]:
    m=re.search(r'<article\b[^>]*\bid="'+re.escape(i)+r'"[^>]*>.*?</article>',s,re.S);assert m
    card=m[0];slug=V if i==L else K;dest='../apendices/animales/'+slug+'/index.html'
    if i==L:card=card.replace('data-categories="Estudios bíblicos|Objetos"','data-categories="Estudios bíblicos|Objetos|Seres Vivos"')
    s=s[:m.start()]+card+s[m.end():];m=re.search(r'<article\b[^>]*\bid="'+re.escape(i)+r'"[^>]*>.*?</article>',s,re.S);assert m
    if not soup(card).select_one(f'a[href="{dest}"]'):
        c=soup(card);det=c.select_one('.bib-uses');li=f'<li><a href="{dest}">{names[slug]}</a></li>'
        if det:
            cnt=len(det.select('li'))+1;summary=det.summary.get_text(strip=True)
            new_summary=re.sub(r'\d+(?=\s*(?:referencia[s]?)?$)',str(cnt),summary)
            if 'referencia' in new_summary:new_summary=new_summary.replace(' referencia',' referencias') if cnt>1 and new_summary.endswith(' referencia') else new_summary
            card=card.replace(str(det.summary),f'<summary>{new_summary}</summary>').replace('</ul></details>',li+'</ul></details>')
        else:card=card.replace('</article>',f'<details class="bib-uses"><summary>Fichas relacionadas · 1</summary><ul>{li}</ul></details></article>')
        s=s[:m.start()]+card+s[m.end():]
s=rep(s,'<strong>302</strong> referencias','<strong>304</strong> referencias');s=rep(s,'>302 referencias</p>','>304 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==304;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
for slug,refs in items.items():
    p=A/slug/'index.html';doc=soup(p.read_text())
    for i,label in refs:
        assert doc.select_one(f'a[href="../../../bibliografia/index.html#{i}"]')
        assert final.select_one(f'article[id="{i}"] a[href="../apendices/animales/{slug}/index.html"]')
    for a in doc.select('main a[href]'):
        href=a['href']
        if '://' in href:continue
        rel,_,frag=href.partition('#');dest=(p.parent/rel).resolve();assert dest.is_file(),href
        if frag:assert soup(dest.read_text()).find(id=frag),href
print('RSV03B',json.dumps({'fichas_academicas':2,'presentacion_actualizada':renamed,'nuevas_fuentes':2,'fuente_reutilizada':L,'catalogo':304,'asociaciones_bibliograficas':7,'retornos_comprobados':7,'enlaces_validos':True,'ruta_preservada':True},ensure_ascii=False),flush=True)
