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
T='bib-todd-2022-domestic-donkeys';R08='bib-rossel-2008-donkey-domestication';L='bib-librado-2021-domestic-horses';AL='bib-almathen-2016-dromedary';S='bib-sapir-hen-ben-yosef-2013-domestic-camels'
items={'asno':[(R08,'Rossel et al. (2008)'),(T,'Todd et al. (2022)')],'caballo':[(L,'Librado et al. (2021)')],'camello':[(AL,'Almathen et al. (2016)'),(S,'Sapir-Hen y Ben-Yosef (2013)')]}
names={'asno':'Asno','caballo':'Caballo','camello':'Camello'}
def support(s,slug):
    lis=''.join('<li>'+cite(i,l)+'</li>' for i,l in items[slug])
    if '<h2>Bibliografía de apoyo</h2>' in s:
        i=s.index('</ul>',s.index('<h2>Bibliografía de apoyo</h2>'))
        return s[:i]+lis+s[i:]
    block='<h2>Bibliografía de apoyo</h2><ul>'+lis+'</ul>'
    if '<h2>Fichas relacionadas</h2>' in s:return before(s,'<h2>Fichas relacionadas</h2>',block)
    i=s.index('</div>',s.index('<h2>Referencias</h2>'));return s[:i]+block+s[i:]
