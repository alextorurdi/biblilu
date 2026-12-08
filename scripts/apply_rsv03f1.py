#!/usr/bin/env python3
"""RSV-03f.1–4: approved cultivated plants and almond remisión."""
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
BDB='bib-brown-driver-briggs-1906-lexicon';K='bib-royal-botanic-gardens-s-f-plants-of-the-world-online';KO='bib-koops-2012-each-according-to-its-kind';S='bib-sanchez-perez-2019-almond-domestication';L='bib-langgut-garfinkel-2022-fruit-tree-cultivation';W='bib-weiss-zohary-2011-founder-crops'
items={'almendro':[(S,'Sánchez-Pérez et al. (2019)')],'almendra':[(BDB,'Brown, Driver y Briggs (1906)')],'higuera':[(L,'Langgut y Garfinkel (2022)'),(K,'Royal Botanic Gardens, Kew (s. f.)'),(BDB,'Brown, Driver y Briggs (1906)')],'lentejas':[(W,'Weiss y Zohary (2011)'),(K,'Royal Botanic Gardens, Kew (s. f.)'),(BDB,'Brown, Driver y Briggs (1906)')],'olivo':[(L,'Langgut y Garfinkel (2022)'),(K,'Royal Botanic Gardens, Kew (s. f.)'),(BDB,'Brown, Driver y Briggs (1906)')]}
names={'almendro':'Almendro','almendra':'Almendra','higuera':'Higuera','lentejas':'Lentejas','olivo':'Olivo'}
totalp6=0
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='almendro':
        s=rep(s,'El almendro mencionado en la Biblia se identifica generalmente con Prunus amygdalus, también conocido en la literatura botánica como Prunus dulcis y Amygdalus communis.',f'El almendro mencionado en la Biblia se identifica generalmente con <em>Prunus amygdalus</em>, nombre aceptado por {cite(K,"Plants of the World Online")}; <em>Prunus dulcis</em> y <em>Amygdalus communis</em> son sinónimos taxonómicos. No es posible determinar la variedad concreta de los árboles de Génesis.')
        s=before(s,'<h2>Simbolismo</h2>',f'<p>La selección de árboles de semillas dulces fue fundamental en su domesticación, pues las semillas amargas contienen compuestos cianogénicos. Los estudios genéticos han identificado una mutación relacionada con esa diferencia ({cite(S,"Sánchez-Pérez et al., 2019")}).</p><h2>Características y usos</h2><p>El almendro florece temprano, generalmente antes de que aparezcan las hojas. Su fruto es una drupa; la almendra comestible es la semilla situada dentro del endocarpio duro. Las semillas de variedades dulces se emplean como alimento y contienen abundantes lípidos.</p>')
    elif slug=='almendra':
        s=rep(s,'<h1>Almendra</h1>','<h1>Almendra<span class="living-title-secondary"><em>šāqēḏ</em></span></h1>')
        s=before(s,'<p>Ver <a href=',f'<p>Semilla del fruto del almendro, apreciada como alimento. El término hebreo <em>šāqēḏ</em> (שָׁקֵד) puede designar al árbol o su semilla; en Génesis 43:11 aparece en plural, <em>šəqēḏîm</em>, entre los productos que Jacob envió a Egipto ({cite(BDB,"Brown, Driver y Briggs, 1906")}).</p>')
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+f'<h2 data-rsv02-alias="true">Referencias</h2><p>{gn("41-46","43-11","Gn 43:11")}.</p>'+s[i:]
    elif slug=='higuera':
        s=rep(s,'cosieron hojas de higuera para hacerse delantales.','cosieron hojas de higuera y se hicieron ropa para cubrirse.')
        s=before(s,'<h2>Simbolismo</h2>',f'<p>El estudio de restos de madera carbonizada en Tel Tsaf, en el valle del Jordán, aporta evidencia interpretada como cultivo de higueras y olivos hace unos 7.000 años ({cite(L,"Langgut y Garfinkel, 2022")}).</p><h2>Características y usos</h2><p>La higuera común es un árbol caducifolio de hojas lobuladas. Sus higos son estructuras carnosas que contienen numerosas flores y frutos diminutos; se consumen frescos o secos, lo que permite conservarlos durante más tiempo.</p>')
    elif slug=='lentejas':
        s=rep(s,'El relato precisa que Jacob le dio pan y un guisado de lentejas.',f'El texto hebreo de {gn("25-19","25-34","Gn 25:34")} especifica que se trataba de un guiso de lentejas, aunque BES 2026 utiliza la denominación genérica «guiso».')
        s=rep(s,'La lenteja cultivada corresponde a <em>Lens culinaris</em>, especie domesticada en el antiguo Oriente Próximo.',f'La lenteja cultivada corresponde a <em>Vicia lens</em>, nombre aceptado por {cite(K,"Plants of the World Online")}, y conocida en la literatura agronómica por el sinónimo <em>Lens culinaris</em>.')
        s=before(s,'<h2>Simbolismo</h2>',f'<p>La lenteja formó parte de los primeros cultivos de leguminosas del Neolítico de Asia sudoccidental, junto a cereales como el trigo y la cebada ({cite(W,"Weiss y Zohary, 2011")}).</p><h2>Características y usos</h2><p>La planta produce vainas que contienen semillas comestibles. Las lentejas aportan proteínas vegetales y otros nutrientes, pueden almacenarse secas y se preparan en guisos. Como otras leguminosas, la planta puede fijar nitrógeno mediante su asociación con bacterias de las raíces.</p>')
    else:
        s=rep(s,'se consumen directamente o se utilizan para obtener aceite de oliva.','se consumen tras su preparación o se utilizan para obtener aceite de oliva.')
        s=rep(s,'El olivo cultivado en el antiguo Israel se identifica con <em>Olea europaea</em>, especie ampliamente distribuida por el Mediterráneo.',f'El olivo cultivado en el antiguo Israel se identifica con <em>Olea europaea</em>, especie ampliamente distribuida por el Mediterráneo, que comprende formas silvestres y cultivadas. No puede determinarse la variedad ni el carácter silvestre o cultivado del árbol de Gn 8:11.')
        s=before(s,'<h2>Simbolismo</h2>',f'<p>En Tel Tsaf, en el valle del Jordán, los restos de madera de olivo de hace unos 7.000 años aportan evidencia de su cultivo fuera de su distribución natural local ({cite(L,"Langgut y Garfinkel, 2022")}).</p><h2>Características y usos</h2><p>El olivo es perenne, longevo y resistente a la sequía. Las aceitunas se destinan al consumo tras su preparación o a la extracción de aceite, utilizado en la alimentación, la iluminación y las prácticas rituales. Su madera también puede aprovecharse.</p>')
    lis=''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug]);block='<h2>Bibliografía de apoyo</h2><ul>'+lis+'</ul>'
    if '<h2>Bibliografía de apoyo</h2>' in s:
        i=s.index('</ul>',s.index('<h2>Bibliografía de apoyo</h2>'));s=s[:i]+lis+s[i:]
    elif '<h2>Fichas relacionadas</h2>' in s:s=before(s,'<h2>Fichas relacionadas</h2>',block)
    else:
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+block+s[i:]
    a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure')]==[str(x) for x in b.select('details.p6-backlinks,figure')],slug
    totalp6+=len(b.select('[data-p6-backref]'))
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    if slug!='almendra':assert str(a.h1)==str(b.h1)
    p.write_text(s)
