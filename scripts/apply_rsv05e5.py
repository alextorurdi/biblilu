#!/usr/bin/env python3
"""Integrate approved RSV-05e.5.1–9."""
from pathlib import Path
import json,re,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos';D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';C=R/'data/bibliography_apa7.json'
def soup(x):return BeautifulSoup(x,'html.parser')
def once(x,a,b):
    assert x.count(a)==1,(a,x.count(a));return x.replace(a,b,1)

from html import escape
rows=json.loads((E/'rsv05e5-matriz.json').read_text())['propuestas']
assert len(rows)==12
titles={}
def tag(f,t,p6=False):
    return '<a class="term'+(' p6-entity' if p6 else '')+' animales" data-entry="animales/'+f+'" href="../../apendices/animales/'+f+'/index.html">'+t+'</a>'
noteextra=' Oseas 12:3–4 evoca este episodio y llama '+tag('angeles','ángel')+' al adversario de Jacob. Génesis lo presenta inicialmente como un hombre y posteriormente Jacob afirma haber visto a Dios cara a cara (Gn 32:30).'
for sc in sorted({r['escena'] for r in rows}):
    p=D/'genesis'/sc/'index.html';x=p.read_text();y=x;a=soup(x);titles[sc]=a.h1.get_text(' ',strip=True)
    for r in [r for r in rows if r['escena']==sc]:
        v=r['versiculo'];f=r['ficha'];t=r['termino']
        if r['clase']=='nota':
            m=re.search(r'<li id="fn-198">[\s\S]*?<span class="p6-note-text">[\s\S]*?</span>',y);assert m
            assert a.find(id=v).find(id='fnref-198')
            y=y[:m.end()-7]+noteextra+y[m.end()-7:]
            continue
        start=y.index('id="'+v+'"')
        m=re.search(r'<span\b[^>]*\bid="gn-\d+-\d+"[^>]*>',y[start+len(v)+5:]);end=start+len(v)+5+m.start() if m else len(y)
        frag=y[start:end];parts=re.split(r'(<[^>]+>)',frag);found=False
        for i in range(0,len(parts),2):
            if found:break
            parts[i],count=re.subn(r'(?<!\w)'+re.escape(t)+r'(?!\w)',lambda _:tag(f,t,r['p6']),parts[i],count=1)
            found=bool(count)
        assert found,(sc,v,t)
        y=y[:start]+''.join(parts)+y[end:]
    z=y
    if sc=='32':z=once(z,noteextra,'')
    b=soup(z)
    for r in [r for r in rows if r['escena']==sc and r['clase']=='texto']:
        tags=b.find(id=r['versiculo']).select('a[data-entry="animales/'+r['ficha']+'"]')
        assert len(tags)==1 and tags[0].get_text()==r['termino'],r
        tags[0].unwrap()
    a.smooth();b.smooth();assert a==b,sc
    if sc=='32':assert soup(y).find(id='fn-198').select_one('a[data-entry="animales/angeles"]').get_text()=='ángel'
    p.write_text(y)
bid='bib-brown-driver-briggs-1906-lexicon';citation='<a href="../../../bibliografia/index.html#'+bid+'">Brown et al., 1906</a>'
def back(sc,v,p6=False):
    return '<a '+('data-p6-backref="'+v+'" ' if p6 else '')+'href="../../../genesis/'+sc+'/index.html#'+v+'">Gn '+v[3:].replace('-',':')+'</a>'
