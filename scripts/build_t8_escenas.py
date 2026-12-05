#!/usr/bin/env python3
"""T8-02. Integrate approved T7 into isolated native site; no publication."""
import json,re,shutil,hashlib,os
from pathlib import Path
from urllib.parse import urlsplit,unquote,quote
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'build/t8-site'
OUT=ROOT/'build/t8-reports'
PRE=ROOT/'editorial/t5-genesis-1-24/candidato'
T4=ROOT/'editorial/t4-genesis-1-24'
T5=ROOT/'editorial/t5-genesis-1-24'
T6=ROOT/'editorial/t6-genesis-1-24'
T7=ROOT/'editorial/t7-genesis-1-24'
def read(p):return p.read_text(encoding='utf-8')
def load(p):return json.loads(read(p))
def put(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(str(s),encoding='utf-8')
def save(p,v):put(p,json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def soup(s):return BeautifulSoup(s,'html.parser')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(source,dest):return quote(os.path.relpath(dest,source.parent),safe='/')
scenes=load(ROOT/'editorial/t0-transicion-genesis-bes2026.json')['inventario']['escenas']
routes={i+1:SITE/row['ruta'].removeprefix('docs/') for i,row in enumerate(scenes[:15])}
resourceplan=load(T5/'plan-insercion-recursos.json')['recursos']
entries=load(SITE/'assets/entries.json')
patch=load(T7/'parche-pa07.json')
notes=load(T6/'plan-revision-notas.json')['notas']
patched={x['id']:x['definitivo'] for x in patch['notas']}
expected=load(ROOT/'data/genesis_1_24_bes.json')
expected_text={'gn-'+str(v['chapter'])+'-'+str(v['verse']):v['text'] for v in expected}
layer=load(ROOT/'editorial/t3-genesis-1-24/control-cobertura-y-capa-provisional.json')
expected_links={x['ref']+'|'+str(x['inicio'])+'|'+x['id']:x['termino'] for x in layer['enlaces_propuestos']}
# Copy only approved revised graphic files into their native asset paths.
assets={}
for r in resourceplan:
    src=ROOT/r['fuente'];dst=SITE/'assets'/r['asset']
    assert src.is_file(),src
    if not r['fuente'].startswith('docs/'):
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    assert sha(src)==sha(dst),r['asset']
    assets[src.resolve()]=dst
# Resolve original preview URLs onto final native paths.
newbib=PRE/'bibliografia/index.html'
route_map={ (PRE/'borradores'/f'{i:02}'/'index.html').resolve():p for i,p in routes.items() }
def mapped(p):
    p=p.resolve()
    if p in route_map:return route_map[p]
    if p in assets:return assets[p]
    if p==newbib.resolve():return SITE/'bibliografia/index.html'
    if p==(PRE/'visores/mapas/index.html').resolve():return SITE/'apendices/mapas/index.html'
    if p==(PRE/'visores/genealogias/index.html').resolve():return SITE/'assets/genealogias/visor.html'
    try:return SITE/p.relative_to(ROOT/'docs')
    except ValueError:pass
    try:return SITE/'apendices'/p.relative_to(T4/'candidato/apendices')
    except ValueError:pass
    raise ValueError('Destino candidato sin correspondencia: '+str(p))
def rebase(node,source,dest):
    for tag in node.find_all(['a','img','link','script','iframe','source']):
        for attr in ['href','src']:
            if not tag.has_attr(attr):continue
            val=tag[attr];u=urlsplit(val)
            if u.scheme or u.netloc or not u.path:continue
            target=mapped(source.parent/unquote(u.path))
            tag[attr]=rel(dest,target)+('?' +u.query if u.query else '')+('#'+u.fragment if u.fragment else '')
# Preserve native design and reader controls, scope new rules only to first 15 scenes.
css="""/* T8: approved responsive layout, restricted to migrated scenes. */
.t8-scene .t8-layout{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:clamp(24px,4vw,70px);align-items:start;max-width:1370px}
.t8-scene .t8-main{min-width:0}
.t8-scene .t5-side{position:sticky;top:18px;max-height:calc(100vh - 36px);overflow:auto;min-width:0;max-width:none;width:100%;margin:0;align-self:start}
.t8-scene .t5-figure{margin:0 0 1.5rem;width:100%;min-width:0}
.t8-scene .t5-figure img{display:block;width:100%;max-height:70vh;object-fit:contain;background:#efede5;border-radius:4px}
.t8-scene .t5-figure figcaption{font:13px/1.5 system-ui,sans-serif;color:var(--muted);margin-top:8px;overflow-wrap:anywhere}
.t8-scene .resource-slot{margin:1.5rem 0;border:0;padding:0}
.t8-scene .resource-slot:empty,.t8-scene .resource-slot:not(:has(.t5-inline:not(.t5-mobile-only))){margin:0}
.t8-scene .t5-mobile-only{display:none}
.t8-scene .t5-side [hidden]{display:none!important}
.t8-scene .t5-side-nav{font:13px system-ui,sans-serif;display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px}
.t8-scene .t5-side-nav button{font:inherit;border:1px solid var(--line);background:var(--paper);color:var(--green);border-radius:4px;padding:6px;cursor:pointer}
.t8-scene .t5-side-nav button[aria-pressed=true]{background:var(--green);color:white}
.t8-scene .t5-detail summary{font:15px/1.5 system-ui,sans-serif;cursor:pointer;color:var(--green)}
.t8-scene .divine .entry-link{color:inherit}.t8-scene .entry-link .divine{color:var(--divine)}
.t8-scene.hide-colors .verses .entry-link,.t8-scene.hide-colors .verses .entry-link .divine{color:inherit}
.t8-scene.hide-images .t8-layout{display:block;max-width:850px}
.t8-scene.hide-images .t5-side,.t8-scene.hide-images .resource-slot{display:none!important}
.t8-scene .notes ol{list-style:none;padding-inline-start:0}
.t8-scene .legacy-note-anchor{display:inline;scroll-margin-top:2rem}
.t8-scene .verses #gn-3-1{margin-top:0}
@media(max-width:850px){.t8-scene .t8-layout{display:block}.t8-scene .t5-side{display:none}.t8-scene .t5-mobile-only{display:block}.t8-scene .t5-figure img{max-height:none}.t8-scene .resource-slot:not(:has(.t5-inline:not(.t5-mobile-only))){margin:1.5rem 0}}
@media print{.t8-scene .t8-layout{display:block}.t8-scene .t5-side{display:none}.t8-scene .t5-mobile-only{display:block}}
"""
put(SITE/'assets/t8-reader.css',css)
# Use the approved T5 panel interaction verbatim, but scoped by scene.
js="""(()=>{const side=document.querySelector('.t8-scene .t5-side');if(!side||side.dataset.static==='true')return;const panels=[...side.querySelectorAll('[data-panel]')],buttons=[...side.querySelectorAll('button[data-target]')];if(!panels.length)return;const set=i=>{panels.forEach((p,j)=>{p.hidden=j!==i;p.setAttribute('aria-hidden',String(j!==i))});buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));};buttons.forEach((b,i)=>b.addEventListener('click',()=>set(i)));const markers=panels.map(p=>document.getElementById('gn-'+p.dataset.after.replace(':','-')));const update=()=>{let index=0;for(let i=0;i<markers.length-1;i++){if(markers[i]&&markers[i].getBoundingClientRect().bottom<window.innerHeight*.36)index=i+1;}set(index);};let pending=false;addEventListener('scroll',()=>{if(!pending){pending=true;requestAnimationFrame(()=>{update();pending=false;});}},{passive:true});update();})();"""
put(SITE/'assets/t8-reader.js',js)
tot={'escenas':0,'versiculos':0,'enlaces_entidades':0,'notas_visibles':0,'anclas_notas_retiradas':0,'recursos':0,'anclas_historicas':0,'parrafos':0,'cortes':0}
seen=set();seenlinks=set();checks=[]
for i,row in enumerate(scenes[:15],1):
    dest=routes[i];src=PRE/'borradores'/f'{i:02}'/'index.html'
    draft=soup(read(src));doc=soup(read(dest))
    oldlayout=doc.select_one('.reading-layout');assert oldlayout is not None,i
    original_notes=doc.select_one('.editorial-notes, .footnotes, .notes');assert original_notes is not None,i
    notes_inside=oldlayout in original_notes.parents
    original_notes['class']=list(dict.fromkeys(original_notes.get('class',[])+['notes']))
    verses=draft.select_one('article.verses');side=draft.select_one('.t5-side');nsec=draft.select_one('.notes')
    assert all(x is not None for x in [verses,side,nsec]),i
    rebase(verses,src,dest);rebase(side,src,dest);rebase(nsec,src,dest)
    for a in verses.select('a.entry-link'):
        id=a['data-entry'];a['href']=rel(dest,SITE/'apendices'/id/'index.html')
        assert id in entries,id
        a['class']=list(dict.fromkeys(a.get('class',[])+['term',id.split('/')[0]]))
    for a in verses.select('sup.fn-marker a'):
        a['class']=['fn-link'];a['data-note']=a['id'].removeprefix('fnref-')
    for f in [*verses.select('.t5-figure'),*side.select('.t5-figure')]:
        im=f.img
        if not im.find_parent('a'):
            a=draft.new_tag('a',href=im['src']);a['aria-label']='Abrir imagen ampliada: '+im.get('alt','');im.wrap(a)
    for a in nsec.select('a[data-entry]'):
        id=a['data-entry'];a['href']=rel(dest,SITE/'apendices'/id/'index.html')
    # Preserve native note-section heading/structure and replace only list.
    original_notes.select_one('ol').replace_with(nsec.select_one('ol').extract())
    layout=doc.new_tag('div',attrs={'class':'reading-layout t8-layout'})
    main=doc.new_tag('div',attrs={'class':'t8-main'})
    main.append(verses.extract())
    if notes_inside:main.append(original_notes.extract())
    layout.append(main)
    side['class']=list(dict.fromkeys(side.get('class',[])+['reading-art']))
    layout.append(side.extract());oldlayout.replace_with(layout)
    doc.body['class']=['reader','t8-scene']
    doc.select_one('.subtitle').string=f"La Biblia en Español Sencillo 2026 (BES) · Génesis {row['inicio']}–{row['final']}"
    for text in doc.footer.find_all(string=True):
        if 'RVR' in text or 'Reina-Valera' in text:text.replace_with('Español · BES 2026')
    for asset in ['p2-prose.css','t8-reader.css']:
        doc.head.append(doc.new_tag('link',rel='stylesheet',href='../../assets/'+asset))
    doc.head.append(doc.new_tag('script',src='../../assets/t8-reader.js',defer=''))
    doc.head.append(doc.new_tag('meta',attrs={'name':'robots','content':'noindex,nofollow'}))
    # Preserve ancillary native sections, including Creation infographic and credits.
    for a in doc.select('.related-articles a'):
        if not a.find_next_sibling('small'):
            a.insert_after(soup(' <small>(Próximamente)</small>').small)
    # Verify literal text by restoring the editorial punctuation represented in data-source-char.
    for v in doc.select('.verse-inline'):
        id=v['id'];assert id not in seen;seen.add(id)
        clone=soup(str(v.select_one('.bes-text')))
        for x in clone.select('[data-source-char]'):x.replace_with(x['data-source-char'])
        assert clone.get_text()==expected_text[id],id
    for a in doc.select('article.verses a.entry-link'):
        key=a['data-ref']+'|'+a['data-inicio']+'|'+a['data-entry']
        assert key in expected_links and key not in seenlinks,key
        clone=soup(str(a))
        for x in clone.select('[data-source-char]'):x.replace_with(x['data-source-char'])
        assert clone.get_text()==expected_links[key],key
        seenlinks.add(key)
    ids=[x['id'] for x in doc.select('[id]')];assert len(ids)==len(set(ids)),f'IDs duplicados escena {i}'
    visible=doc.select('.notes li[id^="fn-"]')
    approved=[n for n in notes if n['escena']==i and n['decision_T6']!='retirar']
    assert len(visible)==len(approved),i
    for n in approved:
        li=doc.select_one('#fn-'+str(n['id']))
        approved_html=soup(patched.get(n['id'],n['html_definitivo']))
        assert li.get_text()==approved_html.get_text(),n['id']
        assert doc.select_one('#fnref-'+str(n['id']))['data-note']==str(n['id'])
    assets_seen={x['data-asset'] for x in doc.select('.t5-figure')}
    assert assets_seen=={r['asset'] for r in resourceplan if r['escena']==i},i
    counts={'escenas':1,'versiculos':len(doc.select('.verse-inline')),'enlaces_entidades':len(doc.select('article.verses a.entry-link')),'notas_visibles':len(visible),'anclas_notas_retiradas':len(doc.select('.legacy-note-anchor')),'recursos':len(assets_seen),'anclas_historicas':len(doc.select('.legacy-anchor')),'parrafos':len(doc.select('.prose-paragraph')),'cortes':len(doc.select('.resource-slot'))}
    for k,v in counts.items():tot[k]+=v
    checks.append({'escena':i,'ruta':str(dest.relative_to(SITE)),**counts})
    put(dest,doc)
assert set(expected_text)==seen and set(expected_links)==seenlinks
assert tot=={'escenas':15,'versiculos':659,'enlaces_entidades':1203,'notas_visibles':149,'anclas_notas_retiradas':8,'recursos':52,'anclas_historicas':114,'parrafos':307,'cortes':47},tot
# Reuse native bibliography from T7 with all paths mapped to final locations.
bibdest=SITE/'bibliografia/index.html';bib=soup(read(newbib));rebase(bib,newbib,bibdest)
# PA-08: explicit bibliographic record and bidirectional uses.
pa08=load(ROOT/'editorial/t8-genesis-1-24/propuestas-completar-objetos.json')
newid='bib-ter-haar-romeny-de-hoop-2026-shoqet'
assert not bib.select_one('#'+newid)
source=pa08['propuestas'][1]['fuentes'][0]
anchor=bib.select_one('#bib-semantics-of-ancient-hebrew-database-s-f-semantics-of-ancient-hebrew-database')
assert anchor
from html import escape
newref='Ter Haar Romeny, B., &amp; De Hoop, R. (2026, 31 de marzo). <em>שֹׁ֫קֶת šṓqet – Drinking-trough</em> [Trabajo en desarrollo]. Semantics of Ancient Hebrew Database. <a class="bib-external" href="'+source['url']+'" rel="noopener noreferrer" target="_blank">'+source['url']+'</a>'
article=soup('<article class="bib-item" data-categories="Objetos" data-search="'+escape('Ter Haar Romeny, B., De Hoop, R. 2026 shoqet drinking-trough abrevadero Semantics of Ancient Hebrew Database',quote=True)+'" id="'+newid+'"><p class="bib-reference">'+newref+'</p></article>').article
anchor.insert_after(article)
uses={'bib-brown-driver-briggs-1906-lexicon':['Brazalete','Abrevadero'],'bib-metropolitan-museum-of-art-s-f-the-met-collection-catalogo-de':['Brazalete'],'bib-semantics-of-ancient-hebrew-database-s-f-semantics-of-ancient-hebrew-database':['Brazalete'],newid:['Abrevadero']}
for aid,names in uses.items():
    item=bib.select_one('#'+aid);assert item,aid
    det=item.select_one('details.bib-uses')
    if not det:
        det=soup('<details class="bib-uses"><summary>Fichas relacionadas · 0</summary><ul></ul></details>').details
        item.append(det)
    ul=det.select_one('ul')
    for name in names:
        href='../apendices/objetos/'+name.lower()+'/index.html'
        if not item.select_one('a[href="'+href+'"]'):ul.append(soup('<li><a href="'+href+'">'+name+'</a></li>').li)
    summary=det.summary
    label=summary.get_text().split(' · ')[0]
    summary.string=label+' · '+str(len(ul.select('li')))
put(bibdest,bib)
# Native map catalog and map viewer preserve existing public routes.
mapcat=load(T5/'recursos/catalogo-mapas-candidato.json');assert len(mapcat)==26
for m in mapcat:assert (SITE/'assets'/m['asset']).is_file(),m['id']
save(SITE/'assets/mapas/catalogo.json',mapcat)
mapjs=SITE/'assets/mapas/visor.js';s=read(mapjs)
s=s.replace("if(!labels.length&&norm(m.title).includes(q))","for(const c of (m.contextos||[])){if(norm(c.label+' '+c.id.replaceAll('-',' ')).includes(q)){const a=document.createElement('a');a.href='#mapa='+m.id+'&contexto='+encodeURIComponent(c.id);a.textContent=c.label+' (contexto) · '+m.title;results.append(a);count++;}}\n   if(!labels.length&&norm(m.title).includes(q))")
s=s.replace("let drag,moved=false;","if(m.nota){const p=document.createElement('p');p.textContent=m.nota;caption.append(p);}for(const c of (m.contextos||[])){const p=document.createElement('p'),a=document.createElement('a');a.href=base+'apendices/'+c.id+'/index.html';a.textContent=c.label+' ↗';p.append(a,document.createTextNode(' · '+c.texto));caption.append(p);if(new URLSearchParams(location.hash.slice(1)).get('contexto')===c.id)status.textContent=c.label+': referencia contextual, sin punto propio.';}\n   let drag,moved=false;")
assert 'c.texto' in s;put(mapjs,s)
mapindex=SITE/'apendices/mapas/index.html';doc=soup(read(mapindex).replace('los 25 mapas','los 26 mapas'))
ul=doc.select_one('details ul')
assert ul is not None
if not ul.select_one('a[href="../../assets/mapa-ararat.svg"]'):
    ul.insert(0,soup('<li><a href="../../assets/mapa-ararat.svg">Diluvio · Montes de Ararat (región)</a></li>').li)
put(mapindex,doc)
gene=SITE/'assets/genealogias/visor.html';s=read(gene).replace('Askenaz','Asquenaz').replace('Fut','Put')
s=s.replace('según Reina-Valera 1960. Los nombres de las imágenes de referencia se normalizan a esta versión.','según las láminas históricas con los rótulos Asquenaz y Put adaptados a BES 2026. Se conserva la relación Casluhim → Filisteos (véase Gn 10:14).')
put(gene,s)
# Native map links on the four newly relevant entries and removal of old Paran marker.
reg=load(OUT/'registro-maestro-candidato.json')
mapaffected={x['id'] for x in load(T5/'parche-registro-cartografico.json')['cambios']}|{'lugares/encina-de-more'}
for x in reg['entidades']:
    id=x['id']
    if id not in mapaffected:continue
    dest=SITE/'apendices'/id/'index.html';doc=soup(read(dest));body=doc.select_one('.entry-body')
    if body is None:continue
    for old in body.select('.map-links'):old.decompose()
    refs=x['mapas']
    if refs or id=='lugares/encina-de-more':
        group=soup('<div class="map-links"><strong>En los mapas</strong></div>').div
        for m in refs:
            a=doc.new_tag('a',href='../../../apendices/mapas/index.html#mapa='+quote(m['mapa'])+'&lugar='+quote(id,safe=''))
            a.string=next((k['title'] for k in mapcat if k['id']==m['mapa']),m['rotulo'])+' ↗';group.append(a)
        if id=='lugares/encina-de-more':
            a=doc.new_tag('a',href='../../../apendices/mapas/index.html#mapa=viaje-1&contexto=lugares%2Fencina-de-more');a.string='Entorno de Siquem (sin punto propio) ↗';group.append(a)
        body.append(group)
    put(dest,doc)
# Update the site index and credits; retain historical credit to RVR.
p=SITE/'genesis/index.html';s=read(p).replace('34 escenas · Génesis 1–24: RVR1960 · Génesis 25–50: BES 2026','34 escenas · Génesis 1–50: BES 2026').replace('escenas 1–15 RVR1960; escenas 16–34 BES 2026. Migración de las primeras quince escenas reservada para la Etapa II.','Génesis 1–50: La Biblia en Español Sencillo 2026 (BES).').replace('Español · RVR60 / BES 2026','Español · BES 2026');put(p,s)
p=SITE/'sobre/index.html';s=read(p).replace('Texto base: Reina-Valera 1960 para Génesis 1–24 y La Biblia en Español Sencillo 2026 (BES) para Génesis 25–50. Se conserva la redacción de cada traducción. La migración de las primeras quince escenas a BES corresponde a una etapa posterior.','Texto base: La Biblia en Español Sencillo 2026 (BES) para Génesis 1–50. Se conserva la redacción de la traducción. La Reina-Valera 1960 se utilizó en la edición anterior de las primeras quince escenas.').replace('Español · RVR60 / BES 2026','Español · BES 2026');put(p,s)
# Normalize mixed-edition labels on non-reader pages, never modify the 19 preserved scenes.
for p in SITE.rglob('*.html'):
    if p.parent.parent==SITE/'genesis' or p==gene:continue
    s=read(p);new=s.replace('Español · RVR60 / BES 2026','Español · BES 2026')
    if s!=new:put(p,new)
p=SITE/'apendices/index.html';s=read(p);s=s.replace('104 entradas','107 entradas').replace('34 entradas','36 entradas').replace('25 mapas','26 mapas');put(p,s)
# Compare all 19 existing BES scene files byte for byte.
index=soup(read(SITE/'genesis/index.html'))
scene_links=index.select('.chapter-grid')[0].select('a[href]')
all_routes=[SITE/'genesis'/a['href'] for a in scene_links]
assert len(all_routes)==34 and all_routes[:15]==list(routes.values()),[str(p) for p in all_routes]
late=all_routes[15:]
assert len(late)==19 and all(sha(p)==sha(ROOT/'docs'/p.relative_to(SITE)) for p in late)
report={'fase':'T8','lote':'T8-02','totales':tot,'escenas':checks,'mapas':26,'bibliografia':'integrada_T7','regresion_escenas_identicas':19,'publicacion':False,'reserva':'Control estático de integración. Navegación efectiva, recursos auxiliares, estilos y capturas se auditan en T8-03.'}
save(OUT/'integracion-escenas.json',report);print(json.dumps(report,ensure_ascii=False))
