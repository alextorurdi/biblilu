#!/usr/bin/env python3
"""RM-05e: audit lexical candidates and existing verse-level material links, without modifying scenes."""
import json,re
from pathlib import Path
from collections import defaultdict
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
D=R/'docs'
E=R/'editorial/rm-materiales'
def main():
    report=json.loads((E/'rm05e-cotejo-lexico.json').read_text())
    audit={a['slug']:a for a in report['audit']}
    assert len(audit)==27
    verses={}; links=defaultdict(list); errors=[]
    for p in sorted((D/'genesis').glob('*/index.html')):
        soup=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
        for node in soup.select('.verse-inline[id^="gn-"]'):
            m=re.fullmatch(r'gn-(\d+)-(\d+)',node['id'])
            assert m
            ref=f'{m[1]}:{m[2]}'
            assert ref not in verses,ref
            verses[ref]=str(p.relative_to(D))
            for a in node.select('a[data-entry^="materiales/"]'):
                slug=a['data-entry'].split('/',1)[1]
                target=(p.parent/a['href'].split('#')[0]).resolve()
                expected=(D/'apendices/materiales'/slug/'index.html').resolve()
                if slug not in audit or target!=expected or not target.is_file():
                    errors.append({'ref':ref,'entry':a['data-entry'],'href':a['href']})
                links[(slug,ref)].append(a.get_text())
    assert len(verses)==1533,len(verses)
    assert not errors,errors
    result=[]
    for slug,a in audit.items():
        covered=set(a['refs_covered'])
        matched={m['ref']:m for m in a['matches']}
        existing={ref:forms for (s,ref),forms in links.items() if s==slug}
        missing=[{'ref':ref,'forms':m['forms'],'covered':m['covered'],'scene':verses[ref]} for ref,m in matched.items() if ref not in existing]
        outside=[{'ref':ref,'forms':forms,'scene':verses[ref]} for ref,forms in existing.items() if ref not in covered]
        nonlex=[{'ref':ref,'forms':forms,'scene':verses[ref]} for ref,forms in existing.items() if ref not in matched]
        result.append({'slug':slug,'pairs_linked':len(existing),'links':sum(map(len,existing.values())),'matches_without_link':missing,'links_outside_refs':outside,'linked_nonlexical':nonlex})
    out={'phase':'RM-05e','status':'diagnostico_sin_modificar_escenas','verse_count':len(verses),'links_total':sum(x['links'] for x in result),'pairs_linked':len(links),'unlinked_lexical_candidates':sum(len(x['matches_without_link']) for x in result),'linked_outside_refs':sum(len(x['links_outside_refs']) for x in result),'linked_nonlexical':sum(len(x['linked_nonlexical']) for x in result),'invalid_targets':errors,'records':result}
    dest=R/'build/rm05e-audit';dest.mkdir(parents=True,exist_ok=True)
    (dest/'scene-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('RM-05e AUDIT',json.dumps({k:v for k,v in out.items() if k!='records'},ensure_ascii=False),flush=True)
    for x in result:
        if x['matches_without_link'] or x['links_outside_refs'] or x['linked_nonlexical']:
            print('RM-05e CANDIDATES',json.dumps(x,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
