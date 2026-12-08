#!/usr/bin/env python3
"""Integrate approved RSV-05c.7-11, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
rey='bib-rey-j-s-2017-70';day='bib-day-j-2013-69';gordon='bib-gordon-c-1997-6';lg='bib-langgut-garfinkel-2022-fruit-tree-cultivation';w='bib-weiss-zohary-2011-founder-crops';h='bib-hundley-2016-of-god-and-angels';aw='bib-angel-walsh-2019-angels';m='bib-mettinger-2007-eden-narrative';l='bib-lanfer-2012-remembering-eden';y='bib-yadin-israel-2023-temptation-transformed'
def link(i,t):return f'<a href="../../../bibliografia/index.html#{i}">{t}</a>'
def soup(s):return BeautifulSoup(s,'html.parser')
def tx(a):return a.get_text(' ',strip=True)
def change(sl,edits,extra=()):
    p=A/sl/'index.html';old=p.read_text();new=old
    for a,b in edits:
        assert new.count(a)==1,(sl,a);new=new.replace(a,b,1)
    x,y=soup(old),soup(new)
    oldlinks=collections.Counter(t['href'] for t in x.select('a[href]'))
    newlinks=collections.Counter(t['href'] for t in y.select('a[href]'))
    assert newlinks==oldlinks+collections.Counter('../../../bibliografia/index.html#'+i for i in extra)
    for sel in ['figure','h1','h2','nav','details.p6-backlinks','img']:
        assert [str(t) for t in x.select(sel)]==[str(t) for t in y.select(sel)],(sl,sel)
    p.write_text(new)
change('arbol-de-la-ciencia-del-bien-y-del-mal',[
(link(gordon,'Gordon y Rendsburg, 1997')+').',link(gordon,'Gordon y Rendsburg, 1997')+'; '+link(rey,'Rey, 2017, p. 473')+').'),
('Otra lectura relaciona el árbol con la capacidad de distinguir entre lo bueno y lo malo.','Otra lectura relaciona el árbol con la capacidad de distinguir entre lo bueno y lo malo ('+link(rey,'Rey, 2017, p. 473')+').')],[rey,rey])
change('higuera',[('El estudio de restos de madera carbonizada en Tel Tsaf, en el valle del Jordán, aporta evidencia interpretada como cultivo de higueras y olivos hace unos 7.000 años','En Tel Tsaf, en el valle del Jordán, se encontraron restos de madera carbonizada de higuera de hace unos 7.000 años. La presencia de ramas jóvenes, posiblemente procedentes de la poda, sugiere que las higueras pudieron cultivarse allí, aunque los restos no permiten distinguir con seguridad entre árboles silvestres y cultivados')])
change('trigo',[('Posteriormente se cultivaron también trigos de grano desnudo, como el trigo duro y el trigo común','Tras el establecimiento del cultivo del trigo emmer aparecieron también trigos de grano desnudo, entre ellos el grupo al que pertenece el trigo duro')])
change('angel-de-jehova',[('Esto explicaría que en algunos pasajes hable en primera persona como si fuera Dios mismo. En las antiguas tradiciones del Oriente Próximo, un mensajero podía actuar en nombre de su señor y expresar directamente su voluntad sin que ello implicara que ambos fueran el mismo individuo.','En las antiguas tradiciones del Oriente Próximo, los mensajeros transmitían habitualmente las palabras de quien los enviaba, distinguiéndose de él. '+link(h,'Hundley (2016)')+' observa que, en Génesis y Éxodo, el mensajero divino puede hablar en primera persona como Jehová, lo que dificulta establecer una distinción clara entre ambos.')],[h])
change('angeles',[('Para el estudio de sus funciones y de las clasificaciones posteriores, véanse '+link(aw,'Angel y Walsh (2019)')+' y '+link(h,'Hundley (2016)')+'.','Para una introducción al estudio de los ángeles, véase '+link(aw,'Angel y Walsh (2019)')+'; para sus funciones como mensajeros divinos en Génesis y Éxodo, véase '+link(h,'Hundley (2016)')+'.')])
change('arbol-de-la-vida',[('<p>El Árbol de la Vida representa el acceso a una vida que no termina, vinculada a la presencia y al don de Dios.</p>','<p>El Árbol de la Vida representa el acceso a una vida que no termina, vinculada a la presencia y al don de Dios.</p><p>'+link(m,'Mettinger (2007)')+' interpreta el Árbol de la Vida como una posible recompensa por la obediencia al mandato divino.</p>')],[m])
adds={
rey:[('https://www.academia.edu/37828269/In_the_Garden_of_Good_and_Evil_Reimagining_a_Tradition_Sir_17_1_14_4Q303_4Qinstruction_1QS_4_25_26_and_1QSa_1_10_11','Pruebas editoriales reproducidas')],
lg:[('https://pubmed.ncbi.nlm.nih.gov/35523827/','Resumen PubMed'),('https://pmc.ncbi.nlm.nih.gov/articles/PMC9076912/','Repositorio PMC'),('https://cris.huji.ac.il/en/publications/7000-year-old-evidence-of-fruit-tree-cultivation-in-the-jordan-va-2/','Registro institucional')],
w:[('https://www.journals.uchicago.edu/doi/full/10.1086/658367?mobileUi=0','Texto editorial')],
h:[('https://academic.oup.com/jts/article-abstract/67/1/1/2451875','Resumen editorial')],
l:[('https://academic.oup.com/book/5292/chapter-abstract/148025973','Resumen: The Tree of Life'),('https://academic.oup.com/book/5292/chapter-abstract/148028275','Resumen: Access to Eden and the Hope for Immortality')],
y:[('https://academic.oup.com/chicago-scholarship-online/book/51604/chapter-abstract/418236871','Resumen de introducción'),('https://ucp-press-web10.uchicago.edu/ucp/books/book/chicago/T/bo181705551.html','Editorial')]
}
cat=json.loads(C.read_text());entries={e['id']:e for e in cat['entries']};assert len(entries)==325
orig=B.read_text();new=orig
for id,items in adds.items():
    ent=entries[id];urls=[u for u,t in items];assert not set(urls)&set(ent['enlaces_fuente']),id
    ent['enlaces_fuente']+=urls
    pat=r'<article\b[^>]*\bid="'+re.escape(id)+r'"[^>]*>[\s\S]*?</article>'
    m=re.search(pat,new);assert m
    a=m[0];b=a
    p=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',b);assert p
    suffix=''.join(' · <a class="bib-external" href="'+html.escape(u,quote=True)+'" rel="noopener noreferrer" target="_blank">'+html.escape(t)+'</a>' for u,t in items)
    b=b[:p.end()-4]+suffix+b[p.end()-4:]
    assert [(t['href'],tx(t)) for t in soup(a).select('details a[href]')]==[(t['href'],tx(t)) for t in soup(b).select('details a[href]')]
    new=new[:m.start()]+b+new[m.end():]
B.write_text(new);C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c711-control.json'")
exec(compile(audit,'audit_rsv05c711','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c36-control.json').read_text());after=json.loads((E/'rsv05c711-control.json').read_text())
expected=dict(before['resumen'])
for field in ['enlaces_internos','anclas_internas','enlaces_bibliograficos','citas_en_texto']:expected[field]+=4
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,s in zip(before['fichas'],after['fichas']):
    assert r['ficha']==s['ficha'] and r['fuentes']==s['fuentes'] and r['apoyo']==s['apoyo'],r['ficha']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['arbol-de-la-ciencia-del-bien-y-del-mal','higuera','trigo','angel-de-jehova','angeles','arbol-de-la-vida']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05c711-integracion.json').write_text(json.dumps({'fichas':6,'fuentes_actualizadas':6,'accesos_nuevos':10,'archivos':diff,'resumen':after['resumen'],'reservas':['Day/Gordon-Rendsburg: pasajes de merismo no recuperados','Langgut/Garfinkel: acceso directo limitado','Mettinger/Lanfer/Yadin-Israel: descripciones o resúmenes; no libros íntegros','Angel/Walsh: cotejo pendiente']},ensure_ascii=False,indent=2)+'\n')