def order(v):return tuple(map(int,v[3:].split('-')))
for f in sorted({r['ficha'] for r in rows}):
    p=A/f/'index.html';x=p.read_text();y=x
    rr=[r for r in rows if r['ficha']==f]
    if f=='vid':
        y=once(y,'<p>Ver también <a href="../../../apendices/animales/vina/index.html">','<p>El término <em>ʿēnāḇ</em> (עֵנָב) designa la uva; su plural aparece en Génesis 40:10–11, en el sueño del copero ('+citation+').</p><p>Ver también <a href="../../../apendices/animales/vina/index.html">')
    elif f=='angel-de-jehova':
        y=once(y,'<p><strong>La zarza ardiente.</strong>','<p><strong>La bendición de Jacob.</strong> En Génesis 48:15–16, Jacob invoca al Dios de sus padres y al ángel que lo ha librado de todo mal para que bendiga a los hijos de José. Aunque el pasaje no utiliza literalmente el título Ángel de Jehová, Brown-Driver-Briggs incluye este caso entre las manifestaciones del ángel teofánico ('+citation+').</p><p><strong>La zarza ardiente.</strong>')
        y=once(y,'<h2>Bibliografía de apoyo</h2><ul>','<h2>Bibliografía de apoyo</h2><ul><li><a href="../../../bibliografia/index.html#'+bid+'">Brown et al. (1906)</a></li>')
    elif f=='cordero':
        y=once(y,'<p>Ver <a href="../../../apendices/animales/oveja/index.html">','<p>La forma <em>keśeḇ</em> (כֶּשֶׂב), variante de <em>keḇeś</em>, designa un cordero. Su plural <em>kəśāḇîm</em> aparece en Génesis 30:32–35 y 30:40; en este último versículo BES lo traduce como «crías» ('+citation+').</p><p>Ver <a href="../../../apendices/animales/oveja/index.html">')
    elif f=='cabra':
        y=once(y,'<h2>Referencias</h2>','<p>El término <em>ʿattûḏ</em> (עַתּוּד) designa al macho cabrío; en Génesis 31:10,12 BES traduce su plural como «machos» en el sueño de Jacob ('+citation+').</p><h2>Referencias</h2>')
    elif f=='ganado-bovino':
        y=once(y,'<p>Durante la hambruna,','<p>En la bendición de Jacob, Génesis 49:6 alude a la violencia de Simeón y Leví. BES traduce «hirieron animales», pero el sustantivo hebreo <em>šôr</em> designa un bovino, sin especificar necesariamente su sexo ('+citation+').</p><p>Durante la hambruna,')
    ordinary=[r for r in rr if not r['p6'] and not r['retorno_existente']]
    if ordinary:
        addition='<p data-rsv05e-contexto="'+('notas' if f=='angeles' else 'arbol-prohibido')+'">'+' · '.join(back(r['escena'],r['versiculo'])+(' (nota del editor)' if r['clase']=='nota' else ' (referencia contextual)') for r in ordinary)+'</p>'
        y=once(y,'<h2>Bibliografía de apoyo</h2>',addition+'<h2>Bibliografía de apoyo</h2>')
    p6=[r for r in rr if r['p6']]
    if p6:
        m=re.search(r'<details class="p6-backlinks">[\s\S]*?</details>',y)
        by={}
        if m:
            for p0 in soup(m[0]).select('p'):
                label=p0.strong.get_text()
                for t in p0.select('a[data-p6-backref]'):
                    sc=t['href'].split('/genesis/')[1].split('/')[0]
                    by.setdefault(sc,{'label':label,'links':[]})['links'].append((t['data-p6-backref'],str(t)))
        for r in p6:
            sc,v=r['escena'],r['versiculo'];by.setdefault(sc,{'label':titles[sc],'links':[]})['links'].append((v,back(sc,v,True)))
        count=sum(len(g['links']) for g in by.values())
        block='<details class="p6-backlinks"><summary>Referencias enlazadas en Génesis 25–50 ('+str(count)+')</summary>'
        for sc,g in sorted(by.items(),key=lambda z:min(order(v) for v,_ in z[1]['links'])):
            block+='<p><strong>'+escape(g['label'])+'</strong> · '+', '.join(a for v,a in sorted(g['links'],key=lambda t:order(t[0])))+'</p>'
        block+='</details>'
        y=once(y,m[0],block) if m else once(y,'<h2>Bibliografía de apoyo</h2>',block+'<h2>Bibliografía de apoyo</h2>')
    for sel in ['figure','h2','nav','img']:assert soup(x).select(sel)==soup(y).select(sel),(f,sel)
    p.write_text(y)
