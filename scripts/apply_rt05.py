"""RT-05: apply approved reference and bibliography changes; fail closed."""
import re,json,html,subprocess
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[1]
D=R/'docs'; E=R/'editorial/rt-tribus'
def read(p):return p.read_text(encoding='utf-8')
def write(p,s):p.write_text(s,encoding='utf-8')
def save(p,obj):write(p,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def plain(s):return html.unescape(re.sub(r'<[^>]+>','',s))
def apa(s):return plain(s.replace('<em>','*').replace('</em>','*'))
def hrefs(s):return set(re.findall(r'<a\b[^>]*href="([^"]+)"',s))
def anchor_map():
    out={}
    for p in (D/'genesis').glob('*/index.html'):
        for c,v in re.findall(r'\bid="gn-(\d+)-(\d+)"',read(p)):
            key=(int(c),int(v)); link='../../../'+p.relative_to(D).as_posix()+f'#gn-{c}-{v}'
            assert key not in out or out[key]==link,(key,out.get(key),link)
            out[key]=link
    assert len(out)==1533,len(out)
    return out
A=anchor_map()
def parse(text):
    """Parse only approved Genesis portion; retain exact remaining book text."""
    assert text.startswith('Gn '),text
    m=re.search(r'; (?=(?:[1-3] )?[A-Za-zÁÉÍÓÚ])|\. (?=Pasaje relacionado:|Otros usos del término:)|\.$',text)
    assert m,text
    genesis=text[3:m.start()]
    tail=text[m.start():]
    records=[]
    for group in genesis.split('; '):
        chapter=None
        for token in group.split(', '):
            q=re.fullmatch(r'(\d+)(?::(\d+)(?:[-–](\d+))?|[-–](\d+))?(?: \(([^)]+)\))?',token)
            assert q,(text,token)
            x,y,z,w,qual=q.groups()
            if y:
                chapter=int(x); c=chapter; v=int(y); end=(c,int(z or y)); whole=False
            elif chapter is not None:
                # A comma without chapter denotes a verse of the current chapter.
                c=chapter;v=int(x);end=(c,int(w or x));whole=False
            else:
                c=int(x); v=1; last=int(w or x);end=(last,max(k[1] for k in A if k[0]==last));whole=True
            assert (c,v) in A and end in A and (c,v)<=end,(token,c,v,end)
            records.append({'start':(c,v),'end':end,'whole':whole,'qual':qual,'extra':[]})
    return records,tail
def bounds(records):
    return {k for r in records for k in A if r['start']<=k<=r['end']}
def format_refs(s):
    paragraphs=re.findall(r'<p>([\s\S]*?)</p>',s)
    assert paragraphs and ''.join('<p>'+p+'</p>' for p in paragraphs)==s,s
    first=plain(paragraphs[0])
    records,tail=parse(first)
    old={}
    for m in re.finditer(r'(<a\b[^>]*href="([^"]*#gn-(\d+)-(\d+))"[^>]*>)(.*?)</a>',s,re.S):
        k=(int(m[3]),int(m[4])); assert m[2]==A[k],(k,m[2],A[k]);assert k not in old,k
        old[k]=m[1]
    expected=bounds(records)|set(old)
    for k in sorted(old):
        contained=[r for r in records if r['start']<=k<=r['end']]
        if contained:
            r=contained[0]
            if k!=r['start']:r['extra'].append(k)
        else:
            records.append({'start':k,'end':k,'whole':False,'qual':None,'extra':[]})
    assert bounds(records)==expected
    def link(k,label):
        return old.get(k,'<a href="'+A[k]+'">')+label+'</a>'
    rendered=[]
    prev_ch=None
    for r in sorted(records,key=lambda r:r['start']):
        c,v=r['start']; ec,ev=r['end'];whole=r['whole']
        if whole:
            label=str(c)+(f'–{ec}' if ec!=c else '')
        else:
            label=f'{c}:{v}' if prev_ch!=c else str(v)
            if ev!=v:label+=f'–{ev}'
        seg=link((c,v),label)
        if r['qual']:seg+=' ('+html.escape(r['qual'])+')'
        if r['extra']:
            same=not whole and all(k[0]==c for k in r['extra'])
            # For whole-chapter ranges display full chapter:verse, avoiding ambiguity.
            tag=('v. ' if len(r['extra'])==1 else 'vv. ') if same else 'accesos: '
            seg+=' ('+tag+', '.join(link(k,str(k[1]) if same else f'{k[0]}:{k[1]}') for k in r['extra'])+')'
        rendered.append((',' if prev_ch==c and not whole else ';',seg))
        prev_ch=None if whole else c
    output='Gn '+rendered[0][1]+''.join(sep+' '+seg for sep,seg in rendered[1:])+html.escape(tail,quote=False)
    assert hrefs(s)<=hrefs(output),(hrefs(s)-hrefs(output),s)
    for k,opening in old.items():assert opening in output,(k,opening)
    assert len(re.findall(r'<a\b[^>]*href="[^"]*#gn-',output))==len(hrefs(output))
    return '<p>'+output+'</p>',len(old),len(hrefs(output)),len(expected)
def apply():
    index=read(D/'apendices/tribus/index.html')
    routes=re.findall(r'<a class="entry-row tribus"[^>]*href="([^"]+)"',index)
    assert len(routes)==46
    results=[]
    for route in routes:
        if route in ('hebreos/index.html','israel/index.html'):continue
        p=D/'apendices/tribus'/route;s=read(p)
        m=re.search(r'(<h2>Referencias</h2>)([\s\S]*?)(?=<h2>)',s)
        assert m,route
        original=m[2]
        if route=='zabulon/index.html':
            residual='<p>Objetos y Símbolos</p><p>Fichas nuevas 106–132 · Borradores de Génesis · Pendientes de aprobación de su redacción.</p>'
            assert residual in original
            original=original.replace(residual,'')
        out,n0,n1,coverage=format_refs(original)
        revised=s[:m.start(2)]+out+s[m.end(2):]
        assert hrefs(s)<=hrefs(revised),route
        write(p,revised)
        results.append({'ficha':route,'enlaces_anteriores':n0,'enlaces_finales':n1,'versiculos_cubiertos':coverage,'antes':plain(original),'despues':plain(out)})
    assert len(results)==44
    # Modify only approved bibliographic records.
    p=D/'bibliografia/index.html';b=read(p)
    def edit(id,fn):
        nonlocal b
        pat=r'<article class="bib-item"[^>]*id="'+id+r'"[\s\S]*?</article>'
        m=re.search(pat,b);assert m,id
        result=fn(m[0]);assert result!=m[0],id
        b=b[:m.start()]+result+b[m.end():]
    def marr(s):
        return s.replace('33(11). https://','33(11), 1514–1535. https://').replace('</em>(11). <a','</em>(11), 1514–1535. <a')
    def potts(s):
        url='https://doi.org/10.1017/CBO9781316148501'
        return s.replace('cambridge university press. "','cambridge university press. '+url+'"').replace('Cambridge University Press.</p>','Cambridge University Press. <a class="bib-external" href="'+url+'" rel="noopener noreferrer" target="_blank">'+url+'</a></p>')
    edit('bib-marriner-2006-sidon',marr);edit('bib-potts-2016-elam',potts)
    oldcat=json.loads(read(R/'data/bibliography_apa7.json'));by={x['id']:x for x in oldcat['entries']}
    new=[];differences=[];seen=set()
    for m in re.finditer(r'<article class="bib-item"([^>]*)>([\s\S]*?)</article>',b):
        attrs,content=m.groups()
        id=re.search(r'\bid="([^"]+)"',attrs)[1];assert id not in seen;seen.add(id)
        cats=html.unescape(re.search(r'data-categories="([^"]+)"',attrs)[1]).split('|')
        ref=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',content)[1]
        if id in by:
            e=by[id]
            if plain(ref)!=e['apa'].replace('*','') or set(cats)!=set(e['categories']):
                differences.append({'id':id,'apa_html':apa(ref),'apa_json':e['apa'],'categorias_html':cats,'categorias_json':e['categories']})
            new.append(e)
        else:
            new.append({'id':id,'apa':apa(ref),'categories':cats,'legacy':None,'legacy_aliases':[],'enlaces_fuente':[html.unescape(x) for x in re.findall(r'<a class="bib-external" href="([^"]+)"',ref)],'fuente_editorial':'RT-03; sincronización RT-05d.1','estado_cotejo':'metadatos_pendientes_RT05c' if id not in ('bib-marriner-2006-sidon','bib-potts-2016-elam') else 'correccion_aprobada_RT05c'})
    assert len(new)==len(seen)==261 and set(by)<=seen
    assert len(new)-len(by)==38
    oldcat.update(total=261,estado='indice_consolidado_RT05',entries=new)
    save(R/'data/bibliography_apa7.json',oldcat)
    write(p,b);write(E/'rt05-bibliografia-template.html',b)
    save(E/'rt05-integracion.json',{'fase':'RT-05','fichas':results,'fichas_total':len(results),'enlaces_anteriores':sum(x['enlaces_anteriores'] for x in results),'enlaces_finales':sum(x['enlaces_finales'] for x in results),'bibliografia':261,'altas_sincronizadas':38,'diferencias_previas_html_json':differences,'anclas_genesis':len(A),'correcciones':['RT-05a.1','RT-05a.2','RT-05a.3','RT-05b.1','RT-05c.1','RT-05c.2','RT-05d.1']})
    print('RT05',len(results),'fichas;',sum(x['enlaces_anteriores'] for x in results),'->',sum(x['enlaces_finales'] for x in results),'enlaces; 261 fuentes, 38 altas, diferencias previas',len(differences))
if __name__=='__main__':apply()
