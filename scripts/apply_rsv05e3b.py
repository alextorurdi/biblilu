#!/usr/bin/env python3
"""Integrate approved RSV-05e.3h–n only; context returns are not P6."""
from pathlib import Path
import json,re,subprocess,collections
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/rsv-seres-vivos';A=D/'apendices/animales'
def soup(x):return BeautifulSoup(x,'html.parser')
rows=[
 ('2','gn-3-15',20,'serpiente-natural','serpientes'),
 ('6','gn-6-2',53,'angeles','ángeles'),
 ('18','gn-18-2',119,'angeles','ángeles'),
 ('18','gn-18-2',119,'angel-de-jehova','Ángel de Jehová'),
 ('18','gn-19-21',125,'angeles','ángel'),
 ('32','gn-32-2',196,'angeles','ángeles'),
 ('20','gn-21-31',130,'cordero','corderas'),
 ('25-19','gn-26-33',162,'cordero','corderas'),
 ('4','gn-4-5',25,'oveja','ovejas'),
 ('47-27','gn-49-12',251,'leon','león'),
 ('47-27','gn-49-15',253,'asno','asno'),
 ('37','gn-37-34',220,'cabra','cabra'),
 ('47-27','gn-49-20',256,'olivo','olivos')]
assert len(rows)==13
for sc in sorted({r[0] for r in rows}):
    p=D/'genesis'/sc/'index.html';x=p.read_text();y=x
    for scene,v,n,sl,term in rows:
        if sc!=scene:continue
        m=re.search(r'<li\b[^>]*\bid="fn-'+str(n)+r'"[^>]*>[\s\S]*?</li>',y);assert m,(sc,n)
        pattern=r'(?<![\w])'+re.escape(term)+r'(?![\w])'
        # Search text nodes, not tag attributes; preserve all source bytes.
        parts=re.split(r'(<[^>]+>)',m[0]);found=False
        for i in range(0,len(parts),2):
            if found:break
            parts[i],count=re.subn(pattern,lambda z:f'<a class="term animales" data-entry="animales/{sl}" href="../../apendices/animales/{sl}/index.html">{z[0]}</a>',parts[i],count=1)
            found=bool(count)
        assert found,(sc,n,term)
        y=y[:m.start()]+''.join(parts)+y[m.end():]
    a,b=soup(x),soup(y)
    assert a.get_text()==b.get_text(),sc
    for _,v,n,sl,term in [r for r in rows if r[0]==sc]:
        marker=b.find(id='fn-'+str(n));assert marker
        links=[t for t in marker.select('a[data-entry]') if t['data-entry']=='animales/'+sl and t.get_text()==term];assert len(links)==1,(sc,n,sl)
        assert any(t.get('data-note')==str(n) for t in b.find(id=v).select('a[data-note]')),(sc,v,n)
        links[0].unwrap()
    a.smooth();b.smooth();assert a==b,sc
    p.write_text(y)
for sl in sorted({r[3] for r in rows}):
    p=A/sl/'index.html';x=p.read_text()
    refs=[r for r in rows if r[3]==sl]
    def gn(sc,v):
        label='Gn '+v[3:].replace('-',':')
        return f'<a href="../../../genesis/{sc}/index.html#{v}">{label}</a> (nota del editor)'
    addition='<p data-rsv05e-contexto="notas">'+ ' · '.join(gn(sc,v) for sc,v,n,_,term in refs)+'</p>'
    anchor='<h2>Bibliografía de apoyo</h2>';assert x.count(anchor)==1
    y=x.replace(anchor,addition+anchor,1)
    a,b=soup(x),soup(y);b.select_one('[data-rsv05e-contexto="notas"]').decompose();a.smooth();b.smooth();assert a==b,sl
    p.write_text(y)
src=(R/'scripts/renumber_genesis_pa09a.py').read_text().replace('len(refs)==261','len(refs)==263')
ns={'__file__':str(R/'scripts/renumber_genesis_pa09a.py'),'__name__':'audit_rsv05e3_notes'}
exec(compile(src,'note_audit','exec'),ns);notes=ns['audit'](D,list(range(1,263)))
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e3b-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111').replace('len(p6)==99','len(p6)==101')
exec(compile(audit,'audit_rsv05e3b','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
old=json.loads((E/'rsv05e3a-control.json').read_text());new=json.loads((E/'rsv05e3b-control.json').read_text())
for k,v in {'pares_entrantes_bes':203,'pares_retorno_biblico':238,'retornos_sin_entrante':35,'pares_entrantes_sin_retorno':0,'retornos_p6':101,'citas_en_texto':91,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert new['resumen'][k]==v,(k,new['resumen'][k],v)
assert not new['incidencias']
for name in ['relaciones_salientes','relaciones_entrantes','escenas','retornos_p6','retornos_sin_entrante']:assert old[name]==new[name],name
for a,b in zip(old['fichas'],new['fichas']):
    for key in ['ficha','fuentes','apoyo','graficos','citas','apartados']:assert a[key]==b[key],(a['ficha'],key)
    if a['ficha'] not in {r[3] for r in rows}:assert a==b,a['ficha']
oi={tuple(x) for x in old['entrantes_bes']};ni={tuple(x) for x in new['entrantes_bes']}
assert not oi-ni and ni-oi=={(sl,sc,v,'nota') for sc,v,n,sl,term in rows}
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={f'docs/genesis/{r[0]}/index.html' for r in rows}|{f'docs/apendices/animales/{r[3]}/index.html' for r in rows},diff
(E/'rsv05e3b-integracion.json').write_text(json.dumps({'nuevos_enlaces':sorted(ni-oi),'retornos_contextuales':rows,'notas':262,'llamadas':263,'escenas_notas':notes,'archivos':diff,'resumen':new['resumen'],'criterio':'No duplicación; no equiparar términos genéricos con categorías específicas. Retornos ordinarios identificados como notas del editor.'},ensure_ascii=False,indent=2)+'\n')
