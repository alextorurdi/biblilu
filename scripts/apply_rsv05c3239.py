#!/usr/bin/env python3
"""Integrate approved RSV-05c.32-39, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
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
n='bib-noegel-1997-sex-sticks'
change('alamo',[(link(n,'Noegel, 1997'),link(n,'Noegel, 1997, p. 16'))])
nf=A/'nefilim'/'index.html';nf_before=nf.read_bytes()
assert sum(1 for a in soup(nf_before).select('a[href]') if a['href'].endswith('#bib-hess-r-1992-48'))==3
adds={
'bib-benitez-2023-mandrake-medicine':[('https://www.researchgate.net/profile/Guillermo-Benitez-2/publication/365412715_The_rise_and_fall_of_mandrake_in_medicine/links/639c22d3e42faa7e75c8b64b/The-rise-and-fall-of-mandrake-in-medicine.pdf','Manuscrito (PDF)'),('https://cris.haifa.ac.il/en/publications/the-rise-and-fall-of-mandrake-in-medicine/','Registro Universidad de Haifa'),('https://produccioncientifica.ugr.es/documentos/63b0d9820f8bcd1826d03562','Registro Universidad de Granada')],
'bib-sanchez-perez-2019-almond-domestication':[('https://pubmed.ncbi.nlm.nih.gov/31197015/','Resumen PubMed'),('https://iris.cnr.it/handle/20.500.14243/370387','Registro CNR')],
'bib-dong-2023-grapevine-domestications':[('https://boa.unimib.it/handle/10281/405955','Registro Milano-Bicocca'),('https://pubmed.ncbi.nlm.nih.gov/36862793/','Resumen PubMed')],
'bib-mcgovern-2017-neolithic-wine-georgia':[('https://pmc.ncbi.nlm.nih.gov/articles/PMC5715782/','Texto PMC'),('https://pubmed.ncbi.nlm.nih.gov/29133421/','Resumen PubMed')],
'bib-fao-ecocrop-tamarix-aphylla':[('https://ecocrop.apps.fao.org/ecocrop/srv/en/dataSheet?id=10274','Ficha técnica EcoCrop')],
n:[('https://faculty.washington.edu/snoegel/PDFs/articles/Noegel%2020%20-%20JANES%201997.pdf','PDF del autor')],
'bib-angel-walsh-2019-angels':[('https://academic.oup.com/reference/62341/reference-article-abstract/554099989','Extracto editorial')],
'bib-carlill-2014-cherubim-seraphim':[('https://www.tandfonline.com/doi/full/10.1080/1474225X.2014.900713','Editorial'),('https://www.researchgate.net/publication/272122103_Angels_and_archangels_and_all_the_company_of_heaven_The_Old_Testament_background_to_Cherubim_and_Seraphim','Resumen del artículo')],
'bib-day-2012-giants':[('https://www.mohrsiebeck.com/artikel/the-sons-of-god-and-daughters-of-men-and-the-giants-disputed-points-in-the-interpretation-of-genesis-61-4-101628219222712805363944/','Resumen editorial')],
'bib-hess-r-1992-48':[('https://oldtestamentquestions.com/publications/','Bibliografía del autor')],
'bib-ryken-l-wilhoit-1998-71':[('https://openlibrary.org/books/OL357065M/Dictionary_of_biblical_imagery','Registro bibliográfico')]}
cat=json.loads(C.read_text());entries={e['id']:e for e in cat['entries']};assert len(entries)==325
orig=B.read_text();new=orig
added=0;updated=0;existing=[]
for id,items in adds.items():
    ent=entries[id];existing.extend((id,u) for u,t in items if u in ent['enlaces_fuente']);items=[(u,t) for u,t in items if u not in ent['enlaces_fuente']];urls=[u for u,t in items];assert len(urls)==len(set(urls));added+=len(urls);updated+=bool(urls)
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
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c3239-control.json'")
exec(compile(audit,'audit_rsv05c3239','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c2731-control.json').read_text());after=json.loads((E/'rsv05c3239-control.json').read_text())
expected=dict(before['resumen'])
for field in ['enlaces_internos','anclas_internas','enlaces_bibliograficos','citas_en_texto']:expected[field]+=0
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,s in zip(before['fichas'],after['fichas']):
    assert r['ficha']==s['ficha'] and r['fuentes']==s['fuentes'] and r['apoyo']==s['apoyo'],r['ficha']
assert nf.read_bytes()==nf_before
assert added==17 and updated==11,(added,updated,existing)
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['alamo']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05c3239-integracion.json').write_text(json.dumps({'fichas':1,'fuentes_actualizadas':updated,'accesos_nuevos':added,'accesos_ya_existentes':existing,'archivos':diff,'resumen':after['resumen'],'reservas':['Hess: acceso confirmado por responsable editorial; no comprobación directa del asistente; dos citas conservadas','Otras reservas documentales de lotes 8–9 conservadas']},ensure_ascii=False,indent=2)+'\n')

matrix=json.loads((E/'rsv05c-matriz-preliminar.json').read_text())
for row in matrix['pares']:
    if row['integracion']=='propuesta pendiente de aprobación':row['integracion']='lote integrado'
    if row['fuente']=='bib-hess-r-1992-48' and row['ficha']=='nefilim':
        row['grado']='acceso confirmado por responsable editorial'
        row['estado']='validación editorial por el responsable'
        row['reserva']='El responsable confirma acceso a las citas; el asistente solo comprobó metadatos. Conservar ambas citas y apoyo.'
assert len(matrix['pares'])==112 and len({(x['ficha'],x['fuente']) for x in matrix['pares']})==112
matrix['base']='candidato integrado c.32–39; informe rsv05c3239-control.json'
matrix['naturaleza']='Matriz consolidada por pares, con grados de acceso diferenciados; quedan cuatro reservas pendientes de pasaje específico. No certifica lectura íntegra de todas las obras.'
matrix['resumen']={'fuentes':47,'pares':112,'respaldo_registrado':107,'validacion_editorial_responsable':1,'reservas_pendientes':4,'propuestas_sin_integrar':0}
(E/'rsv05c-matriz-consolidada.json').write_text(json.dumps(matrix,ensure_ascii=False,indent=2)+'\n')
