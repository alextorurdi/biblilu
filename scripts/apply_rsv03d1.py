#!/usr/bin/env python3
"""RSV-03c.1–3: approved transport animal revisions and bibliography."""
import json,re,html
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';J=R/'data/bibliography_apa7.json'
def soup(s):return BeautifulSoup(s,'html.parser')
def cite(i,l):return f'<a href="../../../bibliografia/index.html#{i}">{l}</a>'
def rep(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b,1)
def before(s,a,b):return rep(s,a,b+a)
def gn(scene,anchor,label):return f'<a href="../../../genesis/{scene}/index.html#gn-{anchor}">{label}</a>'
N='bib-bennett-2022-kungas';A10='bib-amar-2010-ritually-clean-ungulates';BDB='bib-brown-driver-briggs-1906-lexicon'
items={'onagro':[(N,'Bennett et al. (2022)'),(BDB,'Brown, Driver y Briggs (1906)')],'asno-montes':[(BDB,'Brown, Driver y Briggs (1906)')],'ciervo':[(A10,'Amar, Bouchnick y Bar-Oz (2010)')],'leon':[],'lobo':[]}
names={'onagro':'Onagro','asno-montes':'Asno montés','ciervo':'Ciervo','leon':'León','lobo':'Lobo'}
totalp6=0
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='onagro':
        s=rep(s,'La RVR60 traduce esta expresión como «hombre fiero».','BES 2026 traduce: «Será como un asno salvaje entre los hombres».')
        s=before(s,'<h2>Simbolismo</h2>',f'<p>La presencia del asno salvaje sirio (<em>Equus hemionus hemippus</em>) en el antiguo Oriente Próximo está documentada mediante restos arqueológicos y estudios de ADN antiguo. Las investigaciones de {cite(N,"Bennett et al. (2022)")} han demostrado que los équidos conocidos como <em>kungas</em>, utilizados en la antigua Siria y Mesopotamia, eran híbridos de asnas domésticas y machos del asno salvaje sirio.</p><h2>Características y usos</h2><p>El onagro es un équido adaptado a ambientes áridos y espacios abiertos, caracterizado por su velocidad y resistencia. A diferencia del asno doméstico, conserva su condición de animal silvestre.</p>')
    elif slug=='asno-montes':
        s=before(s,'<p>Ver <a href=',f'<p>Denominación genérica del asno salvaje. En el contexto bíblico se relaciona habitualmente con el onagro asiático ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
    elif slug=='ciervo':
        s=rep(s,'compara a su hijo Neftalí con una cierva en libertad,','compara a su hijo Neftalí con una cierva libre que tiene crías hermosas,')
        s=rep(s,'Amar, Bouchnick y Bar-Oz (2009) proponen',f'Amar, Bouchnick y Bar-Oz ({cite("bib-amar-2009-identification-of-kosher-species-of","2009")}, {cite(A10,"2010")}) proponen')
        s=before(s,'<h2>Simbolismo</h2>','<h2>Características y usos</h2><p>Los cérvidos son mamíferos herbívoros caracterizados por su agilidad y por las astas que desarrollan los machos de las especies mencionadas. En el antiguo Levante constituían animales de caza, cuya carne estaba permitida para el consumo según la legislación mosaica.</p>')
    elif slug=='leon':
        s=rep(s,'Los leones que habitaban el antiguo Israel pertenecían a la población asiática del león (Panthera leo), tradicionalmente clasificada como Panthera leo persica. La clasificación taxonómica moderna incluye estas poblaciones dentro de la subespecie Panthera leo leo.',f'Los leones que habitaban el antiguo Israel pertenecían a la especie <em>Panthera leo</em>. Según la revisión taxonómica de {cite("bib-kitchener-2017-a-revised-taxonomy-of-the","Kitchener et al. (2017)")}, las poblaciones asiáticas tradicionalmente denominadas <em>Panthera leo persica</em> se incluyen en <em>Panthera leo leo</em>. No es posible atribuir genéticamente los leones de cada episodio bíblico a una población moderna concreta.')
        s=rep(s,'El león asiático se caracteriza generalmente','En las poblaciones asiáticas actuales, el león se caracteriza generalmente')
        s=before(s,'<h2>Simbolismo</h2>','<h2>Características y usos</h2><p>El león es un gran félido carnívoro de comportamiento predominantemente social. Su fuerza y capacidad de caza lo convertían en una amenaza para los rebaños y para quienes transitaban por regiones donde habitaba. En la literatura bíblica, la defensa frente a sus ataques se presenta como una demostración de valor y fortaleza.</p>')
    else:
        a=s.index('<p>En la región se han descrito tradicionalmente');b=s.index('<h2>Simbolismo</h2>',a)
        s=s[:a]+f'<p>Los estudios genéticos respaldan la diferenciación del lobo árabe (<em>Canis lupus arabs</em>) en la península arábiga ({cite("bib-bray-2014-genetic-variation-and-subspecific-status","Bray et al., 2014")}). Sin embargo, la delimitación de las poblaciones de lobos del Levante y su asignación a subespecies concretas siguen planteando dificultades. Los textos bíblicos no permiten determinar a cuál pertenecían los animales mencionados.</p><h2>Características y usos</h2><p>El lobo posee un olfato desarrollado y suele organizarse en grupos familiares. Su condición de depredador y sus posibles ataques al ganado explican su presencia recurrente en las comparaciones bíblicas relacionadas con el pastoreo, la violencia y el peligro.</p>'+s[b:]
    if items[slug]:
        lis=''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug])
        if '<h2>Bibliografía de apoyo</h2>' in s:
            i=s.index('</ul>',s.index('<h2>Bibliografía de apoyo</h2>'));s=s[:i]+lis+s[i:]
        else:
            i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+'<h2>Bibliografía de apoyo</h2><ul>'+lis+'</ul>'+s[i:]
    a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure,h1')]==[str(x) for x in b.select('details.p6-backlinks,figure,h1')],slug
    totalp6+=len(b.select('[data-p6-backref]'))
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    p.write_text(s)
idx=A/'index.html';s=idx.read_text()
for slug in ('onagro','asno-montes'):
    m=re.search(r'<a class="entry-row animales" data-search="([^"]*)" href="'+slug+r'/index.html">',s);assert m
    s=s[:m.start(1)]+m[1]+' asno salvaje'+s[m.end(1):]
