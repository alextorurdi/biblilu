#!/usr/bin/env python3
"""RO-05c: integrate approved proposals, preserving original graphics and biblical references."""
import json,re,html,unicodedata
from pathlib import Path
from bs4 import BeautifulSoup
from collections import defaultdict
from urllib.parse import urlsplit
R=Path(__file__).resolve().parents[1]; D=R/'docs'; O=D/'apendices/objetos'; E=R/'editorial/ro-objetos'
C=R/'data/bibliography_apa7.json'; B=D/'bibliografia/index.html'
cat=json.loads(C.read_text()); entries={x['id']:x for x in cat['entries']}; assert len(entries)==297
def key(p):
    ks=[k for k in entries if k.startswith('bib-'+p)]; assert len(ks)==1,(p,ks); return ks[0]
def soup(s):return BeautifulSoup(s,'html.parser')
def esc(s):return html.escape(s,quote=True)
def txt(e):return e.get_text(' ',strip=True)
def link(k,label):return '<a href="../../../bibliografia/index.html#'+k+'">'+esc(label)+'</a>'
def ext(url,label):return '<a href="'+esc(url)+'" rel="noopener noreferrer" target="_blank">'+esc(label)+'</a>'
def cite(p,label):return link(key(p),label)
def met(n,label):return ext('https://www.metmuseum.org/art/collection/search/'+str(n),label)
def parent(p,label):return ' ('+cite(p,label)+')'
def bibid(a):
    u=urlsplit(a.get('href',''));return u.fragment if u.path.endswith('bibliografia/index.html') and u.fragment.startswith('bib-') else None
bdb=key('brown-driver-briggs-1906'); sa=key('semantics-of-ancient-hebrew-database-s-f'); wal=key('walton-1995')
new=[('bib-korpel-2011-tabbaat','Korpel, M. (2011, 28 de octubre). *טַבַּעַת ṭabbàʿat – ring, signet ring* [Trabajo en desarrollo; actualización del 1 de octubre de 2025]. Semantics of Ancient Hebrew Database. https://sahd-online.com/words/tabba3at/','Korpel, 2011','https://sahd-online.com/words/tabba3at/'),('bib-korpel-2021-hotam','Korpel, M. (2021, 8 de noviembre). *חוֹתָם ḥotām – seal, signet ring* [Trabajo en desarrollo; actualización del 13 de enero de 2026]. Semantics of Ancient Hebrew Database. https://sahd-online.com/words/chotam/','Korpel, 2021','https://sahd-online.com/words/chotam/')]
changed=set()
for k,apa,label,url in new:
    assert k not in entries and not any(url in x.get('enlaces_fuente',[]) for x in entries.values())
    entries[k]={'id':k,'apa':apa,'categories':['Lenguas y lexicografía','Objetos'],'legacy':None,'legacy_aliases':[],'enlaces_fuente':[url],'fuente_editorial':'RO-05c aprobado','citation_label':label};changed.add(k)
urls={'brown-driver-briggs-1906':['https://archive.org/details/hebrewenglishlex00browuoft','https://en.wikisource.org/wiki/A_Hebrew_and_English_Lexicon_(Brown-Driver-Briggs)'],'avner-2001':['https://library.biblicalarchaeology.org/article/sacred-stones-in-the-desert/'],'cohen-1978':['https://openlibrary.org/books/OL4545655M/Biblical_hapax_legomena_in_the_light_of_Akkadian_and_Ugaritic'],'day-2005':['https://www.bloomsbury.com/uk/temple-and-worship-in-biblical-israel-9780567042620/'],'greenberg-1962':['https://doi.org/10.2307/3264421'],'hundley-2013':['https://www.jstor.org/stable/j.ctt5vjz5q'],'noonan-2019':['https://doi.org/10.1515/9781646020416'],'roth-1997':['https://www.jstor.org/stable/jj.25577265'],'speiser-1964':['https://books.google.com/books/about/Genesis_introduction_translation_and_not.html?id=8gBf0AEACAAJ','https://hurqalya.ucmerced.edu/node/416'],'van-der-toorn-1990':['https://www.jstor.org/stable/43719462'],'walker-2001':['https://cdli.earth/publications/76343'],'walton-1995':['https://www.galaxie.com/article/bbr05-1-09']}
for p,us in urls.items():
    k=key(p);entries[k]['enlaces_fuente']=list(dict.fromkeys(entries[k].get('enlaces_fuente',[])+us));changed.add(k)
