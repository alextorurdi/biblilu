#!/usr/bin/env python3
"""RT-02: normalizar encabezados sin reescribir los cuerpos de las fichas."""
import re,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'docs'
OUT=ROOT/'editorial/rt-tribus/rt02-estructura.json'
INDEX=SITE/'apendices/tribus/index.html'
ROW=re.compile(r'<a class="entry-row tribus"[^>]*href="([^"]+)"[^>]*><strong>([\s\S]*?)</strong>')
TITLE=re.compile(r'<h1>([\s\S]*?)</h1>')
ATLAS='<link rel="stylesheet" href="../../../assets/atlas/atlas.css?v=2">'
def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def main():
    report=[];changed=0
    for route,label in ROW.findall(INDEX.read_text(encoding='utf-8')):
        name=re.sub(r'<small[\s\S]*?</small>','',label).strip()
        match=re.search(r'<em>(.*?)</em>',label)
        p=INDEX.parent/route
        before=p.read_bytes().decode('utf-8')
        h=TITLE.search(before)
        assert h,(route,'h1')
        old=h[1];after=before
        if match:
            translit=match[1]
            new=f'{name}<span class="tribe-title-secondary">{translit}</span>'
            assert old in (new,f'{name} ({translit})'),(route,old,new)
            after=TITLE.sub(lambda m:'<h1>'+new+'</h1>',after,count=1)
            if 'assets/atlas/atlas.css' not in after:
                after=after.replace('</head>',ATLAS+'</head>',1)
            assert after.count('assets/atlas/atlas.css')==1,route
        else:
            assert name in ('Hebreos','Israel') and old==name,route
        # The content and all existing link destinations remain identical.
        assert before[before.index('<div class="entry-body tribus">'):]==after[after.index('<div class="entry-body tribus">'):],route
        links_before=re.findall(r'href="([^"]+)"',before)
        links_after=re.findall(r'href="([^"]+)"',after)
        if 'assets/atlas/atlas.css' not in before and match:links_after.remove('../../../assets/atlas/atlas.css?v=2')
        assert links_before==links_after,route
        headings=re.findall(r'<h2[^>]*>([\s\S]*?)</h2>',after)
        report.append({'ruta':route,'nombre':name,'transliteracion':match[1] if match else None,'remision':not bool(match),'encabezado_anterior':old,'encabezado_normalizado':TITLE.search(after)[1],'apartados_existentes':headings,'sha256_anterior':sha(before),'sha256_candidato':sha(after),'modificada':before!=after})
        if after!=before:
            p.write_bytes(after.encode('utf-8'));changed+=1
    assert len(report)==46 and sum(x['remision'] for x in report)==2 and changed==17,changed
    OUT.write_text(json.dumps({'fase':'RT-02','estado':'candidato_encabezados','fichas':report,'modificadas':changed,'criterio':'Normalizar los 17 títulos P4; conservar íntegramente el contenido, enlaces y remisiones. Las diferencias de apartados quedan inventariadas para decisión editorial.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('RT-02 ESTATICO',json.dumps({'entradas':46,'encabezados_normalizados':44,'modificadas':changed,'remisiones':2},ensure_ascii=False))
if __name__=='__main__':main()