idx.write_text(s)
records=[
(N,'Bennett, E. A., Weber, J., Bendhafer, W., Champlot, S., Peters, J., Schwartz, G. M., Grange, T., & Geigl, E.-M. (2022). The genetic identity of the earliest human-made hybrid animals, the kungas of Syro-Mesopotamia. *Science Advances, 8*(2), Article eabm0218. https://doi.org/10.1126/sciadv.abm0218','Bennett et al., 2022',['https://doi.org/10.1126/sciadv.abm0218','https://pmc.ncbi.nlm.nih.gov/articles/PMC8759742/']),
(A10,'Amar, Z., Bouchnick, R., & Bar-Oz, G. (2010). The contribution of archaeozoology to the identification of the ritually clean ungulates mentioned in the Hebrew Bible. *Journal of Hebrew Scriptures, 10*, Article 1. https://doi.org/10.5508/jhs.2010.v10.a1','Amar et al., 2010',['https://doi.org/10.5508/jhs.2010.v10.a1','https://cris.haifa.ac.il/en/publications/the-contribution-of-archaeozoology-to-the-identification-of-the-r/'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==312
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03d.1–4 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==314;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==312
for i,apa,label,urls in records:
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Historia y arqueología|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start();s=s[:start]+card+s[start:]
# Reuse BDB and extend its existing reciprocal returns without losing prior associations.
m=re.search(r'<article\b[^>]*\bid="'+BDB+r'"[^>]*>.*?</article>',s,re.S);assert m
card=m[0];c=soup(card);det=c.select_one('.bib-uses')
missing=[]
for slug in items:
    if not any(i==BDB for i,l in items[slug]):continue
    dest=f'../apendices/animales/{slug}/index.html'
    if not c.select_one(f'a[href="{dest}"]'):missing.append(f'<li><a href="{dest}">{names[slug]}</a></li>')
if missing:
    if det:
        cnt=len(det.select('li'))+len(missing);summary=det.summary.get_text(strip=True)
        summary=re.sub(r'\d+(?=\s*(?:referencia[s]?)?$)',str(cnt),summary)
        card=card.replace(str(det.summary),f'<summary>{summary}</summary>').replace('</ul></details>',''.join(missing)+'</ul></details>')
    else:card=card.replace('</article>',f'<details class="bib-uses"><summary>Fichas relacionadas · {len(missing)}</summary><ul>'+''.join(missing)+'</ul></details></article>')
    s=s[:m.start()]+card+s[m.end():]
s=rep(s,'<strong>312</strong> referencias','<strong>314</strong> referencias');s=rep(s,'>312 referencias</p>','>314 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==314;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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

assert totalp6==3,totalp6
print('RSV03D1',json.dumps({'fichas':4,'remisiones':1,'nuevas_fuentes':2,'catalogo':314,'asociaciones':4,'retornos_p6':totalp6,'enlaces_validos':True},ensure_ascii=False),flush=True)
