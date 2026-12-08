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
G='bib-daly-2018-goat-genomes';S='bib-daly-2025-sheep-genomes';C='bib-bollongino-2012-taurine-cattle';BDB='bib-brown-driver-briggs-1906-lexicon'
items={'cabra':[(G,'Daly et al. (2018)'),(BDB,'Brown, Driver y Briggs (1906)')],'oveja':[(S,'Daly et al. (2025)'),(BDB,'Brown, Driver y Briggs (1906)')],'ganado-bovino':[(C,'Bollongino et al. (2012)'),(BDB,'Brown, Driver y Briggs (1906)')]}
names={'cabra':'Cabra','oveja':'Oveja','ganado-bovino':'Ganado Bovino','carnero':'Carnero','cordero':'Cordero','becerro':'Becerro','vaca':'Vaca'}
aliases={'carnero':('oveja','Macho adulto de la oveja. El hebreo <em>ʾayil</em> (אַיִל) designa al carnero, por ejemplo el ofrecido en lugar de Isaac (Gn 22:13).'),'cordero':('oveja','Cría de la oveja. El hebreo <em>śeh</em> (שֶׂה) puede designar un individuo del rebaño de ovejas o cabras, no necesariamente un cordero.'),'becerro':('ganado-bovino','Cría del ganado bovino, también llamada ternero. El hebreo <em>ʿēḡel</em> (עֵגֶל) designa al becerro; su femenino se emplea en Gn 15:9.'),'vaca':('ganado-bovino','Hembra adulta del ganado bovino. El hebreo <em>pārāh</em> (פָּרָה) designa a la vaca, como las del sueño del faraón (Gn 41:2–4).')}
for slug in aliases:items[slug]=[(BDB,'Brown, Driver y Briggs (1906)')]
def support(s,slug):
    lis=''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug])
    block='<h2>Bibliografía de apoyo</h2><ul>'+lis+'</ul>'
    i=s.index('</div>',s.index('<h2>Referencias</h2>')) if '<h2>Referencias</h2>' in s else s.index('</div>',s.index('<div class="entry-body animales">'))
    return s[:i]+block+s[i:]
