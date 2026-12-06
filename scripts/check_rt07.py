"""RT-07: scene link coverage and site-wide internal link regression."""
import json,re,subprocess,collections
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];D=R/'docs';OUT=R/'build/rt07-control'
BASE='48a0b5480fe36d775817e5957a9ab7b6c5ff307d'
def read(p):return p.read_text(encoding='utf-8')
def prior(p):return subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()]).decode()
def soup(s):return BeautifulSoup(s,'html.parser')
def target(p,h):
    if not h or h.startswith(('mailto:','tel:','data:','javascript:')):return None
    u=urlsplit(h)
    if u.scheme or u.netloc:return None
    if u.path.startswith('/biblilu/'):q=D/unquote(u.path.removeprefix('/biblilu/'))
    elif u.path.startswith('/'):return None
    else:q=(p.parent/unquote(u.path)).resolve() if u.path else p
    if q.is_dir():q=q/'index.html'
    return q,unquote(u.fragment)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    data=json.loads(read(D/'assets/entries.json'));model=json.loads(read(R/'editorial/rt-tribus/rt06-modelo-integrado.json'))['model']
    approvals=json.loads(read(R/'editorial/rt-tribus/rt07-control-preliminar.json'))['propuestas']
    paths=sorted((D/'genesis').glob('*/index.html'))
    verses={};allnotes=set();calls=0;direct=collections.Counter();details={};unresolved=[];scenes=[];redirects=[]
    for p in paths:
        s=read(p)
        old=prior(p)
        # Reverse only the approved changes; require byte equality afterwards.
        restored=s
        for item in approvals['RT-07a.1']:
            ref0=item['ref'];term=item['terminos'][0];entry=item['ficha']
            marker='id="gn-'+ref0.replace(':','-')+'"'
            if marker not in restored:continue
            i=restored.index(marker);n=re.search(r'id="gn-\d+-\d+"',restored[i+1:]);j=i+1+n.start() if n else len(restored)
            part=restored[i:j]
            pattern=r'<a [^>]*data-entry="'+re.escape(entry)+r'"[^>]*>'+re.escape(term)+r'</a>'
            part,count=re.subn(pattern,term,part)
            assert count==1,(p,ref0,count)
            restored=restored[:i]+part+restored[j:]
        marker='id="gn-10-19"'
        if marker in restored:
            src='class="entry-link term lugares" data-entry="lugares/sidon" data-inicio="48" data-ref="10:19" href="../../apendices/lugares/sidon/index.html"'
            assert restored.count(src)==1
            restored=restored.replace(src,src.replace('lugares','onomastico'),1)
        assert restored==old,p
        doc=soup(s)
        if doc.select_one('[id^="gn-"]'):scenes.append(str(p.relative_to(D)))
        else:redirects.append(str(p.relative_to(D)))
        allnotes.update(x['id'] for x in doc.select('li[id^="fn-"]'));calls+=len(doc.select('a.fn-link'))
        for el in doc.select('[id^="gn-"]'):
            if not re.fullmatch(r'gn-\d+-\d+',el['id']):continue
            ref=el['id'][3:].replace('-',':')
            assert ref not in verses
            links=[{'id':a['data-entry'],'text':a.get_text(),'href':a.get('href','')} for a in el.select('a[data-entry]')]
            for a in links:
                if a['id'].startswith('tribus/'):direct[a['id']]+=1
                if a['id'] not in data:unresolved.append({'ref':ref,'entry':a['id']})
            verses[ref]={'escena':str(p.relative_to(D)),'links':links,'texto':el.get_text(' ',strip=True)}
    assert len(scenes)==34 and len(redirects)==6 and len(verses)==1533 and len(allnotes)==260 and calls==261,(len(scenes),len(redirects),len(verses),len(allnotes),calls)
    # Match unlinked explicit ethnonyms in canonical BES text. Preserve existing
    # person/place phrases; contextual candidates are not automatic replacements.
    corpus=json.loads(read(R/'data/genesis_1_24_bes.json'))+json.loads(read(R/'data/genesis_25_50_bes.json'))
    pats={'cananeo':r'canane[oa]s?','heteo':r'(?:hitit|het[eé])[ao]s?','heveo':r'heve[oa]s?','horeos':r'hore[oa]s?','egipcios':r'egipci[oa]s?','filisteos':r'filiste[oa]s?','edomitas':r'edomit[ae]s?','ismaelitas':r'ismaelit[ae]s?','madianitas':r'madianit[ae]s?','israelitas':r'(?:israelit[ae]s?|hebre[oa]s?)','caldeos':r'calde[oa]s?','amorreos':r'amorre[oa]s?','araceo':r'arace[oa]s?','arvadeo':r'arvade[oa]s?','cadmoneos':r'cadmone[oa]s?','ceneos':r'cene[oa]s?','cenezeos':r'ceneze[oa]s?','emitas':r'(?:emit[ae]s?|emim)','ferezeo':r'fereze[oa]s?','gergeseo':r'gergese[oa]s?','hamateo':r'hamate[oa]s?','jebuseo':r'jebuse[oa]s?','refaitas':r'refa[ií]t[ae]s?','sineo':r'sine[oa]s?','zemareo':r'zemare[oa]s?','zuzitas':r'(?:zuzit[ae]s?|zuzim)','sidonios':r'sidoni[oa]s?','elamitas':r'elamit[ae]s?','amalecitas':r'amalecit[ae]s?','amonitas':r'amonit[ae]s?','moabitas':r'moabit[ae]s?'}
    missing=[]
    for v in corpus:
        ref=f"{v['chapter']}:{v['verse']}";row=verses[ref]
        for k,pat in pats.items():
            hits=re.findall(r'\b(?:'+pat+r')\b',v['text'],re.I)
            if not hits:continue
            linked=[a for a in row['links'] if a['id']=='tribus/'+k]
            if len(linked)<len(hits):
                missing.append({'ref':ref,'ficha':'tribus/'+k,'terminos':hits,'enlaces_tribales':linked,'enlaces_existentes':row['links']})
    selected=['10:15','10:19','10:22','11:28','11:31','14:1','14:9','14:13','15:7','39:14','39:17','40:15','41:12','42:5','43:32','45:21','46:8','46:9','46:10','46:11','46:20','48:5','48:20','49:3','49:5','49:13','50:23']
    for ref in selected:details[ref]=verses[ref]
    # Check all static internal link/resource destinations; identify pre-existing
    # failures separately rather than silently accepting new ones.
    pages=sorted(D.rglob('*.html'));cache={};broken=[];checked=0
    def ids(q):
        if q not in cache:cache[q]=set(x['id'] for x in soup(read(q)).select('[id]'))
        return cache[q]
    def broken_in(p,doc):
        nonlocal checked
        result=[]
        for el in doc.find_all(['a','img','script','link','source']):
            h=el.get('href') or el.get('src');t=target(p,h)
            if not t:continue
            checked+=1;q,fragment=t
            if not q.is_file() or (fragment and '=' not in fragment and q.suffix=='.html' and fragment not in ids(q)):
                result.append(h)
        return sorted(set(result))
    for p in pages:
        cur=broken_in(p,soup(read(p)))
        if not cur:continue
        try:old=broken_in(p,soup(prior(p)))
        except subprocess.CalledProcessError:old=[]
        for h in cur:broken.append({'pagina':str(p.relative_to(D)),'href':h,'preexistente':h in old})
    report={'escenas':len(scenes),'rutas_historicas':redirects,'versiculos':len(verses),'notas':len(allnotes),'llamadas_notas':calls,'disparadores_tribales':dict(direct),'sin_disparador_real':sorted(k for k in data if k.startswith('tribus/') and k not in direct),'coincidencias_sin_enlace_directo':missing,'contextos':details,'entradas_no_resueltas':unresolved,'html':len(pages),'destinos_comprobados':checked,'incidencias':broken,'incidencias_nuevas':sum(not x['preexistente'] for x in broken)}
    (OUT/'cobertura.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('RT07 AUDIT',json.dumps({k:v for k,v in report.items() if k not in ('contextos','incidencias','disparadores_tribales')},ensure_ascii=False))
    print('RT07 LINKS',json.dumps(broken,ensure_ascii=False))
    assert not unresolved,unresolved
    assert {(x['ref'],x['ficha']) for x in missing}=={(r,'tribus/caldeos') for r in ('11:28','11:31','15:7')},missing
    assert not report['incidencias_nuevas'],[x for x in broken if not x['preexistente']]
if __name__=='__main__':main()
