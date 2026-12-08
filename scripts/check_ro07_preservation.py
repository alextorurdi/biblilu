#!/usr/bin/env python3
"""RO-07: verify the exact five approved anchors and preservation of previous editions."""
import json,re,subprocess
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';OUT=R/'build/ro07-control'
BASE='f0b92cb11df4f7c1f194930348e2e06c5465b557'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()],cwd=R)
changes={'20':('arco-y-flechas','arquero',1,['gn-21-20']), '30-25':('abrevadero','canales',2,['gn-30-38','gn-30-41']), '32':('cabana','cabañas',1,['fn-201']), '47-27':('arco-y-flechas','arqueros',1,['gn-49-23'])}
added=0
for p in (D/'genesis').glob('*/index.html'):
    slug=p.parent.name;now=p.read_bytes()
    if slug not in changes:assert now==old(p),p;continue
    entry,word,n,ids=changes[slug]
    s=now.decode();pattern=r'<a\b[^>]*data-entry="objetos/'+entry+r'"[^>]*>'+word+r'</a>'
    reduced,count=re.subn(pattern,word,s)
    assert count==n and reduced.encode()==old(p),(p,count)
    soup=BeautifulSoup(s,'html.parser')
    for id in ids:
        node=soup.find(id=id);assert node and len(node.select(f'a[data-entry="objetos/{entry}"]'))>=1,(p,id)
    if slug=='20':assert soup.select_one('a[data-entry="objetos/arco-y-flechas"][data-ref="21:20"]')['data-inicio']=='75'
    added+=count
assert added==5
p=D/'genesis/index.html';before=old(p).decode();after=p.read_text()
# Only the edition label in the footer may change; compare exact remaining bytes.
pattern=r'(<footer\b[\s\S]*?<span>Español · )([^<]+)(</span>[\s\S]*?</footer>)'
assert re.sub(pattern,r'\1EDICION\3',before)==re.sub(pattern,r'\1EDICION\3',after)
assert 'Español · BES 2026' in after
# Regression of published Materiales: only three approved external cross-links
# may alter those pages; all others are byte-identical by the staging allowlist.
scene_pages=[p for p in (D/'genesis').glob('*/index.html')]
matlinks=sum(len(BeautifulSoup(p.read_text(),'html.parser').select('.verse-inline[id^="gn-"] a[data-entry^="materiales/"]')) for p in scene_pages)
matp6=sum(len(BeautifulSoup(p.read_text(),'html.parser').select('a[data-p6-backref]')) for p in (D/'apendices/materiales').glob('*/index.html'))
assert matlinks==156 and matp6==55,(matlinks,matp6)
modal=json.loads((D/'assets/entries.json').read_text());prev=json.loads(old(D/'assets/entries.json'))
assert modal.keys()==prev.keys() and all(modal[k]==v for k,v in prev.items() if not k.startswith('objetos/'))
assert len(modal)==597
result={'nuevos_anclajes':added,'escenas_modificadas':sorted(changes),'texto_bes_y_notas_intactos':True,'indice_solo_pie':True,'enlaces_materiales':matlinks,'retornos_materiales_p6':matp6,'modales_ajenos_intactos':True}
OUT.mkdir(parents=True,exist_ok=True);(OUT/'preservacion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('RO07 PRESERVATION',json.dumps(result,ensure_ascii=False),flush=True)
