#!/usr/bin/env python3
"""Integrate approved RSV-05d.1-4, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
def soup(s):return BeautifulSoup(s,'html.parser')
def link(path,t):return f'<a href="../../../apendices/{path}/index.html">{t}</a>'
def change(sl,old,new,path):
    p=A/sl/'index.html';x=p.read_text();assert x.count(old)==1,(sl,old)
    y=x.replace(old,new,1);before,after=soup(x),soup(y)
    assert collections.Counter(a['href'] for a in after.select('a[href]'))==collections.Counter(a['href'] for a in before.select('a[href]'))+collections.Counter(['../../../apendices/'+path+'/index.html'])
    for sel in ['figure','h1','h2','nav','details.p6-backlinks','img']:
        assert [str(t) for t in before.select(sel)]==[str(t) for t in after.select(sel)],(sl,sel)
    p.write_text(y)
change('almendro','una semilla, la almendra, apreciada','una semilla, la '+link('animales/almendra','almendra')+', apreciada','animales/almendra')
change('querubin','<p>Ver también '+link('animales/arbol-de-la-vida','Árbol de la Vida')+'.</p>','<p>Ver también '+link('animales/arbol-de-la-vida','Árbol de la Vida')+' y '+link('animales/angeles','Ángeles')+'.</p>','animales/angeles')
change('serpiente','comer del Árbol del Conocimiento del Bien y del Mal.','comer del '+link('animales/arbol-de-la-ciencia-del-bien-y-del-mal','Árbol del Conocimiento del Bien y del Mal')+'.','animales/arbol-de-la-ciencia-del-bien-y-del-mal')
change('tortola','<p>El término hebreo <em>tôr</em> (תֹּר) significa «tórtola».</p>','<p>El término hebreo <em>tôr</em> (תֹּר) significa «tórtola».</p><p>Ver también '+link('animales/paloma','Paloma')+'.</p>','animales/paloma')
change('encina','junto a la encina de More (','junto a la '+link('lugares/encina-de-more','encina de More')+' (','lugares/encina-de-more')
change('cabra','Su cría proporcionaba carne, leche, pieles y pelo;','Su cría proporcionaba carne, '+link('materiales/leche','leche')+', pieles y pelo;','materiales/leche')
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05d14-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111')
exec(compile(audit,'audit_rsv05d14','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c-final-control.json').read_text());after=json.loads((E/'rsv05d14-control.json').read_text())
expected=dict(before['resumen']);expected['enlaces_internos']+=6;expected['relaciones_salientes']+=6
# Determine distinct destinations added from the actual audit, independently of total count.
def destinations(d):
    return {(a['destino'],a.get('ancla','')) for r in d['fichas'] for a in r['enlaces'] if 'destino' in a}
bd,ad=destinations(before),destinations(after)
assert bd<=ad
expected['destinos_internos_distintos']+=len(ad-bd)
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_entrantes','fuentes']:assert before[name]==after[name],name
for r,t in zip(before['fichas'],after['fichas']):
    for key in ['ficha','fuentes','apoyo','citas','graficos','referencias_texto']:assert r[key]==t[key],(r['ficha'],key)
added={tuple(x) for x in after['relaciones_salientes']}-{tuple(x) for x in before['relaciones_salientes']}
assert added=={('animales/almendro','animales/almendra','Introducción'),('animales/querubin','animales/angeles','Etimología'),('animales/serpiente','animales/arbol-de-la-ciencia-del-bien-y-del-mal','Hechos bíblicos'),('animales/tortola','animales/paloma','Etimología'),('animales/encina','lugares/encina-de-more','Hechos bíblicos'),('animales/cabra','materiales/leche','Características y usos')},added
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['almendro','querubin','serpiente','tortola','encina','cabra']},diff
(E/'rsv05d14-integracion.json').write_text(json.dumps({'fichas':6,'relaciones_nuevas':sorted(added),'archivos':diff,'resumen':after['resumen'],'retornos_contextuales_conservados':32},ensure_ascii=False,indent=2)+'\n')
