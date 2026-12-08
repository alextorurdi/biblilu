#!/usr/bin/env python3
"""Integrate approved RSV-05c.40-43, verify exact scope and link changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
def link(i,t):return f'<a href="../../../bibliografia/index.html#{i}">{t}</a>'
def soup(s):return BeautifulSoup(s,'html.parser')
def tx(a):return a.get_text(' ',strip=True)
def change(sl,edits,extra=(),removed=()):
    p=A/sl/'index.html';old=p.read_text();new=old
    for a,b in edits:
        assert new.count(a)==1,(sl,a);new=new.replace(a,b,1)
    x,y=soup(old),soup(new)
    oldlinks=collections.Counter(t['href'] for t in x.select('a[href]'))
    newlinks=collections.Counter(t['href'] for t in y.select('a[href]'))
    assert newlinks==oldlinks+collections.Counter('../../../bibliografia/index.html#'+i for i in extra)-collections.Counter('../../../bibliografia/index.html#'+i for i in removed)
    for sel in ['figure','h1','h2','nav','details.p6-backlinks','img']:
        assert [str(t) for t in x.select(sel)]==[str(t) for t in y.select(sel)],(sl,sel)
    p.write_text(new)
day='bib-day-j-2013-69';rey='bib-rey-j-s-2017-70';mu='bib-musselman-2012-a-dictionary-of-bible-plants';ko='bib-koops-2012-each-according-to-its-kind'
change('arbol-de-la-ciencia-del-bien-y-del-mal',[(link(day,'Day, 2013')+'; ',''),(link(rey,'Rey, 2017, p. 473')+').</p><p><strong>Autonomía moral.',link(rey,'Rey, 2017, p. 473')+'). '+link(day,'Day (2013, pp. 42–43)')+' considera más adecuada esta interpretación que la del conocimiento total.</p><p><strong>Autonomía moral.')])
change('tamarisco',[('Los tamariscos presentan adaptaciones a ambientes secos y, en numerosas especies, a suelos salinos.','Los tamariscos presentan adaptaciones a ambientes secos y, en numerosas especies, a suelos salinos ('+link(mu,'Musselman, 2012, pp. 132–133')+').')],[mu])
change('zarzal',[('<li>'+link(ko,'Koops (2012)')+'</li>','')],removed=[ko])
old=B.read_text();pat=r'<article\b[^>]*\bid="'+re.escape(ko)+r'"[^>]*>[\s\S]*?</article>'
m=re.search(pat,old);assert m
a=m[0];b=a.replace('Fichas relacionadas · 7','Fichas relacionadas · 6').replace('<li><a href="../apendices/animales/zarzal/index.html">Arbustos</a></li>','')
assert a.count('Fichas relacionadas · 7')==1 and a.count('<li><a href="../apendices/animales/zarzal/index.html">Arbustos</a></li>')==1
assert [str(t) for t in soup(a).select('.bib-reference,.bib-legacy-anchor')]==[str(t) for t in soup(b).select('.bib-reference,.bib-legacy-anchor')]
assert [t['href'] for t in soup(a).select('details a[href]') if t['href']!='../apendices/animales/zarzal/index.html']==[t['href'] for t in soup(b).select('details a[href]')]
B.write_text(old[:m.start()]+b+old[m.end():])
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c-final-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111')
exec(compile(audit,'audit_rsv05c_final','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05c3239-control.json').read_text());after=json.loads((E/'rsv05c-final-control.json').read_text())
expected=dict(before['resumen']);expected['citas_en_texto']+=1
for field in ['pares_ficha_fuente','pares_apoyo','retornos_bibliograficos']:expected[field]-=1
assert expected==after['resumen'],(expected,after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,t in zip(before['fichas'],after['fichas']):
    assert r['ficha']==t['ficha']
    for key in ['fuentes','apoyo']:
        assert [x for x in r[key] if not(r['ficha']=='zarzal' and x==ko)]==t[key],(r['ficha'],key)
    assert r['graficos']==t['graficos'],r['ficha']
assert len([c for c in next(r for r in after['fichas'] if r['ficha']=='nefilim')['citas'] if c['id']=='bib-hess-r-1992-48'])==3
matrix=json.loads((E/'rsv05c-matriz-consolidada.json').read_text())
retired=[]
for row in matrix['pares']:
    pair=(row['ficha'],row['fuente'])
    if pair==('arbol-de-la-ciencia-del-bien-y-del-mal',day):
        row.update(grado='transcripción HTML, pp. 42–43',estado='respaldo pertinente registrado',reserva='Day enumera el merismo pero favorece el discernimiento ético; no facsímil.',decision='RSV-05c.40',documento='rsv05c-reservas-finales.md')
    elif pair==('arbol-de-la-ciencia-del-bien-y-del-mal','bib-gordon-c-1997-6'):
        row.update(grado='corroboración indirecta; reserva aprobada',estado='reserva editorial aceptada',reserva='Página 36 no recuperada; atribución corroborada por Lings (2013), interpretación también descrita por Rey y Day. Conservación aprobada expresamente.',decision='RSV-05c.41',documento='rsv05c-reservas-finales.md')
    elif pair==('tamarisco',mu):
        row.update(grado='reproducción HTML, pp. 132–133',estado='respaldo pertinente registrado',reserva='Respalda rasgos del género, no identificación de la especie bíblica; no facsímil.',decision='RSV-05c.42',documento='rsv05c-reservas-finales.md')
    elif pair==('zarzal',ko):
        row.update(estado='retirado por decisión editorial',decision='RSV-05c.43',documento='rsv05c-reservas-finales.md',reserva='No se localizó entrada pertinente de səbak; BDB respalda la ficha. Retirados apoyo y retorno, registro general preservado.')
        retired.append(row)
matrix['pares']=[r for r in matrix['pares'] if r not in retired]
matrix['pares_retirados']=retired
actual={(r['ficha'],x) for r in after['fichas'] for x in r['fuentes']}
assert len(retired)==1 and len(actual)==111 and len(matrix['pares'])==111
assert {(x['ficha'],x['fuente']) for x in matrix['pares']}==actual
assert not any(r['estado']=='reserva pendiente' for r in matrix['pares'])
counts=collections.Counter(r['estado'] for r in matrix['pares'])
assert counts=={'respaldo pertinente registrado':109,'validación editorial por el responsable':1,'reserva editorial aceptada':1},counts
matrix['base']='candidato integrado c.40–43; rsv05c-final-control.json'
matrix['naturaleza']='Matriz final de asociaciones vigentes, con grados de acceso diferenciados y reserva indirecta aceptada; no certificación facsimilar o lectura íntegra de todas las obras.'
matrix['resumen']={'fuentes':47,'pares_vigentes':111,'respaldo_registrado':109,'validacion_editorial_responsable':1,'reserva_editorial_aceptada':1,'pares_retirados':1,'reservas_pendientes_de_decision':0}
(E/'rsv05c-matriz-final.json').write_text(json.dumps(matrix,ensure_ascii=False,indent=2)+'\n')
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/'+x+'/index.html' for x in ['arbol-de-la-ciencia-del-bien-y-del-mal','tamarisco','zarzal']}|{'docs/bibliografia/index.html'},diff
(E/'rsv05c-final-integracion.json').write_text(json.dumps({'fichas':3,'registros_modificados':1,'pares_retirados':1,'archivos':diff,'resumen':after['resumen'],'matriz':matrix['resumen'],'reservas':['Gordon/Rendsburg: corroboración indirecta aceptada','Hess: acceso confirmado por responsable editorial','Demás reservas de facsímil y acceso parcial conservadas']},ensure_ascii=False,indent=2)+'\n')
