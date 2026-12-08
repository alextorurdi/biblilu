#!/usr/bin/env python3
"""Apply approved RSV-05e.1 only; exact scene and P6 changes."""
from pathlib import Path
import collections,json,re,subprocess
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos';A=R/'docs/apendices/animales';B=R/'docs/bibliografia/index.html';C=R/'data/bibliography_apa7.json'
def soup(s):return BeautifulSoup(s,'html.parser')
def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def edit(sl,fn):
    p=A/sl/'index.html';x=p.read_text();y=fn(x);assert x!=y
    for sel in ['figure','h1','h2','nav','img']:
        assert [str(t) for t in soup(x).select(sel)]==[str(t) for t in soup(y).select(sel)],(sl,sel)
    p.write_text(y)
m=json.loads((E/'rsv05e1-matriz.json').read_text())
groups=collections.Counter((x['escena'],x['versiculo'],x['termino'],x['destino'],x['destino_propuesto']) for x in m['ocurrencias'] if x['decision']=='redirigir')
assert sum(groups.values())==17 and len(groups)==16
for scene in sorted({x[0] for x in groups}):
    p=R/'docs/genesis'/scene/'index.html';old=p.read_text();new=old
    for (sc,v,term,src,dst),n in groups.items():
        if sc!=scene:continue
        markers=list(re.finditer(r'<span\b[^>]*\bid="gn-\d+-\d+"[^>]*>',new))
        i=next(i for i,t in enumerate(markers) if f'id="{v}"' in t[0])
        start=markers[i].start();end=markers[i+1].start() if i+1<len(markers) else len(new)
        frag=new[start:end]
        pat=r'<a\b[^>]*\bdata-entry="animales/'+re.escape(src)+r'"[^>]*>'+re.escape(term)+r'</a>'
        def redir(match):
            t=match[0];assert t.count('animales/'+src+'/index.html')==1
            return t.replace('data-entry="animales/'+src+'"','data-entry="animales/'+dst+'"').replace('animales/'+src+'/index.html','animales/'+dst+'/index.html')
        frag,k=re.subn(pat,redir,frag);assert k==n,(scene,v,term,k,n)
        new=new[:start]+frag+new[end:]
    assert soup(old).get_text()==soup(new).get_text(),scene
    # Compare complete DOM with only the approved target attributes changed.
    a,b=soup(old),soup(new)
    aa=a.find_all('a');bb=b.find_all('a');assert len(aa)==len(bb)
    changed=0
    for x,y in zip(aa,bb):
        if x.attrs!=y.attrs:
            assert x.get_text()==y.get_text()
            assert set(x.attrs)==set(y.attrs)
            assert all(x.attrs[k]==y.attrs[k] for k in x.attrs if k not in ('href','data-entry'))
            x.attrs.update({'href':y['href'],'data-entry':y['data-entry']});changed+=1
    assert changed==sum(n for g,n in groups.items() if g[0]==scene)
    assert a==b,scene
    p.write_text(new)
def gn(scene,v,label=None,p6=False):
    if label is None:label='Gn '+v[3:].replace('-',':')
    return '<a '+(f'data-p6-backref="{v}" ' if p6 else '')+f'href="../../../genesis/{scene}/index.html#{v}">{label}</a>'
