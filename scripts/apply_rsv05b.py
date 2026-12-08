#!/usr/bin/env python3
"""Integrate approved RSV-05b, keeping all destinations and non-bibliographic content."""
from pathlib import Path
from bs4 import BeautifulSoup
import re,json,html,collections,subprocess
R=Path(__file__).resolve().parents[1]; A=R/'docs/apendices/animales'; B=R/'docs/bibliografia/index.html'; C=R/'data/bibliography_apa7.json'; E=R/'editorial/rsv-seres-vivos'
inventory=json.loads((E/'rsv05a-inventario.json').read_text())
cat=json.loads(C.read_text()); entries={e['id']:e for e in cat['entries']}
assert len(entries)==325 and len(inventory['fuentes'])==47
used={s['id'] for s in inventory['fuentes']}
def key(p):
    xs=[k for k in used if k.startswith('bib-'+p)]
    assert len(xs)==1,(p,xs)
    return xs[0]
def esc(t):return html.escape(t,quote=True)
def soup(t):return BeautifulSoup(t,'html.parser')
def tx(a):return a.get_text(' ',strip=True)
def addurl(p,*urls):
    e=entries[key(p)];e['enlaces_fuente']=list(dict.fromkeys(e['enlaces_fuente']+list(urls)))
def anchor(k,t):return f'<a href="../../../bibliografia/index.html#{k}">{esc(t)}</a>'
manual={
'amar-2009':'Amar et al. (2009)','bray-2014':'Bray et al. (2014)','brown-driver-briggs':'Brown et al. (1906)','cantrell-2011':'Cantrell (2011)','day-2012':'Day (2012)','day-j-2013':'Day (2013)','gordon-c-1997':'Gordon y Rendsburg (1997)','hess-r-1992':'Hess (1992)','hope-2005':'Hope (2005)','keil-delitzsch':'Keil y Delitzsch (1866)','kitchener-2017':'Kitchener et al. (2017)','koops-2012':'Koops (2012)','lawrence-2017':'Lawrence (2017)','musselman-2012':'Musselman (2012)','nicholson-2025':'Nicholson et al. (2025)','rey-j-s-2017':'Rey (2017)','royal-botanic-gardens':'Royal Botanic Gardens, Kew (s. f.)','ryken-l-wilhoit':'Ryken et al. (1998)','zohary-1982':'Zohary (1982)'}
labels={key(p):v for p,v in manual.items()}
for k in used-labels.keys():
    a,y=entries[k]['citation_label'].rsplit(', ',1)
    labels[k]=f'{a} ({y})'
assert len(labels)==47
# Exact approved bibliography additions.
addurl('amar-2009','https://cris.biu.ac.il/en/publications/identification-of-kosher-species-of-animals-in-the-light-of-archa/','https://cris.haifa.ac.il/en/publications/identification-of-the-biblical-clean-animals-in-view-of-the-archa/')
addurl('day-j-2013','https://www.nli.org.il/en/books/NNL_ALEPH990036393480205171/NLI','https://ci.nii.ac.jp/ncid/BB14256885','https://openlibrary.org/books/OL28392319M/From_creation_to_Babel?show_page_status=1')
addurl('gordon-c-1997','https://obnb.uk/p11952980-the-bible-and-the-ancient-near-east')
addurl('hess-r-1992','https://denverseminary.edu/directory/hess-phd-richard-s/')
addurl('hope-2005','https://translation.bible/tools-resources/flora-fauna-and-realia-handbooks/')
addurl('koops-2012','https://thebibletranslator.org/product/each-according-to-its-kind-plants-and-trees-in-the-bible-flora/')
addurl('musselman-2012','https://doi.org/10.1017/CBO9781139035323','https://www.cambridge.org/core/books/dictionary-of-bible-plants/7A7839DCECFE762102DBAD5B0CC3758B')
addurl('ryken-l-wilhoit','https://ivpress.com/dictionary-of-biblical-imagery')
addurl('zohary-1982','https://content.www.wellcomecollection.org/works/jdrps6hg','https://catalogo.upsa.es/cgi-bin/koha/opac-detail.pl?biblionumber=89982')
addurl('mettinger-2007','https://doi.org/10.5325/j.ctv1bxh48b')
addurl('noegel-1997','https://faculty.washington.edu/snoegel/pubs.html')
doiadd={key('musselman-2012'):'https://doi.org/10.1017/CBO9781139035323',key('mettinger-2007'):'https://doi.org/10.5325/j.ctv1bxh48b'}
for k,u in doiadd.items():
    assert u not in entries[k]['apa']; entries[k]['apa']+=' '+u
