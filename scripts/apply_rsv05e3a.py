#!/usr/bin/env python3
"""Integrate approved RSV-05e.3a–g and preserve chronological numbering."""
from pathlib import Path
import json,re,subprocess
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from renumber_genesis_pa09a import SCENES,translate,translate_external
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/rsv-seres-vivos'
def soup(x):return BeautifulSoup(x,'html.parser')
def once(x,a,b):
    assert x.count(a)==1,(a,x.count(a));return x.replace(a,b,1)
def link(sl,txt):return f'<a class="term animales" data-entry="animales/{sl}" href="../../apendices/animales/{sl}/index.html">{txt}</a>'
def citation():return '<a href="../../bibliografia/index.html#bib-brown-driver-briggs-1906-lexicon">Brown et al., 1906</a>'
def editnote(s,n,old,new,first=False):
    m=re.search(r'<li\b[^>]*\bid="fn-'+str(n)+r'"[^>]*>[\s\S]*?</li>',s);assert m
    assert old in m[0]
    if not first:assert m[0].count(old)==1,(n,old)
    return s[:m.start()]+m[0].replace(old,new,1)+s[m.end():]
def marker(n):return f'<sup class="fn-marker"><a class="fn-link" id="fnref-{n}" data-note="{n}" href="#fn-{n}" aria-label="Nota {n}">{n}</a></sup>'
def addnote(s,v,end,n,nextnum,body,value=False,p6=False):
    start=s.index('id="'+v+'"')
    i=s.index(end,start)+len(end)
    assert i<s.index('id="gn-',start+len(v)+5)
    s=s[:i]+marker(n)+s[i:]
    note=f'<li id="fn-{n}"'+(f' value="{n}"' if value else '')+f'><b>{n}</b><div>'+('<span class="p6-note-text">'+body+'</span>' if p6 else body)+f' <a aria-label="Volver al versículo" href="#fnref-{n}">↩</a></div></li>'
    m=re.search(r'<li\b[^>]*\bid="fn-'+str(nextnum)+r'"',s);assert m
    return s[:m.start()]+note+s[m.start():]
before={rel:(D/rel).read_text() for rel in SCENES}
work=dict(before)
for sc,n,old,new,first in [
 ('2',9,'<em>śîaḥ haśśāḏeh</em>',link('zarzal','<em>śîaḥ haśśāḏeh</em>'),False),
 ('6',55,'<em>nefilim</em>',link('nefilim','<em>nefilim</em>'),True),
 ('15',103,'fuera una paloma','fuera una '+link('paloma','paloma'),False),
 ('16',112,'ángel de Jehová',link('angel-de-jehova','ángel de Jehová'),False),
 ('29-31',184,'mandrágoras',link('mandragora','mandrágoras'),False)
]:
    rel=f'genesis/{sc}/index.html';work[rel]=editnote(work[rel],n,old,new,first)
rel='genesis/20/index.html'
work[rel]=addnote(work[rel],'gn-21-33',' eterno.</span>',261,131,'El término hebreo <em>ʾēšel</em>, traducido aquí por BES 2026 como «árbol», se identifica habitualmente con el '+link('tamarisco','tamarisco')+' ('+citation()+'). El texto no permite determinar una especie concreta.',value=True)
rel='genesis/25-19/index.html'
work[rel]=addnote(work[rel],'gn-25-34','derecho de hijo mayor.',262,156,'Literalmente, «guiso de '+link('lentejas','lentejas')+'». El término hebreo <em>ʿădāšîm</em> designa las lentejas ('+citation()+').',p6=True)
# Use the existing PA-09a reversible renumbering functions.
order=list(range(1,131))+[261]+list(range(131,156))+[262]+list(range(156,261))
mapping=dict(zip(order,range(1,263)));inverse={v:k for k,v in mapping.items()}
for rel in SCENES:
    x=work[rel];y=translate(x,mapping);assert translate(y,inverse)==x,rel
    if y!=before[rel]:(D/rel).write_text(y)
    # Compare complete original content with only approved note changes and new markers removed.
    a,b=soup(before[rel]),soup(translate(y,inverse))
    for node in b.select('li[id="fn-261"],li[id="fn-262"]'):node.decompose()
    for node in b.select('a[id="fnref-261"],a[id="fnref-262"]'):node.parent.decompose()
    for n in [9,55,103,112,184]:
        note=b.find(id=f'fn-{n}')
        if note:
            for node in note.select('a[data-entry^="animales/"]'):node.unwrap()
    a.smooth();b.smooth();assert a==b,rel
