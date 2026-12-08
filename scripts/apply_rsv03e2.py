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
BDB='bib-brown-driver-briggs-1906-lexicon';K='bib-royal-botanic-gardens-s-f-plants-of-the-world-online';KO='bib-koops-2012-each-according-to-its-kind';M='bib-musselman-2012-a-dictionary-of-bible-plants';Z='bib-zohary-1982-plants-of-the-bible-a';BEN='bib-benitez-2023-mandrake-medicine'
items={'cardo':[(BDB,'Brown, Driver y Briggs (1906)'),(K,'Royal Botanic Gardens, Kew (s. f.)')],'centaurea':[(BDB,'Brown, Driver y Briggs (1906)'),(K,'Royal Botanic Gardens, Kew (s. f.)')],'mandragora':[(BEN,'Benítez et al. (2023)')],'zarzal':[(BDB,'Brown, Driver y Briggs (1906)'),(KO,'Koops (2012)')],'matorral':[(BDB,'Brown, Driver y Briggs (1906)')]}
names={'cardo':'Cardo','centaurea':'Espino','mandragora':'Mandrágora','zarzal':'Arbustos','matorral':'Matorral'}
totalp6=0
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='cardo':
        s=s.replace('qôts','qôṣ').replace('>Centáurea</a>','>Espino</a>')
        s=before(s,'<h2>Identificación</h2>','<p>En Oseas 10:8, los cardos y espinos aparecen creciendo sobre los altares abandonados.</p>')
        s=before(s,'<h2>Simbolismo</h2>','<h2>Características y usos</h2><p>Los cardos comprenden diversas plantas herbáceas, generalmente provistas de estructuras espinosas. Algunas especies colonizan terrenos alterados y campos agrícolas, donde pueden competir con los cultivos por el agua, la luz y los nutrientes.</p>')
        s=before(s,'<p>Ver también',f'<p>La voz <em>dardar</em> aparece únicamente en Gn 3:18 y Os 10:8, en ambos casos junto a <em>qôṣ</em>; su identificación botánica exacta es incierta ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        s=rep(s,'>Gn 3:17-18</a>.</p>','>Gn 3:17-18</a>; Os 10:8.</p>')
    elif slug=='centaurea':
        s=s.replace('Centáurea','Espino').replace('qôts','qôṣ')
        a=s.index('<div class="entry-body animales">')+len('<div class="entry-body animales">');b=s.index('<h2>Hechos bíblicos</h2>',a)
        # Preserve any existing illustration; replace only introductory prose.
        i=s.index('<p>Nombre aplicado',a);s=s[:i]+'<p>Denominación general de plantas provistas de espinas, pertenecientes a distintos grupos botánicos. Algunas crecen espontáneamente en campos y terrenos alterados.</p>'+s[b:]
        a=s.index('<h2>Identificación</h2>');b=s.index('<h2>Simbolismo</h2>',a)
        s=s[:a]+f'<h2>Identificación</h2><p>El término hebreo designa genéricamente espinos o plantas espinosas ({cite(BDB,"Brown, Driver y Briggs, 1906")}). Entre las especies regionales que pueden ilustrar esta denominación se encuentran <em>Centaurea iberica</em> y <em>Centaurea solstitialis</em>, sin que pueda identificarse inequívocamente ninguna de ellas con la planta de Génesis 3:18 ({cite(K,"Plants of the World Online")}).</p><h2>Características y usos</h2><p>Las plantas espinosas presentan estructuras que pueden dificultar el consumo por los herbívoros. Su proliferación en campos de cultivo y terrenos abandonados ayuda a comprender las imágenes bíblicas de adversidad agrícola y abandono.</p>'+s[b:]
        s=rep(s,'que la Reina-Valera 1960 traduce como «cardos».','que BES 2026 traduce como «cardos».')
    elif slug=='mandragora':
        s=rep(s,'El botánico Michael <a href="../../../bibliografia/index.html#bib-zohary-1982-plants-of-the-bible-a">Zohary (1982</a>) cuestiona la identificación de la planta mencionada en Génesis debido a la ausencia de mandrágoras en Mesopotamia, donde transcurre el relato. Por tanto, aunque la identificación tradicional es plausible, no puede considerarse definitiva.',f'La distribución conocida de estas plantas no permite determinar con seguridad qué especie encontró Rubén. Se conserva la reserva geográfica atribuida a {cite(Z,"Zohary (1982)")}, pendiente de cotejo de la edición original; no demuestra la ausencia histórica absoluta de mandrágoras en Mesopotamia. La identificación tradicional es plausible, no definitiva.')
        s=before(s,'<h2>Simbolismo</h2>',f'<h2>Características y usos</h2><p>La mandrágora es una planta herbácea perenne con hojas dispuestas en roseta y frutos carnosos. En diversas tradiciones antiguas se le atribuyeron propiedades medicinales, afrodisíacas y relacionadas con la fertilidad. Sin embargo, estas creencias no demuestran su eficacia para favorecer la concepción. La planta contiene alcaloides tóxicos y su consumo puede provocar intoxicaciones graves ({cite(BEN,"Benítez et al., 2023")}).</p>')
        s=s.replace('supuestas propiedades..','supuestas propiedades.')
    elif slug=='zarzal':
        # Do not change image captions or other protected attributes.
        s=rep(s,'<h1>Zarzal<span','<h1>Arbustos<span') if '<h1>Zarzal<span' in s else s
        s=s.replace('<title>Zarzal','<title>Arbustos').replace('səḇāḵ','səḇaḵ')
        s=rep(s,'en un zarzal.','entre los arbustos.')
        a=s.index('<h2>Identificación</h2>');b=s.index('<h2>Simbolismo</h2>',a)
        s=s[:a]+f'<h2>Identificación</h2><p>El término hebreo <em>səḇaḵ</em> designa una espesura o conjunto de ramas entrelazadas ({cite(BDB,"Brown, Driver y Briggs, 1906")}). No implica necesariamente la presencia de zarzas ni permite determinar una especie vegetal concreta en {gn("20","22-13","Génesis 22:13")}.</p><p>Debe distinguirse de la zarza ardiente de Éxodo 3:2, para la que se utiliza un término hebreo diferente, <em>səneh</em>.</p><h2>Características y usos</h2><p>Las espesuras de arbustos pueden constituir obstáculos naturales debido a la densidad de sus ramas y, en algunas especies, a la presencia de espinas. Esta característica resulta compatible con el relato del carnero cuyos cuernos quedaron atrapados entre los arbustos.</p>'+s[b:]
        s=rep(s,'el zarzal forma parte','la espesura de arbustos forma parte')
    else:
        s=s.replace('<em>sebak</em>','<em>səḇaḵ</em>').replace('>Zarzal</a>','>Arbustos</a>')
        s=before(s,'<p>Ver <a href=',f'<p>Formación de vegetación arbustiva que puede presentar ramas densamente entrelazadas. El término hebreo empleado en Génesis 22:13 describe una espesura, sin identificar una especie botánica concreta ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+f'<h2 data-rsv02-alias="true">Referencias</h2><p>{gn("20","22-13","Gn 22:13")}.</p>'+s[i:]
    lis=''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug])
    if '<h2>Bibliografía de apoyo</h2>' in s:
        i=s.index('</ul>',s.index('<h2>Bibliografía de apoyo</h2>'));s=s[:i]+lis+s[i:]
    else:
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+'<h2>Bibliografía de apoyo</h2><ul>'+lis+'</ul>'+s[i:]
    a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure')]==[str(x) for x in b.select('details.p6-backlinks,figure')],slug
    totalp6+=len(b.select('[data-p6-backref]'))
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    p.write_text(s)
# Preserve all 46 routes and prior search text, reorder visible rows only.
import unicodedata
idx=A/'index.html';s=idx.read_text()
pattern=r'<a class="entry-row animales" data-search="([^"]*)" href="([^"]+)">.*?</a>'
matches=list(re.finditer(pattern,s,re.S));assert len(matches)==46
rows=[]
for m in matches:
    row=m[0];slug=m[2].split('/')[0]
    if slug in ('centaurea','zarzal','matorral'):
        new={'centaurea':('Centáurea','Espino','qôts','qôṣ',' espino qôṣ'),'zarzal':('Zarzal','Arbustos','səḇāḵ','səḇaḵ',' arbustos səḇaḵ'),'matorral':('Zarzal','Arbustos','sebak','səḇaḵ',' səḇaḵ')}[slug]
        row=row.replace('>'+new[0]+' ','>'+new[1]+' ').replace('Ver '+new[0],'Ver '+new[1]).replace('<em>'+new[2]+'</em>','<em>'+new[3]+'</em>')
        row=row.replace('data-search="'+m[1]+'"','data-search="'+m[1]+new[4]+'"')
    label=soup(row).select_one('strong').contents[0].strip()
    key=''.join(c for c in unicodedata.normalize('NFD',label.casefold()) if not unicodedata.combining(c))
    rows.append((key,row))