for slug in items:
    p=A/slug/'index.html';old=p.read_text();s=old
    if slug=='asno':
        a=s.index('<h2>Identificación</h2>');b=s.index('<h2>Simbolismo</h2>',a)
        state=s[s.index('<p><strong>Estado actual.</strong>',a):b]
        s=s[:a]+f'<h2>Identificación</h2><p>El asno doméstico (<em>Equus africanus asinus</em>) desciende del asno salvaje africano. Los estudios genómicos sitúan su domesticación inicial en África hacia el 5000 a. C., desde donde se extendió posteriormente a otras regiones de África y Eurasia ({cite(T,"Todd et al., 2022")}). Debe distinguirse del onagro (<em>Equus hemionus</em>), que pertenece a otra especie de équido. Las razas domésticas utilizadas en tiempos bíblicos no pueden identificarse con precisión.</p><h2>Características y usos</h2><p>Su resistencia y adaptación a los ambientes áridos favorecieron su utilización como animal de carga y montura. En Abidos (Egipto) se han encontrado esqueletos de asnos de aproximadamente el 3000 a. C. con lesiones óseas compatibles con el transporte de cargas, lo que documenta su utilización desde los primeros tiempos del Egipto dinástico ({cite(R08,"Rossel et al., 2008")}).</p>'+state+s[b:]
        s=before(s,'<p>Los asnos también fueron utilizados',f'<p>Los hermanos de José utilizaron asnos para transportar provisiones durante sus viajes a Egipto (Gn 42–44). Durante la hambruna, los egipcios entregaron asnos y otros animales a José a cambio de alimentos ({gn("47-13","47-17","Gn 47:17")}).</p>')
        s=before(s,'<h2>Etimología</h2>',f'<p>En las palabras de Jacob sobre Judá, el asno aparece junto a la vid como imagen de abundancia ({gn("47-27","49-11","Gn 49:11")}); Isacar es comparado con un asno fuerte, en una imagen que también alude al trabajo y las cargas ({gn("47-27","49-14","Gn 49:14-15")}).</p>')
        s=rep(s,'; 22:3; Nm 22:21-33','; 22:3; 42–44; 47:17; 49:11, 14-15; Nm 22:21-33')
    elif slug=='caballo':
        s=rep(s,'<p>Su presencia en el registro arqueológico del antiguo Oriente Próximo se hace más frecuente durante el segundo milenio a. C. A diferencia del asno, utilizado habitualmente para el transporte de personas y mercancías, el caballo estuvo especialmente vinculado a la guerra y a las élites gobernantes.</p>',f'<p>Los estudios de ADN antiguo sitúan el origen de la principal línea ancestral de los caballos domésticos actuales en las estepas occidentales de Eurasia. Su rápida expansión comenzó aproximadamente hacia el 2200 a. C., alcanzando Anatolia y otras regiones durante los siglos siguientes ({cite(L,"Librado et al., 2021")}). Su presencia en el registro arqueológico del antiguo Oriente Próximo se hace más frecuente durante el segundo milenio a. C.</p><h2>Características y usos</h2><p>Su velocidad, fuerza y capacidad de tracción favorecieron su empleo como montura y animal de tiro. En el antiguo Oriente Próximo adquirió especial importancia en el transporte militar mediante carros y, posteriormente, en las unidades de caballería. Su mantenimiento y adiestramiento estuvieron frecuentemente vinculados a las élites gobernantes.</p><p>El estudio de {cite("bib-cantrell-2011-the-horsemen-of-israel-horses","Cantrell (2011)")} se refiere al contexto monárquico israelita, no directamente a la época patriarcal.</p>')
    else:
        s=before(s,'<p>En el Nuevo Testamento, Jesús',f'<p>Una caravana de ismaelitas que viajaba desde Galaad hacia Egipto transportaba especias y perfumes en sus camellos ({gn("37","37-25","Gn 37:25")}).</p>')
        s=rep(s,'<p>La domesticación de los camellos permitió transportar mercancías y personas a través de rutas desérticas. Sin embargo, los relatos bíblicos no especifican la especie concreta de los animales mencionados en cada episodio.</p>',f'<p>Los relatos bíblicos no especifican la especie concreta de los animales mencionados en cada episodio; el término hebreo <em>gāmāl</em> tampoco permite distinguirla inequívocamente.</p><p>La cronología de la domesticación del dromedario es relevante para el estudio histórico de los relatos patriarcales. Las investigaciones genéticas y arqueozoológicas sitúan habitualmente este proceso hacia finales del segundo milenio o comienzos del primero a. C. ({cite(AL,"Almathen et al., 2016")}). Los estudios realizados en el valle de la Arabá documentan una presencia significativa de camellos domésticos a partir del último tercio del siglo X a. C. ({cite(S,"Sapir-Hen y Ben-Yosef, 2013")}).</p><p>Estos resultados han llevado a cuestionar la correspondencia cronológica entre las menciones de camellos en Génesis y las dataciones tradicionales de la época patriarcal. No obstante, la fecha de su utilización generalizada en una región no excluye por sí sola posibles usos anteriores aislados.</p><h2>Características y usos</h2><p>Los camellos presentan adaptaciones fisiológicas que les permiten desenvolverse en ambientes áridos. Sus jorobas almacenan grasa, no agua. Su capacidad para transportar personas y mercancías favoreció su utilización en las rutas comerciales que atravesaban regiones desérticas.</p>')
        s=rep(s,'; 24:10, 19-20, 61; Mt','; 24:10, 19-20, 61; 37:25; Mt')
    s=support(s,slug);a,b=soup(old),soup(s)
    assert {x['href'] for x in a.select('a[href]')}<={x['href'] for x in b.select('a[href]')},slug
    assert [str(x) for x in a.select('details.p6-backlinks,figure,h1')]==[str(x) for x in b.select('details.p6-backlinks,figure,h1')],slug
    assert len(b.select('nav[aria-label="Principal"] a'))==4
    p.write_text(s)
