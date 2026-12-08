#!/usr/bin/env python3
"""Integrate approved RSV-05e.4c.1–4."""
from pathlib import Path
import json,re,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos';D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';C=R/'data/bibliography_apa7.json'
def soup(x):return BeautifulSoup(x,'html.parser')
def once(x,a,b):
    assert x.count(a)==1,(a,x.count(a));return x.replace(a,b,1)

p=D/'genesis/4/index.html';x=p.read_text()
tag='<a class="term animales" data-entry="animales/oveja" href="../../apendices/animales/oveja/index.html">rebaño</a>'
start=x.index('id="gn-4-4"');end=x.index('id="gn-4-5"',start)
frag=x[start:end];y=x[:start]+once(frag,'rebaño',tag)+x[end:]
a,b=soup(x),soup(y)
t=b.find(id='gn-4-4').select_one('a[data-entry="animales/oveja"]');assert t and t.get_text()=='rebaño';t.unwrap()
a.smooth();b.smooth();assert a==b
p.write_text(y)
bid='bib-brown-driver-briggs-1906-lexicon';citation='<a href="../../../bibliografia/index.html#'+bid+'">Brown et al., 1906</a>'
p=A/'oveja/index.html';x=p.read_text();y=x
needle='<p>El término hebreo <em>ṣōʾn</em> (צֹאן) significa «rebaño» o «ganado menor» y puede incluir ovejas y cabras.</p>'
y=once(y,needle,needle+'<p>El término <em>ʿēḏer</em> (עֵדֶר) designa un rebaño de animales, no necesariamente de ovejas. En Génesis 29:2 se emplea junto con <em>ṣōʾn</em>, en la expresión traducida como «rebaños de ovejas». En Génesis 30–31, los rebaños de Labán y Jacob incluyen ovejas y cabras, de modo que no siempre es posible identificar una especie concreta cuando se utiliza una denominación colectiva ('+citation+').</p>')
y=once(y,'<h2>Bibliografía de apoyo</h2>','<p data-rsv05e-contexto="rebaño"><a href="../../../genesis/4/index.html#gn-4-4">Gn 4:4</a> (referencia contextual: rebaño de Abel).</p><h2>Bibliografía de apoyo</h2>')
for sel in ['figure','h2','nav','img','.p6-backlinks']:assert soup(x).select(sel)==soup(y).select(sel),sel
p.write_text(y)
cat=json.loads(C.read_text());e=next(x for x in cat['entries'] if x['id']==bid)
adds=[('https://biblehub.com/bdb/5739.htm','ʿēḏer (H5739)')]
assert 'https://biblehub.com/bdb/6629.htm' in e['enlaces_fuente']
for url,label in adds:assert url not in e['enlaces_fuente'];e['enlaces_fuente'].append(url)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
x=B.read_text();m=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<p class="bib-reference">[\s\S]*?</p>',x);assert m
y=m[0][:-4]
for url,label in adds:
    assert url not in y
    y+=' · <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+label+'</a>'
B.write_text(x[:m.start()]+y+'</p>'+x[m.end():])
src=(R/'scripts/renumber_genesis_pa09a.py').read_text().replace('len(refs)==261','len(refs)==263')
ns={'__file__':str(R/'scripts/renumber_genesis_pa09a.py'),'__name__':'audit_rsv05e4c_notes'}
exec(compile(src,'note_audit','exec'),ns);notes=ns['audit'](D,list(range(1,263)))
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e4c-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111').replace('len(p6)==99','len(p6)==106')
exec(compile(audit,'audit_rsv05e4c','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})

old=json.loads((E/'rsv05e4b-control.json').read_text());new=json.loads((E/'rsv05e4c-control.json').read_text())
for k,v in {'pares_entrantes_bes':222,'pares_retorno_biblico':254,'retornos_sin_entrante':32,'pares_entrantes_sin_retorno':0,'retornos_p6':106,'citas_en_texto':96,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert new['resumen'][k]==v,(k,new['resumen'][k],v)
assert not new['incidencias']
for name in ['relaciones_salientes','relaciones_entrantes','escenas','retornos_p6','retornos_sin_entrante']:assert old[name]==new[name],name
for a,b in zip(old['fichas'],new['fichas']):
    for key in ['ficha','fuentes','apoyo','graficos','apartados']:assert a[key]==b[key],(a['ficha'],key)
    if a['ficha']!='oveja':assert a==b,a['ficha']
oi={tuple(x) for x in old['entrantes_bes']};ni={tuple(x) for x in new['entrantes_bes']}
added={('oveja','4','gn-4-4','texto')};assert ni-oi==added and not oi-ni
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/genesis/4/index.html','docs/apendices/animales/oveja/index.html','docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05e4c-integracion.json').write_text(json.dumps({'nuevos_enlaces':sorted(added),'retorno_contextual':['oveja','4','gn-4-4'],'accesos_bdb':adds,'notas':262,'llamadas':263,'archivos':diff,'resumen':new['resumen'],'reserva':'Sincronizar generadores en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
