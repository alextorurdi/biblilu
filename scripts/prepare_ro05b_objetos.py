#!/usr/bin/env python3
"""RO-05b: apply approved bibliographic changes; preserve graphics and Bible links."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,unicodedata,subprocess
from collections import defaultdict
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'; DIR=DOCS/'apendices/objetos'; ED=ROOT/'editorial/ro-objetos'
catpath=ROOT/'data/bibliography_apa7.json'; bibpath=DOCS/'bibliografia/index.html'
cat=json.loads(catpath.read_text()); entries={e['id']:e for e in cat['entries']}
assert len(entries)==cat['total']==289
inventory=json.loads((ED/'ro05a-inventario.json').read_text())
assert len(inventory['fuentes'])==39
def idp(prefix):
    matches=[k for k in entries if k.startswith('bib-'+prefix)]
    assert len(matches)==1,(prefix,matches)
    return matches[0]
def e(s):return html.escape(s,quote=True)
def soup(h):return BeautifulSoup(h,'html.parser')
def link(k,label):return f'<a href="../../../bibliografia/index.html#{k}">{e(label)}</a>'
def ext(url,label):return f'<a href="{e(url)}" rel="noopener noreferrer" target="_blank">{e(label)}</a>'
def get(prefix):return idp(prefix)
bdb=get('brown-driver-briggs-1906');met=get('metropolitan-museum-of-art-s-f');net=get('biblical-studies-press-2005-net')
noonan=get('noonan-2019');cohen=get('cohen-1978');shoq=get('ter-haar-romeny-de-hoop-2026-shoqet')
turner=get('turner-1993');wolde=get('van-wolde-2013')
new=[
('bib-ter-haar-romeny-de-hoop-2026-rahat','Ter Haar Romeny, B., & De Hoop, R. (2026a, 31 de marzo). *רַהַט rahaṭ – Drinking-trough* [Trabajo en desarrollo]. Semantics of Ancient Hebrew Database. https://sahd-online.com/words/rahat/','Ter Haar Romeny y De Hoop, 2026a',['Lenguas y lexicografía','Objetos'],['https://sahd-online.com/words/rahat/']),
('bib-wilson-wright-2023-out-of-egypt','Wilson-Wright, A. M. (2023). Out of Egypt: Lexicographic evidence for Egyptian influence on West Semitic and Israelite administrative and scribal practice. In E. Eshel & M. Langlois (Eds.), *The scribe in the biblical world: A bridge between scripts, languages and cultures* (pp. 163–182). De Gruyter.','Wilson-Wright, 2023',['Lenguas y lexicografía','Objetos'],['https://www.academia.edu/98752243/Out_of_Egypt_Lexicographic_Evidence_for_Egyptian_Influence_on_West_Semitic_and_Israelite_Administrative_and_Scribal_Practice']),
('bib-ben-dor-evian-2025-yavneh-yam','Ben-Dor Evian, S., Yasur-Landau, A., Finkelstein, I., Edrey, M., & Itach, G. (2025). A monumental burial complex from an Amarna-age port at Yavneh-Yam, Israel. *Antiquity, 99*(408), Article e55. https://doi.org/10.15184/aqy.2025.10204','Ben-Dor Evian et al., 2025',['Historia y arqueología','Objetos'],['https://doi.org/10.15184/aqy.2025.10204']),
('bib-faust-bunimovitz-2008-judahite-rock-cut-tomb','Faust, A., & Bunimovitz, S. (2008). The Judahite rock-cut tomb: Family response at a time of change. *Israel Exploration Journal, 58*(2), 150–170.','Faust y Bunimovitz, 2008',['Historia y arqueología','Objetos'],['https://cris.tau.ac.il/en/publications/the-judahite-rock-cut-tomb-family-response-at-a-time-of-change/']),
('bib-moster-2021-sukkah','Moster, D. Z. (2021, 24 de septiembre). *What exactly is a sukkah?* Jewish Theological Seminary. https://www.jtsa.edu/torah/what-exactly-is-a-sukkah/','Moster, 2021',['Estudios bíblicos','Objetos'],['https://www.jtsa.edu/torah/what-exactly-is-a-sukkah/']),
('bib-ben-yehuda-2019-textile-production','Ben-Yehuda, N. (2019). Textile production in the Iron Age ancient Near East. In C. Berner, M. Schäfer, M. Schott, S. Schulz, & M. Weingärtner (Eds.), *Clothing and nudity in the Hebrew Bible: A handbook* (pp. 53–86). T&T Clark.','Ben-Yehuda, 2019',['Historia y arqueología','Objetos'],['https://cris.biu.ac.il/en/publications/textile-production-in-the-iron-age-ancient-near-east/','https://www.academia.edu/115153362/Textile_Production_in_the_Iron_Age_Ancient_Near_East']),
('bib-junge-2021-rock-cut-cisterns','Junge, A., Dunseth, Z. C., Shahack-Gross, R., Finkelstein, I., & Fuchs, M. (2021). Construction and use of rock-cut cisterns: A chronological OSL approach in the arid Negev Highlands, Israel. *Archaeological and Anthropological Sciences, 13*(9), Article 150. https://doi.org/10.1007/s12520-021-01366-5','Junge et al., 2021',['Historia y arqueología','Objetos'],['https://doi.org/10.1007/s12520-021-01366-5']),
('bib-weinberger-2008-water-systems','Weinberger, R., Sneh, A., & Shalev, E. (2008). Hydrogeological insights in antiquity as indicated by Canaanite and Israelite water systems. *Journal of Archaeological Science, 35*(11), 3035–3042. https://doi.org/10.1016/j.jas.2008.06.024','Weinberger et al., 2008',['Historia y arqueología','Objetos'],['https://doi.org/10.1016/j.jas.2008.06.024'])]
for k,apa,label,categories,urls in new:
    assert k not in entries and all(apa!=x['apa'] for x in entries.values()),k
    entries[k]={'id':k,'apa':apa,'categories':categories,'legacy':None,'legacy_aliases':[],'enlaces_fuente':urls,'fuente_editorial':'RO-05b aprobado','citation_label':label}
rahat,wilson,evian,faust,moster,ben,junge,wein=[x[0] for x in new]
changed=set(k for k,*_ in new)
def addurl(k,url,replace=False):
    a=entries[k];a['enlaces_fuente']=list(dict.fromkeys(([url] if replace else a.get('enlaces_fuente',[])+[url])))
    changed.add(k)
entries[shoq]['apa']=entries[shoq]['apa'].replace('(2026,','(2026b,',1);entries[shoq]['citation_label']='Ter Haar Romeny y De Hoop, 2026b';changed.add(shoq)
addurl(get('frese-2020'),'https://www.degruyterbrill.com/de/document/isbn/9789004416673/html')
hendel=get('hendel-1985')
addurl(hendel,'https://www.jstor.org/stable/3260679',True)
addurl(hendel,'https://www.academia.edu/113697228/_The_Flame_of_the_Whirling_Sword_A_Note_on_Genesis_3_24')
entries[hendel]['apa']+=' https://doi.org/10.2307/3260679';addurl(hendel,'https://doi.org/10.2307/3260679')
entries[turner]['apa']+=' https://doi.org/10.2307/1518766';addurl(turner,'https://doi.org/10.2307/1518766')
addurl(get('hendrix-1992'),'https://digitalcommons.andrews.edu/auss/vol30/iss1/4/',True)
addurl(wolde,'https://www.academia.edu/3632788/One_Bow_or_Another_A_study_of_the_bow_in_Gen_9_8_17')
addurl(noonan,'https://www.eisenbrauns.org/books/titles/978-1-57506-774-2.html')
addurl(net,'https://classic.net.bible.org/passage.php?mode=print&passage=Gen+28%3A12-14')
for pfx in ['beaulieu-2019','danker-2000','george-2003','george-2005-2006']:changed.add(get(pfx))
# Author-year labels for all 39 existing sources; preserve catalog full APA.
labels={
'brown-driver-briggs-1906':'Brown et al. (1906)','avner-2001':'Avner (2001)','avner-2023':'Avner (2023)','aharoni-1974':'Aharoni (1974)','beaulieu-2019':'Beaulieu (2019)','biran-1981':'Biran (1981)','cohen-1978':'Cohen (1978)','danker-2000':'Danker (2000)','day-2005':'Day (2005)','frese-2020':'Frese (2020)','george-2003':'George (2003)','george-2005-2006':'George (2005–2006)','greenberg-1962':'Greenberg (1962)','grossman-2017':'Grossman (2017)','hendel-1985':'Hendel (1985)','hendrix-1992':'Hendrix (1992)','hoffner-1968':'Hoffner (1968)','huddlestun-2001':'Huddlestun (2001)','hundley-2013':'Hundley (2013)','lanfer-2012':'Lanfer (2012)','met-office':'Met Office (s. f.)','metropolitan-museum-of-art-s-f':'Metropolitan Museum of Art (s. f.)','museo-egizio-s-f':'Museo Egizio (s. f.)','noonan-2019':'Noonan (2019)','oblath-2001':'Oblath (2001)','pedersen-2023':'Pedersén (2023)','rosen-saidel-2010':'Rosen y Saidel (2010)','roth-1997':'Roth (1997)','semantics-of-ancient-hebrew-database-s-f':'Semantics of Ancient Hebrew Database (s. f.)','sommer-2009':'Sommer (2009)','speiser-1964':'Speiser (1964)','ter-haar-romeny-de-hoop-2026-shoqet':'Ter Haar Romeny y De Hoop (2026b)','turner-1993':'Turner (1993)','van-der-toorn-1990':'Van der Toorn (1990)','van-der-toorn-1995':'Van der Toorn (1995)','van-wolde-2013':'van Wolde (2013)','walker-2001':'Walker y Dick (2001)','walton-1995':'Walton (1995)','wasserman-2020':'Wasserman (2020)','biblical-studies-press-2005-net':'Biblical Studies Press (2005)'}
labels={get(k):v for k,v in labels.items()}
for k,apa,label,*_ in new:
    author,year=label.rsplit(', ',1);labels[k]=f'{author} ({year})'
assert all(x['id'] in labels for x in inventory['fuentes'])
def cite(k,label=None):return link(k,label or entries[k].get('citation_label') or labels[k])
def cmet(num):return ext('https://www.metmuseum.org/art/collection/search/'+str(num),'ejemplar del Metropolitan Museum of Art')+' ('+cite(met,'Metropolitan Museum of Art, s. f.')+')'
def replace_p(h,prefix,new):
    pat=r'<p>'+re.escape(prefix)+r'[\s\S]*?</p>'
    h,n=re.subn(pat,lambda _:new,h,count=1);assert n==1,prefix
    return h
def replace_once(h,old,new):
    assert h.count(old)==1,old
    return h.replace(old,new,1)
def add_characteristics(h,paragraph):
    # insert at end of approved section; preserve original paragraphs
    marker='<h2>Simbolismo</h2>'
    assert h.count(marker)==1
    return h.replace(marker,'<p>'+paragraph+'</p>'+marker,1)
add=defaultdict(list);remove=defaultdict(list)
def support(n,*ids):add[n].extend(ids)
support('abrevadero',rahat);support('anillo',wilson);support('sello-y-cordon',wilson)
support('escalera-de-jacob',net);support('saco',met);remove['saco'].append(get('museo-egizio-s-f'))
support('tumba',evian,faust)
for n in ['baston','canasta','manto']:support(n,met)
for n,k in [('cabana',moster),('cilicio',ben),('cisterna',junge),('pozo',wein)]:support(n,k)
# preserve linked biblical passages, images, P6 and navigation. Only replace approved prose.
def edit(n,h):
    if n=='arco-iris':
        h=replace_p(h,'<strong>Cese de las hostilidades.</strong>','<p><strong>Cese de las hostilidades.</strong> El término hebreo empleado en Génesis 9 es el mismo que designa el arco de guerra. Por ello, algunos intérpretes han entendido el arco colocado en las nubes como el arma que Dios depone después del Diluvio, en señal de que no volverá a destruir a los seres vivos mediante las aguas. '+cite(wolde,'Van Wolde (2013)')+' interpreta el arco como un arma divina cuya colocación en las nubes simboliza también la transferencia de poder sobre la tierra a sus habitantes. '+cite(turner,'Turner (1993)')+', en cambio, rechaza la interpretación militar y propone que la forma del arco iris recuerda el firmamento que contiene las aguas superiores, evocando la preservación del orden creado.</p>')
    elif n=='abrevadero':
        h=replace_p(h,'Por comparación con instalaciones tradicionales','<p>Según comparaciones con instalaciones tradicionales del Medio Oriente, podían consistir en cavidades excavadas en el suelo, recipientes tallados en la roca o construcciones de piedra. Los de forma alargada permitían beber a varios animales simultáneamente. El texto bíblico no especifica la forma ni los materiales ('+cite(shoq,'Ter Haar Romeny y De Hoop, 2026b')+').</p>')
        h=replace_once(h,cite(shoq,'Ter Haar Romeny y De Hoop, 2026'),cite(rahat,'Ter Haar Romeny y De Hoop, 2026a'))
        h=replace_once(h,cite(rahat,'Ter Haar Romeny y De Hoop, 2026a')+').</p>',cite(rahat,'Ter Haar Romeny y De Hoop, 2026a')+'). Se ha propuesto que sea un préstamo arameo ('+cite(rahat,'Ter Haar Romeny y De Hoop, 2026a')+').</p>')
        # include source for the other lexeme explicitly, preserving the original paragraph.
        marker='<h2>Referencias</h2>'
        h=replace_once(h,marker,'<p>Para el término <em>šōqeṯ</em>, véase también '+cite(shoq,'Ter Haar Romeny y De Hoop (2026b)')+'.</p>'+marker)
    elif n=='anillo':
        h=replace_p(h,'Se ha propuesto que <em>ṭabbaʿat</em>','<p>Se ha propuesto un origen egipcio para <em>ṭabbaʿat</em>, relacionado con el vocabulario de los sellos y anillos; esta hipótesis no permite fechar el relato ni demostrar por sí sola el origen egipcio del objeto de José ('+cite(noonan,'Noonan, 2019')+'; '+cite(wilson,'Wilson-Wright, 2023')+').</p>')
    elif n=='sello-y-cordon':
        h=replace_once(h,'Se ha propuesto un origen egipcio remoto para <em>ḥôtām</em>, a través del vocabulario semítico occidental relacionado con el sello; no necesariamente se trata de un préstamo directo al hebreo ('+cite(noonan,'Noonan, 2019')+').','Se ha propuesto un origen egipcio remoto para <em>ḥôtām</em>, transmitido al hebreo a través de una lengua semítica ancestral, sin que necesariamente constituya un préstamo directo al hebreo ('+cite(noonan,'Noonan, 2019')+'; '+cite(wilson,'Wilson-Wright, 2023')+').')
        h=replace_once(h,'Sin embargo, investigadores como Othmar Keel han señalado que los sellos de estampación también podían llevarse mediante cordones. Por tanto, el relato no permite determinar con certeza a cuál de estos tipos pertenecía.','Sin embargo, también se conservan sellos de estampación provistos de perforaciones para llevarlos suspendidos, como '+ext('https://www.metmuseum.org/art/collection/search/322244','un ejemplar de hematita procedente de Anatolia')+' ('+cite(met,'Metropolitan Museum of Art, s. f.')+'). Por tanto, el relato no permite determinar con certeza a cuál de estos tipos pertenecía el sello de Judá.')
    elif n=='escalera-de-jacob':
        h=replace_once(h,cite(cohen,'Cohen, 1978'),cite(cohen,'Cohen, 1978, p. 34')+', citado en la '+ext('https://classic.net.bible.org/passage.php?mode=print&passage=Gen+28%3A12-14','nota de traducción de Gn 28:12')+' de la '+cite(net,'NET Bible'))
    elif n=='majano':
        h=replace_once(h,'las olas del mar, dependiendo del contexto.</p>','las olas del mar, dependiendo del contexto ('+cite(bdb,'Brown et al., 1906')+').</p>')
    elif n=='saco':
        h=replace_p(h,'En el antiguo Egipto se utilizaban sacos textiles','<p>En el antiguo Egipto se documentan recipientes flexibles para distintos usos. El Metropolitan Museum of Art conserva una pequeña '+ext('https://www.metmuseum.org/art/collection/search/561804','alforja de cuerda vegetal del Reino Medio')+', procedente de Deir el-Bahri (ca. 2030–1640 a. C.). Su tamaño y contexto funerario aconsejan tratarla como ejemplo tipológico, no como prueba de las dimensiones o la forma de los sacos de los hermanos de José ('+cite(met,'Metropolitan Museum of Art, s. f.')+').</p>')
        h=replace_p(h,'Durante los desplazamientos comerciales','')
    elif n=='tumba':
        h=replace_p(h,'En Canaán se documentan cámaras funerarias','<p>En Canaán se documentan distintos tipos de enterramientos, incluidas cámaras rupestres con varios difuntos y depósitos funerarios. Un ejemplo del Bronce Tardío es la tumba monumental de Yavneh-Yam, donde se encontraron numerosos recipientes cerámicos y otros objetos ('+cite(evian)+'). En Judá, las tumbas familiares excavadas en roca adquirieron especial importancia durante la Edad del Hierro II ('+cite(faust)+'). Estos testimonios ilustran prácticas de épocas y contextos diversos; Génesis no menciona la deposición de ajuares en las sepulturas patriarcales.</p>')
        h=replace_p(h,'Las tumbas podían contener','')
    elif n=='baston':h=add_characteristics(h,'Se conserva un bastón egipcio de madera de tamarisco, como el '+cmet(550419)+'. Este testimonio permite ilustrar el tipo de objeto, sin identificarlo con un bastón bíblico concreto.')
    elif n=='canasta':h=add_characteristics(h,'Como ejemplo arqueológico se conserva una cesta egipcia del Reino Medio, como el '+cmet(545610)+'. No permite determinar la forma concreta de las canastas mencionadas en Génesis.')
    elif n=='manto':h=add_characteristics(h,'El '+cmet(548291)+' es un chal calado de época romana, útil como analogía tardía de un tejido para cubrir el cuerpo, no como identificación de un manto patriarcal.')
    elif n=='cabana':h=add_characteristics(h,'Isaías 1:8 y 4:6 ilustran su función como refugio provisional en el campo; las descripciones etnográficas de chozas agrícolas en Palestina ofrecen analogías para comprender este uso ('+cite(moster)+').')
    elif n=='cilicio':h=add_characteristics(h,'La aspereza del tejido empleado como vestidura de duelo es compatible con el uso de fibras gruesas o pelo animal; no todos los pasajes permiten identificar su composición exacta ('+cite(ben)+').')
    elif n=='cisterna':h=add_characteristics(h,'En el Néguev se documentan cisternas rupestres alimentadas por escorrentías, conducidas mediante canales, con necesidad de retirar sedimentos periódicamente. El sistema de Borot Hazaz estudiado por '+cite(junge,'Junge et al. (2021)')+' corresponde a época tardorromana y bizantina, y constituye un ejemplo comparativo posterior, no una datación de las cisternas patriarcales.')
    elif n=='pozo':h=add_characteristics(h,'Los sistemas de abastecimiento de agua de las ciudades cananeas e israelitas de las edades del Bronce y del Hierro muestran distintas soluciones para acceder al agua subterránea, condicionadas por la geología local ('+cite(wein)+'). Estos ejemplos no permiten identificar los pozos particulares de Abraham e Isaac.')
    return h
def support_ids(h):
    m=re.search(r'<h2>Bibliografía de apoyo</h2>\s*<ul[^>]*>[\s\S]*?</ul>',h)
    assert m
    return m,[a['href'].split('#')[-1] for a in soup(m.group()).select('a[href]')]
oldrefs={x['ficha']:x['referencias'] for x in inventory['referencias']}
byfile={}; report=[]
for p in sorted(DIR.glob('*/index.html')):
    n=p.parent.name;old=p.read_text();m,ids=support_ids(old)
    assert sorted(ids)==sorted(oldrefs[n]) and len(ids)==len(set(ids)),(n,ids,oldrefs[n])
    h=edit(n,old)
    m2,ids2=support_ids(h);assert ids==ids2
    newids=[k for k in ids if k not in remove[n]]+add[n]
    assert len(newids)==len(set(newids))
    # order citations by author-year, retaining stable IDs
    newids.sort(key=lambda k:unicodedata.normalize('NFKD',labels[k]).casefold())
    newsection='<h2>Bibliografía de apoyo</h2><ul>'+''.join('<li>'+link(k,labels[k])+'</li>' for k in newids)+'</ul>'
    h=h[:m2.start()]+newsection+h[m2.end():]
    before=soup(old);after=soup(h)
    for selector in ['figure','details.p6-backlinks','nav[aria-label="Principal"]','h1']:
        assert [str(x) for x in before.select(selector)]==[str(x) for x in after.select(selector)],(n,selector)
    # No old non-bibliographic links/anchors lost.
    def local(s):return {a['href'] for a in s.select('a[href]') if 'bibliografia/index.html#' not in a['href']}
    assert local(before)<=local(after),n
    assert {x['id'] for x in before.select('[id]')}=={x['id'] for x in after.select('[id]')},n
    # Biblical references section and related links unchanged.
    def sections(s):
        return [str(x) for x in s.select('h2') if x.get_text(strip=True)=='Referencias']
    assert sections(before)==sections(after)
    byfile[n]=newids
    if old!=h:p.write_text(h)
    report.append({'ficha':n,'antes':len(ids),'despues':len(newids),'added':add[n],'removed':remove[n]})
assert len(byfile)==36
# Update a/b suffix only at links to this specific entry if any other document references it.
other_suffix=[]
for p in DOCS.rglob('*.html'):
    if p==bibpath or p.parent.parent==DIR:continue
    h=p.read_text()
    if '#'+shoq not in h:continue
    h2=re.sub(r'(<a\b[^>]*href="[^"]*#'+re.escape(shoq)+r'"[^>]*>)([^<]*?)2026(?![ab])([^<]*</a>)',r'\g<1>\g<2>2026b\g<3>',h)
    if h2!=h:p.write_text(h2);other_suffix.append(str(p.relative_to(ROOT)))
# Update bibliography articles preserving external unrelated entries and all legacy anchors.
bib=bibpath.read_text();pat=r'<article\b[^>]*class="bib-item"[^>]*>[\s\S]*?</article>'
oldarticles={soup(m.group()).article['id']:m.group() for m in re.finditer(pat,bib)}
assert len(oldarticles)==289 and set(oldarticles)==set(entries)-{k for k,*_ in new}
def apatext(apa):
    out=[]
    for i,chunk in enumerate(apa.split('*')):
        esc=e(chunk)
        esc=re.sub(r'https?://[^\s<>]+',lambda m:ext(html.unescape(m.group()),html.unescape(m.group())),esc)
        out.append('<em>'+esc+'</em>' if i%2 else esc)
    return ''.join(out)
def returns(k):
    return sorted(n for n,ids in byfile.items() if k in ids)
def title(n):
    p=DIR/n/'index.html';h=soup(p.read_text()).select_one('h1')
    for el in h.select('.object-title-secondary'):el.decompose()
    return h.get_text(' ',strip=True)
def rebuild(k,old=None):
    entry=entries[k]
    if old:
        a=soup(old).article
        # only update entries with changed source metadata or return set.
        prev=[x['href'] for x in a.select('details.bib-uses a[href]')]
        obj=[x for x in prev if x.startswith('../apendices/objetos/')]
        want=['../apendices/objetos/'+n+'/index.html' for n in returns(k)]
        if k not in changed and set(obj)==set(want):return old
        # Preserve non-Objetos returns and every existing matching Object return.
        d=a.select_one('details.bib-uses')
        if d:
            for x in list(d.select('li')):
                anc=x.select_one('a[href]')
                if anc and anc['href'].startswith('../apendices/objetos/') and anc['href'] not in want:x.decompose()
        if k in changed:
            par=a.select_one('.bib-reference')
            rendered=apatext(entry['apa'])
            # Add supplemental source accesses; DOI within APA already linked.
            urls=set(x['href'] for x in soup(rendered).select('a[href]'))
            for url in entry['enlaces_fuente']:
                if url not in urls:rendered+=' · '+ext(url,'Fuente')
            par.clear()
            for child in list(soup(rendered).contents):par.append(child)
            a['data-search']=entry['apa'].replace('*','').lower()+' '+ ' '.join(entry['enlaces_fuente'])
    else:
        a=soup('<article class="bib-item"><p class="bib-reference"></p></article>').article
        a['id']=k;a['data-categories']='|'.join(entry['categories'])
        a['data-search']=entry['apa'].replace('*','').lower()+' '+' '.join(entry['enlaces_fuente'])
        rendered=apatext(entry['apa']);urls={x['href'] for x in soup(rendered).select('a[href]')}
        for url in entry['enlaces_fuente']:
            if url not in urls:rendered+=' · '+ext(url,'Fuente')
        for child in list(soup(rendered).contents):a.p.append(child)
    d=a.select_one('details.bib-uses')
    if not d and returns(k):
        a.append(soup('<details class="bib-uses"><summary></summary><ul></ul></details>').details);d=a.select_one('details.bib-uses')
    if d:
        ul=d.select_one('ul');assert ul
        exist={x['href'] for x in d.select('a[href]')}
        for n in returns(k):
            href='../apendices/objetos/'+n+'/index.html'
            if href not in exist:ul.append(soup('<li><a href="'+e(href)+'">'+e(title(n))+'</a></li>').li)
        count=len(d.select('a[href]'))
        if count:d.summary.string=f'Fichas relacionadas · {count}'
        else:d.decompose()
    return str(a)
# Only touch catalog entries used in Objects; never remove existing unrelated returns.
used=set(k for ids in byfile.values() for k in ids)
affected=used|set(k for ids in remove.values() for k in ids)|changed
articles=dict(oldarticles)
for k in affected:articles[k]=rebuild(k,oldarticles.get(k))
# Insert new records in existing alphabetical order, preserving all old order.
keys=list(oldarticles)
def key(k):
    a=entries[k]['apa'].replace('*','')
    return ''.join(c for c in unicodedata.normalize('NFKD',a.casefold()) if not unicodedata.combining(c))
for k,*_ in sorted(new,key=lambda row:key(row[0])):
    pos=next((i for i,x in enumerate(keys) if key(x)>key(k)),len(keys));keys.insert(pos,k)
matches=list(re.finditer(pat,bib)); assert matches
# articles are contiguous apart from whitespace, do not erase other markup.
assert all(not bib[x.end():y.start()].strip() for x,y in zip(matches,matches[1:]))
out=bib[:matches[0].start()]+''.join(articles[k] for k in keys)+bib[matches[-1].end():]
out=out.replace('<strong>289</strong> referencias','<strong>297</strong> referencias',1).replace('>289 referencias</p>','>297 referencias</p>',1)
bibpath.write_text(out)
cat['entries']=[entries[e['id']] for e in cat['entries']]+[entries[k] for k,*_ in new]
cat['total']=len(cat['entries']);cat['estado']='indice_consolidado_RO05b';assert cat['total']==297
catpath.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
# Verify every source and return, including old non-Objects links.
bs=soup(out);ars={a['id']:a for a in bs.select('article.bib-item[id]')}
assert set(ars)==set(entries)
for k in changed:
    links={a['href'] for a in ars[k].select('.bib-reference a[href]')}
    assert set(entries[k]['enlaces_fuente'])<=links,(k,links)
for k,orig in oldarticles.items():
    orig=soup(orig)
    prev={a['href'] for a in orig.select('details.bib-uses a[href]') if not a['href'].startswith('../apendices/objetos/')}
    assert prev<={a['href'] for a in ars[k].select('details.bib-uses a[href]')},k
    assert {x['id'] for x in orig.select('[id]')}<={x['id'] for x in ars[k].select('[id]')}|{k},k
for n,ids in byfile.items():
    for k in ids:
        assert '../apendices/objetos/'+n+'/index.html' in {a['href'] for a in ars[k].select('details.bib-uses a[href]')},(n,k)
res={'fichas':36,'catalogo':297,'nuevas_fuentes':8,'enlaces_apoyo':sum(map(len,byfile.values())),'fuentes_distintas':len(used),'modificaciones_fuera_objetos_sufijo':other_suffix,'fichas_detalle':report,'reservas':['Noonan 2019 y Cohen 1978: lectura directa de páginas no realizada; respaldo indirecto identificado','RO-05c: revisar 21 fuentes reutilizadas y correspondencia cita-texto']}
(ED/'ro05b-integracion.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print('RO-05b CONTROL',json.dumps(res,ensure_ascii=False),flush=True)
