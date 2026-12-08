#!/usr/bin/env python3
"""RSV-03f.5–7: approved wheat, grapevine and vineyard."""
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
BDB='bib-brown-driver-briggs-1906-lexicon';K='bib-royal-botanic-gardens-s-f-plants-of-the-world-online';W='bib-weiss-zohary-2011-founder-crops';DO='bib-dong-2023-grapevine-domestications';MC='bib-mcgovern-2017-neolithic-wine-georgia'
items={'trigo':[(W,'Weiss y Zohary (2011)')],'vid':[(DO,'Dong et al. (2023)'),(MC,'McGovern et al. (2017)'),(BDB,'Brown, Driver y Briggs (1906)'),(K,'Royal Botanic Gardens, Kew (s. f.)')],'vina':[(BDB,'Brown, Driver y Briggs (1906)')]}
names={'trigo':'Trigo','vid':'Vid','vina':'Viña'}
totalp6=0
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='trigo':
        s=rep(s,'poblaciones de la región..','poblaciones de la región.')
        s=rep(s,'siete espigas llenas y hermosas que eran devoradas por otras siete espigas menudas y marchitas','siete espigas llenas y buenas que eran devoradas por otras siete espigas delgadas y secas por el viento del oriente')
        a=s.index('<h2>Identificación</h2>');b=s.index('<h2>Simbolismo</h2>',a)
        s=s[:a]+f'<h2>Identificación</h2><p>El término hebreo parece designar genéricamente a distintas especies de trigo cultivadas en el antiguo Oriente Próximo. El trigo fue uno de los primeros cultivos del Neolítico de Asia sudoccidental. Entre los primeros trigos domesticados se encuentran la escaña (<em>Triticum monococcum</em>) y el trigo emmer (<em>Triticum turgidum</em> subsp. <em>dicoccum</em>). Posteriormente se cultivaron también trigos de grano desnudo, como el trigo duro y el trigo común ({cite(W,"Weiss y Zohary, 2011")}).</p><p>Entre los tipos documentados arqueológicamente se encuentran:</p><ul><li>Escaña (<em>Triticum monococcum</em>).</li><li>Emmer o trigo de dos granos (<em>Triticum turgidum</em> subsp. <em>dicoccum</em>), ampliamente cultivado en Egipto y el Levante.</li><li>Trigo duro (<em>Triticum turgidum</em> subsp. <em>durum</em>).</li><li>Trigo común (<em>Triticum aestivum</em>), especialmente adecuado para elaborar pan.</li></ul><p>Los estudios arqueobotánicos documentan diversos tipos de trigo en el antiguo Oriente Próximo. No es posible determinar cuál se menciona en Génesis 30:14.</p><h2>Características y usos</h2><p>El trigo es un cereal anual cuyos granos se desarrollan en espigas. Tras la siega, la trilla y el aventado permiten separar el grano de buena parte de sus envolturas e impurezas. Los trigos vestidos requieren además un descascarillado, a diferencia de los trigos desnudos. Los granos pueden almacenarse secos y molerse para obtener harina, utilizada principalmente en la preparación de pan.</p>'+s[b:]
        s=rep(s,'<p>Materiales</p>','')
        s=rep(s,'<p>Fichas nuevas 074–088 · Borradores de Génesis · Pendientes de aprobación de su redacción.</p>','')
    elif slug=='vid':
        s=before(s,'<p>Posteriormente, la vid y sus frutos',f'<p>El copero del faraón soñó con una vid de tres ramas que produjo racimos de uvas maduras; en el sueño exprimió las uvas en la copa del faraón ({gn("39","40-9","Gn 40:9–11")}). En las palabras de Jacob sobre Judá, la vid y el vino aparecen como imágenes de abundancia ({gn("47-27","49-11","Gn 49:11–12")}).</p>')
        s=rep(s,'<p>Su cultivo requiere atención y trabajo, especialmente en la poda, el cuidado de los sarmientos y la protección de los frutos.</p>',f'<p>Los estudios genéticos de {cite(DO,"Dong et al. (2023)")} proponen dos procesos de domesticación de la vid, desarrollados aproximadamente hace 11.000 años en Asia occidental y el Cáucaso. La posterior difusión y el cruzamiento con poblaciones silvestres contribuyeron a la diversidad de variedades cultivadas.</p>')
        s=before(s,'<h2>Simbolismo</h2>',f'<h2>Características y usos</h2><p>La vid es una planta trepadora de tallos leñosos que produce frutos agrupados en racimos. Su cultivo requiere labores de poda y cuidado de los sarmientos. Las uvas se consumen frescas, desecadas como pasas o se utilizan para elaborar vino.</p><p>Los análisis químicos de recipientes cerámicos neolíticos de Georgia han aportado evidencia de elaboración de vino de uva hacia el 6000–5800 a. C. ({cite(MC,"McGovern et al., 2017")}).</p>')
        s=rep(s,'; Nm 13:23; Dt 8:8; Is 5:1-7; Jn 15:1-8.</p>','; 40:9-11; 49:11-12; Nm 13:23; Dt 8:8; Is 5:1-7; Jn 15:1-8.</p>')
    else:
        s=before(s,'<p>Ver <a href=',f'<p>Terreno dedicado al cultivo de vides. El término hebreo <em>kerem</em> (כֶּרֶם) designa habitualmente un viñedo ({cite(BDB,"Brown, Driver y Briggs, 1906")}). En Génesis 9:20 se emplea para describir la plantación realizada por Noé después del Diluvio.</p>')
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+f'<h2 data-rsv02-alias="true">Referencias</h2><p>{gn("6","9-20","Gn 9:20")}.</p>'+s[i:]
    lis=''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug]);block='<h2>Bibliografía de apoyo</h2><ul>'+lis+'</ul>'
    if '<h2>Bibliografía de apoyo</h2>' in s:
        i=s.index('</ul>',s.index('<h2>Bibliografía de apoyo</h2>'));s=s[:i]+lis+s[i:]
    elif '<h2>Fichas relacionadas</h2>' in s:s=before(s,'<h2>Fichas relacionadas</h2>',block)
    else:
        i=s.index('</div>',s.index('<div class="entry-body animales">'));s=s[:i]+block+s[i:]
    a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure,h1')]==[str(x) for x in b.select('details.p6-backlinks,figure,h1')],slug
    totalp6+=len(b.select('[data-p6-backref]'))
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    p.write_text(s)
records=[
(DO,'Dong, Y., Duan, S., Xia, Q., Liang, Z., Dong, X., Margaryan, K., Musayev, M., Goryslavets, S., Zdunić, G., Bert, P.-F., Lacombe, T., Maul, E., Nick, P., Bitskinashvili, K., Bisztray, G. D., Drori, E., De Lorenzis, G., Cunha, J., Popescu, C. F., … Chen, W. (2023). Dual domestications and origin of traits in grapevine evolution. *Science, 379*(6635), 892–901. https://doi.org/10.1126/science.add8655','Dong et al., 2023',['https://doi.org/10.1126/science.add8655','https://publikationen.bibliothek.kit.edu/1000156901']),
(MC,'McGovern, P., Jalabadze, M., Batiuk, S., Callahan, M. P., Smith, K. E., Hall, G. R., Kvavadze, E., Maghradze, D., Rusishvili, N., Bouby, L., Failla, O., Cola, G., Mariani, L., Boaretto, E., Bacilieri, R., This, P., Wales, N., & Lordkipanidze, D. (2017). Early Neolithic wine of Georgia in the South Caucasus. *Proceedings of the National Academy of Sciences, 114*(48), E10309–E10318. https://doi.org/10.1073/pnas.1714728114','McGovern et al., 2017',['https://doi.org/10.1073/pnas.1714728114','https://pure.york.ac.uk/portal/en/publications/early-neolithic-wine-of-georgia-in-the-south-caucasus/'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==323
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03f.5–7 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==325;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==323
for i,apa,label,urls in records:
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Historia y arqueología|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start();s=s[:start]+card+s[start:]
# Reuse existing records and append only missing reciprocal associations.
for ref in (BDB,K,W):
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
s=rep(s,'<strong>323</strong> referencias','<strong>325</strong> referencias');s=rep(s,'>323 referencias</p>','>325 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==325;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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
print('RSV03F2',json.dumps({'fichas':2,'remisiones':1,'nuevas_fuentes':2,'catalogo':325,'asociaciones':sum(map(len,items.values())),'retornos_p6':totalp6,'enlaces_validos':True},ensure_ascii=False),flush=True)
