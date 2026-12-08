#!/usr/bin/env python3
"""Integrate approved RSV-05d.5-9, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
def soup(s):return BeautifulSoup(s,'html.parser')
def gn(scene,chapter,verse,label):return f'<a href="../../../genesis/{scene}/index.html#gn-{chapter}-{verse}">{label}</a>'
def entry(path,label):return f'<a href="../../../apendices/{path}/index.html">{label}</a>'
def replace_once(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new,1)
def change(sl,fn,adds=(),removes=(),newheading=False):
    p=R/'docs/apendices'/sl/'index.html';x=p.read_text();y=fn(x);assert x!=y
    b,a=soup(x),soup(y)
    assert collections.Counter(t['href'] for t in a.select('a[href]'))==collections.Counter(t['href'] for t in b.select('a[href]'))+collections.Counter(adds)-collections.Counter(removes),sl
    for sel in ['figure','h1','nav','details.p6-backlinks','img']:
        assert [str(t) for t in b.select(sel)]==[str(t) for t in a.select(sel)],(sl,sel)
    bh=[t.get_text(strip=True) for t in b.select('h2')];ah=[t.get_text(strip=True) for t in a.select('h2')]
    if newheading:assert ah==bh[:bh.index('Bibliografía de apoyo')]+['Referencias']+bh[bh.index('Bibliografía de apoyo'):]
    else:assert ah==bh
    p.write_text(y)
def href(a):return soup(a).a['href']
c=gn('37',37,31,'Génesis 37:31');s=entry('materiales/sangre','sangre')
change('animales/cabra',lambda x:replace_once(x,'<p>Las cabras también aparecen relacionadas','<p>En '+c+', los hermanos de José mataron un cabrito y empaparon la túnica de José en su '+s+'.</p><p>Las cabras también aparecen relacionadas'),[href(c),href(s)])
t=entry('animales/trigo','Trigo')
for sl,old,new in [('arena','José reúne tanto trigo','José reúne tanto grano'),('rocio','abundancia de trigo y vino','abundancia de grano y vino')]:
    change('materiales/'+sl,lambda x:replace_once(replace_once(x,old,new),'<li>'+t+'</li>',''),removes=[href(t)])
# Only change approved segments inside the first References paragraph, not other occurrences.
spec={
'angel-de-jehova':[('31:11-13','30-25',31,11,'')],
'arbol-de-la-ciencia-del-bien-y-del-mal':[('16-17','2',2,16,''),('3:1-24','2',3,1,'')],
'ganado-bovino':[('21:27','20',21,27,''),('32:5','32',32,5,''),('41:2-4','39',41,2,''),('26-27','39',41,26,''),('47:17','47-13',47,17,'')],
'paloma':[('15:9','15',15,9,'')],
'caballo':[('50:9','50',50,9,'')],
'lentejas':[('Gn 25:29-34','25-19',25,29,'')],
'mandragora':[('22-23','29-31',30,22,'')],
'trigo':[('41:5-7','39',41,5,' (espigas de cereal, sin identificación segura del trigo)')]}
for sl,items in spec.items():
    def edit(x):
        m=re.search(r'<h2>Referencias</h2><p>[\s\S]*?</p>',x);assert m,sl
        p=m[0]
        for label,scene,ch,v,tail in items:p=replace_once(p,label,gn(scene,ch,v,label)+tail)
        return x[:m.start()]+p+x[m.end():]
    change('animales/'+sl,edit,[href(gn(scene,ch,v,label)) for label,scene,ch,v,tail in items])
rem={'asno-montes':[('16',16,12,'Gn 16:12')],'becerro':[('15',15,9,'Gn 15:9'),('18',18,7,'Gn 18:7'),('18',18,8,'Gn 18:8')],'cordero':[('20',22,7,'Gn 22:7'),('20',22,8,'Gn 22:8')]}
for sl,items in rem.items():
    links=[gn(*i) for i in items]
    if sl=='becerro':links[0]+=' (becerra)'
    change('animales/'+sl,lambda x:replace_once(x,'<h2>Bibliografía de apoyo</h2>','<h2>Referencias</h2><p>'+'; '.join(links)+'.</p><h2>Bibliografía de apoyo</h2>'),[href(a) for a in links],newheading=True)
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05d-final-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111')
exec(compile(audit,'audit_rsv05d_final','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05d14-control.json').read_text());after=json.loads((E/'rsv05d-final-control.json').read_text())
expected=dict(before['resumen'])
for k,v in {'enlaces_internos':21,'anclas_internas':20,'relaciones_salientes':1,'relaciones_entrantes_otros_apendices':-2,'pares_retorno_biblico':11,'retornos_sin_entrante':11,'fichas_con_referencias':3}.items():expected[k]+=v
def destinations(d):return {(a['destino'],a.get('ancla','')) for r in d['fichas'] for a in r['enlaces'] if 'destino' in a}
bd,ad=destinations(before),destinations(after);assert bd<=ad
expected['destinos_internos_distintos']+=len(ad-bd)
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','fuentes']:assert before[name]==after[name],name
for r,t in zip(before['fichas'],after['fichas']):
    for key in ['ficha','fuentes','apoyo','citas','graficos']:assert r[key]==t[key],(r['ficha'],key)
added={tuple(x) for x in after['relaciones_salientes']}-{tuple(x) for x in before['relaciones_salientes']}
assert added=={('animales/cabra','materiales/sangre','Hechos bíblicos')}
assert {tuple(x) for x in before['relaciones_entrantes']}-{tuple(x) for x in after['relaciones_entrantes']}=={('materiales/arena','animales/trigo'),('materiales/rocio','animales/trigo')}
pairs={tuple(x[:2]) for x in after['relaciones_salientes']}|{tuple(x) for x in after['relaciones_entrantes']}
assert len(pairs)==60 and all((b,a) in pairs for a,b in pairs)
assert {tuple(x) for x in before['retornos_sin_entrante']}<={tuple(x) for x in after['retornos_sin_entrante']}
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in set(spec)|set(rem)|{'cabra'}}|{'docs/apendices/materiales/'+x+'/index.html' for x in ['arena','rocio']},diff
(E/'rsv05d-final-integracion.json').write_text(json.dumps({'fichas_seres_vivos':12,'fichas_materiales':2,'archivos':diff,'relaciones_reciprocas':30,'referencias_nuevas':11,'resumen':after['resumen'],'reserva':'Sincronizar datos/modales Arena/Rocío y demás fichas en RSV-06; no se modificaron escenas.'},ensure_ascii=False,indent=2)+'\n')
