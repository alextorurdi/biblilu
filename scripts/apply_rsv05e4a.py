#!/usr/bin/env python3
"""Integrate approved RSV-05e.4a.1–4."""
from pathlib import Path
import json,re,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos';D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';C=R/'data/bibliography_apa7.json'
def soup(x):return BeautifulSoup(x,'html.parser')
def once(x,a,b):
    assert x.count(a)==1,(a,x.count(a));return x.replace(a,b,1)
p=D/'genesis/39/index.html';x=p.read_text()
tag='<a class="term p6-entity animales" data-entry="animales/aves-de-rapina" href="../../apendices/animales/aves-de-rapina/index.html">aves</a>'
assert x.count(tag)==2
y=x.replace(tag,'aves')
a,b=soup(x),soup(y)
for v in ['gn-40-17','gn-40-19']:
    t=a.find(id=v).select_one('a[data-entry="animales/aves-de-rapina"]');assert t and t.get_text()=='aves';t.unwrap()
a.smooth();b.smooth();assert a==b
p.write_text(y)
bid='bib-brown-driver-briggs-1906-lexicon';citation='<a href="../../../bibliografia/index.html#'+bid+'">Brown et al., 1906</a>'
p=A/'aves-de-rapina/index.html';x=p.read_text();y=x
y=once(y,'<p>En el sueño del copero y el panadero, Génesis 40:17, 19 menciona aves, sin especificar que sean rapaces.</p>','<p>En el sueño del panadero (Gn 40:17), unas aves comen los alimentos de una canasta. En la interpretación del sueño (Gn 40:19), las aves comerían su carne. En ambos versículos se emplea el término genérico <em>ʿôp̄</em>, sin identificar las aves como rapaces. El segundo pasaje evoca la imagen de aves que se alimentan de cadáveres ('+citation+').</p>')
y=once(y,'<h2>Referencias</h2>','<p>En Génesis 15:10 se utiliza <em>ṣippôr</em>, referido a las aves del sacrificio, y en Génesis 40:17, 19 se utiliza <em>ʿôp̄</em>, un término genérico para las aves. Ninguno de estos términos designa específicamente aves de rapiña ('+citation+').</p><h2>Referencias</h2>')
m=re.search(r'<details class="p6-backlinks">[\s\S]*?</details>',y);assert m and len(re.findall('data-p6-backref=',m[0]))==2
y=once(y,m[0],'<p data-rsv05e-contexto="aves"><a href="../../../genesis/39/index.html#gn-40-19">Gn 40:19</a> (referencia contextual: aves que comen cadáveres; especie indeterminada).</p>')
for sel in ['figure','h2','nav','img']:assert soup(x).select(sel)==soup(y).select(sel),sel
p.write_text(y)
cat=json.loads(C.read_text());e=next(x for x in cat['entries'] if x['id']==bid)
adds=[('https://biblehub.com/bdb/5775.htm','ʿôp̄ (H5775)'),('https://biblehub.com/bdb/6833.htm','ṣippôr (H6833)')]
assert 'https://biblehub.com/bdb/5861.htm' in e['enlaces_fuente']
for url,label in adds:assert url not in e['enlaces_fuente'];e['enlaces_fuente'].append(url)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
x=B.read_text();m=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<p class="bib-reference">[\s\S]*?</p>',x);assert m
y=m[0][:-4]
for url,label in adds:
    assert url not in y
    y+=' · <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+label+'</a>'
B.write_text(x[:m.start()]+y+'</p>'+x[m.end():])
src=(R/'scripts/renumber_genesis_pa09a.py').read_text().replace('len(refs)==261','len(refs)==263')
ns={'__file__':str(R/'scripts/renumber_genesis_pa09a.py'),'__name__':'audit_rsv05e4a_notes'}
exec(compile(src,'note_audit','exec'),ns);notes=ns['audit'](D,list(range(1,263)))
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e4a-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111')
exec(compile(audit,'audit_rsv05e4a','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
old=json.loads((E/'rsv05e3c-control.json').read_text());new=json.loads((E/'rsv05e4a-control.json').read_text())
for k,v in {'pares_entrantes_bes':208,'pares_retorno_biblico':244,'retornos_sin_entrante':36,'pares_entrantes_sin_retorno':0,'retornos_p6':99,'citas_en_texto':93,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert new['resumen'][k]==v,(k,new['resumen'][k],v)
assert not new['incidencias']
for name in ['relaciones_salientes','relaciones_entrantes','escenas']:assert old[name]==new[name],name
for a,b in zip(old['fichas'],new['fichas']):
    for key in ['ficha','fuentes','apoyo','graficos','apartados']:assert a[key]==b[key],(a['ficha'],key)
    if a['ficha']!='aves-de-rapina':assert a==b,a['ficha']
oi={tuple(x) for x in old['entrantes_bes']};ni={tuple(x) for x in new['entrantes_bes']}
removed={('aves-de-rapina','39',v,'texto') for v in ['gn-40-17','gn-40-19']}
assert oi-ni==removed and not ni-oi
op={tuple(x) for x in old['retornos_p6']};np={tuple(x) for x in new['retornos_p6']}
assert op-np=={x[:3] for x in removed} and not np-op
assert {tuple(x) for x in new['retornos_sin_entrante']}=={tuple(x) for x in old['retornos_sin_entrante']}|{('aves-de-rapina','39','gn-40-19')}
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/genesis/39/index.html','docs/apendices/animales/aves-de-rapina/index.html','docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05e4a-integracion.json').write_text(json.dumps({'retiradas':sorted(removed),'p6_retiradas':sorted(op-np),'retorno_contextual':['aves-de-rapina','39','gn-40-19'],'accesos_bdb':adds,'notas':262,'llamadas':263,'archivos':diff,'resumen':new['resumen'],'reserva':'Sincronizar generadores en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
