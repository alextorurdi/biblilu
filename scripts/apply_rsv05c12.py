#!/usr/bin/env python3
"""RSV-05c.1-2: exact approved textual and documentary changes."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,subprocess,collections
R=Path(__file__).resolve().parents[1];A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json';E=R/'editorial/rsv-seres-vivos'
z='bib-zohary-1982-plants-of-the-bible-a';l='bib-lawrence-2017-adam-linnaeus-and-lexicography-the';k='bib-koops-2012-each-according-to-its-kind'
def link(i,t):return f'<a href="../../../bibliografia/index.html#{i}">{t}</a>'
def soup(s):return BeautifulSoup(s,'html.parser')
def tx(a):return a.get_text(' ',strip=True)
def change(sl,old,new):
    p=A/sl/'index.html';a=p.read_text();assert a.count(old)==1,sl
    b=a.replace(old,new,1)
    x,y=soup(a),soup(b)
    assert collections.Counter(t['href'] for t in x.select('a[href]'))==collections.Counter(t['href'] for t in y.select('a[href]'))
    for sel in ['figure','h1','h2','nav','details.p6-backlinks','img']:
        assert [str(t) for t in x.select(sel)]==[str(t) for t in y.select(sel)],(sl,sel)
    p.write_text(b)
change('alamo','<p>Se conserva una reserva documental respecto de la atribución de las identificaciones específicas en '+link(z,'Zohary (1982)')+' y '+link(l,'Lawrence (2017)')+', pendiente de cotejo de la edición original.</p>','<p>'+link(z,'Zohary (1982, pp. 118, 132)')+' propone identificar el árbol de Génesis 30:37 con el álamo blanco y el de Oseas 4:13 con el estoraque. '+link(l,'Lawrence (2017, p. 144)')+' atribuye a Zohary la distribución inversa, aunque esta no coincide con los pasajes consultados de su obra. Ambas identificaciones siguen siendo propuestas interpretativas.</p>')
change('mandragora','Se conserva la reserva geográfica atribuida a '+link(z,'Zohary (1982)')+', pendiente de cotejo de la edición original; no demuestra la ausencia histórica absoluta de mandrágoras en Mesopotamia.',link(z,'Zohary (1982, p. 188)')+' cuestionó esta identificación por considerar que la mandrágora no crecía en Mesopotamia. Actualmente se documenta <em>Mandragora autumnalis</em> desde la región mediterránea hasta Irán occidental; estos datos no permiten establecer su distribución exacta en época patriarcal ni identificar con seguridad la planta que encontró Rubén.')
base='https://www.silene.ong/wp-content/uploads/2018/10/Plants-of-the-Bible-Michael-Zohary.pdf#page='
adds={z:[base+'119',base+'133',base+'189'],l:['https://translation.bible/wp-content/uploads/2024/07/lawrence-2017-adam-linnaeus-and-lexicography.pdf'],k:['https://tips.translation.bible/story/poplar/','https://tips.translation.bible/story/mandrake/']}
cat=json.loads(C.read_text());entries={e['id']:e for e in cat['entries']};assert len(entries)==325
orig=B.read_text();new=orig
for id,urls in adds.items():
    ent=entries[id];assert not set(urls)&set(ent['enlaces_fuente']),id
    ent['enlaces_fuente']+=urls
    pat=r'<article\b[^>]*\bid="'+re.escape(id)+r'"[^>]*>[\s\S]*?</article>'
    m=re.search(pat,new);assert m
    a=m[0];p=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',a);assert p
    suffix=''.join(' · <a class="bib-external" href="'+html.escape(u,quote=True)+'" rel="noopener noreferrer" target="_blank">'+('Pasaje indexado (PDF)' if id==z else 'Texto de consulta')+'</a>' for u in urls)
    b=a[:p.end()-4]+suffix+a[p.end()-4:]
    assert [(t['href'],tx(t)) for t in soup(a).select('details a[href]')]==[(t['href'],tx(t)) for t in soup(b).select('details a[href]')]
    new=new[:m.start()]+b+new[m.end():]
B.write_text(new);C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05c12-control.json'")
exec(compile(audit,'audit_rsv05c12','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05b-control.json').read_text());after=json.loads((E/'rsv05c12-control.json').read_text())
assert before['resumen']==after['resumen'],(before['resumen'],after['resumen'])
assert not after['incidencias']
for name in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:assert before[name]==after[name],name
for r,s in zip(before['fichas'],after['fichas']):
    assert r['ficha']==s['ficha'] and r['fuentes']==s['fuentes'] and r['apoyo']==s['apoyo'],r['ficha']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/apendices/animales/alamo/index.html','docs/apendices/animales/mandragora/index.html','docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05c12-integracion.json').write_text(json.dumps({'fichas':2,'fuentes_actualizadas':3,'accesos_nuevos':6,'archivos':diff,'resumen':after['resumen'],'reserva':'Zohary: texto indexado, no inspección directa del PDF; identificación botánica e histórica no definitiva.'},ensure_ascii=False,indent=2)+'\n')