cat=json.loads(C.read_text());e=next(x for x in cat['entries'] if x['id']==bid)
adds=[('https://biblehub.com/bdb/6025.htm','ʿēnāḇ (H6025)'),('https://biblehub.com/bdb/4397.htm','malʾāḵ (H4397)'),('https://biblehub.com/bdb/3775.htm','keśeḇ (H3775)'),('https://biblehub.com/bdb/6260.htm','ʿattûḏ (H6260)')]
assert 'https://biblehub.com/bdb/7794.htm' in e['enlaces_fuente']
for url,label in adds:assert url not in e['enlaces_fuente'];e['enlaces_fuente'].append(url)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
x=B.read_text();m=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<p class="bib-reference">[\s\S]*?</p>',x);assert m
y=m[0][:-4]
for url,label in adds:
    assert url not in y
    y+=' · <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+label+'</a>'
x=x[:m.start()]+y+'</p>'+x[m.end():]
m=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<details class="bib-uses">[\s\S]*?</details>',x);assert m
block=m[0];details=soup(block).select_one('.bib-uses');n=len(details.select('li'))
assert '../apendices/animales/angel-de-jehova/index.html' not in block
block=once(block,'Escenas y fichas relacionadas · '+str(n),'Escenas y fichas relacionadas · '+str(n+1))
block=once(block,'</ul></details>','<li><a href="../apendices/animales/angel-de-jehova/index.html">Ángel de Jehová</a></li></ul></details>')
B.write_text(x[:m.start()]+block+x[m.end():])
src=(R/'scripts/renumber_genesis_pa09a.py').read_text().replace('len(refs)==261','len(refs)==263')
ns={'__file__':str(R/'scripts/renumber_genesis_pa09a.py'),'__name__':'audit_rsv05e5_notes'}
exec(compile(src,'note_audit','exec'),ns);notes=ns['audit'](D,list(range(1,263)))
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e5-control.json'").replace('len(p6)==99','len(p6)==112')
exec(compile(audit,'audit_rsv05e5','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})



old=json.loads((E/'rsv05e4d-control.json').read_text());new=json.loads((E/'rsv05e5-control.json').read_text())
for k,v in {'pares_entrantes_bes':234,'pares_retorno_biblico':265,'retornos_sin_entrante':31,'pares_entrantes_sin_retorno':0,'retornos_p6':112,'citas_en_texto':102,'pares_ficha_fuente':112,'pares_apoyo':112,'retornos_bibliograficos':112,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert new['resumen'][k]==v,(k,new['resumen'][k],v)
assert not new['incidencias'] and not new['enlaces_sin_versiculo_asignado']
for name in ['relaciones_salientes','relaciones_entrantes','escenas']:assert old[name]==new[name],name
for a,b in zip(old['fichas'],new['fichas']):
    for key in ['ficha','graficos','apartados']:assert a[key]==b[key],(a['ficha'],key)
    if a['ficha']=='angel-de-jehova':
        for k in ['fuentes','apoyo']:assert set(b[k])-set(a[k])=={bid} and not set(a[k])-set(b[k]),k
    else:
        for k in ['fuentes','apoyo']:assert a[k]==b[k],(a['ficha'],k)
    if a['ficha'] not in {r['ficha'] for r in rows}:assert a==b,a['ficha']
oi={tuple(x) for x in old['entrantes_bes']};ni={tuple(x) for x in new['entrantes_bes']}
added={(r['ficha'],r['escena'],r['versiculo'],r['clase']) for r in rows};assert ni-oi==added and not oi-ni
op={tuple(x) for x in old['retornos_p6']};np={tuple(x) for x in new['retornos_p6']}
assert np-op=={(r['ficha'],r['escena'],r['versiculo']) for r in rows if r['p6']} and not op-np
assert {tuple(x) for x in new['retornos_sin_entrante']}=={tuple(x) for x in old['retornos_sin_entrante']}-{(r['ficha'],r['escena'],r['versiculo']) for r in rows}
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={f'docs/genesis/{r["escena"]}/index.html' for r in rows}|{f'docs/apendices/animales/{r["ficha"]}/index.html' for r in rows}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05e5-integracion.json').write_text(json.dumps({'nuevos_enlaces':sorted(added),'p6_nuevos':sorted(np-op),'accesos_bdb':adds,'nuevo_par_bibliografico':['angel-de-jehova',bid],'nota_ampliada':198,'notas':262,'llamadas':263,'archivos':diff,'resumen':new['resumen'],'reserva':'Sincronizar generadores en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