# Update published-site crosslinks to renumbered notes, including bibliography.
external=[]
for p in sorted(D.rglob('*.html')):
    rel=p.relative_to(D).as_posix()
    if rel in SCENES:continue
    x=p.read_text();y=translate_external(x,mapping)
    assert translate_external(y,inverse)==x,rel
    if x!=y:p.write_text(y);external.append(rel)
# Add two bibliographic returns to the existing BDB card, no extra record.
p=D/'bibliografia/index.html';x=p.read_text()
bid='bib-brown-driver-briggs-1906-lexicon'
m=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?</article>',x);assert m
card=m[0];d=re.search(r'(<details class="bib-uses"><summary>Escenas y fichas relacionadas · )(\d+)(</summary><ul>)',card);assert d
card=card[:d.start()]+d[1]+str(int(d[2])+2)+d[3]+card[d.end():]
title=soup(before['genesis/25-19/index.html']).h1.get_text(' ',strip=True)
# Existing scene labels in bibliography use short scene titles; source h1 is the scene title.
links=f'<li><a href="../genesis/20/index.html#fn-{mapping[261]}">Cumplimiento · nota {mapping[261]}</a></li><li><a href="../genesis/25-19/index.html#fn-{mapping[262]}">{title} · nota {mapping[262]}</a></li>'
i=card.index('</ul></details>',card.index('class="bib-uses"'));card=card[:i]+links+card[i:]
p.write_text(x[:m.start()]+card+x[m.end():])
# Run prior global note audit adapted for the two new calls and notes.
src=(R/'scripts/renumber_genesis_pa09a.py').read_text().replace('len(refs)==261','len(refs)==263')
ns={'__file__':str(R/'scripts/renumber_genesis_pa09a.py'),'__name__':'audit_rsv05e3_notes'}
exec(compile(src,'note_audit','exec'),ns)
notes=ns['audit'](D,list(range(1,263)))
for p in sorted(D.rglob('*.html')):
    for href in re.findall(r'href="([^"]*#fn(?:ref)?-\d+[^"]*)"',p.read_text()):
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        dst=(p.parent/unquote(u.path)).resolve() if u.path else p
        assert dst.is_file() and soup(dst.read_text()).find(id=u.fragment),(p,href)
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e3a-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111').replace('len(p6)==99','len(p6)==101')
exec(compile(audit,'audit_rsv05e3','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
old=json.loads((E/'rsv05e2-control.json').read_text());new=json.loads((E/'rsv05e3a-control.json').read_text())
for k,v in {'pares_entrantes_bes':190,'pares_retorno_biblico':225,'retornos_sin_entrante':35,'pares_entrantes_sin_retorno':0,'retornos_p6':101,'citas_en_texto':91,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert new['resumen'][k]==v,(k,new['resumen'][k],v)
assert not new['incidencias']
for name in ['fichas','relaciones_salientes','relaciones_entrantes','escenas','retornos_p6']:assert old[name]==new[name],name
oi={tuple(x) for x in old['entrantes_bes']};ni={tuple(x) for x in new['entrantes_bes']}
assert not oi-ni and ni-oi=={('zarzal','2','gn-2-5','nota'),('nefilim','6','gn-6-4','nota'),('paloma','15','gn-15-9','nota'),('angel-de-jehova','16','gn-16-13','nota'),('mandragora','29-31','gn-30-22','nota'),('tamarisco','20','gn-21-33','nota'),('lentejas','25-19','gn-25-34','nota')},ni-oi
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert all(x.startswith('docs/genesis/') or x[5:] in external or x=='docs/bibliografia/index.html' for x in diff),diff
(E/'rsv05e3a-integracion.json').write_text(json.dumps({'nuevos_enlaces':sorted(ni-oi),'notas_nuevas':{'gn-21-33':mapping[261],'gn-25-34':mapping[262]},'equivalencia_notas_anteriores':{k:v for k,v in mapping.items() if k<=260},'notas':262,'llamadas':263,'escenas_notas':notes,'archivos':diff,'resumen':new['resumen'],'reserva':'Sincronizar generadores en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
