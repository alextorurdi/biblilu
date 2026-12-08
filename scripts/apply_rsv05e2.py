#!/usr/bin/env python3
"""RSV-05e.2: integrate exclusively approved explicit mentions."""
from pathlib import Path
import json,re,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]; E=R/'editorial/rsv-seres-vivos'; A=R/'docs/apendices/animales'; B=R/'docs/bibliografia/index.html'; C=R/'data/bibliography_apa7.json'
def soup(x):return BeautifulSoup(x,'html.parser')
def once(x,a,b):
    assert x.count(a)==1,(a,x.count(a));return x.replace(a,b,1)
def gn(scene,v,label):return f'<a href="../../../genesis/{scene}/index.html#{v}">{label}</a>'
def row(scene,ref,slug,needle,word,offset=None):
    p=R/'docs/genesis'/scene/'index.html';x=p.read_text()
    v='gn-'+ref.replace(':','-');start=x.index('id="'+v+'"')
    end=re.search(r'<span\b[^>]*\bid="gn-\d+-\d+"[^>]*>',x[start+len(v)+5:]);end=start+len(v)+5+end.start() if end else len(x)
    frag=x[start:end]
    if offset is not None:
        link=f'<a class="entry-link term animales" data-entry="animales/{slug}" data-inicio="{offset}" data-ref="{ref}" href="../../apendices/animales/{slug}/index.html">{word}</a>'
    else:link=f'<a class="term p6-entity animales" data-entry="animales/{slug}" href="../../apendices/animales/{slug}/index.html">{word}</a>'
    assert needle.count(word)==1
    new=once(frag,needle,needle.replace(word,link))
    y=x[:start]+new+x[end:]
    a,b=soup(x),soup(y);assert a.get_text()==b.get_text()
    el=[t for t in b.find(id=v).select('a[data-entry]') if t['data-entry']=='animales/'+slug and t.get_text()==soup(word).get_text()][0]
    el.unwrap();a.smooth();b.smooth();assert a==b,(scene,ref)
    p.write_text(y)
