#!/usr/bin/env python3
"""Integrate approved RSV-05e.4d.1–4."""
from pathlib import Path
import json,re,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos';D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';C=R/'data/bibliography_apa7.json'
def soup(x):return BeautifulSoup(x,'html.parser')
def once(x,a,b):
    assert x.count(a)==1,(a,x.count(a));return x.replace(a,b,1)

bid='bib-brown-driver-briggs-1906-lexicon';citation='<a href="../../../bibliografia/index.html#'+bid+'">Brown et al., 1906</a>'
p=A/'trigo/index.html';x=p.read_text()
needle='<p>El término hebreo ḥiṭṭāh (חִטָּה) designa tanto a la planta como a su grano. Aparece frecuentemente en plural, ḥiṭṭîm (חִטִּים), como sucede en Génesis 30:14.</p>'
extra='<p>En hebreo bíblico, <em>dāgān</em> y <em>bār</em> pueden designar el grano de cereal sin especificar su especie; <em>šeḇer</em> se utiliza para el grano como provisión o mercancía, y el verbo <em>šāḇar</em> expresa su compra o venta. <em>Šibbōleṯ</em> designa una espiga de cereal, como en el sueño del faraón de Génesis 41. Por ello, las menciones de grano y espigas en BES 2026 no permiten por sí solas identificar el trigo ('+citation+').</p>'
y=once(x,needle,needle+extra)
for sel in ['figure','h2','nav','img','.p6-backlinks']:assert soup(x).select(sel)==soup(y).select(sel),sel
assert once(y,extra,'')==x
p.write_text(y)
cat=json.loads(C.read_text());e=next(x for x in cat['entries'] if x['id']==bid)
adds=[('https://biblehub.com/bdb/1715.htm','dāgān (H1715)'),('https://biblehub.com/bdb/1250.htm','bār (H1250)'),('https://biblehub.com/bdb/7668.htm','šeḇer (H7668)'),('https://biblehub.com/bdb/7666.htm','šāḇar (H7666)'),('https://biblehub.com/bdb/7641.htm','šibbōleṯ (H7641)')]
assert 'https://biblehub.com/bdb/2406.htm' in e['enlaces_fuente']
for url,label in adds:assert url not in e['enlaces_fuente'];e['enlaces_fuente'].append(url)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
x=B.read_text();m=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<p class="bib-reference">[\s\S]*?</p>',x);assert m
y=m[0][:-4]
for url,label in adds:
    assert url not in y
    y+=' · <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+label+'</a>'
B.write_text(x[:m.start()]+y+'</p>'+x[m.end():])
src=(R/'scripts/renumber_genesis_pa09a.py').read_text().replace('len(refs)==261','len(refs)==263')
ns={'__file__':str(R/'scripts/renumber_genesis_pa09a.py'),'__name__':'audit_rsv05e4d_notes'}
exec(compile(src,'note_audit','exec'),ns);notes=ns['audit'](D,list(range(1,263)))
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e4d-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111').replace('len(p6)==99','len(p6)==106')
exec(compile(audit,'audit_rsv05e4d','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})


old=json.loads((E/'rsv05e4c-control.json').read_text());new=json.loads((E/'rsv05e4d-control.json').read_text())
for k,v in {'pares_entrantes_bes':222,'pares_retorno_biblico':254,'retornos_sin_entrante':32,'pares_entrantes_sin_retorno':0,'retornos_p6':106,'citas_en_texto':97,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert new['resumen'][k]==v,(k,new['resumen'][k],v)
assert not new['incidencias']
for name in ['relaciones_salientes','relaciones_entrantes','escenas','retornos_p6','retornos_sin_entrante','entrantes_bes']:assert old[name]==new[name],name
for a,b in zip(old['fichas'],new['fichas']):
    for key in ['ficha','fuentes','apoyo','graficos','apartados']:assert a[key]==b[key],(a['ficha'],key)
    if a['ficha']!='trigo':assert a==b,a['ficha']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/trigo/index.html','docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05e4d-integracion.json').write_text(json.dumps({'nuevos_enlaces':[],'retorno_contextual_conservado':['trigo','39','gn-41-5'],'accesos_bdb':adds,'notas':262,'llamadas':263,'archivos':diff,'resumen':new['resumen'],'reserva':'Sincronizar generadores en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