g=key('greenberg-1962')
if '10.2307/3264421' not in entries[g]['apa']:entries[g]['apa']+=' https://doi.org/10.2307/3264421'
# Verified BDB main headwords: cite the lexical sense only; not the entire etymology.
lex={'anillo':('ṭabbaʿat',2885),'arco-y-flechas':('qešet',7198),'aretes':('nezem',5141),'cabana':('sukkâ',5521),'cama':('Miṭṭâ',4296),'canasta':('Sal',5536),'carro':('Merkāḇâ',4818),'cetro':('Šēḇeṭ',7626),'cilicio':('śaq',8242),'cisterna':('bôr',953),'copa':('Kôs',3563),'escalera-de-jacob':('sullām',5551),'espada':('ḥereḇ',2719),'estela':('maṣṣēḇâ',4676),'idolo':('Pesel',6459),'manto':('ʾAdderet',155),'mesa':('šulḥān',7979),'pozo':('bəʾēr',875),'sello-y-cordon':('ḥôtām',2368),'terafin':('tərāfîm',8655),'tumba':('qeḇer',6913),'tunica':('kuttōneṯ',3801),'velo':('Ṣāʿîp̄',6809),'yugo':('ʿōl',5923)}
mus={
'arco-y-flechas':'Se conservan ejemplares egipcios de '+met(544262,'arco de madera')+' y '+met(549080,'flecha')+', como los del Metropolitan Museum of Art'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'aretes':'El '+met(548527,'par de aretes estriados de oro ilustrado')+' pertenece a la dinastía XVIII egipcia'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'cama':'El '+met(551048,'ejemplar egipcio ilustrado')+' es una cama o lecho funerario del período dinástico temprano; constituye una analogía tipológica, no una cama doméstica patriarcal'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'carro':'Se conservan representaciones egipcias del Imperio Nuevo de '+met(544062,'caballos uncidos a un carro de Amarna')+' y una '+met(548483,'escena de carro')+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'. Estas piezas no establecen la fecha de introducción del carro en Egipto.',
'cetro':'El '+met(546307,'cetro was')+' y la '+met(555856,'cabeza de un cetro was')+' del Reino Medio ilustran su forma y su vinculación con el dominio'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'copa':'La '+met(549989,'copa egipcia ilustrada')+' es un ejemplo de recipiente del Imperio Nuevo, no una prueba de adivinación'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'espada':'Como ejemplo comparativo, se conserva una '+met(322443,'espada curva asiria')+' de época medioasiria, testimonio del tipo y de su valor simbólico'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'mesa':'La '+met(544802,'mesa egipcia ilustrada')+' constituye un ejemplo comparativo de mobiliario antiguo'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'tunica':'Un ejemplo concreto es una '+met(548736,'prenda egipcia de lino plegada y cosida')+', distinta de la túnica de Kha que se ilustra en esta ficha'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.',
'yugo':'El '+met(544255,'modelo egipcio de un agricultor arando con dos bueyes')+' pertenece al Reino Medio'+parent('metropolitan-museum-of-art-s-f','Metropolitan Museum of Art, s. f.')+'.'}
def sect(h,title,fn):
    pat=r'(<h2>'+re.escape(title)+r'</h2>)(.*?)(?=<h2>|</div></article>)'
    m=re.search(pat,h,re.S);assert m,title
    return h[:m.start(2)]+fn(m.group(2))+h[m.end(2):]
def addp(h,title,paragraph):return sect(h,title,lambda x:x+'<p>'+paragraph+'</p>')
def swap(h,old,new):
    assert h.count(old)==1,old
    return h.replace(old,new,1)
def replace_par(h,title,needle,new):
    def f(x):
        s=soup(x); matches=[p for p in s.select('p') if needle in txt(p)]
        assert len(matches)==1,(needle,len(matches))
        old=str(matches[0]); assert old in x,needle
        return x.replace(old,'<p>'+new+'</p>',1)
    return sect(h,title,f)
def supp(h,remove=(),add=()):
    def f(x):
        s=soup(x);ul=s.ul;assert ul
        for k in remove:
            a=[a for a in ul.select('a[href]') if bibid(a)==k];assert len(a)==1,k;a[0].parent.decompose()
        for k,label in add:
            assert not any(bibid(a)==k for a in ul.select('a[href]'))
            ul.append(soup('<li>'+link(k,label)+'</li>').li)
        return str(s)
    return sect(h,'Bibliografía de apoyo',f)