# offsets derived from adjacent existing BES anchors (original quotation markers retained)
row('2','3:18','centaurea','producirá espinos y ','espinos',20)
row('15','15:9','palomino',' y un pichón<span','pichón',118)
row('20','21:15','zarzal','debajo de un arbusto.','arbusto',69)
row('20','22:13','zarzal','entre los arbustos.','arbustos',77)
row('30-25','31:11','angel-de-jehova','el ángel de <span class="divine">Dios</span> me llamó','ángel de <span class="divine">Dios</span>')
bid='bib-brown-driver-briggs-1906-lexicon';citation='<a href="../../../bibliografia/index.html#'+bid+'">Brown et al., 1906</a>'
p=A/'zarzal'/'index.html';x=p.read_text();y=x
y=once(y,'Arbustos (*səḇaḵ*)','Arbustos (*səḇaḵ, śîaḥ*)')
y=once(y,'<em>səḇaḵ</em></span></h1>','<em>səḇaḵ, śîaḥ</em></span></h1>')
y=once(y,'Conjunto denso de arbustos, ramas o vegetación leñosa entrelazada. El término no identifica una especie vegetal concreta, sino un tipo de espesura o matorral.','Denominación de plantas leñosas generalmente ramificadas desde la base, así como de conjuntos densos de arbustos, ramas o vegetación leñosa entrelazada. Los términos bíblicos no identifican una especie vegetal concreta.')
y=once(y,'<h2>Hechos bíblicos</h2>','<h2>Hechos bíblicos</h2><p>En '+gn('20','gn-21-15','Génesis 21:15')+', cuando se agotó el agua que llevaba Agar, esta dejó a Ismael debajo de un arbusto.</p>')
y=once(y,'<h2>Características y usos</h2>','<p>En Génesis 21:15, el hebreo <em>śîaḥ</em> designa genéricamente un arbusto o planta y tampoco permite identificar una especie concreta.</p><h2>Características y usos</h2>')
y=once(y,'<p>Ver también <a href="../../../apendices/animales/matorral/index.html">','<p><em>Śîaḥ</em> (שִׂיחַ) significa «arbusto» o «planta». También aparece en Génesis 2:5, donde BES 2026 traduce la expresión <em>śîaḥ haśśāḏeh</em> como «plantas del campo» ('+citation+').</p><p>Ver también <a href="../../../apendices/animales/matorral/index.html">')
y=once(y,'<h2>Referencias</h2><p>','<h2>Referencias</h2><p>'+gn('2','gn-2-5','Gn 2:5')+'; '+gn('20','gn-21-15','21:15')+'; ')
y=once(y,'; Is 9:18; 10:34.</p>','; Job 30:4,7; Is 9:18; 10:34.</p>')
for sel in ['figure','h2','nav','img']:assert soup(x).select(sel)==soup(y).select(sel),sel
p.write_text(y)
p=A/'angel-de-jehova'/'index.html';x=p.read_text()
back='<details class="p6-backlinks"><summary>Referencias enlazadas en Génesis 25–50 (1)</summary><p><strong>Salario</strong> · <a data-p6-backref="gn-31-11" href="../../../genesis/30-25/index.html#gn-31-11">Gn 31:11</a></p></details>'
p.write_text(once(x,'<h2>Bibliografía de apoyo</h2>',back+'<h2>Bibliografía de apoyo</h2>'))
url='https://biblehub.com/bdb/7880.htm';cat=json.loads(C.read_text());e=next(x for x in cat['entries'] if x['id']==bid)
assert url not in e['enlaces_fuente'];e['enlaces_fuente'].append(url)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
old=B.read_text();p=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<p class="bib-reference">[\s\S]*?</p>',old);assert p and url not in p[0]
B.write_text(old[:p.start()]+p[0][:-4]+' · <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">śîaḥ (H7880)</a></p>'+old[p.end():])
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e2-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111').replace('len(p6)==99','len(p6)==101')
exec(compile(audit,'audit_rsv05e2','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05e1-control.json').read_text());after=json.loads((E/'rsv05e2-control.json').read_text())
for k,v in {'pares_entrantes_bes':183,'pares_retorno_biblico':225,'retornos_sin_entrante':42,'pares_entrantes_sin_retorno':0,'retornos_p6':101,'citas_en_texto':91,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert after['resumen'][k]==v,(k,after['resumen'][k],v)
assert not after['incidencias']
for name in ['relaciones_salientes','relaciones_entrantes','escenas']:assert before[name]==after[name]
oldp={tuple(x) for x in before['retornos_p6']};newp={tuple(x) for x in after['retornos_p6']}
assert newp-oldp=={('angel-de-jehova','30-25','gn-31-11')} and not oldp-newp
oldi={tuple(x) for x in before['entrantes_bes']};newi={tuple(x) for x in after['entrantes_bes']}
assert not oldi-newi and newi-oldi=={('centaurea','2','gn-3-18','texto'),('palomino','15','gn-15-9','texto'),('zarzal','20','gn-21-15','texto'),('zarzal','20','gn-22-13','texto'),('angel-de-jehova','30-25','gn-31-11','texto')}
for x,y in zip(before['fichas'],after['fichas']):
    for k in ['ficha','fuentes','apoyo','graficos']:assert x[k]==y[k],(x['ficha'],k)
    if x['ficha']!='zarzal':assert x['citas']==y['citas']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/genesis/'+g+'/index.html' for g in ['2','15','20','30-25']}|{'docs/apendices/animales/'+s+'/index.html' for s in ['zarzal','angel-de-jehova']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05e2-integracion.json').write_text(json.dumps({'nuevos_enlaces':sorted(newi-oldi),'archivos':diff,'resumen':after['resumen'],'p6_nuevos':sorted(newp-oldp),'reserva':'Sincronizar datos generadores y modales en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
