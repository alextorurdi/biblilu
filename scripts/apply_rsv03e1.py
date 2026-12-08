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
BDB='bib-brown-driver-briggs-1906-lexicon';Z='bib-zohary-1982-plants-of-the-bible-a';LAW='bib-lawrence-2017-adam-linnaeus-and-lexicography-the';K='bib-royal-botanic-gardens-s-f-plants-of-the-world-online';M='bib-musselman-2012-a-dictionary-of-bible-plants';KO='bib-koops-2012-each-according-to-its-kind';N='bib-noegel-1997-sex-sticks';F='bib-fao-ecocrop-tamarix-aphylla'
items={'alamo':[(N,'Noegel (1997)')],'encina':[],'platano-oriental':[],'tamarisco':[(BDB,'Brown, Driver y Briggs (1906)'),(K,'Royal Botanic Gardens, Kew (s. f.)'),(KO,'Koops (2012)'),(M,'Musselman (2012)'),(F,'FAO (s. f.)')]}
names={'alamo':'Álamo','encina':'Encina','platano-oriental':'Plátano oriental','tamarisco':'Tamarisco'}
totalp6=0
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='alamo':
        a=s.index('<h2>Identificación</h2>');b=s.index('<h2>Etimología</h2>',a)
        s=s[:a]+f'<h2>Identificación</h2><p>La identificación botánica del término hebreo <em>liḇneh</em> es discutida. Se ha relacionado tanto con el álamo blanco (<em>Populus alba</em>) como con el estoraque (<em>Styrax officinalis</em>). Algunos especialistas consideran que el término pudo designar especies diferentes según el contexto geográfico. En Génesis 30:37, BES 2026 utiliza la denominación «álamo».</p><p>Se conserva una reserva documental respecto de la atribución de las identificaciones específicas en {cite(Z,"Zohary (1982)")} y {cite(LAW,"Lawrence (2017)")}, pendiente de cotejo de la edición original.</p><h2>Características y usos</h2><p>El álamo blanco es un árbol caducifolio de crecimiento rápido, frecuente en terrenos húmedos y junto a cursos de agua. Su madera clara concuerda con la descripción de las ramas parcialmente descortezadas que utilizó Jacob. Esta concordancia no demuestra la identidad de la especie.</p><h2>Simbolismo</h2><p>El álamo no presenta un simbolismo bíblico recurrente. Sin embargo, en Génesis 30:37, su denominación hebrea participa en un juego de palabras relacionado con el color blanco y el nombre de Labán, reforzando literariamente el contraste entre este y Jacob ({cite(N,"Noegel, 1997")}).</p>'+s[b:]
        s=rep(s,'<p>Gn 30:37</p>','<p>Gn 30:37; Os 4:13.</p>')
    elif slug=='encina':
        s=rep(s,'<p>En Ezequiel 27:6 se menciona la utilización de la madera de las encinas de Basán para fabricar los remos de las embarcaciones de Tiro.</p>','')
        s=before(s,'<p>En Génesis 35:4',f'<p>Abram llegó a Siquem junto a la encina de More ({gn("12","12-6","Gn 12:6")}). Posteriormente se estableció junto a las encinas de Mamre ({gn("12","13-18","Gn 13:18")}; {gn("14","14-13","14:13")}), donde también se relata la aparición del Señor a Abraham ({gn("18","18-1","Gn 18:1")}).</p>')
        s=rep(s,'la encina de Palestina (Quercus calliprinos) y el roble del Tabor (Quercus ithaburensis)',f'la encina de Palestina (<em>Quercus coccifera</em>, que incluye <em>Quercus calliprinos</em> como sinónimo según {cite(K,"Plants of the World Online")}) y el roble del Tabor (<em>Quercus ithaburensis</em>)')
        s=rep(s,'(Pistacia palaestina o especies afines)','(<em>Pistacia terebinthus</em>, incluido su sinónimo <em>Pistacia palaestina</em> según Plants of the World Online, o especies afines)')
        s=before(s,'<h2>Simbolismo</h2>','<h2>Características y usos</h2><p>Las encinas y los robles proporcionaban sombra, madera resistente y combustible. Sus dimensiones y longevidad favorecieron su utilización como referencias geográficas y lugares de reunión. Ezequiel 27:6 menciona la madera de las encinas de Basán empleada para fabricar remos.</p>')
        s=rep(s,'lo que indica que designaban árboles diferentes.','lo que sugiere que se distinguían árboles diferentes, sin establecer una correspondencia botánica inequívoca para todos los pasajes.')
    elif slug=='platano-oriental':
        s=rep(s,'El árbol mencionado en estos pasajes se identifica generalmente con Platanus orientalis, especie presente en el antiguo Oriente Próximo.',f'El árbol mencionado en estos pasajes se identifica generalmente con <em>Platanus orientalis</em>, especie presente en el antiguo Oriente Próximo ({cite(K,"Plants of the World Online")}). Esta identificación es probable, no demostrable para cada episodio. Pertenece a la familia Platanaceae, sin relación botánica con los plátanos o bananos comestibles del género <em>Musa</em>.')
        s=before(s,'<h2>Simbolismo</h2>','<h2>Características y usos</h2><p>El plátano oriental es un árbol de gran porte y amplia copa, apreciado por la sombra que proporciona. Su corteza se desprende en placas, dejando zonas de distinta tonalidad. Esta característica resulta compatible con la descripción de las ramas utilizadas por Jacob en Génesis 30:37.</p>')
    else:
        s=rep(s,'Abraham plantó un tamarisco en Beerseba e invocó allí el nombre de Jehová, Dios eterno','Abraham plantó un árbol en Beerseba y allí adoró al Señor, el Dios eterno')
        s=before(s,'<h2>Identificación</h2>','<p>BES 2026 utiliza la denominación genérica «árbol» en Gn 21:33. El término hebreo <em>ʾēšel</em> se identifica habitualmente con un tamarisco.</p>')
        a=s.index('<h2>Identificación</h2>');b=s.index('<h2>Etimología</h2>',a)
        s=s[:a]+f'<h2>Identificación</h2><p><em>Tamarix aphylla</em>, un árbol de porte grande cuya distribución natural se extiende desde el Sáhara hasta la India ({cite(K,"Plants of the World Online")}), constituye una identificación plausible, sin que pueda atribuirse esta especie con certeza al árbol plantado por Abraham.</p><h2>Características y usos</h2><p>Los tamariscos presentan adaptaciones a ambientes secos y, en numerosas especies, a suelos salinos. El tamarisco de gran porte se utiliza para proporcionar sombra, proteger del viento y estabilizar terrenos arenosos ({cite(F,"FAO, s. f.")}).</p><h2>Simbolismo</h2><p>La plantación del árbol en Beerseba se sitúa en el contexto del pacto entre Abraham y Abimelec y de la invocación del Dios eterno. Puede interpretarse como una señal de permanencia y arraigo, aunque el texto no atribuye expresamente ese simbolismo al árbol.</p>'+s[b:]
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
records=[(F,'Organización de las Naciones Unidas para la Alimentación y la Agricultura. (s. f.). *Tamarix aphylla*. EcoCrop. Recuperado el 8 de diciembre de 2026, de https://ecocrop.apps.fao.org/ecocrop/srv/en/cropView?id=10274','FAO, s. f.',['https://ecocrop.apps.fao.org/ecocrop/srv/en/cropView?id=10274'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==318
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03e.1–4 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==319;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==318
for i,apa,label,urls in records:
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Historia y arqueología|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start();s=s[:start]+card+s[start:]
# Reuse existing records and append only missing reciprocal associations.
for ref in (BDB,K,KO,M,N):
    m=re.search(r'<article\b[^>]*\bid="'+ref+r'"[^>]*>.*?</article>',s,re.S);assert m,ref
    card=m[0];c=soup(card);det=c.select_one('.bib-uses');missing=[]
    for slug,refs in items.items():
        if not any(i==ref for i,l in refs):continue
        dest=f'../apendices/animales/{slug}/index.html'
        if not c.select_one(f'a[href="{dest}"]'):missing.append(f'<li><a href="{dest}">{names[slug]}</a></li>')
    if missing:
        if det:
            cnt=len(det.select('li'))+len(missing);summary=det.summary.get_text(strip=True)
            summary=re.sub(r'\d+(?=\s*(?:referencia[s]?)?$)',str(cnt),summary)
            card=card.replace(str(det.summary),f'<summary>{summary}</summary>').replace('</ul></details>',''.join(missing)+'</ul></details>')
        else:card=card.replace('</article>',f'<details class="bib-uses"><summary>Fichas relacionadas · {len(missing)}</summary><ul>'+''.join(missing)+'</ul></details></article>')
        s=s[:m.start()]+card+s[m.end():]
s=rep(s,'<strong>318</strong> referencias','<strong>319</strong> referencias');s=rep(s,'>318 referencias</p>','>319 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==319;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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

assert totalp6==4,totalp6
print('RSV03E1',json.dumps({'fichas':4,'nuevas_fuentes':1,'catalogo':319,'asociaciones':sum(map(len,items.values())),'retornos_p6':totalp6,'enlaces_validos':True},ensure_ascii=False),flush=True)