records=[
(T,'Todd, E. T., Tonasso-Calvière, L., Chauvey, L., Schiavinato, S., Fages, A., Seguin-Orlando, A., Clavel, P., Khan, N., Pérez Pardal, L., Patterson Rosa, L., Librado, P., Ringbauer, H., Verdugo, M., Southon, J., Aury, J.-M., Perdereau, A., Vila, E., Marzullo, M., Prato, O., … Orlando, L. (2022). The genomic history and global expansion of domestic donkeys. *Science, 377*(6611), 1172–1180. https://doi.org/10.1126/science.abo3503','Todd et al., 2022',['https://doi.org/10.1126/science.abo3503','https://www.cnrs.fr/en/press/origins-donkey-domestication']),
(R08,"Rossel, S., Marshall, F., Peters, J., Pilgram, T., Adams, M. D., & O’Connor, D. (2008). Domestication of the donkey: Timing, processes, and indicators. *Proceedings of the National Academy of Sciences, 105*(10), 3715–3720. https://doi.org/10.1073/pnas.0709692105",'Rossel et al., 2008',['https://doi.org/10.1073/pnas.0709692105','https://pmc.ncbi.nlm.nih.gov/articles/PMC2268817/']),
(L,'Librado, P., Khan, N., Fages, A., Kusliy, M. A., Suchan, T., Tonasso-Calvière, L., Schiavinato, S., Alioglu, D., Fromentier, A., Perdereau, A., Aury, J.-M., Gaunitz, C., Chauvey, L., Seguin-Orlando, A., Der Sarkissian, C., Southon, J., Shapiro, B., Tishkin, A. A., Kovalev, A. A., … Orlando, L. (2021). The origins and spread of domestic horses from the Western Eurasian steppes. *Nature, 598*, 634–640. https://doi.org/10.1038/s41586-021-04018-9','Librado et al., 2021',['https://doi.org/10.1038/s41586-021-04018-9']),
(AL,'Almathen, F., Charruau, P., Mohandesan, E., Mwacharo, J. M., Orozco-terWengel, P., Pitt, D., Abdussamad, A. M., Uerpmann, M., Uerpmann, H.-P., De Cupere, B., Magee, P., Alnaqeeb, M. A., Salim, B., Raziq, A., Dessie, T., Abdelhadi, O. M., Banabazi, M. H., Al-Eknah, M., Walzer, C., … Burger, P. A. (2016). Ancient and modern DNA reveal dynamics of domestication and cross-continental dispersal of the dromedary. *Proceedings of the National Academy of Sciences, 113*(24), 6707–6712. https://doi.org/10.1073/pnas.1519508113','Almathen et al., 2016',['https://doi.org/10.1073/pnas.1519508113','https://pmc.ncbi.nlm.nih.gov/articles/PMC4914195/']),
(S,'Sapir-Hen, L., & Ben-Yosef, E. (2013). The introduction of domestic camels to the southern Levant: Evidence from the Aravah Valley. *Tel Aviv, 40*(2), 277–285. https://doi.org/10.1179/033443513X13753505864089','Sapir-Hen y Ben-Yosef, 2013',['https://doi.org/10.1179/033443513X13753505864089'])]
j=json.loads(J.read_text());ids={x['id'] for x in j['entries']};assert len(ids)==len(j['entries'])==304
for i,apa,label,urls in records:
    assert i not in ids and not any(urls[0].lower() in x['apa'].lower() for x in j['entries']),i
    j['entries'].append(dict(id=i,apa=apa,categories=['Historia y arqueología','Seres Vivos'],legacy=None,legacy_aliases=[],enlaces_fuente=urls,fuente_editorial='RSV-03c.1–3 aprobado',citation_label=label))
j['total']=len(j['entries']);assert j['total']==309;J.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
s=B.read_text();assert len(soup(s).select('article.bib-item'))==304
for i,apa,label,urls in records:
    escaped=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',html.escape(apa))
    url=urls[0];escaped=escaped.replace(url,f'<a class="bib-external" href="{url}" rel="noopener noreferrer" target="_blank">{url}</a>')
    uses=[slug for slug,v in items.items() if any(k==i for k,l in v)]
    card=f'<article class="bib-item" data-categories="Historia y arqueología|Seres Vivos" data-search="{html.escape(apa.replace("*","").lower(),quote=True)}" id="{i}"><p class="bib-reference">{escaped}</p><details class="bib-uses"><summary>Fichas relacionadas · {len(uses)}</summary><ul>'+''.join(f'<li><a href="../apendices/animales/{slug}/index.html">{names[slug]}</a></li>' for slug in uses)+'</ul></details></article>'
    target=next(x for x in soup(s).select('article.bib-item') if x.select_one('.bib-reference').get_text(' ',strip=True).casefold()>apa.casefold())
    start=re.search(r'<article\b[^>]*\bid="'+re.escape(target['id'])+r'"[^>]*>',s).start();s=s[:start]+card+s[start:]
s=rep(s,'<strong>304</strong> referencias','<strong>309</strong> referencias');s=rep(s,'>304 referencias</p>','>309 referencias</p>');B.write_text(s)
final=soup(s);assert len(final.select('article.bib-item'))==309;assert {a['id'] for a in final.select('article.bib-item')}=={a['id'] for a in j['entries']}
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
print('RSV03C1',json.dumps({'fichas':3,'nuevas_fuentes':5,'catalogo':309,'retornos_nuevos':5,'p6_preservados':23,'enlaces_validos':True},ensure_ascii=False),flush=True)
