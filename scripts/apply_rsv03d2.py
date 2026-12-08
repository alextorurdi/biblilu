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
BDB='bib-brown-driver-briggs-1906-lexicon';H='bib-hope-2005-all-creatures-great-and-small';K='bib-keil-delitzsch-1866-pentateuch';RY='bib-ryken-l-wilhoit-1998-71';CR='bib-cornell-common-raven';CP='bib-cornell-rock-pigeon';BI='bib-birdlife-2019-streptopelia-turtur';BT='bib-biton-2021-snake-human-interactions'
items={'aves-de-rapina':[(BDB,'Brown, Driver y Briggs (1906)')],'cuervo':[(CR,'Cornell Lab of Ornithology (s. f.-a)'),(BDB,'Brown, Driver y Briggs (1906)'),(H,'Hope (2005)'),(K,'Keil y Delitzsch (1866)')],'paloma':[(CP,'Cornell Lab of Ornithology (s. f.-b)'),(BDB,'Brown, Driver y Briggs (1906)')],'palomino':[(BDB,'Brown, Driver y Briggs (1906)')],'tortola':[(BI,'BirdLife International (2019)'),(BDB,'Brown, Driver y Briggs (1906)')],'serpiente-natural':[(BT,'Biton et al. (2021)'),(BDB,'Brown, Driver y Briggs (1906)'),(RY,'Ryken, Wilhoit y Longman (1998)')]}
names={'aves-de-rapina':'Aves de rapiña','cuervo':'Cuervo','paloma':'Paloma','palomino':'Pichón','tortola':'Tórtola','serpiente-natural':'Serpiente'}
totalp6=0
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='aves-de-rapina':
        s=before(s,'<h2>Identificación</h2>',f'<p>En el sueño del copero y el panadero, Génesis 40:17, 19 menciona aves, sin especificar que sean rapaces.</p>')
        s=rep(s,'sin identificar necesariamente una especie concreta.','sin identificar necesariamente una especie concreta ni corresponder a un orden zoológico determinado.')
        s=before(s,'<p>Estos animales presentan',f'<p>En Génesis 15:11 no puede determinarse si se trataba de buitres, águilas u otras aves que aprovechan carroña ({cite(BDB,"Brown, Driver y Briggs, 1906")}). Los ejemplos anteriores son ilustrativos.</p><h2>Características y usos</h2><p>Las rapaces presentan adaptaciones al tipo de alimentación de cada especie. Muchas capturan presas mediante sus garras y pico curvado; otras, como los buitres, consumen principalmente carroña. En los ecosistemas contribuyen al control de presas y a la eliminación de cadáveres.</p>')
        s=rep(s,'Algunas, como el halcón peregrino, han mostrado signos de recuperación gracias a programas de conservación.','El estado de conservación depende de la especie y de la región.')
    elif slug=='cuervo':
        a=s.index('<p>Algunos estudiosos creen');b=s.index('<p>En la Ley de Moisés',a)
        s=s[:a]+f'<p>Según una interpretación de {cite(K,"Keil y Delitzsch (1866)")}, el cuervo pudo hallar alimento en cadáveres flotantes y posarse en lugares que ya habían emergido. Génesis no especifica dónde se alimentó ni dónde descansó.</p>'+s[b:]
        s=before(s,'<h2>Simbolismo</h2>',f'<p>Para el alcance de la denominación bíblica, véanse {cite(BDB,"Brown, Driver y Briggs (1906)")} y {cite(H,"Hope (2005)")}.</p><h2>Características y usos</h2><p>Los cuervos presentan una alimentación oportunista y omnívora que puede incluir carroña, pequeños animales y materia vegetal. El cuervo grande puede anidar en árboles y paredes rocosas, según el hábitat ({cite(CR,"Cornell Lab of Ornithology, s. f.-a")}).</p>')
    elif slug=='paloma':
        s=before(s,'<p>Las palomas también aparecen',f'<p>En el pacto con Abraham, Dios pidió una tórtola y un pichón ({gn("15","15-9","Gn 15:9")}). Este episodio precede a las disposiciones levíticas.</p>')
        s=before(s,'<h2>Simbolismo</h2>',f'<h2>Características y usos</h2><p>Las palomas suelen alimentarse de semillas y otros recursos vegetales. La paloma bravía aprovecha cavidades o repisas rocosas para anidar; sus formas domésticas conviven desde antiguo con las poblaciones humanas ({cite(CP,"Cornell Lab of Ornithology, s. f.-b")}).</p>')
        s=before(s,'<p>Ver también',f'<p>El hebreo <em>gôzāl</em> (גּוֹזָל) significa cría de ave; BES 2026 lo traduce como pichón en Gn 15:9, mientras que Dt 32:11 lo aplica a las crías del águila ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        s=s.replace('>Palomino</a>','>Pichón</a>')
        s=rep(s,'; Lv 5:7; 12:8; Cant','; 15:9; Dt 32:11; Lv 5:7; 12:8; Cant')
    elif slug=='palomino':
        s=s.replace('Palomino','Pichón').replace('ben yonah','gôzāl, ben-yônāh')
        s=before(s,'<p>Ver <a href=',f'<p>Cría de ave; en Génesis 15:9 se traduce como pichón el hebreo <em>gôzāl</em> (גּוֹזָל), voz que no designa exclusivamente a las crías de paloma. En las ofrendas levíticas aparece la expresión <em>ben-yônāh</em> (בֶּן־יוֹנָה), literalmente «hijo de paloma», habitualmente en plural ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+f'<h2 data-rsv02-alias="true">Referencias</h2><p>{gn("15","15-9","Gn 15:9")}; Dt 32:11; Lv 1:14.</p>'+s[i:]
    elif slug=='tortola':
        s=rep(s,'Su uso como ofrenda en los sacrificios estaba especialmente permitido para personas de recursos limitados, según la Ley de Moisés (Lv 1:14; 5:7).',f'En el pacto con Abraham, Dios pidió una tórtola y un pichón ({gn("15","15-9","Gn 15:9")}). La Ley de Moisés permitía ofrendas de aves (Lv 1:14) y contemplaba alternativas para las personas de recursos limitados (Lv 5:7; 12:8).')
        a=s.index('<p>La tórtola común');b=s.index('<h2>Simbolismo</h2>',a)
        s=s[:a]+f'<p>La tórtola común (<em>Streptopelia turtur</em>) es una identificación plausible del hebreo <em>tôr</em>, sin que pueda asignarse una especie concreta a todos los pasajes.</p><h2>Características y usos</h2><p>La tórtola común se alimenta principalmente de semillas y realiza migraciones estacionales. En Cant 2:12, su canto se asocia a la llegada de la estación favorable; en Jer 8:7 se alude a su conocimiento de los tiempos de migración.</p><p><strong>Estado de conservación.</strong> La evaluación mundial de {cite(BI,"BirdLife International (2019)")} clasifica a la tórtola común como Vulnerable, por pérdida de hábitat, disminución de recursos alimentarios y presión cinegética. Esta categoría corresponde a la especie, no a todas las tórtolas.</p>'+s[b:]
        s=rep(s,'En la cultura hebrea, la tórtola era símbolo de humildad y pureza, frecuentemente asociada con el sacrificio ritual.','La tórtola aparece asociada al sacrificio ritual y a las ofrendas de purificación.')
        s=rep(s,'<p>Lv 1:14; 5:7; 12:8; Lc 2:24.</p>','<p>Gn 15:9; Lv 1:14; 5:7; 12:8; Cant 2:12; Jer 8:7; Lc 2:24.</p>')
    else:
        s=rep(s,'las serpientes aparecen entre los animales creados por Dios. Sin embargo, el término hebreo empleado en este pasaje es','BES 2026 menciona los «animales que se arrastran», sin identificar específicamente a las serpientes. El término hebreo empleado es')
        s=rep(s,'la RVR60 utiliza la palabra «serpientes» para traducir','BES 2026 utiliza «animales que se arrastran» para traducir')
        s=before(s,'<h2>Simbolismo</h2>',f'<h2>Identificación</h2><p>El hebreo <em>nāḥāš</em> (נָחָשׁ) es una denominación general de serpiente, no de una especie determinada. En Gn 49:17 aparece también <em>šəfîfōn</em> (שְׁפִיפֹן), traducido como víbora; se ha relacionado con víboras del género <em>Cerastes</em>, pero la identificación exacta es incierta ({cite(BDB,"Brown, Driver y Briggs, 1906")}). El registro arqueozoológico del Levante documenta diversas serpientes desde la prehistoria ({cite(BT,"Biton et al., 2021")}); esto no permite identificar la especie aludida por Jacob.</p><h2>Características y usos</h2><p>Las serpientes son reptiles carnívoros con el cuerpo alargado y sin extremidades externas funcionales. Capturan presas de diversos tamaños según la especie; algunas poseen veneno, mientras que otras no representan un peligro comparable para las personas. Su diversidad de comportamientos y adaptaciones ayuda a contextualizar las imágenes bíblicas de peligro y prudencia.</p>')
    lis=''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug]);block='<h2>Bibliografía de apoyo</h2><ul>'+lis+'</ul>'
    if '<h2>Fichas relacionadas</h2>' in s:s=before(s,'<h2>Fichas relacionadas</h2>',block)
    else:
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+block+s[i:]
    a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure')]==[str(x) for x in b.select('details.p6-backlinks,figure')],slug
    totalp6+=len(b.select('[data-p6-backref]'))
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    p.write_text(s)
idx=A/'index.html';s=idx.read_text()
m=re.search(r'<a class="entry-row animales" data-search="([^"]*)" href="palomino/index.html">.*?</a>',s,re.S);assert m
row=m[0].replace('>Palomino ','>Pichón ').replace('<em>ben yonah</em>','<em>gôzāl, ben-yônāh</em>').replace('data-search="'+m[1]+'"','data-search="'+m[1]+' pichón pichon gôzāl ben-yônāh"')
s=s[:m.start()]+s[m.end():];s=before(s,re.search(r'<a class="entry-row animales" data-search="[^"]*" href="platano-oriental/index.html">',s)[0],row)
idx.write_text(s)
records=[
(CR,'Cornell Lab of Ornithology. (s. f.-a). *Common Raven: Life history*. All About Birds. Recuperado el 8 de diciembre de 2026, de https://www.allaboutbirds.org/guide/Common_Raven/lifehistory','Cornell Lab of Ornithology, s. f.-a',['https://www.allaboutbirds.org/guide/Common_Raven/lifehistory']),
(CP,'Cornell Lab of Ornithology. (s. f.-b). *Rock Pigeon: Life history*. All About Birds. Recuperado el 8 de diciembre de 2026, de https://www.allaboutbirds.org/guide/Rock_Pigeon/lifehistory','Cornell Lab of Ornithology, s. f.-b',['https://www.allaboutbirds.org/guide/Rock_Pigeon/lifehistory']),
(BI,'BirdLife International. (2019). Streptopelia turtur. *The IUCN Red List of Threatened Species 2019*, e.T22690419A154373407. https://doi.org/10.2305/IUCN.UK.2019-3.RLTS.T22690419A154373407.en','BirdLife International, 2019',['https://doi.org/10.2305/IUCN.UK.2019-3.RLTS.T22690419A154373407.en','https://datazone.birdlife.org/species/factsheet/european-turtle-dove-streptopelia-turtur']),
(BT,'Biton, R., Bailon, S., Birkenfeld, M., Bridault, A., Khalaily, H., Valla, F. R., & Rabinovich, R. (2021). The anurans and squamates assemblage from Final Natufian Eynan (Ain Mallaha, Israel) with an emphasis on snake-human interactions. *PLOS ONE, 16*(2), e0247283. https://doi.org/10.1371/journal.pone.0247283','Biton et al., 2021',['https://doi.org/10.1371/journal.pone.0247283'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==314
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03d.5–10 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==318;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==314
for i,apa,label,urls in records:
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Historia y arqueología|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start();s=s[:start]+card+s[start:]
# Reuse existing records and append only missing reciprocal associations.
for ref in (BDB,H,K,RY):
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
s=rep(s,'<strong>314</strong> referencias','<strong>318</strong> referencias');s=rep(s,'>314 referencias</p>','>318 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==318;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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
print('RSV03D2',json.dumps({'fichas':5,'remisiones':1,'nuevas_fuentes':4,'catalogo':318,'asociaciones':sum(map(len,items.values())),'retornos_p6':totalp6,'enlaces_validos':True},ensure_ascii=False),flush=True)
