#!/usr/bin/env python3
"""RM-05f: exact scene preservation and audited exclusions."""
import json,re,subprocess
from pathlib import Path
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
D=R/'docs'
BASE='b63118873f733ef1d8c6de2dfd8c1e30f9d181ab'
spec={'27-41':('28-14','polvo','polvo'),'37':('37-25','perfume','perfumes'),'47-27':('49-25','agua','aguas')}
count=0
for p in (D/'genesis').glob('*/index.html'):
    s=p.read_text(encoding='utf-8')
    old=subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(R)}'],text=True,cwd=R)
    if p.parent.name in spec:
        ref,slug,word=spec[p.parent.name]
        tag=f'<a class="term p6-entity materiales" data-entry="materiales/{slug}" href="../../apendices/materiales/{slug}/index.html">{word}</a>'
        soup=BeautifulSoup(s,'html.parser')
        a=soup.select(f'#gn-{ref} a[data-entry="materiales/{slug}"]')
        assert len(a)==1 and a[0].get_text()==word,ref
        # The literal tag may occur elsewhere; exactly one replacement must restore the entire previous file.
        positions=[m.start() for m in re.finditer(re.escape(tag),s)]
        assert sum(s[:i]+word+s[i+len(tag):]==old for i in positions)==1,ref
        count+=1
    else: assert s==old,p
assert count==3
print('RM-05f SCENES',json.dumps({'exact_changes':count,'other_scenes_unchanged':True,'text_notes_and_markup_preserved':True}),flush=True)