# Replace rows in original positions, preserving inter-row whitespace.
out=[];pos=0
for m,(_,row) in zip(matches,sorted(rows)):
    out.append(s[pos:m.start()]);out.append(row);pos=m.end()
out.append(s[pos:]);idx.write_text(''.join(out))
records=[(BEN,'Benítez, G., Leonti, M., Böck, B., Vulfsons, S., & Dafni, A. (2023). The rise and fall of mandrake in medicine. *Journal of Ethnopharmacology, 303*, Article 115874. https://doi.org/10.1016/j.jep.2022.115874','Benítez et al., 2023',['https://doi.org/10.1016/j.jep.2022.115874','https://pubmed.ncbi.nlm.nih.gov/36395976/'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==319
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03e.5–9 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==320;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==319
for i,apa,label,urls in records:
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Historia y arqueología|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start();s=s[:start]+card+s[start:]
# Reuse existing records and append only missing reciprocal associations.
for ref in (BDB,K,KO):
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
s=rep(s,'<strong>319</strong> referencias','<strong>320</strong> referencias');s=rep(s,'>319 referencias</p>','>320 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==320;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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
print('RSV03E2',json.dumps({'fichas':4,'remisiones':1,'nuevas_fuentes':1,'catalogo':320,'asociaciones':sum(map(len,items.values())),'retornos_p6':totalp6,'enlaces_validos':True},ensure_ascii=False),flush=True)
