#!/usr/bin/env python3
"""Integrate approved RSV-03a only, preserving links and prior bibliographic records."""
import json,re,html,subprocess
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';J=R/'data/bibliography_apa7.json'
def soup(s):return BeautifulSoup(s,'html.parser')
def citation(id,label):return f'<a href="../../../bibliografia/index.html#{id}">{label}</a>'
def gn(scene,anchor,label):return f'<a href="../../../genesis/{scene}/index.html#gn-{anchor}">{label}</a>'
def add_before(s,anchor,fragment):
    assert s.count(anchor)==1,anchor
    return s.replace(anchor,fragment+anchor,1)
def replace(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new,1)
def support(s,items):
    assert '<h2>Bibliografía de apoyo</h2>' not in s
    block='<h2>Bibliografía de apoyo</h2><ul>'+''.join('<li>'+citation(i,l)+'</li>' for i,l in items)+'</ul>'
    if '<h2>Fichas relacionadas</h2>' in s:return add_before(s,'<h2>Fichas relacionadas</h2>',block)
    h=s.index('<h2>Referencias</h2>');end=s.index('</div>',h)
    return s[:end]+block+s[end:]
H='bib-hundley-2016-of-god-and-angels';W='bib-angel-walsh-2019-angels';C='bib-carlill-2014-cherubim-seraphim';DAY='bib-day-2012-giants';HESS='bib-hess-r-1992-48';D13='bib-day-j-2013-69'
items={'angel-de-jehova':[(H,'Hundley (2016)')],'angeles':[(W,'Angel y Walsh (2019)'),(H,'Hundley (2016)')],'querubin':[(C,'Carlill (2014)')],'nefilim':[(DAY,'Day (2012)'),(HESS,'Hess (1992)')],'serpiente':[(D13,'Day (2013)')]}
names={'angel-de-jehova':'Ángel de Jehová','angeles':'Ángeles','querubin':'Querubín','nefilim':'Nefilim','serpiente':'Serpiente (ser sobrenatural)'}
def edit(slug,s):
    if slug=='angel-de-jehova':
        s=add_before(s,'<p><strong>La zarza ardiente.',f'<p><strong>La expulsión de Agar e Ismael.</strong> En {gn("20","21-17","Génesis 21:17-18")}, el ángel de Dios llamó a Agar desde el cielo y le aseguró que Dios había oído el llanto de su hijo, prometiéndole que haría de él una gran nación.</p><p><strong>El sueño de Jacob.</strong> En {gn("30-25","31-11","Génesis 31:11-13")}, el ángel de Dios se dirigió a Jacob durante un sueño y se identificó como el Dios de Betel, ordenándole regresar a su tierra.</p>')
        s=add_before(s,'<h2>Simbolismo</h2>',f'<p>Las expresiones «ángel de Dios» y «ángel del Señor» no demuestran necesariamente que todas las apariciones correspondan al mismo individuo. La relación entre el mensajero y la divinidad en estos relatos ha sido estudiada por {citation(H,"Hundley (2016)")}.</p>')
        s=replace(s,'; 22:11-18; Ex 3:2-6','; 21:17-18; 22:11-18; 31:11-13; Ex 3:2-6')
    elif slug=='angeles':
        s=add_before(s,'<p><strong>El sueño de Jacob.',f'<p><strong>La búsqueda de esposa para Isaac.</strong> Abraham afirmó que Dios enviaría su ángel para acompañar al siervo encargado de buscar esposa para Isaac ({gn("24","24-7","Gn 24:7")}, {gn("24","24-40","40")}).</p>')
        s=add_before(s,'<h2>Etimología</h2>',f'<h2>Simbolismo</h2><p>La presencia de los ángeles en los relatos bíblicos está asociada con la comunicación de la voluntad divina, la protección, la ejecución del juicio y la adoración a Dios. En el sueño de Jacob, su movimiento entre la tierra y el cielo acompaña una manifestación divina en la que Dios reafirma sus promesas al patriarca (Gn 28:12-15).</p><p>Para el estudio de sus funciones y de las clasificaciones posteriores, véanse {citation(W,"Angel y Walsh (2019)")} y {citation(H,"Hundley (2016)")}.</p>')
        s=replace(s,'; 28:12; 32:1-2;','; 24:7, 40; 28:12-15; 32:1-2;')
    elif slug=='querubin':
        s=add_before(s,'<h2>Simbolismo</h2>',f'<h2>Identificación</h2><p>Génesis no describe la apariencia de los querubines que custodiaban el camino hacia el Árbol de la Vida. Las representaciones del tabernáculo y del templo destacan sus alas y su relación con el arca del pacto, mientras que las visiones de Ezequiel presentan seres de apariencia compuesta. Estas descripciones corresponden a contextos narrativos, cultuales y visionarios diferentes y no permiten establecer una apariencia física única de los querubines ({citation(C,"Carlill, 2014")}).</p>')
    elif slug=='nefilim':
        s=replace(s,f'Nombre dado a unos personajes mencionados en {gn("6","6-4","Génesis 6:4")}, en el contexto de los acontecimientos que precedieron al Diluvio. Se los describe como hombres valientes y varones de renombre de la Antigüedad, pero su identidad es objeto de debate.',f'Denominación hebrea de los personajes mencionados en {gn("6","6-4","Génesis 6:4")}, descritos en BES 2026 como hombres de gran fuerza y tamaño, en el contexto de los acontecimientos anteriores al Diluvio. Su naturaleza y su relación con los llamados «hijos de Dios» son objeto de diversas interpretaciones.')
        s=replace(s,'[John Day, 2012]','[Day, 2012]')
        s=add_before(s,'<p>Ninguna de estas interpretaciones',f'<p>{citation(DAY,"Day (2012)")} interpreta que los nefilim ya existían cuando ocurrieron las uniones descritas en Génesis 6.</p>')
    elif slug=='serpiente':
        s=replace(s,'se arrastraría sobre su pecho','se arrastraría sobre su vientre')
        s=add_before(s,'<h2>Simbolismo</h2>',f'<h2>Identificación</h2><p>El relato de Génesis presenta a la serpiente como uno de los animales del campo creados por Dios, aunque le atribuye capacidades extraordinarias, particularmente el habla. El texto no explica expresamente la naturaleza de estas capacidades ni identifica al personaje por el nombre de Satanás. Su identificación con el diablo pertenece a la interpretación cristiana del relato, especialmente a partir de Apocalipsis 12:9 y 20:2 ({citation(D13,"Day, 2013, pp. 35–37")}).</p>')
    return support(s,items[slug])
