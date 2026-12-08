#!/usr/bin/env python3
"""Integrate approved RSV-05e.4b.1–5."""
from pathlib import Path
import json,re,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos';D=R/'docs';A=D/'apendices/animales';B=D/'bibliografia/index.html';C=R/'data/bibliography_apa7.json'
def soup(x):return BeautifulSoup(x,'html.parser')
def once(x,a,b):
    assert x.count(a)==1,(a,x.count(a));return x.replace(a,b,1)

rows=[('12','gn-12-16'),('12','gn-13-5'),('18','gn-18-7'),('20','gn-20-14'),('20','gn-21-27'),('24','gn-24-35'),('25-19','gn-26-14'),('32','gn-32-5'),('32','gn-32-7'),('33-18','gn-34-28'),('45-4','gn-45-10'),('45-4','gn-47-1'),('50','gn-50-8')]
assert len(rows)==13
slug='ganado-bovino'
titles={}
for sc in sorted({r[0] for r in rows}):
    p=D/'genesis'/sc/'index.html';x=p.read_text();y=x
    a=soup(x);titles[sc]=a.h1.get_text(' ',strip=True)
    for _,v in [r for r in rows if r[0]==sc]:
        start=y.index('id="'+v+'"')
        m=re.search(r'<span\b[^>]*\bid="gn-\d+-\d+"[^>]*>',y[start+len(v)+5:]);end=start+len(v)+5+m.start() if m else len(y)
        frag=y[start:end]
        parts=re.split(r'(<[^>]+>)',frag);found=False
        for i in range(0,len(parts),2):
            if found:break
            tag='<a class="term'+(' p6-entity' if (sc,v) in rows[6:] else '')+' animales" data-entry="animales/'+slug+'" href="../../apendices/animales/'+slug+'/index.html">ganado</a>'
            parts[i],count=re.subn(r'(?<!\w)ganado(?!\w)',lambda _:tag,parts[i],count=1)
            found=bool(count)
        assert found,(sc,v)
        y=y[:start]+''.join(parts)+y[end:]
    b=soup(y)
    for _,v in [r for r in rows if r[0]==sc]:
        tags=b.find(id=v).select('a[data-entry="animales/ganado-bovino"]')
        assert len(tags)==1 and tags[0].get_text()=='ganado',(sc,v)
        tags[0].unwrap()
    a.smooth();b.smooth();assert a==b,sc
    p.write_text(y)
bid='bib-brown-driver-briggs-1906-lexicon';citation='<a href="../../../bibliografia/index.html#'+bid+'">Brown et al., 1906</a>'
p=A/'ganado-bovino/index.html';x=p.read_text();y=x
y=once(y,'Conjunto de animales domésticos de la familia de los bóvidos (<em>Bovidae</em>), que incluye vacas, toros, bueyes y terneros.','Conjunto de bovinos domésticos del género <em>Bos</em>, que incluye vacas, toros, bueyes y terneros.')
y=once(y,'<p>Ver también <a href="../../../apendices/animales/vaca/index.html">','<p>El término <em>bāqār</em> designa específicamente al ganado bovino, mientras que <em>miqneh</em> puede abarcar distintas clases de ganado y <em>bəhēmāh</em> designa animales en un sentido más amplio. <em>Ṣōʾn</em> se refiere al ganado menor, formado habitualmente por ovejas y cabras. Por ello, no todas las apariciones de «ganado» en BES 2026 corresponden a bovinos ('+citation+').</p><p>El término <em>par</em> (פַּר) designa un toro joven y aparece en Génesis 32:15, donde se enumeran los toros que Jacob envió a Esaú ('+citation+').</p><p>Ver también <a href="../../../apendices/animales/vaca/index.html">')
def back(sc,v,p6=False):
    return '<a '+('data-p6-backref="'+v+'" ' if p6 else '')+'href="../../../genesis/'+sc+'/index.html#'+v+'">Gn '+v[3:].replace('-',':')+'</a>'
addition='<p data-rsv05e-contexto="bovino">'+ ' · '.join(back(sc,v) for sc,v in rows[:6] if v in ['gn-13-5','gn-20-14','gn-24-35'])+'</p>'
y=once(y,'<details class="p6-backlinks">',addition+'<details class="p6-backlinks">')
m=re.search(r'<details class="p6-backlinks">[\s\S]*?</details>',y);assert m
oldblock=m[0]
# Preserve all original returns; combine by scene and order numerically.
s=soup(oldblock);by={}
for p0 in s.select('p'):
    label=p0.strong.get_text();links=p0.select('a[data-p6-backref]')
    for t in links:
        sc=t['href'].split('/genesis/')[1].split('/')[0]
        by.setdefault(sc,{'label':label,'links':[]})['links'].append((t['data-p6-backref'],str(t)))
