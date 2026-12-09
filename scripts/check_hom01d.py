#!/usr/bin/env python3
"""HOM-01d read-only independent integrity audit. No editorial classification is promoted."""
import collections as co, json, pathlib, re, subprocess, unicodedata, xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
R=pathlib.Path(__file__).resolve().parents[1]
E=R/'editorial/hom-menciones'
O=R/'build/hom01d'; O.mkdir(parents=True,exist_ok=True)
def load(p): return json.loads((R/p).read_text(encoding='utf-8'))
def save(p,v): (O/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def key(id,ref): return id+'|'+ref
def norm(t): return ''.join(c for c in unicodedata.normalize('NFD',t.casefold()) if not unicodedata.combining(c))
def codes(s): return set('H'+x for x in re.findall(r'(?<!\d)(\d{1,4})(?!\d)',s or ''))
def refs(p): return {(f['id'],x['ref']) for f in p['filas'] for x in f['pares']}
m=load(E/'hom01c4-matriz-consolidada.json')
b=load(E/'hom01-matriz-base.json')
c=load(E/'hom01c3-concordancia.json')
l=load(E/'hom01c1-lemas.json')
i=load(E/'hom00-inventario.json')
audit=load(E/'hom01d-indicios-y-solapamientos.json')
old=load('build/hom01/matriz.json')
cur=load('build/hom01c/matriz-depurada.json')
B={f"Gn {x['chapter']}:{x['verse']}":x['text'] for x in load('data/genesis_1_24_bes.json')+load('data/genesis_25_50_bes.json')}
M={(r['id'],r['ref']):r for r in m['filas']}
assert len(M)==len(m['filas'])==1112
assert set(M)==refs(cur), 'Active set not equal to reproducible HOM01c set'
assert refs(b)<=set(M)
assert len({k[0] for k in M})==156 and len(B)==1533
assert all(x['BES']==B[x['ref']] and x['justificacion'] and x['clase'] in {'E','R','C','D'} for x in M.values())
assert co.Counter(x['clase'] for x in M.values())==co.Counter({'E':643,'R':8,'C':229,'D':232})
# Independent XML parse from immutable source; direct reference and word-ID verification.
root=ET.parse(R/'build/hom01-source/Gen.xml').getroot()
H={}; MT={}; shifted=0
for v in root.findall('.//{*}verse'):
    a,z=map(int,v.attrib['osisID'].split('.')[1:])
    mr=f'Gn {a}:{z}'; r='Gn 31:55' if (a,z)==(32,1) else f'Gn 32:{z-1}' if a==32 else mr
    if r!=mr:
        shifted+=1
        assert any(n.text=='KJV:Gen.'+r[3:].replace(':','.') for n in v.findall('{*}note'))
    H[r]={w.get('id'):w.get('lemma','') for w in v.findall('.//{*}w')};MT[r]=mr
assert set(H)==set(B) and shifted==33
raw={r:set().union(*(codes(w) for w in words.values())) for r,words in H.items()}
assert all(x['ref_MT']==MT[x['ref']] and set(x['lemas'])<=raw[x['ref']] for x in M.values())
selected={f['id']:{x['strong'] for x in f['lemas_nucleo']+f['lemas_condicionados']} for f in l['filas']}
word_checks=0; raw_gaps=[]; evidence={}
for f in c['filas']:
    fid=f['id']; covered=set()
    for field,hfield in [('concordancia','hebreo'),('homonimos_filtrados','exclusiones')]:
        for q in f[field]:
            r=q['ref']; covered.add(r); assert q['ref_MT']==MT[r]
            for w in q[hfield]:
                assert w['strong'] in codes(H[r][w['palabra']['id']])
                assert w['palabra']['lemma']==H[r][w['palabra']['id']]
                word_checks+=1
            if field=='concordancia': assert (fid,r) in M
            evidence.setdefault((fid,r),[]).extend(q[hfield])
            for phrase in q.get('sintagmas',[]):
                assert len(phrase['palabras'])==len(phrase['codigos'])
                for w,code in zip(phrase['palabras'],phrase['codigos']):
                    assert code in codes(H[r][w['id']]) and H[r][w['id']]==w['lemma']
                    word_checks+=1
                evidence[(fid,r)].append(phrase)
    for r,cs in raw.items():
        if cs&selected[fid] and r not in covered: raw_gaps.append([fid,r])
assert not raw_gaps
unsupported=[k for k,x in M.items() if x['clase'] in ('E','R') and not evidence.get(k)]
assert not unsupported, unsupported
# Read the published scene HTML, independently recover note anchors and actual entries.
N={};V={};entries=set()
for path in i['escenas']:
    h=BeautifulSoup((R/path).read_text(encoding='utf-8'),'html.parser')
    for note in h.select('li[id^=fn-]'):
        num=int(note['id'][3:]);assert num not in N
        N[num]=note.get_text(' ',strip=True)
    for v in h.select('.verse-inline[id^=gn-]'):
        r='Gn '+v['id'][3:].replace('-',':')
        assert r not in V
        V[r]=[int(x['data-note']) for x in v.select('a[data-note]')]
assert set(V)==set(B) and len(N)==262 and sum(map(len,V.values()))==263
Rnotes=[]
for k,x in M.items():
    if x['clase']!='R':continue
    n=x.get('nota_recuperacion') or {'animales/nefilim':55,'objetos/puerta':147}[x['id']]
    assert n in V[x['ref']]
    Rnotes.append({'id':x['id'],'ref':x['ref'],'nota':n,'texto':N[n],'campo_explicito':bool(x.get('nota_recuperacion'))})
# Reconstruct the actual 6127 non-priority pair set, and check its remaining evidence.
outside={(f['id'],q['ref']):q for f in cur['filas'] for q in f['evidencia_no_prioritaria']}
assert len(outside)==6127 and not set(outside)&set(M)
assert refs(old)==(refs(old)&set(M))|set(outside)
signals={(q['id'],q['ref']):q for q in audit['rechazos_fuera']+audit['literales_fuera']}
rangos={(q['id'],q['ref']):q for q in audit['rangos_fuera']}
source_counts=co.Counter(t for q in outside.values() for t in q['fuentes_anteriores'])
residual=[{'id':k[0],'ref':k[1],'BES':B[k[1]],**q} for k,q in outside.items() if q.get('literal_BES_previo') and k not in signals]
raw_out=[k for k in outside if selected[k[0]]&raw[k[1]] and k not in signals]
assert not raw_out
# Note vocabulary sweep: labels are discovery signals only. No automatic R.
import ast
tree=ast.parse((R/'scripts/check_hom01c.py').read_text(encoding='utf-8'))
patterns=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PATTERNS' for t in x.targets))
note_signals=[]
for cat,pp in patterns.items():
    for slug,p in pp.items():
        fid=cat+'/'+slug
        rx=re.compile(r'(?<!\w)(?:'+p+r')(?!\w)')
        for r,nn in V.items():
            if (fid,r) in M:continue
            for num in nn:
                if rx.search(norm(N[num])):
                    note_signals.append({'id':fid,'ref':r,'nota':num,'texto_nota':N[num],'BES':B[r],'lemas_seleccionados_en_MT':sorted(selected[fid]&raw[r]),'indicio_previo':(fid,r) in signals,'no_prioritaria_previa':(fid,r) in outside})
# Reconstruct literal + filtered union counts and exact range candidates.
assert len(signals)==421
assert len(rangos)==1351
meta_missing=[{'id':x['id'],'ref':x['ref'],'nota':x['nota']} for x in Rnotes if not x['campo_explicito']]
report={'fase':'HOM-01d','controles_estructurales':'success','matriz_activa':len(M),'base_preservada':len(refs(b)),'versiculos':len(B),'MT_desplazados':shifted,'palabras_original':sum(map(len,H.values())),'comprobaciones_palabra_original':word_checks,'notas':len(N),'anclajes':sum(map(len,V.values())),'R_ancladas':len(Rnotes),'R_metadato_faltante':meta_missing,'no_prioritarias':len(outside),'no_prioritarias_con_indicio_ya_cotejado':len(set(outside)&set(signals)),'no_prioritarias_con_rango_normalizado':len(set(outside)&set(rangos)),'no_prioritarias_fuentes':dict(source_counts),'literal_previo_no_cubierto':residual,'raw_omitidas':len(raw_out),'notas_indicios_fuera_matriz':len(note_signals),'notas_indicios_con_lema_original':sum(bool(x['lemas_seleccionados_en_MT']) for x in note_signals),'notas_parejas_unicas':len({(x['id'],x['ref']) for x in note_signals}),'notas_revisar':[{k:x[k] for k in ('id','ref','nota','lemas_seleccionados_en_MT','indicio_previo')} for x in note_signals]}
save('control.json',report)
save('notas-indicios.json',note_signals)
save('R-notas.json',Rnotes)
save('no-prioritarias.json',[{'id':k[0],'ref':k[1],**q,'indicio_revisado':(k in signals),'rango_catalogo':(k in rangos)} for k,q in outside.items()])
assert not subprocess.check_output(['git','diff','--','docs','data'],cwd=R)
print('HOM01D CONTROL '+json.dumps(report,ensure_ascii=False),flush=True)