almond=key('sanchez-perez-2019');assert entries[almond]['apa'].count('Møller, B. L.')==1
entries[almond]['apa']=entries[almond]['apa'].replace('Møller, B. L.','Lindberg Møller, B.')
# Clear typographic normalizations, without replacing metadata.
italic={key('birdlife-2019'):'Streptopelia turtur',key('nicholson-2025'):'Panthera leo',key('bray-2014'):'Canis lupus'}
for k,t in italic.items():
    assert entries[k]['apa'].count(t)==1
    entries[k]['apa']=entries[k]['apa'].replace(t,'*'+t+'*')
articleid={key('biton-2021'):'e0247283'}
for k,t in articleid.items():entries[k]['apa']=entries[k]['apa'].replace(', '+t+'.',', Article '+t+'.')
# Render only approved edits to existing HTML; preserve existing blocks outside scope.
oldbib=B.read_text()
pat=r'<article\b[^>]*\bid="(bib-[^"]+)"[^>]*>[\s\S]*?</article>'
stats={'retornos':{},'urls_html_nuevas':0,'catalogo_registros_actualizados':0,'fichas_modificadas':0,'apoyos_etiquetas_normalizadas':0,'citas_etiquetas_normalizadas':0}
def ext(u,label):
    return f'<a class="bib-external" href="{esc(u)}" rel="noopener noreferrer" target="_blank">{esc(label)}</a>'
def return_links(raw):
    s=soup(raw);return [(a['href'],tx(a)) for a in s.select('details a[href]')]
dedup={key('brown-driver-briggs'):(430,170),key('keil-delitzsch'):(4,3)}
def update_card(m):
    k=m[1]; raw=m[0]
    if k not in used:return raw
    p=re.search(r'<p class="bib-reference">([\s\S]*?)</p>',raw);assert p,k
    q=p[1]
    if k==almond:
        assert q.count('Møller, B. L.')==1
        q=q.replace('Møller, B. L.','Lindberg Møller, B.')
        raw=raw.replace('møller, b. l.','lindberg møller, b.',1)
    if k in italic:
        t=italic[k];assert q.count(t)==1
        q=q.replace(t,'<em>'+t+'</em>')
    if k in articleid:
        t=articleid[k];assert ', '+t+'.' in q
        q=q.replace(', '+t+'.',', Article '+t+'.')
    if k in doiadd:
        # insert DOI immediately after the APA bibliographic part, not after existing extra access.
        u=doiadd[k]
        i=q.find(' <a ')
        if i<0:i=len(q)
        q=q[:i]+' '+ext(u,u)+q[i:]
    present={a['href'] for a in soup(q).select('a[href]')}
    for u in entries[k]['enlaces_fuente']:
        if u not in present:
            q+=' · '+ext(u,'Acceso complementario')
            stats['urls_html_nuevas']+=1
    # q from old p; replace only the first matched paragraph
    raw=re.sub(r'<p class="bib-reference">[\s\S]*?</p>',lambda _:'<p class="bib-reference">'+q+'</p>',raw,count=1)
    if k in dedup:
        ls=return_links(raw); unique=dict(ls)
        assert len(ls)==dedup[k][0] and len(unique)==dedup[k][1]
        assert all(unique[h]==t for h,t in ls)
        ds=list(re.finditer(r'<details\b[^>]*>[\s\S]*?</details>',raw))
        assert len(ds)>1
        first=ds[0].start()
        block='<details class="bib-uses"><summary>Escenas y fichas relacionadas · '+str(len(unique))+'</summary><ul>'+''.join(f'<li><a href="{esc(h)}">{esc(t)}</a></li>' for h,t in unique.items())+'</ul></details>'
        raw=raw[:first]+block+re.sub(r'<details\b[^>]*>[\s\S]*?</details>','',raw[first:])
        assert dict(return_links(raw))==unique and len(return_links(raw))==len(unique)
        stats['retornos'][k]={'antes':len(ls),'despues':len(unique),'excedentes':len(ls)-len(unique)}
    return raw