for sc,v in rows[6:]:
    by.setdefault(sc,{'label':titles[sc],'links':[]})['links'].append((v,back(sc,v,True)))
def order(v):return tuple(map(int,v[3:].split('-')))
block='<details class="p6-backlinks"><summary>Referencias enlazadas en Génesis 25–50 (10)</summary>'
for sc,group in sorted(by.items(),key=lambda z:min(order(v) for v,_ in z[1]['links'])):
    from html import escape
    block+='<p><strong>'+escape(group['label'])+'</strong> · '+', '.join(a for v,a in sorted(group['links'],key=lambda t:order(t[0])))+'</p>'
block+='</details>'
y=once(y,oldblock,block)
for sel in ['figure','h2','nav','img']:assert soup(x).select(sel)==soup(y).select(sel),sel
p.write_text(y)
cat=json.loads(C.read_text());e=next(x for x in cat['entries'] if x['id']==bid)
adds=[('https://biblehub.com/bdb/4735.htm','miqneh (H4735)'),('https://biblehub.com/bdb/929.htm','bəhēmāh (H929)'),('https://biblehub.com/bdb/6499.htm','par (H6499)')]
assert all('https://biblehub.com/bdb/'+n+'.htm' in e['enlaces_fuente'] for n in ['1241','6629','7794'])
for url,label in adds:assert url not in e['enlaces_fuente'];e['enlaces_fuente'].append(url)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
x=B.read_text();m=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<p class="bib-reference">[\s\S]*?</p>',x);assert m
y=m[0][:-4]
for url,label in adds:
    assert url not in y
    y+=' · <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+label+'</a>'
B.write_text(x[:m.start()]+y+'</p>'+x[m.end():])
src=(R/'scripts/renumber_genesis_pa09a.py').read_text().replace('len(refs)==261','len(refs)==263')
ns={'__file__':str(R/'scripts/renumber_genesis_pa09a.py'),'__name__':'audit_rsv05e4b_notes'}
exec(compile(src,'note_audit','exec'),ns);notes=ns['audit'](D,list(range(1,263)))
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e4b-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111').replace('len(p6)==99','len(p6)==106')
exec(compile(audit,'audit_rsv05e4b','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})

old=json.loads((E/'rsv05e4a-control.json').read_text());new=json.loads((E/'rsv05e4b-control.json').read_text())
for k,v in {'pares_entrantes_bes':221,'pares_retorno_biblico':253,'retornos_sin_entrante':32,'pares_entrantes_sin_retorno':0,'retornos_p6':106,'citas_en_texto':95,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert new['resumen'][k]==v,(k,new['resumen'][k],v)
assert not new['incidencias']
for name in ['relaciones_salientes','relaciones_entrantes','escenas']:assert old[name]==new[name],name
for a,b in zip(old['fichas'],new['fichas']):
    for key in ['ficha','fuentes','apoyo','graficos','apartados']:assert a[key]==b[key],(a['ficha'],key)
    if a['ficha']!=slug:assert a==b,a['ficha']
oi={tuple(x) for x in old['entrantes_bes']};ni={tuple(x) for x in new['entrantes_bes']}
added={(slug,sc,v,'texto') for sc,v in rows};assert ni-oi==added and not oi-ni
op={tuple(x) for x in old['retornos_p6']};np={tuple(x) for x in new['retornos_p6']}
assert np-op=={(slug,sc,v) for sc,v in rows[6:]} and not op-np
assert {tuple(x) for x in new['retornos_sin_entrante']}=={tuple(x) for x in old['retornos_sin_entrante']}-{(slug,sc,v) for sc,v in rows}
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={f'docs/genesis/{sc}/index.html' for sc,v in rows}|{'docs/apendices/animales/ganado-bovino/index.html','docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05e4b-integracion.json').write_text(json.dumps({'nuevos_enlaces':sorted(added),'p6_nuevos':sorted(np-op),'accesos_bdb':adds,'notas':262,'llamadas':263,'archivos':diff,'resumen':new['resumen'],'reserva':'Sincronizar generadores en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
