#!/usr/bin/env python3
"""T8-01: isolated full-site copy, approved entry changes; never writes docs."""
import json,re,shutil,hashlib
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'build/t8-site'
OUT=ROOT/'build/t8-reports'
T4=ROOT/'editorial/t4-genesis-1-24'
T6=ROOT/'editorial/t6-genesis-1-24'
T7=ROOT/'editorial/t7-genesis-1-24'
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def save(p,obj): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def html(p): return p.read_text(encoding='utf-8')
def put(p,s): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(str(s),encoding='utf-8')
def soup(s): return BeautifulSoup(s,'html.parser')
def esc(s): return escape(str(s),quote=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
if SITE.exists(): shutil.rmtree(SITE)
shutil.copytree(ROOT/'docs',SITE)
OUT.mkdir(parents=True,exist_ok=True)
entries=load(T4/'candidato/entries.json')
old=load(ROOT/'docs/assets/entries.json')
reg=load(T4/'candidato/registro_maestro.json')
con=load(T4/'consolidacion-candidata.json')
patch=load(T7/'parche-pa07.json')
t6=load(T6/'revision-referencias-historicas.json')
cart=load(ROOT/'editorial/t5-genesis-1-24/parche-registro-cartografico.json')
assert len(entries)==597 and len(reg['entidades'])==598
assert all(entries[f['id']]['body']==f['definitivo'] for f in patch['fichas'])
for r in cart['cambios']:
    item=next(x for x in reg['entidades'] if x['id']==r['id'])
    assert item['mapas']==r['antes'] or item['mapas']==r['despues'],r['id']
    item['mapas']=r['despues']
reg['relaciones_cartograficas_contextuales']=cart['relaciones_contextuales']
# Map from exact verse anchor in the preserved site, including split chapters.
scene_routes={}
scene_files=[]
for p in (SITE/'genesis').glob('*/index.html'):
    text=html(p)
    ids=re.findall(r'\bid="gn-(\d+)-(\d+)"',text)
    if ids:
        scene_files.append(p)
        for c,v in ids:
            scene_routes.setdefault((int(c),int(v)),p.parent.name)
def ref_link(t):
    m=re.match(r'Gn\s+(\d+):(\d+)',t)
    if not m:return esc(t)
    c,v=map(int,m.groups());route=scene_routes.get((c,v))
    if route is None:return esc(t)
    return '<a href="../../../genesis/'+route+'/index.html#gn-'+str(c)+'-'+str(v)+'">'+esc(t)+'</a>'
bibids={'Hess, 2007':'bib-hess-r-2007-8','Strong, 1890':'bib-strong-1890-concordance','Brown et al., 1906':'bib-brown-driver-briggs-1906-lexicon','Ryle, 1921':'bib-ryle-1921-genesis','Metropolitan Museum of Art, s. f.':'bib-metropolitan-museum-of-art-s-f-the-met-collection-catalogo-de','Ter Haar Romeny y De Hoop, 2026':'bib-ter-haar-romeny-de-hoop-2026-shoqet'}
def render(text):
    s=esc(text)
    s=re.sub(r'\[\[([^|\]]+)\|([^\]]+)\]\]',lambda m:'<a href="../../../apendices/'+m[1]+'/index.html">'+m[2]+'</a>',s)
    s=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',s)
    s=re.sub(r'Gn \d+:\d+(?:-(?:\d+:)?\d+)?',lambda m:ref_link(m[0]),s)
    for label,anchor in bibids.items():
        s=s.replace(label,'<a href="../../../bibliografia/index.html#'+anchor+'">'+label+'</a>')
        name,year=label.rsplit(', ',1)
        inline=name+' ('+year+')'
        s=s.replace(inline,'<a href="../../../bibliografia/index.html#'+anchor+'">'+inline+'</a>')
    return s
def section_replace(doc,section,text,refs=''):
    h=next((x for x in doc.select('.entry-body h2') if x.get_text(strip=True)==section),None)
    assert h is not None,section
    p=h.find_next_sibling()
    assert p is not None and p.name=='p',section
    p.replace_with(soup('<p>'+render(text)+(' '+render(refs) if refs else '')+'</p>').p)
def update_backlinks(doc,mentions,add=False):
    a=doc.select_one('.entry')
    if a is None:return False
    b=doc.select_one('.backlinks')
    if b is None:
        if not mentions:return True
        b=soup('<div class="backlinks"><h2>Menciones bíblicas</h2><p></p></div>').div
        a.append(b)
    ps=b.find_all('p')
    # Preserve all non-Genesis entries, and all labels; replace only the list.
    if len(ps)>1:return False
    p=ps[0] if ps else doc.new_tag('p')
    if not ps:b.append(p)
    p.clear()
    p.append(soup(' · '.join(ref_link(t) for t in mentions)))
    return True
# PA-08: supplement the T4 baseline only in the generated candidate.
pa08=load(ROOT/'editorial/t8-genesis-1-24/propuestas-completar-objetos.json')
pa08_report=[]
for proposal in pa08['propuestas']:
    assert proposal['estado']=='aprobada',proposal['id']
    id=proposal['ficha'];x=entries[id];original=x['body']
    marker='### Etimología'
    assert original.count(marker)==1 and '### Características y usos' not in original
    block=''.join('### '+heading+'\n\n'+'\n\n'.join(paragraphs)+'\n\n' for heading,paragraphs in proposal['secciones'].items())
    updated=original.replace(marker,block+marker)
    if id=='objetos/abrevadero':
        old_sentence='El hebreo שֹׁקֶת (*šōqeṯ*) designa un abrevadero o recipiente para beber;'
        new_sentence='El hebreo שֹׁקֶת (*šōqeṯ*) designa un abrevadero o recipiente para beber y deriva de la raíz hebrea *šqh*, «dar de beber» o «regar»;'
        assert updated.count(old_sentence)==1
        updated=updated.replace(old_sentence,new_sentence).replace('Gn 30:41 y Ex 2:16.','Gn 30:41 y Ex 2:16 (Brown et al., 1906).')
    # Preserve the approved list and add contextual reference intervals, not modal mention claims.
    updated=updated.rstrip().removesuffix('.')+'; '+'; '.join(proposal['referencias_adicionales'])+'.'
    x['body']=updated
    entity=next(e for e in reg['entidades'] if e['id']==id)
    entity.setdefault('fuentes',[])
    source='editorial/t8-genesis-1-24/propuestas-completar-objetos.json'
    if source not in entity['fuentes']:entity['fuentes'].append(source)
    pa08_report.append({'id':id,'decision':proposal['id'],'secciones':list(proposal['secciones']),'original':original,'definitivo':updated,'menciones_preservadas':x['mentions']})
save(OUT/'integracion-pa08.json',pa08_report)
# Approved new cards use native production shell and the full approved T4 body.
new_ids=set(entries)-set(old)
assert len(new_ids)==5
templates={'lugares':'lugares/paran','objetos':'objetos/pozo'}
for id in sorted(new_ids):
    x=entries[id];cat,slug=id.split('/')
    doc=soup(html(ROOT/'docs/apendices'/templates[cat]/'index.html'))
    doc.title.string=x['title']+' · BIBLILU'
    doc.select_one('.entry h1').string=x['title']
    body=doc.select_one('.entry-body');body.clear()
    for part in x['body'].split('\n\n'):
        if part.startswith('### '):body.append(soup('<h2>'+esc(part[4:])+'</h2>').h2)
        elif part:body.append(soup('<p>'+render(part)+'</p>').p)
    if id in {'objetos/brazalete','objetos/abrevadero'}:
        # The template Pozo contains backlinks to unrelated later scenes.
        for inherited in doc.select('details.p6-backlinks'):inherited.decompose()
        refs={'objetos/brazalete':[('bib-brown-driver-briggs-1906-lexicon','Brown, Driver y Briggs (1906)'),('bib-metropolitan-museum-of-art-s-f-the-met-collection-catalogo-de','Metropolitan Museum of Art (s. f.)'),('bib-semantics-of-ancient-hebrew-database-s-f-semantics-of-ancient-hebrew-database','Semantics of Ancient Hebrew Database (s. f.)')],'objetos/abrevadero':[('bib-brown-driver-briggs-1906-lexicon','Brown, Driver y Briggs (1906)'),('bib-ter-haar-romeny-de-hoop-2026-shoqet','Ter Haar Romeny y De Hoop (2026)')]}[id]
        body.append(soup('<h2>Bibliografía de apoyo</h2>').h2)
        ul=doc.new_tag('ul')
        for anchor,label in refs:
            ul.append(soup('<li><a href="../../../bibliografia/index.html#'+anchor+'">'+esc(label)+'</a></li>').li)
        body.append(ul)
    for figure in doc.select('.entry figure,.entry .entry-image,.entry .object-illustration'):
        if not figure.find_parent(class_='entry-body'):figure.decompose()
    assert update_backlinks(doc,x['mentions'])
    put(SITE/'apendices'/id/'index.html',doc)
# Apply the explicitly approved content changes to existing cards without
# flattening their headings, illustrations or genealogy blocks.
second=load(T7/'propuestas-segundo-lote.json')['decisiones'][2]['fichas']
third=[f for d in load(T7/'propuestas-tercer-lote.json')['propuestas'] for f in d['fichas']]
updates={f['id']:{**f,'seccion':f.get('seccion','Etimología')} for f in second+third}
assert len(updates)==13
affected={x['id'] for x in con['cambios']}|set(updates)
issues=[]
for id in sorted(affected-new_ids):
    x=entries[id]
    p=SITE/'apendices'/id/'index.html'
    if not p.exists():issues.append({'id':id,'tipo':'ficha_ausente'});continue
    doc=soup(html(p))
    if id in updates:
        f=updates[id]
        tail=re.search(r'(\(Gn [^()]+\))$',x['body']) if f['seccion']=='Etimología' else None
        section_replace(doc,f['seccion'],f['texto'],tail[1] if tail else '')
    for row in t6['referencias']:
        if row['id']!=id or row['clasificacion']!='corregir_cita_erronea':continue
        for a in doc.select('.entry-body a'):
            if a.get_text(strip=True)==row['referencia_original']:
                replacement=row['propuesta'][0];a.replace_with(soup(ref_link(replacement)).a)
        # Exact unlinked occurrences as well, but never the first part of a range.
        for n in list(doc.select_one('.entry-body').find_all(string=True)):
            if n.parent.name=='a':continue
            val=re.sub(re.escape(row['referencia_original'])+r'(?![\d-])',row['propuesta'][0],str(n))
            if val!=str(n):n.replace_with(val)
    if id=='onomastico/cain':
        h=next(x for x in doc.select('.entry-body h2') if x.get_text(strip=True)=='Etimología')
        p2=h.find_next_sibling('p')
        original=str(p2)
        updated=re.sub(r'\(<a[^>]*>Gn 1:26-30</a>;\s*2:7-25;\s*3:1-24;\s*4:1-25;\s*5:1-5;\s*Rom 5:12-14;\s*1 Co 15:22\)',lambda _: '('+ref_link('Gn 4:1-25')+')',original)
        assert original!=updated,id
        p2.replace_with(soup(updated).p)
    c=next((r for r in con['cambios'] if r['id']==id),None)
    if c:
        for addition in c.get('adiciones_cuerpo_propuestas',[]):
            if addition not in x['body']:
                x['body']+=' '+addition
            doc.select_one('.entry-body').append(soup('<p>'+render(addition)+'</p>').p)
    if not update_backlinks(doc,x['mentions']):issues.append({'id':id,'tipo':'estructura_backlinks_no_estandar'})
    put(p,doc)
# Include new cards in native category directories, without rebuilding existing rows.
for cat in ['lugares','objetos']:
    p=SITE/'apendices'/cat/'index.html';doc=soup(html(p));lst=doc.select_one('.entry-list')
    for id in sorted(new_ids):
        if not id.startswith(cat+'/'):continue
        slug=id.split('/')[1];x=entries[id]
        assert not lst.select_one('a[href="'+slug+'/index.html"]')
        row=soup('<a class="entry-row '+cat+'" data-search="'+esc(x['title']+' '+x['body'])+'" href="'+slug+'/index.html"><strong>'+esc(x['title'])+'</strong><span>↗</span></a>').a
        import unicodedata
        def key(v):return ''.join(ch for ch in unicodedata.normalize('NFD',v.casefold()) if not unicodedata.combining(ch))
        target=next((r for r in lst.select('a.entry-row') if key(r.strong.get_text())>key(x['title'])),None)
        if target:target.insert_before(row)
        else:lst.append(row)
    count=len(lst.select('a.entry-row'))
    doc.select_one('.directory .eyebrow').string=str(count)+' ENTRADAS'
    doc.select_one('#result-count').string=str(count)+' entradas'
    put(p,doc)
# Candidate modal catalog uses the approved text. Preserve independent source data.
save(SITE/'assets/entries.json',entries)
save(OUT/'registro-maestro-candidato.json',reg)
unchanged=[p for p in scene_files if all(int(c)>=25 for c in re.findall(r'\bid="gn-(\d+)-\d+"',html(p)))]
assert len(unchanged)==19
assert all(sha(p)==sha(ROOT/'docs'/p.relative_to(SITE)) for p in unchanged)
missing=[x['id'] for x in reg['entidades'] if not (SITE/'apendices'/x['id']/'index.html').exists()]
report={'fase':'T8','lote':'T8-01','fichas_afectadas':len(affected),'altas':len(new_ids),'fichas_T7':len(updates),'entradas_modales':len(entries),'rutas_registro':len(reg['entidades']),'rutas_ausentes':missing,'incidencias':issues,'regresion_escenas_identicas':len(unchanged),'publicacion':False,'reserva':'Lote inicial; bibliografía, visores, índices globales y escenas BES se integran en T8-02.'}
save(OUT/'integracion-fichas.json',report)
print(json.dumps(report,ensure_ascii=False))
assert not missing and not issues