totalp6=0
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='cabra':
        s=rep(s,'<p><strong>Estado de conservación.</strong> Aunque la especie doméstica es abundante, las cabras montesas silvestres están clasificadas como «casi amenazadas» debido a la pérdida de hábitat y la caza.</p>',f'<p>Los análisis de ADN antiguo muestran que la domesticación de las cabras en el Creciente Fértil fue un proceso complejo, en el que participaron poblaciones de distintas regiones durante el Neolítico ({cite(G,"Daly et al., 2018")}).</p><h2>Características y usos</h2><p>Las cabras se adaptan a terrenos secos y escarpados. Su cría proporcionaba carne, leche, pieles y pelo; este último podía emplearse en tejidos, como las cortinas del tabernáculo (Ex 26:7).</p>')
        s=before(s,'<p>En Génesis 27:16',f'<p>En el pacto con Abraham, Dios pidió una cabra de tres años ({gn("15","15-9","Gn 15:9")}). Rebeca preparó comida para Isaac con dos cabritos (Gn 27:9–16).</p>')
        s=before(s,'<p>Las cabras también aparecen',f'<p>Las cabras manchadas o moteadas formaban parte del salario de Jacob ({gn("30-25","30-32","Gn 30:32–35")}); también entregó cabras y machos cabríos a Esaú ({gn("32","32-14","Gn 32:14")}).</p>')
        s=before(s,'<h2>Referencias</h2>',f'<p>Entre las voces específicas se encuentran <em>gədî</em> (גְּדִי), cabrito, y <em>śāʿîr</em> (שָׂעִיר), macho cabrío en determinados contextos ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        s=rep(s,'<p>Gn 27:16; Ex 25:4;', '<p>Gn 15:9; 27:9-16; 30:32-35; 32:14; Ex 25:4; 26:7;')
    elif slug=='oveja':
        s=before(s,'<h2>Simbolismo</h2>',f'<p>La oveja doméstica (<em>Ovis aries</em>) procede de poblaciones silvestres de Asia sudoccidental. Los estudios genómicos de restos antiguos documentan una historia compleja de domesticación, difusión y selección de rasgos, así como intercambios posteriores entre poblaciones ({cite(S,"Daly et al., 2025")}).</p><h2>Características y usos</h2><p>Su comportamiento gregario facilita el manejo de rebaños. De las ovejas se obtenían carne, leche, pieles y lana. El pastoreo y el esquileo formaban parte de la economía familiar; Génesis menciona expresamente el esquileo de Labán y el de Judá (Gn 31:19; 38:12).</p>')
        s=before(s,'<p>En la Ley de Moisés',f'<p>Abraham ofreció un carnero en lugar de Isaac ({gn("20","22-13","Gn 22:13")}). Jacob trabajó como pastor de los rebaños de Labán; el relato distingue ovejas y cabras al establecer su salario (Gn 29–31).</p>')
        s=before(s,'<p>Ver también',f'<p>El hebreo <em>ʾayil</em> (אַיִל) designa al carnero; <em>śeh</em> (שֶׂה) designa un individuo del ganado menor, sea oveja o cabra según el contexto ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        s=rep(s,'; 13:5; 30:32; Ex','; 13:5; 22:13; 29–31; 30:32; 31:19; 38:12; Ex')
    elif slug=='ganado-bovino':
        s=rep(s,'se mencionan las vacas entre los animales','se menciona el ganado entre los animales')
        s=rep(s,'Abraham entregó ovejas y vacas a Abimelec','Abraham entregó ovejas y ganado a Abimelec')
        s=before(s,'<p>Posteriormente, el ganado',f'<p>En el pacto de Abraham se menciona una becerra de tres años ({gn("15","15-9","Gn 15:9")}). Abraham también preparó un ternero para sus visitantes ({gn("18","18-7","Gn 18:7–8")}).</p>')
        s=before(s,'<p>En la Ley de Moisés',f'<p>Durante la hambruna, los egipcios entregaron vacas y otros animales a José a cambio de alimentos ({gn("47-13","47-17","Gn 47:17")}).</p>')
        s=before(s,'<h2>Simbolismo</h2>',f'<p>El ganado taurino doméstico procede de poblaciones de uros (<em>Bos primigenius</em>) domesticadas en el Próximo Oriente desde hace aproximadamente 10.500 años, según evidencia genética y arqueozoológica ({cite(C,"Bollongino et al., 2012")}).</p><h2>Características y usos</h2><p>Además de proporcionar carne, leche y cuero, los bovinos se empleaban en labores agrícolas, especialmente como animales de tiro. El buey es un macho castrado utilizado tradicionalmente para estos trabajos. En el contexto bíblico se menciona su uso en la trilla (Dt 25:4).</p>')
        s=before(s,'<h2>Etimología</h2>',f'<p>Las siete vacas gordas y las siete vacas flacas del sueño del faraón representan siete años de abundancia y siete de hambre ({gn("39","41-2","Gn 41:2–4")}, {gn("39","41-26","26–27")}).</p>')
        s=before(s,'<p>Ver también',f'<p>El término <em>pārāh</em> (פָּרָה) designa a la vaca ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        s=rep(s,'; 21:27; 32:5; Ex','; 15:9; 18:7-8; 21:27; 32:5; 41:2-4, 26-27; 47:17; Dt 25:4; Ex')
    else:
        dest,desc=aliases[slug];s=before(s,'<p>Ver <a href=',f'<p>{desc} ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        if slug=='carnero':
            s=rep(s,'<em>ayil</em>','<em>ʾayil</em>')
            s=s.replace('(*ayil*)','(*ʾayil*)')
    s=support(s,slug);a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure')]==[str(x) for x in b.select('details.p6-backlinks,figure')],slug
    totalp6+=len(b.select('[data-p6-backref]'))
    if slug in aliases:assert b.select_one(f'.entry-body a[href="../../../apendices/animales/{aliases[slug][0]}/index.html"]')
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    p.write_text(s)
idx=A/'index.html';s=idx.read_text();m=re.search(r'<a class="entry-row animales" data-search="([^"]*)" href="carnero/index.html">.*?</a>',s,re.S);assert m
row=m[0].replace('<em>ayil</em>','<em>ʾayil</em>').replace('data-search="'+m[1]+'"','data-search="'+m[1]+' ʾayil"')
assert row!=m[0];idx.write_text(s[:m.start()]+row+s[m.end():])
records=[
(G,'Daly, K. G., Maisano Delser, P., Mullin, V. E., Scheu, A., Mattiangeli, V., Teasdale, M. D., Hare, A. J., Burger, J., Pereira Verdugo, M., Collins, M. J., Kehati, R., Erek, C. M., Bar-Oz, G., Pompanon, F., Cumer, T., Çakirlar, C., Mohaseb, A. F., Decruyenaere, D., Davoudi, H., … Bradley, D. G. (2018). Ancient goat genomes reveal mosaic domestication in the Fertile Crescent. *Science, 361*(6397), 85–88. https://doi.org/10.1126/science.aas9411','Daly et al., 2018',['https://doi.org/10.1126/science.aas9411','https://pure.york.ac.uk/portal/en/publications/ancient-goat-genomes-reveal-mosaic-domestication-in-the-fertile-c/']),
(S,'Daly, K. G., Mullin, V. E., Hare, A. J., Halpin, Á., Mattiangeli, V., Teasdale, M. D., Rossi, C., Geiger, S., Krebs, S., Medugorac, I., Sandoval-Castellanos, E., Özbaşaran, M., Duru, G., Gülcür, S., Pöllath, N., Collins, M., Frantz, L., Vila, E., Zidarov, P., … Bradley, D. G. (2025). Ancient genomics and the origin, dispersal, and development of domestic sheep. *Science, 387*(6733), 492–497. https://doi.org/10.1126/science.adn2094','Daly et al., 2025',['https://doi.org/10.1126/science.adn2094','https://orca.cardiff.ac.uk/id/eprint/176192/']),
(C,'Bollongino, R., Burger, J., Powell, A., Mashkour, M., Vigne, J.-D., & Thomas, M. G. (2012). Modern taurine cattle descended from small number of Near-Eastern founders. *Molecular Biology and Evolution, 29*(9), 2101–2104. https://doi.org/10.1093/molbev/mss092','Bollongino et al., 2012',['https://doi.org/10.1093/molbev/mss092'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==309
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03c.4–7 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==312;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==309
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
    dest=f'../apendices/animales/{slug}/index.html'
    if not c.select_one(f'a[href="{dest}"]'):missing.append(f'<li><a href="{dest}">{names[slug]}</a></li>')
if missing:
    if det:
        cnt=len(det.select('li'))+len(missing);summary=det.summary.get_text(strip=True)
        summary=re.sub(r'\d+(?=\s*(?:referencia[s]?)?$)',str(cnt),summary)
        card=card.replace(str(det.summary),f'<summary>{summary}</summary>').replace('</ul></details>',''.join(missing)+'</ul></details>')
    else:card=card.replace('</article>',f'<details class="bib-uses"><summary>Fichas relacionadas · {len(missing)}</summary><ul>'+''.join(missing)+'</ul></details></article>')
    s=s[:m.start()]+card+s[m.end():]
s=rep(s,'<strong>309</strong> referencias','<strong>312</strong> referencias');s=rep(s,'>309 referencias</p>','>312 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==312;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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

assert totalp6==55,totalp6
print('RSV03C2',json.dumps({'fichas':3,'remisiones':4,'nuevas_fuentes':3,'catalogo':312,'asociaciones':10,'p6_preservados':totalp6,'enlaces_validos':True},ensure_ascii=False),flush=True)