newbib=re.sub(pat,update_card,oldbib)
oldcards={m[1]:m[0] for m in re.finditer(pat,oldbib)}
newcards={m[1]:m[0] for m in re.finditer(pat,newbib)}
assert len(oldcards)==len(newcards)==325 and oldcards.keys()==newcards.keys()
for k in oldcards:
    assert set(return_links(oldcards[k]))==set(return_links(newcards[k])),k
    assert len({h for h,t in return_links(newcards[k])})==len(return_links(newcards[k])),k
    assert [a['id'] for a in soup(oldcards[k]).select('[id]')]==[a['id'] for a in soup(newcards[k]).select('[id]')],k
    if k not in used:assert oldcards[k]==newcards[k],k
    else:
        assert set(entries[k]['enlaces_fuente'])<={a['href'] for a in soup(newcards[k]).select('p.bib-reference a[href]')},k
assert sum(x['excedentes'] for x in stats['retornos'].values())==261
assert all(entries[k]['enlaces_fuente'] for k in used)
beforecat=json.loads(C.read_text());before={e['id']:e for e in beforecat['entries']}
assert all(before[k]==entries[k] for k in entries.keys()-used)
stats['catalogo_registros_actualizados']=sum(before[k]!=entries[k] for k in entries)
# Update support labels by exact link match within its heading only.
bp=r'<a\b[^>]*href="[^"]*bibliografia/index\.html#(bib-[^"]+)"[^>]*>[\s\S]*?</a>'
def support(m):
    k=m[1]; a=soup(m[0]).a
    if tx(a)!=labels[k]:
        stats['apoyos_etiquetas_normalizadas']+=1
        return re.sub(r'>[\s\S]*?</a>$',lambda _: '>'+esc(labels[k])+'</a>',m[0],count=1)
    return m[0]
def norm_cites(s):
    # Convert adjacent legacy bracket citations to one parenthetical group.
    grp=r'(?:<a\b[^>]*href="[^"]*bibliografia/index\.html#bib-[^"]+"[^>]*>\[[^\[\]]+\]</a>)(?:\s+<a\b[^>]*href="[^"]*bibliografia/index\.html#bib-[^"]+"[^>]*>\[[^\[\]]+\]</a>)*'
    def group(m):
        parts=[]
        for a in soup(m[0]).select('a'):
            k=a['href'].split('#')[1]
            au,yr=labels[k].rsplit(' (',1); yr=yr[:-1]
            parts.append((au,yr,k))
        parts.sort(key=lambda x:(x[0].casefold(),x[1]))
        stats['citas_etiquetas_normalizadas']+=len(parts)
        return '('+'; '.join(anchor(k,au+', '+yr) for au,yr,k in parts)+')'
    s=re.sub(grp,group,s)
    def single(m):
        a=soup(m[0]).a;k=m[1];t=tx(a)
        nt=t.replace('Brown, Driver y Briggs','Brown et al.')
        if t!=nt:stats['citas_etiquetas_normalizadas']+=1;return anchor(k,nt)
        return m[0]
    return re.sub(bp,single,s)
