#!/usr/bin/env python3
"""Integrate approved RSV-05c.27-31, verify exact scope and link changes."""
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
k='bib-kitchener-2017-a-revised-taxonomy-of-the';br='bib-bray-2014-genetic-variation-and-subspecific-status';bi='bib-biton-2021-snake-human-interactions';p='bib-cornell-rock-pigeon'
change('leon',[('Según la revisión taxonómica de '+link(k,'Kitchener et al. (2017)'),'Según la revisión taxonómica de '+link(k,'Kitchener et al. (2017, p. 72)'))])
change('lobo',[('Los estudios genéticos respaldan la diferenciación del lobo árabe (<em>Canis lupus arabs</em>) en la península arábiga ('+link(br,'Bray et al., 2014')+').','A partir de muestras procedentes de Arabia Saudí, '+link(br,'Bray et al. (2014)')+' propusieron mantener provisionalmente el reconocimiento del lobo árabe (<em>Canis lupus arabs</em>) como subespecie.')])
adds={
k:[('https://fishingcat.org/wp-content/uploads/2020/10/kitchener-et-al-2016.pdf','Informe completo (PDF)'),('https://repository.si.edu/items/3d130d51-a9e7-47b0-b24a-422fbebce472','Repositorio Smithsonian'),('https://www.catsg.org/classification','Grupo de clasificación')],
br:[('https://wildsolutions.nl/wp-content/uploads/Bray-et-al.-Subspecific_status_of_wolf_in_Saudi_Arabia-2014.pdf','Pruebas editoriales (PDF)'),('https://www.sciencedirect.com/science/article/pii/S1616504714000603','Editorial')],
bi:[('https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0247283','Texto editorial'),('https://pubmed.ncbi.nlm.nih.gov/33630883/','Resumen PubMed'),('https://pmc.ncbi.nlm.nih.gov/articles/PMC7906325/','Repositorio PMC')],
p:[('https://www.allaboutbirds.org/guide/Rock_Pigeon/overview','Información general y domesticación')]}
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
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c2731-control.json'")
exec(compile(audit,'audit_rsv05c2731','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c2226-control.json').read_text());after=json.loads((E/'rsv05c2731-control.json').read_text())
expected=dict(before['resumen'])
for field in ['enlaces_internos','anclas_internas','enlaces_bibliograficos','citas_en_texto']:expected[field]+=0
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,s in zip(before['fichas'],after['fichas']):
    assert r['ficha']==s['ficha'] and r['fuentes']==s['fuentes'] and r['apoyo']==s['apoyo'],r['ficha']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['leon','lobo']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05c2731-integracion.json').write_text(json.dumps({'fichas':2,'fuentes_actualizadas':updated,'accesos_nuevos':added,'accesos_ya_existentes':existing,'archivos':diff,'resumen':after['resumen'],'reservas':['Kitchener: año editorial 2017 frente a cita interna 2016','Bray: alcance Arabia Saudí, reconocimiento provisional','Cornell/BirdLife: acceso directo limitado, evaluación fechada']},ensure_ascii=False,indent=2)+'\n')