def signatures(h):
    s=soup(h)
    return ([str(x) for x in s.select('figure')],[str(x) for x in s.select('.p6-backlinks')],[str(x) for x in s.select('header')],[str(x) for x in s.select('footer')], [str(x) for x in s.select('img')])
files={};support=defaultdict(set);report=[];reservas=[]
for p in sorted(O.glob('*/index.html')):
    n=p.parent.name; h=p.read_text(); original=h
    if n in lex:
        word,num=lex[n]
        # An explicit restricted gloss reference avoids attaching BDB to Greek, archaeology or later hypotheses.
        def lexnote(x):
            ss=soup(x); items=ss.select('p,li')
            candidates=[p for p in items if word.casefold() in txt(p).casefold()]
            # Match the first Hebrew definition; use Hebrew-script fallback, never Greek.
            if not candidates:
                candidates=[p for p in items if re.search(r'[\u0590-\u05ff]',txt(p))]
            assert candidates,(n,word)
            el=candidates[0]; old=str(el); assert old in x
            note=' Para la acepción básica de '+esc(word)+', véase '+link(bdb,'Brown et al. (1906)')+' ('+ext('https://biblehub.com/bdb/'+str(num)+'.htm','entrada lexicográfica')+').'
            end='</'+el.name+'>'
            return x.replace(old,old[:-len(end)]+note+end,1)
        h=sect(h,'Etimología',lexnote)
        reservas.append(n+': cita limitada a la acepción básica; restantes voces, derivados y comparaciones pendientes de cotejo exhaustivo.')
    if n in mus:h=addp(h,'Características y usos',mus[n])
    if n=='anillo':
        h=addp(h,'Etimología','El término puede referirse a un anillo de sello, a un anillo personal o a una pieza anular de sujeción, según el contexto'+parent('korpel-2011','Korpel, 2011')+'.')
        h=swap(h,'Noonan, 2019</a>;','Noonan, 2019</a>, citado indirectamente;')
        h=swap(h,'Wilson-Wright, 2023</a>).','Wilson-Wright, 2023</a>; '+cite('korpel-2011','Korpel, 2011')+').')
        h=supp(h,[sa],[(new[0][0],'Korpel (2011)')])
    if n=='sello-y-cordon':
        h=addp(h,'Características y usos','Las perforaciones longitudinales de los sellos cilíndricos permitían pasar un cordón o alambre para llevarlos suspendidos'+parent('korpel-2021','Korpel, 2021')+'.')
        h=swap(h,'Noonan, 2019</a>;','Noonan, 2019</a>, citado indirectamente;')
        h=swap(h,'Wilson-Wright, 2023</a>).','Wilson-Wright, 2023</a>; '+cite('korpel-2021','Korpel, 2021')+').')
        h=supp(h,[sa],[(new[1][0],'Korpel (2021)')])
    if n=='brazalete':h=supp(h,[sa])
    if n=='copa':
        h=swap(h,'Algunos investigadores han relacionado esta práctica con la copa de José, aunque su documentación en el Egipto faraónico es problemática y Génesis no describe el procedimiento empleado.','El relato no describe el procedimiento de adivinación ni permite establecer si se practicaba alguna modalidad de lecanomancia.')
    if n=='yugo':
        h=sect(h,'Características y usos',lambda x:x.replace('Imperio Medio','Reino Medio'))
    if n=='estela':
        h=addp(h,'Características y usos','En particular, '+cite('avner-2001','Avner (2001)')+' estudia piedras erguidas en instalaciones religiosas del Néguev y del Sinaí; ese estudio no acredita por sí solo todos los tipos funerarios y conmemorativos.')
    if n=='idolo':
        h=swap(h,'la presencia de la divinidad. Mediante','la presencia de la divinidad'+parent('hundley-2013','Hundley, 2013')+'. Mediante')
        h=swap(h,'desempeñar su función religiosa.','desempeñar su función religiosa'+parent('walker-2001','Walker y Dick, 2001')+'.')
    if n=='terafin':
        h=swap(h,'Karel van der Toorn ha relacionado','Karel van der Toorn '+cite('van-der-toorn-1990','(1990)')+' ha relacionado')
        h=swap(h,'Moshe Greenberg cuestionó','Moshe Greenberg '+cite('greenberg-1962','(1962)')+' cuestionó')
        h=swap(h,'forma singular independiente en el hebreo bíblico.</p>','forma singular independiente en el hebreo bíblico. Su etimología última es discutida; se ha propuesto una relación con el hitita tarpiš'+parent('hoffner-1968','Hoffner, 1968')+', sin que esta comparación haya establecido de manera concluyente el origen del término.</p>')
    if n=='velo':
        h=swap(h,'entre ellas las prostitutas.','entre ellas las prostitutas ('+cite('roth-1997','Roth, 1997, Leyes medioasirias A §40, pp. 167–169')+', referencia corroborada indirectamente).')
        h=replace_par(h,'Características y usos','John Huddlestun',cite('huddlestun-2001','Huddlestun (2001)')+' cuestiona que el velo fuera un distintivo de prostitución y propone que su función en el relato consistía en ocultar la identidad de Tamar.')
    if n=='tunica':
        h=swap(h,'E. A. Speiser,','E. A. Speiser '+cite('speiser-1964','(1964, pp. 287, 289–290)')+' (pasaje reproducido en una fuente académica),')
    if n=='escalera-de-jacob':h=supp(h,[wal])
    if n=='abrevadero':
        def f(x):
            s=soup(x); ps=[p for p in s.select('p') if 'préstamo arameo' in txt(p)];assert len(ps)==1
            q=ps[0]; a=[a for a in q.select('a[href]') if bibid(a)==key('ter-haar-romeny-de-hoop-2026-rahat')];assert len(a)==2
            # Reconstruct the two sentences, retaining both distinct references.
            replacement='El término רַהַט (rahaṭ), documentado en plural en los pasajes relativos al ganado, designa canales o abrevaderos (Gn 30:38, 41; Ex 2:16). Se ha propuesto que sea un préstamo arameo ('+link(bdb,'Brown et al., 1906')+'; '+cite('ter-haar-romeny-de-hoop-2026-rahat','Ter Haar Romeny y De Hoop, 2026a')+').'
            old=str(q);assert old in x;return x.replace(old,'<p>'+replacement+'</p>',1)
        h=sect(h,'Etimología',f)
    if n=='cisterna':
        h=replace_par(h,'Características y usos','Borot Hazaz','En el Néguev se documentan cisternas rupestres alimentadas por escorrentías, conducidas mediante canales, con necesidad de retirar sedimentos periódicamente. En Borot Hazaz, '+cite('junge-2021','Junge et al. (2021)')+' datan la construcción de la cisterna IV en época tardorromana o bizantina; para la cisterna I establecen una fecha límite de construcción entre los siglos VII y X d. C. Son ejemplos posteriores, no una datación de las cisternas patriarcales.')
    if n=='cilicio':
        h=replace_par(h,'Características y usos','La aspereza del tejido empleado','El tejido podía ser áspero; el término śaq designa también el saco o tejido de saco'+parent('brown-driver-briggs-1906','Brown et al., 1906')+'. La producción textil del antiguo Oriente Próximo utilizaba distintas fibras y técnicas'+parent('ben-yehuda-2019','Ben-Yehuda, 2019')+'; los pasajes bíblicos no siempre permiten determinar la composición exacta de la prenda de duelo.')
    assert signatures(h)==signatures(original),n
    s=soup(h); heading=next(x for x in s.select('h2') if txt(x)=='Bibliografía de apoyo');ul=heading.find_next_sibling('ul')
    ids=[bibid(a) for a in ul.select('a[href]')];assert all(k in entries for k in ids) and len(ids)==len(set(ids)),n
    for k in ids:support[k].add(n)
    inline=[bibid(a) for a in s.select('a[href]') if ul not in a.parents and bibid(a)]
    assert set(inline)<=set(ids),(n,set(inline)-set(ids))
    report.append({'ficha':n,'apoyos':len(ids),'citas':len(inline),'sin_cita_explicita':sorted(set(ids)-set(inline)),'modificada':h!=original})
    files[p]=h