for slug in items:
    p=A/slug/'index.html';old=p.read_text();new=edit(slug,old)
    a,b=soup(old),soup(new)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure,h1')]==[str(x) for x in b.select('details.p6-backlinks,figure,h1')],slug
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    assert len([h for h in b.select('h2') if h.get_text(strip=True)=='Bibliografía de apoyo'])==1
    p.write_text(new)
new_records=[
(H,'Hundley, M. B. (2016). Of God and angels: Divine messengers in Genesis and Exodus in their ancient Near Eastern contexts. *The Journal of Theological Studies, 67*(1), 1–22. https://doi.org/10.1093/jts/flw066','Hundley, 2016',['https://doi.org/10.1093/jts/flw066','https://www.academia.edu/10342562/Of_God_and_Angels_Divine_Messengers_in_Genesis_and_Exodus_in_their_Ancient_Near_Eastern_Contexts']),
(W,'Angel, J., & Walsh, M. (2019). Angels. En *Oxford Bibliographies in Biblical Studies*. Oxford University Press. https://doi.org/10.1093/obo/9780195393361-0079','Angel y Walsh, 2019',['https://doi.org/10.1093/obo/9780195393361-0079']),
(C,'Carlill, A. J. (2014). ‘Angels and archangels and all the company of heaven’: The Old Testament background to Cherubim and Seraphim. *International Journal for the Study of the Christian Church, 14*(1), 41–53. https://doi.org/10.1080/1474225X.2014.900713','Carlill, 2014',['https://doi.org/10.1080/1474225X.2014.900713'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==299
for id,apa,label,urls in new_records:
    assert id not in ids
    j['entries'].append(dict(id=id,apa=apa,categories=['Estudios bíblicos','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03a aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==302;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
# Insert new sources alphabetically without rewriting unrelated bibliography cards.
s=B.read_text();original=soup(s);assert len(original.select('article.bib-item'))==299
def article(id,apa,urls):
    escaped=html.escape(apa);escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',escaped)
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(i==id for i,l in v)]
    return f'<article class="bib-item" data-categories="Estudios bíblicos|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{id}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
for id,apa,label,urls in new_records:
    ss=soup(s);target=next(x for x in ss.select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start()
    s=s[:start]+article(id,apa,urls)+s[start:]
# Day 2013 acquires a new reciprocal return; existing Day 2012 and Hess already have Nefilim.
m=re.search(r'<article\b[^>]*\bid="'+D13+r'"[^>]*>.*?</article>',s,re.S);assert m
card=m[0];assert 'Utilizado en BIBLILU · 1 referencia' in card
card=card.replace('Utilizado en BIBLILU · 1 referencia','Utilizado en BIBLILU · 2 referencias').replace('</ul></details>','<li><a href="../apendices/animales/serpiente/index.html">Serpiente (ser sobrenatural)</a></li></ul></details>')
s=s[:m.start()]+card+s[m.end():];s=replace(s,'<strong>299</strong> referencias','<strong>302</strong> referencias');s=replace(s,'>299 referencias</p>','>302 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==302
assert {x['id'] for x in final.select('article.bib-item')}=={x['id'] for x in j['entries']}
for slug,refs in items.items():
    p=A/slug/'index.html';doc=soup(p.read_text())
    for id,label in refs:
        assert doc.select_one(f'a[href="../../../bibliografia/index.html#{id}"]')
        assert final.select_one(f'article[id="{id}"] a[href="../apendices/animales/{slug}/index.html"]')
    for a in doc.select('main a[href]'):
        href=a['href']
        if '://' in href:continue
        rel,_,frag=href.partition('#');dest=(p.parent/rel).resolve();assert dest.is_file(),href
        if frag:assert soup(dest.read_text()).find(id=frag),href
print('RSV03A',json.dumps({'fichas':5,'nuevas_fuentes':3,'catalogo':302,'asociaciones_bibliograficas':7,'retornos_comprobados':7,'enlaces_internos_validos':True,'p6_preservados':True},ensure_ascii=False),flush=True)
