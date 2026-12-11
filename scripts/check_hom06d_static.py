#!/usr/bin/env python3
"""HOM-06d.1: compare local HTML links and navigation with the immutable public base."""
import collections, json, posixpath, subprocess
from pathlib import Path
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
import stage_genesis_hom as hom
R=Path(__file__).resolve().parents[1]
m,original,expected=hom.load()
hom.compare(hom.inventory(R/'docs'),expected)
LABELS=['Los libros','Apéndices','Bibliografía','Artículos']
def scan(tree,reader):
    paths=set(tree)
    pages={p:BeautifulSoup(reader(p),'html.parser') for p in paths if p.endswith(('.html','.htm'))}
    anchors={p:{x.get('id') for x in h.select('[id]')}|{x.get('name') for x in h.select('a[name]')} for p,h in pages.items()}
    problems=collections.Counter(); nav={}; checked=0; dynamic=collections.Counter()
    for p,h in sorted(pages.items()):
        menu=h.select('nav[aria-label="Principal"] a')
        if menu:nav[p]=[x.get_text(' ',strip=True) for x in menu]
        for tag in h.find_all(True):
            for attr in ('href','src'):
                raw=tag.get(attr)
                if not isinstance(raw,str) or not raw.strip():continue
                try:u=urlsplit(raw.strip())
                except ValueError:
                    problems[(p,attr,raw,'invalid URL')]+=1;continue
                if u.scheme or u.netloc:continue
                checked+=1
                f=unquote(u.path)
                if not f:target=p
                elif f.startswith('/biblilu/'):target='docs/'+f[len('/biblilu/'):]
                elif f.startswith('/'):target='docs/'+f.lstrip('/')
                else:target=posixpath.normpath(posixpath.join(posixpath.dirname(p),f))
                if target not in paths and (target.rstrip('/')+'/index.html') in paths:target=target.rstrip('/')+'/index.html'
                frag=unquote(u.fragment)
                if target not in paths:
                    problems[(p,attr,target,'missing file')]+=1
                elif frag and target in anchors and frag not in anchors[target]:
                    if '=' in frag:
                        dynamic[(target,frag.split('=',1)[0])]+=1
                    else:problems[(p,attr,target+'#'+frag,'missing anchor')]+=1
    return {'pages':len(pages),'local_checks':checked,'problems':problems,'nav':nav,'dynamic':dynamic}
old=scan(original,lambda p:hom.git('show',m['base_publica']+':'+p))
new=scan(expected,lambda p:(R/p).read_bytes())
def rows(c):
    return [{'page':p,'attribute':a,'target':t,'issue':e,'occurrences':n} for (p,a,t,e),n in sorted(c.items())]
introduced=new['problems']-old['problems']
nav_issues=[{'page':p,'labels':v} for p,v in sorted(new['nav'].items()) if v!=LABELS]
lost=sorted(old['nav'].keys()-new['nav'].keys())
ladano='docs/apendices/materiales/ladano/index.html'
if new['nav'].get(ladano)!=LABELS:nav_issues.append({'page':ladano,'labels':new['nav'].get(ladano)})
report={'base_pages':old['pages'],'candidate_pages':new['pages'],'local_checks':new['local_checks'],'base_issues':rows(old['problems']),'candidate_issues':rows(new['problems']),'introduced_issues':rows(introduced),'resolved_issues':rows(old['problems']-new['problems']),'navigation_pages':len(new['nav']),'navigation_issues':nav_issues,'lost_navigation':lost,'dynamic_fragments':[{'target':t,'parameter':k,'occurrences':n} for (t,k),n in sorted(new['dynamic'].items())]}
out=R/'build/hom06d';out.mkdir(parents=True,exist_ok=True)
(out/'static-links.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('base_issues','candidate_issues','resolved_issues','dynamic_fragments')},ensure_ascii=False,indent=2))
if introduced or nav_issues or lost:raise RuntimeError('HOM static audit: investigate reported differences')