def row(title,scene,v):return '<p><strong>'+title+'</strong> · '+gn(scene,v,p6=True)+'</p>'
def details(rows):return '<details class="p6-backlinks"><summary>Referencias enlazadas en Génesis 25–50 ('+str(len(rows))+')</summary>'+''.join(rows)+'</details>'
hambre=row('Hambre','41-46','gn-43-11');reenc=row('Reencuentro','45-4','gn-46-32');quinto=row('Quinto','47-13','gn-47-17')
edit('almendro',lambda x:once(once(once(x,hambre,''),'Referencias enlazadas en Génesis 25–50 (2)','Referencias enlazadas en Génesis 25–50 (1)'),'<p>Gn 30:37; 43:11;','<p>Gn 30:37; '+gn('41-46','gn-43-11','43:11')+';'))
edit('almendra',lambda x:once(x,'<h2>Bibliografía de apoyo</h2>',details([hambre])+'<h2>Bibliografía de apoyo</h2>'))
edit('vaca',lambda x:once(once(once(x,reenc,''),quinto,''),'Referencias enlazadas en Génesis 25–50 (12)','Referencias enlazadas en Génesis 25–50 (10)'))
edit('ganado-bovino',lambda x:once(x,'<h2>Bibliografía de apoyo</h2>',details([row('Luchas','32','gn-32-15'),reenc,quinto])+'<h2>Bibliografía de apoyo</h2>'))
bid='bib-brown-driver-briggs-1906-lexicon';citation='<a href="../../../bibliografia/index.html#'+bid+'">Brown et al., 1906</a>'
edit('cordero',lambda x:once(once(x,'<p>Ver <a href="../../../apendices/animales/oveja/index.html">Oveja</a>.</p>','<p>En Génesis 21:28–30 se utiliza la forma femenina <em>kiḇśāh</em> (כִּבְשָׂה), que designa a una cordera ('+citation+').</p><p>Ver <a href="../../../apendices/animales/oveja/index.html">Oveja</a>.</p>'),'<h2>Referencias</h2><p>','<h2>Referencias</h2><p>'+'; '.join(gn('20',v) for v in ['gn-21-28','gn-21-29','gn-21-30'])+'; '))
url='https://biblehub.com/bdb/3535.htm';cat=json.loads(C.read_text());e=next(x for x in cat['entries'] if x['id']==bid)
assert url not in e['enlaces_fuente'];e['enlaces_fuente'].append(url)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
old=B.read_text();p=re.search(r'<article\b[^>]*\bid="'+bid+r'"[\s\S]*?<p class="bib-reference">[\s\S]*?</p>',old);assert p
assert url not in p[0];new=p[0][:-4]+' · <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">kiḇśāh (H3535)</a></p>'
B.write_text(old[:p.start()]+new+old[p.end():])
audit=(R/'scripts/audit_rsv05a.py').read_text().replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05e1-control.json'").replace('len(bibpairs)==112','len(bibpairs)==111').replace('len(p6)==99','len(p6)==100')
exec(compile(audit,'audit_rsv05e1','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
before=json.loads((E/'rsv05d-final-control.json').read_text());after=json.loads((E/'rsv05e1-control.json').read_text())
for k,v in {'pares_entrantes_bes':178,'pares_retorno_biblico':223,'retornos_sin_entrante':45,'pares_entrantes_sin_retorno':0,'retornos_p6':100,'citas_en_texto':90,'pares_ficha_fuente':111,'pares_apoyo':111,'retornos_bibliograficos':111,'fuentes_distintas':47,'catalogo':325,'fichas':46,'escenas':34,'versiculos':1533}.items():assert after['resumen'][k]==v,(k,after['resumen'][k],v)
assert not after['incidencias']
for name in ['relaciones_salientes','relaciones_entrantes','escenas']:assert before[name]==after[name]
oldp={tuple(x) for x in before['retornos_p6']};newp={tuple(x) for x in after['retornos_p6']}
removed={('almendro','41-46','gn-43-11'),('vaca','45-4','gn-46-32'),('vaca','47-13','gn-47-17')}
added={('almendra','41-46','gn-43-11'),('ganado-bovino','45-4','gn-46-32'),('ganado-bovino','47-13','gn-47-17'),('ganado-bovino','32','gn-32-15')}
assert oldp-newp==removed and newp-oldp==added,(oldp-newp,newp-oldp)
for x,y in zip(before['fichas'],after['fichas']):
    for k in ['ficha','fuentes','apoyo','graficos']:assert x[k]==y[k],(x['ficha'],k)
    if x['ficha']!='cordero':assert x['citas']==y['citas']
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={'docs/genesis/'+g[0]+'/index.html' for g in groups}|{'docs/apendices/animales/'+s+'/index.html' for s in ['almendro','almendra','vaca','ganado-bovino','cordero']}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
(E/'rsv05e1-integracion.json').write_text(json.dumps({'redirecciones':17,'grupos':16,'archivos':diff,'resumen':after['resumen'],'p6_retirados':sorted(removed),'p6_nuevos':sorted(added),'reserva':'Sincronizar datos generadores y modales en RSV-06; no regenerar indiscriminadamente.'},ensure_ascii=False,indent=2)+'\n')
