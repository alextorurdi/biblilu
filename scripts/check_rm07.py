#!/usr/bin/env python3
"""RM-07: site-wide static destination and navigation regression."""
import json,re,subprocess
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';OUT=R/'build/rm07-control'
BASE='a24364c3e778a89e8e2cd420f8231d9d4c6753e9'
def parse(s):return BeautifulSoup(s,'html.parser')
def old(p):return subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()],cwd=R,text=True)
cache={};count=0
def scan(p,s):
    global count
    broken=set()
    for a in s.find_all(['a','img','script','link','source']):
        h=a.get('href') or a.get('src')
        if not h:continue
        u=urlsplit(h)
        if u.scheme or u.netloc:continue
        if u.path.startswith('/biblilu/'):q=D/unquote(u.path.removeprefix('/biblilu/'))
        elif u.path.startswith('/'):continue
        else:q=(p.parent/unquote(u.path)).resolve() if u.path else p
        if q.is_dir():q=q/'index.html'
        count+=1
        if not q.is_file():broken.add(h);continue
        fragment=unquote(u.fragment)
        if fragment and '=' not in fragment and q.suffix=='.html':
            if q not in cache:cache[q]={x['id'] for x in parse(q.read_text(encoding='utf-8')).select('[id]')}
            if fragment not in cache[q]:broken.add(h)
    return broken
def main():
    pages=sorted(D.rglob('*.html'));assert len(pages)==681
    broken=[]
    for p in pages:
        cur=scan(p,parse(p.read_text(encoding='utf-8')))
        if not cur:continue
        prev=scan(p,parse(old(p)))
        broken.extend({'pagina':str(p.relative_to(D)),'href':h,'preexistente':h in prev} for h in sorted(cur))
    result={'html':len(pages),'destinos_comprobados':count,'incidencias':broken,'incidencias_nuevas':sum(not x['preexistente'] for x in broken)}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'enlaces.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print('RM07 LINKS',json.dumps(result,ensure_ascii=False),flush=True)
    assert not result['incidencias_nuevas'],broken
if __name__=='__main__':main()