changes=[]
for p in sorted(A.glob('*/index.html')):
    old=p.read_text();new=old;sl=p.parent.name
    if sl=='ciervo':
        assert new.count('Amar, Bouchnick y Bar-Oz (<a ')==1
        new=new.replace('Amar, Bouchnick y Bar-Oz (<a ','Amar et al. (<a ')
    if sl=='tamarisco':
        k=key('fao-ecocrop');orig='('+anchor(k,'FAO, s. f.')+')'
        assert new.count(orig)==1
        new=new.replace(orig,'(Organización de las Naciones Unidas para la Alimentación y la Agricultura [FAO], '+anchor(k,'s. f.')+')')
    # Split once to prevent any unintended edits in bibliography or related fichas.
    marker='<h2>Bibliografía de apoyo</h2>'
    if marker in new:
        pre,post=new.split(marker,1);pre=norm_cites(pre)
        supportlist=re.match(r'\s*<ul\b[^>]*>[\s\S]*?</ul>',post);assert supportlist,sl
        new=pre+marker+re.sub(bp,support,supportlist[0])+post[supportlist.end():]
    else:assert sl=='burro',sl
    a,b=soup(old),soup(new)
    # exact nonbibliographic links (including graph and P6), identical citations as multisets
    def links(z,bib):
        return collections.Counter((x['href'],tuple(sorted((k,str(v)) for k,v in x.attrs.items()))) for x in z.select('a[href]') if ('bibliografia/index.html#bib-' in x['href'])==bib)
    assert links(a,False)==links(b,False) and links(a,True)==links(b,True),sl
    for sel in ['figure','details.p6-backlinks','h1','h2','img','nav']:
        assert [str(x) for x in a.select(sel)]==[str(x) for x in b.select(sel)],(sl,sel)
    if new!=old:
        p.write_text(new);changes.append(sl)
stats['fichas_modificadas']=len(changes)
B.write_text(newbib)
C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
# Run the complete pre-existing audit into a new artifact, not overwriting the approved inventory.
audit=(R/'scripts/audit_rsv05a.py').read_text()
audit=audit.replace("out=R/'editorial/rsv-seres-vivos/rsv05a-inventario.json'","out=R/'editorial/rsv-seres-vivos/rsv05b-control.json'")
assert "out=R/'editorial/rsv-seres-vivos/rsv05b-control.json'" in audit
exec(compile(audit,'audit_rsv05b','exec'),{'__file__':str(R/'scripts/audit_rsv05a.py'),'__name__':'__main__'})
control=json.loads((E/'rsv05b-control.json').read_text())
old=inventory['resumen'];new=control['resumen']
for k in ['fichas','principales','remisiones','catalogo','fuentes_distintas','pares_ficha_fuente','pares_apoyo','retornos_bibliograficos','citas_en_texto','enlaces_bibliograficos','retornos_p6','pares_retorno_biblico','escenas','versiculos','pares_entrantes_bes','pares_entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes_otros_apendices']:
    assert new[k]==old[k],(k,new[k],old[k])
assert new['fuentes_con_url']==47 and new['fuentes_sin_url']==0 and not control['incidencias'],control['incidencias']
for k in ['entrantes_bes','retornos_p6','entrantes_sin_retorno','retornos_sin_entrante','relaciones_salientes','relaciones_entrantes']:
    assert control[k]==inventory[k],k
for oldr,newr in zip(inventory['fichas'],control['fichas']):
    assert oldr['ficha']==newr['ficha'] and oldr['fuentes']==newr['fuentes'] and oldr['apoyo']==newr['apoyo'],oldr['ficha']
    assert oldr['reservas']==newr['reservas'],oldr['ficha']
# all original resources and index remain byte-identical by git diff scope
diff=subprocess.check_output(['git','diff','--name-only','--','docs','data'],cwd=R,text=True).splitlines()
assert set(diff)=={f'docs/apendices/animales/{x}/index.html' for x in changes}|{'docs/bibliografia/index.html','data/bibliography_apa7.json'},diff
assert sum(len(soup(p.read_text()).select('figure img')) for p in A.glob('*/index.html'))==36
assert len(soup((A/'index.html').read_text()).select('.living-index-mark'))==45
stats['fichas']=changes;stats['control']=new
(E/'rsv05b-integracion.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
print('RSV05B',json.dumps(stats,ensure_ascii=False))
