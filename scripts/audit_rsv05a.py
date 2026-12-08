#!/usr/bin/env python3
"""RSV-05a: read-only audit of all living-being references and links."""
import json,re,collections
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]; D=R/'docs'; A=D/'apendices/animales'; B=D/'bibliografia/index.html'
BASE='3b802238497ad85266d256486ec663e7f250c42b'
ALIASES={'almendra':'almendro','asno-montes':'onagro','becerro':'ganado-bovino','burro':'asno','carnero':'oveja','cordero':'oveja','matorral':'zarzal','palomino':'paloma','vaca':'ganado-bovino','vina':'vid'}
@lru_cache(None)
def soup(p):return BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
def tx(x):return x.get_text(' ',strip=True)
def rel(p):return p.relative_to(R).as_posix()
def target(p,href):
    u=urlsplit(href)
    if u.scheme or u.netloc:return None
    d=(p.parent/unquote(u.path)).resolve() if u.path else p
    if d.is_dir():d=d/'index.html'
    return d,unquote(u.fragment)
def slug(t):
    if t and t[0].parent.parent==A and t[0].name=='index.html':return t[0].parent.name
def bibid(t):
    if t and t[0]==B and t[1].startswith('bib-'):return t[1]
def sections(s):
    out={};name='Introducción';out[name]=[]
    for node in s.children:
        if not getattr(node,'name',None):continue
        if node.name=='h2':name=tx(node);out.setdefault(name,[])
        else:out[name].append(node)
    return out
def refs(nodes):return [a for n in nodes for a in ([n] if n.name=='a' and n.has_attr('href') else [])+n.select('a[href]')]
issues=[];rows=[];counts=collections.Counter();catalog=json.loads((R/'data/bibliography_apa7.json').read_text())['entries'];cat={e['id']:e for e in catalog};cards={a['id']:a for a in soup(B).select('article.bib-item[id]')}
assert len(cat)==len(catalog)==len(cards)==325 and set(cat)==set(cards)
paths=sorted(A.glob('*/index.html'));idx=soup(A/'index.html');assert len(paths)==len(idx.select('a.entry-row.animales'))==46
bibpairs=set();supports=set();back=set();p6=set();outgoing=set();destinations=set()
def check(p,a,section):
    href=a.get('href',a.get('src'));t=target(p,href)
    row={'href':href,'texto':tx(a),'seccion':section}
    if t:
        d,f=t;row.update(destino=rel(d),ancla=f);destinations.add((rel(d),f))
        if not d.is_file():issues.append({'tipo':'ruta_inexistente','archivo':rel(p),'href':href})
        elif f and d.suffix=='.html' and not (soup(d).find(id=f) or soup(d).find('a',attrs={'name':f})):issues.append({'tipo':'ancla_inexistente','archivo':rel(p),'href':href})
        counts['enlaces_internos']+=1
        counts['anclas_internas']+=bool(f)
    else:counts['enlaces_externos']+=1
    return row,t
for p in paths:
    sl=p.parent.name;s=soup(p);body=s.select_one('.entry-body.animales');assert body
    sec=sections(body);row={'ficha':sl,'titulo':tx(s.h1),'remision':ALIASES.get(sl),'apartados':list(sec),'citas':[],'enlaces':[],'graficos':[],'reservas':[],'referencias_texto':[]}
    seen=set();sup=[]
    for name,nodes in sec.items():
        if name=='Referencias':row['referencias_texto']=[tx(n) for n in nodes]
        for n in nodes:
            if re.search(r'reserva documental|pendiente de cotejo|lectura íntegra|sin acceso|no se ha podido',tx(n),re.I):row['reservas'].append(tx(n))
        for a in refs(nodes):
            seen.add(id(a));item,t=check(p,a,name);row['enlaces'].append(item)
            b=bibid(t)
            if b:
                row['citas'].append({'id':b,'texto':tx(a),'seccion':name})
                bibpairs.add((sl,b));counts['enlaces_bibliograficos']+=1
                if name=='Bibliografía de apoyo':sup.append(b);supports.add((sl,b))
                else:counts['citas_en_texto']+=1
            if t and t[0].parent.parent==D/'genesis' and re.fullmatch(r'gn-\d+-\d+',t[1]):
                pair=(sl,t[0].parent.name,t[1]);back.add(pair)
                if a.has_attr('data-p6-backref'):
                    p6.add(pair);counts['retornos_p6']+=1
                    if a['data-p6-backref']!=t[1]:issues.append({'tipo':'p6_incoherente','ficha':sl,'href':a['href']})
            if t and D/'apendices' in t[0].parents and t[0].name=='index.html' and t[0].parent.parent.parent==D/'apendices':
                outgoing.add(('animales/'+sl,t[0].parent.relative_to(D/'apendices').as_posix(),name))
    for a in s.select('a[href],img[src]'):
        if id(a) in seen:continue
        section='Gráficos' if a.find_parent('figure') else 'Navegación y otros'
        item,t=check(p,a,section);row['enlaces'].append(item)
        if section=='Gráficos':row['graficos'].append(item)
    row['fuentes']=sorted({x['id'] for x in row['citas']});row['apoyo']=sup
    if len(sup)!=len(set(sup)):issues.append({'tipo':'apoyo_duplicado','ficha':sl})
    for b in set(row['fuentes'])-set(sup):issues.append({'tipo':'cita_sin_apoyo','ficha':sl,'id':b})
    rows.append(row)