idx=A/'index.html';s=idx.read_text()
m=re.search(r'<a class="entry-row animales" data-search="([^"]*)" href="almendra/index.html">.*?</a>',s,re.S);assert m
row=m[0].replace('data-search="'+m[1]+'"','data-search="'+m[1]+' šāqēḏ"').replace('<strong>Almendra ','<strong>Almendra <small class="living-index-original"><em>šāqēḏ</em></small> ')
assert row!=m[0];idx.write_text(s[:m.start()]+row+s[m.end():])
records=[
(S,'Sánchez-Pérez, R., Pavan, S., Mazzeo, R., Moldovan, C., Aiese Cigliano, R., Del Cueto, J., Ricciardi, F., Lotti, C., Ricciardi, L., Dicenta, F., López-Marqués, R. L., & Møller, B. L. (2019). Mutation of a bHLH transcription factor allowed almond domestication. *Science, 364*(6445), 1095–1098. https://doi.org/10.1126/science.aav8197','Sánchez-Pérez et al., 2019',['https://doi.org/10.1126/science.aav8197','https://researchprofiles.ku.dk/en/publications/mutation-of-a-bhlh-transcription-factor-allowed-almond-domesticat/']),
(L,'Langgut, D., & Garfinkel, Y. (2022). 7000-year-old evidence of fruit tree cultivation in the Jordan Valley, Israel. *Scientific Reports, 12*, Article 7463. https://doi.org/10.1038/s41598-022-10743-6','Langgut y Garfinkel, 2022',['https://doi.org/10.1038/s41598-022-10743-6']),
(W,'Weiss, E., & Zohary, D. (2011). The Neolithic Southwest Asian founder crops: Their biology and archaeobotany. *Current Anthropology, 52*(S4), S237–S254. https://doi.org/10.1086/658367','Weiss y Zohary, 2011',['https://doi.org/10.1086/658367'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==320
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03f.1–4 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==323;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==320
for i,apa,label,urls in records:
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Historia y arqueología|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start();s=s[:start]+card+s[start:]
# Reuse existing records and append only missing reciprocal associations.
for ref in (BDB,K):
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
s=rep(s,'<strong>320</strong> referencias','<strong>323</strong> referencias');s=rep(s,'>320 referencias</p>','>323 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==323;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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

assert totalp6==2,totalp6
print('RSV03F1',json.dumps({'fichas':4,'remisiones':1,'nuevas_fuentes':3,'catalogo':323,'asociaciones':sum(map(len,items.values())),'retornos_p6':totalp6,'enlaces_validos':True},ensure_ascii=False),flush=True)
