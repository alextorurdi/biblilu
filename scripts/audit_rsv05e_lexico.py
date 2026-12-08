#!/usr/bin/env python3
"""RSV-05e: preliminary read-only lexical scan of the certified BES scenes."""
from pathlib import Path
import collections,json,re
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];E=R/'editorial/rsv-seres-vivos'
d=json.loads((E/'rsv05d-final-control.json').read_text())
patterns={
'alamo':r'álamos?', 'almendra':r'almendras?', 'almendro':r'almendros?',
'angel-de-jehova':r'ángel (?:de Jehová|del Señor|de Dios)', 'angeles':r'ángel(?:es)?',
'arbol-de-la-ciencia-del-bien-y-del-mal':r'árbol del conocimiento del bien y del mal',
'arbol-de-la-vida':r'árbol de la vida','asno':r'asnos?|asnas?|burros?|burras?',
'asno-montes':r'asnos? (?:salvajes?|monteses?)','aves-de-rapina':r'aves?|rapaces?',
'becerro':r'becerr[oa]s?|terner[oa]s?|novill[oa]s?', 'caballo':r'caballos?|yeguas?|jinetes?',
'cabra':r'cabras?|cabritos?|cabrones?|machos cabríos','camello':r'camellos?',
'cardo':r'cardos?', 'carnero':r'carneros?', 'centaurea':r'espinos?', 'ciervo':r'cierv[oa]s?',
'cordero':r'corder[oa]s?', 'cuervo':r'cuervos?', 'encina':r'encinas?|robles?|terebintos?',
'ganado-bovino':r'ganado|bueyes|buey|toros?', 'higuera':r'higueras?|higos?',
'lentejas':r'lentejas?', 'leon':r'león|leones|leonas?', 'lobo':r'lobos?',
'mandragora':r'mandragóras?|mandrágoras?', 'matorral':r'matorrales?|arbustos?|zarzales?',
'nefilim':r'nefilim|gigantes|hombres de gran fuerza y tamaño', 'olivo':r'olivos?|aceitunas?',
'onagro':r'onagros?', 'oveja':r'ovejas?|rebaños?|ganado menor', 'paloma':r'palomas?',
'palomino':r'pichones?|pichón|palominos?', 'platano-oriental':r'plátanos?',
'querubin':r'querubines?|querubín', 'serpiente':r'serpientes?', 'tamarisco':r'tamariscos?',
'tortola':r'tórtolas?', 'trigo':r'trigo|grano|espigas?', 'vaca':r'vacas?',
'vid':r'vides|vid|uvas?|racimos?', 'vina':r'viñas?'}
rules={k:re.compile(r'(?<!\w)(?:'+p+r')(?!\w)',re.I) for k,p in patterns.items()}
def hits(s):return [{'ficha':k,'termino':m.group(),'pos':m.start()} for k,r in rules.items() for m in r.finditer(s)]
def links(node):
    out=[]
    for a in node.select('a[href]'):
        m=re.search(r'/apendices/animales/([^/]+)/index\.html',a['href'])
        if m:out.append({'ficha':m[1],'texto':a.get_text(' ',strip=True)})
    return out
rows=[];counts={};seen=set();actual=set();n_notes=set()
for path in d['escenas']:
    scene=Path(path).parent.name;s=BeautifulSoup((R/path).read_text(),'html.parser')
    verses=s.find_all(id=re.compile(r'^gn-\d+-\d+$'));counts[scene]=len(verses)
    for v in verses:
        key=(scene,v['id']);assert key not in seen;seen.add(key)
        ls=links(v)
        notes=[]
        for a in v.select('a[href^="#fn-"]'):
            nid=a['href'][1:];nt=s.find(id=nid)
            if nt:
                n_notes.add((scene,nid));ns=nt.get_text(' ',strip=True);nh=hits(ns);nl=links(nt)
                if nh or nl:notes.append({'id':nid,'texto':ns,'coincidencias':nh,'enlaces':nl})
                for l in nl:actual.add((l['ficha'],scene,v['id'],'nota'))
        for l in ls:actual.add((l['ficha'],scene,v['id'],'texto'))
        copy=BeautifulSoup(str(v),'html.parser')
        for x in copy.select('.verse-num, sup, .fn-ref, .note-ref'):x.decompose()
        text=' '.join(copy.get_text(' ',strip=True).split())
        hs=hits(text)
        if hs or ls or notes:rows.append({'escena':scene,'versiculo':v['id'],'texto':text,'enlaces':ls,'coincidencias':hs,'notas':notes})
assert len(counts)==34 and len(seen)==1533,(len(counts),len(seen))
incoming={tuple(x[:3]) for x in d['entrantes_bes']}
uncovered={(x['ficha'],r['escena'],r['versiculo']) for r in rows for x in r['coincidencias'] if (x['ficha'],r['escena'],r['versiculo']) not in incoming}
summary={'escenas':len(counts),'versiculos':len(seen),'versiculos_candidatos':len(rows),'coincidencias_texto':sum(len(r['coincidencias']) for r in rows),'pares_lexicos_sin_entrada_exacta':len(uncovered),'retornos_sin_entrada_exacta':len(d['retornos_sin_entrante']),'pares_entrantes_auditados_previamente':len(incoming),'notas_asociadas_examinadas':len(n_notes)}
# Verify the previous structural inventory without assuming note extraction equivalence.
summary['pares_detectados_en_barrido']=len({x[:3] for x in actual})
summary['pares_previos_no_detectados']=len(incoming-{x[:3] for x in actual})
report={'base':'39c1c5400458a071f0ff8cb233bb1f1a83516851','metodo':'Barrido léxico preliminar, no certificación semántica. Coincidencias genéricas, solapamientos, sinónimos/remisiones y nombres propios pueden ser falsos positivos; referencias implícitas pueden escapar. Enlaces entrantes del control anterior son la base estructural. No se modifican escenas.','resumen':summary,'patrones':patterns,'versiculos_por_escena':counts,'candidatos':rows,'pares_lexicos_sin_entrada_exacta':sorted(uncovered)}
(E/'rsv05e-barrido-lexico.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False))
print(json.dumps([x for x in sorted(uncovered) if x[0] in ('almendra','centaurea','palomino','nefilim','matorral','carnero','becerro','cordero','vina','tamarisco')],ensure_ascii=False))