assert len(files)==36 and len(entries)==299
# Rebuild only changed bibliography records and object returns; preserve non-object returns and existing IDs.
bib=B.read_text();pat=r'<article\b[^>]*class="bib-item"[^>]*>.*?</article>'; matches=list(re.finditer(pat,bib,re.S))
oldarticles={soup(m.group()).article['id']:m.group() for m in matches};assert len(oldarticles)==297
def render_apa(a):
    parts=re.split(r'(\*[^*]+\*|https?://[^\s]+)',a);out=''
    for x in parts:
        if x.startswith('*') and x.endswith('*'):out+='<em>'+esc(x[1:-1])+'</em>'
        elif x.startswith(('https://','http://')):out+=ext(x,x)
        else:out+=esc(x)
    return out
titles={p.parent.name:txt(soup(h).h1) for p,h in files.items()}
def rebuild(k,old):
    en=entries[k]; a=soup(old).article if old else soup('<article class="bib-item"><p class="bib-reference"></p></article>').article
    want={'../apendices/objetos/'+n+'/index.html' for n in support.get(k,[])}
    prev={x['href'] for x in a.select('details.bib-uses a[href]')}
    obj={x for x in prev if x.startswith('../apendices/objetos/')}
    if old and obj-want:assert k in (sa,wal),(k,obj-want)
    if old and k not in changed and obj==want:return old
    if not old:a['id']=k;a['data-categories']='|'.join(en['categories'])
    if k in changed:
        q=a.select_one('.bib-reference');r=render_apa(en['apa'])
        have={x['href'] for x in soup(r).select('a[href]')}
        for u in en['enlaces_fuente']:
            if u not in have:r+=' · '+ext(u,'Fuente')
        q.clear()
        for el in list(soup(r).contents):q.append(el)
        a['data-search']=en['apa'].replace('*','').lower()+' '+' '.join(en['enlaces_fuente'])
    d=a.select_one('details.bib-uses')
    if not d and want:
        a.append(soup('<details class="bib-uses"><summary></summary><ul></ul></details>').details);d=a.select_one('details.bib-uses')
    if d:
        for li in list(d.select('li')):
            an=li.select_one('a[href]')
            if an and an['href'] in obj-want:li.decompose()
        for u in sorted(want-prev):
            n=u.split('/')[-2]; d.ul.append(soup('<li><a href="'+esc(u)+'">'+esc(titles[n])+'</a></li>').li)
        count=len(d.select('a[href]'))
        if count:d.summary.string='Fichas relacionadas · '+str(count)
        else:d.decompose()
    actual={x['href'] for x in a.select('details.bib-uses a[href]')}
    assert actual==prev-obj|want,(k,actual,prev-obj|want)
    if old:assert {x['id'] for x in soup(old).select('[id]')}<={x['id'] for x in a.select('[id]')}|{k},k
    return str(a)
