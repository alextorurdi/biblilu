#!/usr/bin/env python3
"""RSV-02a: normalize only h1 transliteration presentation, retaining all other bytes."""
import json,re,subprocess
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]; A=R/'docs/apendices/animales'
BASE='9642c64f6d0030e94c46b2a172d97aef2ff4db52'
index=BeautifulSoup((A/'index.html').read_text(),'html.parser')
rows=index.select('a.entry-row.animales')
assert len(rows)==46
changes=[]
for row in rows:
    p=A/row['href']; path=p.relative_to(R).as_posix()
    old=subprocess.check_output(['git','show',BASE+':'+path],cwd=R)
    current=p.read_bytes()
    s=old.decode('utf-8')
    match=re.search(r'<h1>.*?</h1>',s,re.S);assert match,path
    heading=BeautifulSoup(match[0],'html.parser').h1
    tr=row.select_one('.living-index-original em')
    if not tr:
        assert p.parent.name in ('almendra','serpiente')
        assert current==old,path
        continue
    text=tr.get_text(strip=True)
    label=row.select_one('strong').contents[0].strip()
    if heading.find('span',class_='living-title-secondary'):
        secondary=heading.find('span',class_='living-title-secondary')
        assert secondary.get_text(strip=True).strip('()')==text,(path,text)
        assert heading.contents[0].strip()==label,path
    else:
        assert heading.get_text(strip=True)==f'{label} ({text})',(path,text)
    import html
    replacement=f'<h1>{html.escape(label)}<span class="living-title-secondary"><em>{html.escape(text)}</em></span></h1>'
    updated=(s[:match.start()]+replacement+s[match.end():]).encode('utf-8')
    assert current in (old,updated),path
    assert updated.replace(replacement.encode(),match[0].encode(),1)==old,path
    p.write_bytes(updated)
    changes.append({'ruta':path,'antes':match[0],'despues':replacement})
assert len(changes)==44
out=R/'build/rsv02';out.mkdir(parents=True,exist_ok=True)
(out/'encabezados.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
print('RSV02A STATIC',json.dumps({'encabezados':len(changes),'sin_cambio':['almendra','serpiente'],'resto_bytes_intacto':True},ensure_ascii=False),flush=True)