returns=set()
for b,card in cards.items():
    ls=[]
    for a in card.select('a[href]'):
        sl=slug(target(B,a['href']))
        if sl:ls.append(sl);returns.add((sl,b))
    for sl,n in collections.Counter(ls).items():
        if n>1:issues.append({'tipo':'retorno_bibliografico_duplicado','ficha':sl,'id':b,'n':n})
for sl,b in sorted(bibpairs-returns):issues.append({'tipo':'retorno_bibliografico_ausente','ficha':sl,'id':b})
for sl,b in sorted(returns-bibpairs):issues.append({'tipo':'retorno_bibliografico_sin_cita','ficha':sl,'id':b})
used=sorted({b for _,b in bibpairs})
sources=[{'id':b,'registro':cat.get(b),'fichas':sorted(s for s,k in bibpairs if k==b),'citas':[{'ficha':r['ficha'],**c} for r in rows for c in r['citas'] if c['id']==b]} for b in used]
scenes=[];incoming_bible=set();unlocated=[];verseids=[]
for p in sorted((D/'genesis').glob('*/index.html')):
    s=soup(p);verses=s.find_all(id=re.compile(r'^gn-\d+-\d+$'))
    if not verses:continue
    scenes.append(rel(p));verseids.extend(v['id'] for v in verses)
    located=set()
    for v in verses:
        for a in v.select('a[href]'):
            sl=slug(target(p,a['href']))
            if sl:incoming_bible.add((sl,p.parent.name,v['id'],'texto'));located.add(id(a))
        for marker in v.select('a[id^="fnref-"][href]'):
            note=s.find(id=urlsplit(marker['href']).fragment)
            if note:
                for a in note.select('a[href]'):
                    sl=slug(target(p,a['href']))
                    if sl:incoming_bible.add((sl,p.parent.name,v['id'],'nota'));located.add(id(a))
    for a in s.select('a[href]'):
        sl=slug(target(p,a['href']))
        if sl and id(a) not in located:unlocated.append({'escena':p.parent.name,'ficha':sl,'texto':tx(a),'href':a['href']})
incoming=set();scanned=0
for p in sorted((D/'apendices').glob('*/*/index.html')):
    if p.parent.parent==A:continue
    scanned+=1;s=soup(p)
    for a in (s.find('article') or s).select('a[href]'):
        sl=slug(target(p,a['href']))
        if sl:incoming.add((p.parent.relative_to(D/'apendices').as_posix(),'animales/'+sl))
pairs={x[:3] for x in incoming_bible}
summary=dict(counts)|{'fichas':len(rows),'principales':sum(r['remision'] is None for r in rows),'remisiones':len(ALIASES),'catalogo':len(cat),'fuentes_distintas':len(used),'pares_ficha_fuente':len(bibpairs),'pares_apoyo':len(supports),'retornos_bibliograficos':len(returns),'fuentes_con_url':sum(bool(cat.get(b,{}).get('enlaces_fuente')) for b in used),'fuentes_sin_url':sum(not cat.get(b,{}).get('enlaces_fuente') for b in used),'fichas_con_referencias':sum('Referencias' in r['apartados'] for r in rows),'fichas_con_apoyo':sum('Bibliografía de apoyo' in r['apartados'] for r in rows),'destinos_internos_distintos':len(destinations),'pares_retorno_biblico':len(back),'escenas':len(scenes),'versiculos':len(verseids),'pares_entrantes_bes':len(pairs),'pares_entrantes_sin_retorno':len(pairs-back),'retornos_sin_entrante':len(back-pairs),'enlaces_escena_sin_versiculo_asignado':len(unlocated),'relaciones_salientes':len(outgoing),'relaciones_entrantes_otros_apendices':len(incoming),'otras_rutas_examinadas':scanned,'incidencias_estructurales':dict(collections.Counter(i['tipo'] for i in issues))}
report={'base':BASE,'metodo':'Inventario estático, sin consulta remota ni cotejo semántico. Los pares sin retorno o sin entrante son candidatos de revisión, no errores confirmados. Citas detectadas por enlace; fuentes de imagen separadas.','resumen':summary,'fichas':rows,'fuentes':sources,'incidencias':issues,'escenas':scenes,'entrantes_bes':sorted(incoming_bible),'entrantes_sin_retorno':sorted(pairs-back),'retornos_sin_entrante':sorted(back-pairs),'enlaces_sin_versiculo_asignado':unlocated,'retornos_p6':sorted(p6),'relaciones_salientes':sorted(outgoing),'relaciones_entrantes':sorted(incoming),'reservas_heredadas':['Álamo: discrepancia Zohary/Lawrence y cotejo de ediciones originales','Mandrágora: reserva geográfica','Gn 40:17,19: cobertura y pertinencia','Gn 25:34: guiso en BES y lentejas en hebreo','Vid/Viña y Almendro/Almendra: distribución léxica de enlaces','Sánchez-Pérez et al.: normalización Lindberg Møller/Møller','No equiparar metadatos de fuente con lectura íntegra']}
out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
assert len(rows)==46 and len(p6)==99 and len(bibpairs)==112 and len(scenes)==34 and len(set(verseids))==1533
