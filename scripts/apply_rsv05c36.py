#!/usr/bin/env python3
"""Integrate approved RSV-05c.3-6, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
n='bib-nicholson-2025-panthera-leo-the-iucn-red';a9='bib-amar-2009-identification-of-kosher-species-of';a0='bib-amar-2010-ritually-clean-ungulates';k='bib-keil-delitzsch-1866-pentateuch';d='bib-day-j-2013-69'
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
change('leon',[('Actualmente ha desaparecido de Oriente Próximo y sus poblaciones silvestres asiáticas se concentran en el estado de Guyarat, al oeste de la India.','Actualmente ha desaparecido de Oriente Próximo y sus poblaciones silvestres asiáticas se concentran en el estado de Guyarat, al oeste de la India ('+link(n,'Nicholson et al., 2025')+').')],[n])
change('ciervo',[('A partir de los datos textuales y arqueozoológicos, Amar et al. ('+link(a9,'2009')+', '+link(a0,'2010')+') proponen que comprendía las distintas especies de cérvidos presentes en el antiguo Israel:','A partir de datos textuales y arqueozoológicos, Amar et al. ('+link(a9,'2009')+', '+link(a0,'2010')+') proponen que podía abarcar los cérvidos del antiguo Israel o, alternativamente, limitarse a las especies de mayor tamaño. Entre las especies documentadas se encuentran:'),('<p>Corzo (Capreolus capreolus).</p>','<p>Corzo (Capreolus capreolus).</p><p>Los autores consideran poco probable que el término designara exclusivamente al corzo y contemplan también la posibilidad de que se refiriera solo al gamo persa. Estos datos no permiten identificar una especie concreta en Génesis 49:21 ('+link(a0,'Amar et al., 2010, pp. 13, 21')+').</p>')],[a0])
change('cuervo',[('Según una interpretación de '+link(k,'Keil y Delitzsch (1866)')+',','Según una interpretación de C. F. Keil, recogida en el comentario de '+link(k,'Keil y Delitzsch (1866)')+',')])
adds={
n:[('https://www.gbif.org/dataset/19491596-35ae-4a91-9a98-85cf505f1bd3/taxon/15951','Registro GBIF'),('https://iucnredlist.yesdonations.com/species/15951/280792135/pdf','Reproducción HTML de la evaluación')],
a9:[('https://www.jstor.org/stable/23408146','Registro JSTOR')],
a0:[('https://halachicadventures.com/wp-content/uploads/2009/09/Amar-Bochnick-and-Bar-Oz-JHS.pdf','Texto completo (PDF)')],
k:[('https://www.studylight.org/commentary/genesis/8-6.html','Transcripción del comentario'),('https://logia.faith/works/keil-genesis/gen/8/','Transcripción del capítulo')],
d:[('https://www.bloomsbury.com/uk/from-creation-to-babel-studies-in-genesis-111-9780567215093/','Editorial'),('https://bibleinterp.arizona.edu/articles/2015/04/day398028','Adaptación del autor (2015)')]
}
cat=json.loads(C.read_text());entries={e['id']:e for e in cat['entries']};assert len(entries)==325
oldtitle='Identification of kosher species of animals in the light of archaeozoological research [Artículo en hebreo]'
newtitle='זיהוי החיות הטהורות שבמקרא לאור מחקר הארכאו-זואולוגיה [Identification of kosher species of animals in the light of archaeozoological research]'
assert entries[a9]['apa'].count(oldtitle)==1
entries[a9]['apa']=entries[a9]['apa'].replace(oldtitle,newtitle)
orig=B.read_text();new=orig
for id,items in adds.items():
    ent=entries[id];urls=[u for u,t in items];assert not set(urls)&set(ent['enlaces_fuente']),id
    ent['enlaces_fuente']+=urls
    pat=r'<article\b[^>]*\bid="'+re.escape(id)+r'"[^>]*>[\s\S]*?</article>'
    m=re.search(pat,new);assert m
    a=m[0];b=a
    if id==a9:
        assert b.count(oldtitle)==1
        b=b.replace(oldtitle,newtitle)
        b=b.replace(oldtitle.lower(),newtitle.lower())
    p=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',b);assert p
    suffix=''.join(' · <a class="bib-external" href="'+html.escape(u,quote=True)+'" rel="noopener noreferrer" target="_blank">'+html.escape(t)+'</a>' for u,t in items)
    b=b[:p.end()-4]+suffix+b[p.end()-4:]
    assert [(t['href'],tx(t)) for t in soup(a).select('details a[href]')]==[(t['href'],tx(t)) for t in soup(b).select('details a[href]')]
    new=new[:m.start()]+b+new[m.end():]
B.write_text(new);C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c36-control.json'")
exec(compile(audit,'audit_rsv05c36','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c12-control.json').read_text());after=json.loads((E/'rsv05c36-control.json').read_text())
expected=dict(before['resumen'])
for field in ['enlaces_internos','anclas_internas','enlaces_bibliograficos','citas_en_texto']:expected[field]+=2
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,s in zip(before['fichas'],after['fichas']):
    assert r['ficha']==s['ficha'] and r['fuentes']==s['fuentes'] and r['apoyo']==s['apoyo'],r['ficha']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['leon','ciervo','cuervo']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05c36-integracion.json').write_text(json.dumps({'fichas':3,'fuentes_actualizadas':5,'accesos_nuevos':8,'archivos':diff,'resumen':after['resumen'],'reservas':['Nicholson: DOI canónico no recuperado','Amar 2009: no texto íntegro','Keil: impresión exacta no inspeccionada','Day/Gordon-Rendsburg: pasajes de merismo no recuperados']},ensure_ascii=False,indent=2)+'\n')
