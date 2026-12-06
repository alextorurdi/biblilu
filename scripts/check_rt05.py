"""RT-05 independent checks and preservation of the historical bibliography."""
from pathlib import Path
import re,html,json,subprocess
from urllib.parse import urlsplit,unquote
from collections import defaultdict
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/rt-tribus'
BASE='fe314d521fa47b7b889a457774ecd65c717c86c4'
def read(p):return p.read_text(encoding='utf-8')
def prior(p):return subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()]).decode()
def links(s):return set(re.findall(r'<a\b[^>]*href="([^"]+)"',s))
def plain(s):return html.unescape(re.sub(r'<[^>]+>','',s))
def bitems(s):
    out={}
    for m in re.finditer(r'<article class="bib-item"([^>]*)>([\s\S]*?)</article>',s):
        a,b=m.groups(); id=re.search(r'\bid="([^"]+)"',a)[1]
        assert id not in out,id
        ref=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',b)[1]
        txt=plain(ref.replace('<em>','*').replace('</em>','*'))
        txt=re.sub(r'\s*Fuente bibliográfica','',txt)
        out[id]=(txt,html.unescape(re.search(r'data-categories="([^"]+)"',a)[1]).split('|'),links(b))
    return out
def validate_bibliography(page):
    b=read(page);cat=json.loads(read(R/'data/bibliography_apa7.json'));old=json.loads(prior(R/'data/bibliography_apa7.json'))
    items=bitems(b);olditems=bitems(prior(D/'bibliografia/index.html'))
    by={e['id']:e for e in cat['entries']};oldby={e['id']:e for e in old['entries']}
    assert len(by)==len(cat['entries'])==len(items)==cat['total']==261
    assert set(by)==set(items)==set(olditems)
    assert all(by[k]==v for k,v in oldby.items())
    assert len(set(by)-set(oldby))==38
    assert all(items[k][0]==e['apa'] and set(items[k][1])==set(e['categories']) for k,e in by.items()),[k for k,e in by.items() if items[k][0]!=e['apa'] or set(items[k][1])!=set(e['categories'])]
    for k in olditems:
        preserved=olditems[k][2]
        if k=='bib-tanner-2008-amalek':
            preserved=preserved-{'https://www.die-bibel.de/stichwort/13085'}|{'https://bibelwissenschaft.de/stichwort/13085/'}
        if k=='bib-naaman-2014-jebusites-jabeshites':
            preserved=preserved-{'https://www.bsw.org/biblica/vol-95-2014/jebusites-and-jabeshites-in-the-saul-and-david-story-cycles/573/'}|{'https://doi.org/10.2143/BIB.95.4.3186127'}
        assert preserved<=items[k][2],k
    assert set(re.findall(r'\bid="ref-(\d+)"',b))==set(re.findall(r'\bid="ref-(\d+)"',prior(D/'bibliografia/index.html')))
    assert '1514–1535' in items['bib-marriner-2006-sidon'][0] and '10.1017/CBO9781316148501' in items['bib-potts-2016-elam'][0]
    assert b==read(E/'rt05-bibliografia-template.html')
    return items
def validate():
    items=validate_bibliography(D/'bibliografia/index.html')
    rows=re.findall(r'<a class="entry-row tribus"[^>]*href="([^"]+)"',read(D/'apendices/tribus/index.html'))
    counts=defaultdict(int); related=[]
    final=json.loads(read(E/'rt05f-integracion-final.json'))
    assert final['referencias_nuevas']==20 and len(final['fichas'])==8
    assert final['decisiones']==['RT-05a.4','RT-05a.5','RT-05a.6','RT-05f.1']
    for route in rows:
        p=D/'apendices/tribus'/route;s=read(p);old=prior(p)
        if route in ('hebreos/index.html','israel/index.html'):
            assert s==old and 'tribus/israelitas/index.html' in s
            continue
        a=re.search(r'(<h2>Referencias</h2>)([\s\S]*?)(?=<h2>)',s)
        b=re.search(r'(<h2>Referencias</h2>)([\s\S]*?)(?=<h2>)',old)
        approved=json.loads(read(E/'rt05e-enlaces-propuestos.json'))['fichas']
        approved2=json.loads(read(E/'rt05e-enlaces-propuestos-02.json'))['fichas']
        assert not set(approved)&set(approved2)
        expected=old[b.end(2):]
        slug=route.split('/')[0]
        if slug in approved or slug in approved2:
            lot=approved if slug in approved else approved2
            sec='<h2>Fichas relacionadas</h2><ul>'+''.join('<li><a href="../../../apendices/'+p+'/index.html">'+html.escape(label,quote=False)+'</a></li>' for p,label in lot[slug])+'</ul>'
            assert expected.count('</div></article>')==1,route
            expected=expected.replace('</div></article>',sec+'</div></article>',1)
            counts['relaciones_lote1' if slug in approved else 'relaciones_lote2']+=len(lot[slug])
        assert s[:a.start(2)]==old[:b.start(2)] and s[a.end(2):]==expected,route
        assert links(old)<=links(s),route
        assert len(re.findall('<p>',a[2]))==1
        if slug in final['fichas']:
            change=final['fichas'][slug]
            assert a[2]==change['despues'],route
            assert links(change['antes'])<=links(a[2]),route
            expected_new={'../../../'+x.removeprefix('docs/') for x in change['nuevos_destinos']}
            assert links(a[2])-links(change['antes'])==expected_new,route
            counts['referencias_nuevas_RT05f']+=len(expected_new)
        counts['fichas']+=1
        counts['enlaces_gn']+=len(re.findall(r'href="[^"]*#gn-',a[2]))
        counts['enlaces_gn_anteriores']+=len(re.findall(r'href="[^"]*#gn-',b[2]))
        for h in links(s):
            u=urlsplit(h)
            if u.scheme or u.netloc:continue
            dest=(p.parent/unquote(u.path)).resolve() if u.path else p
            assert dest.is_file(),(route,h)
            if u.fragment and '=' not in u.fragment:
                assert re.search(r'\bid=["\']'+re.escape(unquote(u.fragment))+r'["\']',read(dest)),(route,h)
            if u.fragment.startswith('bib-'):
                counts['enlaces_bib']+=1
                assert '../'+p.relative_to(D).as_posix() in items[u.fragment][2],(route,h)
        for label in ('Fichas relacionadas','Artículos relacionados'):
            m=re.search(r'<h2>'+label+r'</h2>([\s\S]*?)(?=<h2>|</div></article>)',s)
            if m:
                counts[label]+=1
                related.append({'ficha':route,'apartado':label,'destinos':sorted(links(m[1]))})
        if route=='zabulon/index.html':assert 'Fichas nuevas 106–132' not in s
    assert counts['fichas']==44 and counts['enlaces_gn']==232 and counts['referencias_nuevas_RT05f']==20 and counts['enlaces_gn_anteriores']==111
    assert counts['Fichas relacionadas']==44 and counts['relaciones_lote1']==28 and counts['relaciones_lote2']==38
    assert sum(len(x['destinos']) for x in related if x['apartado']=='Fichas relacionadas')==84
    result={'fase':'RT-05','controles':dict(counts),'bibliografia':len(items),'enlaces_originales_conservados':True,'redaccion_academica_identica_salvo_relaciones_aprobadas':True,'incidencias_internas':0,'inventario_relacionados':related}
    (R/'build/rt05-control').mkdir(parents=True,exist_ok=True)
    (R/'build/rt05-control/resultado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print('RT05 CONTROL',json.dumps(result,ensure_ascii=False))
if __name__=='__main__':validate()