def sortkey(k):return ''.join(c for c in unicodedata.normalize('NFKD',entries[k]['apa'].replace('*','').casefold()) if not unicodedata.combining(c))
keys=list(oldarticles)
for k,*_ in new:
    pos=next((i for i,x in enumerate(keys) if sortkey(x)>sortkey(k)),len(keys));keys.insert(pos,k)
assert all(not bib[x.end():y.start()].strip() for x,y in zip(matches,matches[1:]))
out=bib[:matches[0].start()]+''.join(rebuild(k,oldarticles.get(k)) for k in keys)+bib[matches[-1].end():]
out=out.replace('<strong>297</strong> referencias','<strong>299</strong> referencias',1).replace('>297 referencias</p>','>299 referencias</p>',1)
arts={a['id']:a for a in soup(out).select('article.bib-item[id]')};assert set(arts)==set(entries)
for k in entries:
    have={a['href'] for a in arts[k].select('details.bib-uses a[href]') if a['href'].startswith('../apendices/objetos/')}
    assert have=={'../apendices/objetos/'+n+'/index.html' for n in support.get(k,[])},k
for k in changed:assert set(entries[k]['enlaces_fuente'])<={a['href'] for a in arts[k].select('.bib-reference a[href]')},k
cat['entries']=[entries[e['id']] for e in cat['entries']]+[entries[k] for k,*_ in new];cat['total']=299;cat['estado']='indice_consolidado_RO05c'
for p,h in files.items():p.write_text(h)
B.write_text(out);C.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n')
res={'fichas':36,'catalogo':299,'citas':sum(x['citas'] for x in report),'apoyos':sum(x['apoyos'] for x in report),'fuentes':len(support),'sin_cita_explicita':sum(len(x['sin_cita_explicita']) for x in report),'citas_fuera_apoyo':0,'retornos_ausentes':0,'detalle':report,'reservas':reservas+['Noonan/Cohen/Roth/Speiser: pasajes no consultados directamente; referencias secundarias o reproducción.','BDB/BDAG: no cotejo exhaustivo de todas las voces y afirmaciones.','Carro: fecha de introducción en Egipto no acreditada por los ejemplos Met.','Majano: Avner 2001 complementario; Avner 2023 evidencia específica.','Van der Toorn 1995: paginación pendiente de original.','No se certifica lectura íntegra de todas las obras.']}
(E/'ro05c-integracion.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(json.dumps(res,ensure_ascii=False),flush=True)
