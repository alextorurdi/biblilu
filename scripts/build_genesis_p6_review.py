"""P6: borrador integrado de revisión, sin tocar la publicación.
Recibe el directorio de artefactos P5 extraídos por ID y valida cada SHA-256.
"""
import argparse, collections, hashlib, html, json, re, shutil, subprocess, sys
from pathlib import Path
import prepare_genesis_p2 as p2
ROOT=Path(__file__).resolve().parents[1]
P5=ROOT/'editorial/p5-genesis-25-50';P6=ROOT/'editorial/p6-genesis-25-50'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def esc(x):return html.escape(str(x or ''),quote=True)
def href(eid):return '../../apendices/'+eid+'/index.html'
def add_panel(page,body):
    s=page.read_text(encoding='utf-8')
    assert '</h1>' in s
    page.write_text(s.replace('</h1>','</h1>'+body,1),encoding='utf-8')
def integrate_p5(out,inputs):
    sel=read(P5/'seleccion-visual-propuesta.json');assert sel['estado']=='aprobada_editorialmente_no_publicada'
    groups=collections.defaultdict(list)
    for i,r in enumerate(sel['registros'],1):
        src=inputs/r['archivo_permanente'] if r.get('archivo_permanente') else inputs/str(r['artefacto_origen'])/r['archivo_revision']
        assert hashlib.sha256(src.read_bytes()).hexdigest()==r['sha256_revision'],r['fuente']
        dest=out/'assets/p5-aprobadas'/r['id']/(str(i).zfill(2)+'.png')
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
        groups[r['id']].append((r,dest))
    for eid,rs in groups.items():
        body='<div class="p5-imagenes" style="display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">'
        for r,d in rs:
            body+='<figure style="margin:0"><img loading="lazy" style="max-width:100%;height:auto" src="../../../'+d.relative_to(out).as_posix()+'" alt="'+esc(r['titulo'])+'"><figcaption>'+esc(r.get('nota_editorial') or r['titulo'])+'<br>'+esc(r['autor'])+' · <a href="'+esc(r['fuente'])+'">Fuente</a> · <a href="'+esc(r['licencia_url'] or r['fuente'])+'">'+esc(r['licencia'])+'</a>. Miniatura de revisión.</figcaption></figure>'
        add_panel(out/'apendices'/eid/'index.html',body+'</div>')
    assert len(groups)==52 and sum(map(len,groups.values()))==54
    # El mapa común permanece al lado de la vista, respetando enlaces bidireccionales.
    for r in read(P5/'lugares.json')['registros']+read(P5/'tribus.json')['registros']:
        add_panel(out/'apendices'/r['id']/'index.html','<p><a href="../../../../p5-cartografia/index.html">Consultar cartografía de revisión P5 ↗</a></p>')
    print('P5_INTEGRADA 54 imágenes en 52 fichas, 48 enlaces cartográficos; SHA256 verificado',flush=True)
def link_rendered(item,original,mentions,out,stats):
    tokens=re.split(r'(<[^>]+>)',original)
    parts=item.get('parts',[{'kind':'plain','text':item['text']}])
    ranges=[];pos=0
    for p in parts:
        if p['kind']=='divine':ranges.append((pos,pos+len(p['text'])))
        pos+=len(p['text'])
    cursor=0; reconstructed=[];skip=False;done=set();render=[]
    for token in tokens:
        if token.startswith('<'):
            m=re.search(r'data-source-char="([^"]+)"',token)
            if m:
                c=html.unescape(m[1]);cursor+=len(c);reconstructed.append(c);skip=True
            elif skip and token=='</span>':skip=False
            render.append(token);continue
        if skip:
            render.append(token);continue
        plain=html.unescape(token);begin=cursor;end=cursor+len(plain);cursor=end;reconstructed.append(plain)
        candidates=[]
        for i,m in enumerate(mentions):
            a,b=m.get('start'),m.get('end');eid=m.get('id')
            if not eid or not isinstance(a,int) or not isinstance(b,int) or not begin<=a<b<=end:continue
            if any(a<y and b>x for x,y in ranges):continue
            if item['text'][a:b]!=m['literal'] or plain[a-begin:b-begin]!=m['literal']:continue
            if not (out/'apendices'/eid/'index.html').is_file():continue
            candidates.append((a-begin,b-begin,i,eid))
        last=0;buf=[]
        for a,b,i,eid in sorted(candidates,key=lambda x:(x[0],-x[1])):
            if a<last:continue
            buf.append(esc(plain[last:a]));buf.append('<a class="term p6-entity '+eid.split('/')[0]+'" data-entry="'+esc(eid)+'" href="'+href(eid)+'">'+esc(plain[a:b])+'</a>');last=b;done.add(i)
        if buf:render.append(''.join(buf)+esc(plain[last:]))
        else:render.append(token)
    # No sustituir por coincidencia global; reconstrucción exacta antes del enlace.
    if ''.join(reconstructed)!=item['text']:
        stats['incidencias'].append({'ref':f"{item['chapter']}:{item['verse']}",'motivo':'reconstruccion_HTML_no_exacta','menciones':len(mentions)})
        return original
    stats['enlaces']+=len(done)
    for i in done:
        eid=mentions[i]['id']
        stats['por_ficha'].setdefault(eid,[]).append(f"{item['chapter']}:{item['verse']}")
    for i,m in enumerate(mentions):
        if i in done:continue
        if not m.get('id'):continue
        a,b=m.get('start'),m.get('end')
        reason='limite_marcado_o_literal'
        if isinstance(a,int) and isinstance(b,int):
            if any(a<y and b>x for x,y in ranges):reason='voz_divina_sin_excepcion_aprobada'
            elif any(a<mentions[j]['end'] and b>mentions[j]['start'] for j in done):reason='solapamiento_con_enlace_prioritario'
        if not (out/'apendices'/m['id']/'index.html').is_file():reason='destino_ausente'
        stats['incidencias'].append({'ref':m['ref'],'id':m['id'],'literal':m['literal'],'motivo':reason})
    return ''.join(render)
def note_html(n,verse_routes=None):
    value=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',esc(n['texto']))
    value=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',value)
    citations={'bib-biblical-studies-press-2005-net':'Biblical Studies Press, 2005','bib-ryle-1921-genesis':'Ryle, 1921','bib-reyburn-fry-1997-genesis':'Reyburn & Fry, 1997','bib-skinner-1910-genesis':'Skinner, 1910','bib-selman-1980-comparative-customs':'Selman, 1980','bib-lange-1868-genesis':'Lange, 1868','bib-himbaza-2026-isaac-blesses':'Himbaza, 2026','bib-sarna-1989-genesis':'Sarna, 1989'}
    citations.update({x['id']:x['citation_label'] for x in read(P6/'bibliografia-notas.json')['entries']})
    citations['bib-arnold-2009-genesis']='Arnold, 2009'
    for bid in n.get('bibliografia',[]):
        label=esc(citations[bid])
        assert label in value,(n['ref'],bid)
        value=value.replace(label,'<a href="../../bibliografia/index.html#'+bid+'">'+label+'</a>')
    for link in n.get('referencias_cruzadas',[]):
        label=esc(link['literal'])
        assert label in value,(n['ref'],link)
        value=value.replace(label,'<a href="'+esc(link['href'])+'">'+label+'</a>',1)
    for eid in n.get('enlaces',[]):
        names={'instrumentos/tof':'tōf','instrumentos/kinnor':'kinnôr'}
        if eid in names:
            label='<em>'+esc(names[eid])+'</em>'
            assert label in value,(n['ref'],eid)
            value=value.replace(label,'<a href="'+href(eid)+'" class="term" data-entry="'+eid+'">'+label+'</a>',1)
        elif eid in ('materiales/plata','medidas/siclo'):
            label=esc({'materiales/plata':'plata','medidas/siclo':'siclo'}[eid])
            assert label in value,(n['ref'],eid)
            value=value.replace(label,'<a href="'+href(eid)+'" class="term" data-entry="'+eid+'">'+label+'</a>',1)
        elif eid in ('objetos/cisterna','objetos/pozo','objetos/cilicio'):
            label={'objetos/cisterna':'<strong>Cisterna</strong>','objetos/pozo':'<strong>Pozo</strong>','objetos/cilicio':'cilicio'}[eid]
            assert label in value,(n['ref'],eid)
            value=value.replace(label,'<a href="'+href(eid)+'" class="term" data-entry="'+eid+'">'+label+'</a>',1)
        elif eid=='medidas/kibra':
            label=esc('kibrāh')
            assert label in value,(n['ref'],eid)
            value=value.replace(label,'<a href="'+href(eid)+'" class="term" data-entry="'+eid+'">'+label+'</a>',1)
    # Enlaces de las citas explícitas a Génesis, sin tocar su literal ni anidar anchors.
    if verse_routes:
        tokens=re.split(r'(<[^>]+>)',value)
        inside=False
        for i,t in enumerate(tokens):
            if t.startswith('<'):
                if re.match(r'<a\b',t):inside=True
                elif t=='</a>':inside=False
                continue
            if inside:continue
            def cross(m):
                c=int(m[1]);v=int(m[2] or 1)
                route=verse_routes.get((c,v))
                if not route:return m[0]
                return '<a data-p6-crossref="gn-'+str(c)+'-'+str(v)+'" href="../'+esc(route)+'/index.html#gn-'+str(c)+'-'+str(v)+'">'+m[0]+'</a>'
            tokens[i]=re.sub(r'\bGn\s+(\d{1,2})(?::(\d{1,2})(?:[–-]\d{1,2}(?::\d{1,2})?)?)?(?![\d:])',cross,t)
        value=''.join(tokens)
    return value

def integrate_p6_bibliography(out):
    path=out/'bibliografia/index.html';s=path.read_text(encoding='utf-8')
    marker='<div class="bib-list" id="bibliography-list">'
    assert marker in s
    new=read(P6/'bibliografia-notas.json')['entries']
    articles=[]
    for b in new:
        if 'id="'+b['id']+'"' in s:continue
        apa=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',esc(b['apa']))
        articles.append('<article class="bib-item" id="'+b['id']+'" data-search="'+esc(b['apa'].lower())+'" data-categories="'+esc('|'.join(b['categories']))+'"><p class="bib-reference">'+apa+' <a class="bib-external" href="'+esc(b['verificacion_url'])+'">Fuente bibliográfica</a></p></article>')
    s=s.replace(marker,marker+''.join(articles),1)
    if articles:
        count=len(re.findall(r'<article class="bib-item"',s))
        s=re.sub(r'<strong>\d+</strong> referencias','<strong>'+str(count)+'</strong> referencias',s)
        s=re.sub(r'>\d+ referencias</p>','>'+str(count)+' referencias</p>',s)
    path.write_text(s,encoding='utf-8')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--inputs',required=True,type=Path);a=ap.parse_args()
    root=a.output.resolve();assert not root.exists() and ROOT not in root.parents
    root.mkdir();out=root/'biblilu-p5-review'
    subprocess.run([sys.executable,str(ROOT/'scripts/build_genesis_p5.py'),'--output',str(out)],check=True)
    subprocess.run([sys.executable,str(ROOT/'scripts/build_genesis_p5_cartografia.py'),'--output',str(root/'p5-cartografia')],check=True)
    integrate_p5(out,a.inputs)
    integrate_p6_bibliography(out)
    raw,scenes,expected,_=p2.structure()
    verses=p2.check_format(expected,p2.check_source(expected))
    mentions=collections.defaultdict(list)
    for m in read(ROOT/'editorial/p4-genesis-25-50/menciones-resueltas.json')['menciones']:
        if m.get('id'):mentions[m['chapter'],m['verse']].append(m)
    plans=[read(P6/n) for n in ('lote-01.json','lote-02.json','lote-03.json','lote-04.json','lote-05.json','lote-06.json') if (P6/n).exists()]
    first={x['numero']:x for plan in plans for x in plan['escenas']}
    explicit=collections.defaultdict(list)
    for scene in first.values():
        for r in scene.get('enlaces_explicitos',[]):explicit[tuple(map(int,r['ref'].split(':')))].append(r)
    stats={'escenas':19,'versiculos':874,'lote_01':3,'versiculos_lote_01':109,'enlaces':0,'incidencias':[],'por_versiculo':{},'por_ficha':{},'menciones_resueltas':sum(map(len,mentions.values()))}
    approved=collections.defaultdict(list)
    for scene in first.values():
        for n in scene['notas']:
            if n.get('estado')!='literal_editor_aprobado':continue
            for r in [n['ref']]+n.get('refs_adicionales',[]):
                approved[tuple(map(int,r.split(':')))].append(n)
    # Rutas reales: las antiguas se leen del HTML copiado, las nuevas del catálogo.
    verse_routes={}
    for page in (out/'genesis').glob('*/index.html'):
        for c,v in re.findall(r'id="gn-(\d+)-(\d+)"',page.read_text(encoding='utf-8')):
            if int(c)<=24:verse_routes[(int(c),int(v))]=page.parent.name
    scene_titles={s['ruta_p2']:s['titulo'] for s in scenes}
    for scene in scenes:
        begin=(scene['inicio']['capitulo'],scene['inicio']['versiculo'])
        end=(scene['fin']['capitulo'],scene['fin']['versiculo'])
        for point in expected:
            if begin<=point<=end:verse_routes[point]=scene['ruta_p2']
    assert all(point in verse_routes for point in expected)
    original=p2.rendered_text
    def render(item):
        body=original(item)
        ref=(item['chapter'],item['verse'])
        ms=list(mentions[ref])
        for r in explicit[ref]:
            matches=list(re.finditer(r'(?<!\w)'+re.escape(r['literal'])+r'(?!\w)',item['text'],flags=re.I))
            assert len(matches)==1,(ref,r,matches)
            m=matches[0]
            # Prevalece la decisión posterior explícita sobre el mismo intervalo.
            ms=[x for x in ms if (x.get('start'),x.get('end'))!=(m.start(),m.end())]
            ms.append({'ref':r['ref'],'id':r['id'],'literal':m[0],'start':m.start(),'end':m.end()})
        previous=stats['enlaces']
        if ms:body=link_rendered(item,body,ms,out,stats)
        stats['por_versiculo'][f"{ref[0]}:{ref[1]}"]=stats['enlaces']-previous
        for r in explicit[ref]:
            assert 'data-entry="'+esc(r['id'])+'"' in body,(ref,r)
        for n in approved[ref]:
            num=str(n['numero'])
            r=':'.join(map(str,ref))
            marker='fnref-'+num+('' if r==n['ref'] else '-'+r.replace(':','-'))
            body+='<sup class="fn-marker"><a class="fn-link" id="'+marker+'" data-note="'+num+'" href="#fn-'+num+'" aria-label="Nota '+num+'">'+num+'</a></sup>'
        return body
    p2.rendered_text=render
    for s in scenes:
        begin=(s['inicio']['capitulo'],s['inicio']['versiculo']);end=(s['fin']['capitulo'],s['fin']['versiculo'])
        segment=[v for v in verses if begin<=(v['chapter'],v['verse'])<=end]
        page=p2.make_scene_html(s,segment,scenes)
        if s['numero'] in first:
            review=first[s['numero']]
            notes='<section class="section"><h2>Notas explicativas · propuestas P6</h2>'
            approved_notes=[n for n in review['notas'] if n.get('estado')=='literal_editor_aprobado']
            if approved_notes:
                assert len(approved_notes)==len(review['notas'])
                notes='<section class="section footnotes"><h2>Notas explicativas</h2><ol>'
                for n in approved_notes:
                    num=str(n['numero'])
                    notes+='<li id="fn-'+num+'"><b>'+num+'</b><div><span class="p6-note-ref">Gn '+esc(n.get('ref_visible',n['ref']))+'. </span><span class="p6-note-text">' +note_html(n,verse_routes)+'</span> <a href="#fnref-'+num+'" aria-label="Volver al versículo">↩</a>'+''.join(' <a href="#fnref-'+num+'-'+r.replace(':','-')+'" aria-label="Volver a Gn '+esc(r)+'">↩ Gn '+esc(r)+'</a>' for r in n.get('refs_adicionales',[]))+'</div></li>'
                notes+='</ol></section>'
            for n in ([] if approved_notes else review['notas']):
                notes+='<p><strong><a href="#gn-'+n['ref'].replace(':','-')+'">Gn '+esc(n['ref'])+'</a></strong> '+esc(n['texto'])
                for eid in n['enlaces']:
                    assert (out/'apendices'/eid/'index.html').is_file(),eid
                    notes+=' · <a href="'+href(eid)+'">'+esc(eid.split('/')[-1].replace('-',' '))+'</a>'
                notes+='</p>'
            if not approved_notes:notes=notes+'</section>' if review['notas'] else ''
            resources='<section class="section"><h2>Recursos previstos · pendientes de montaje P6</h2>'
            for r in review['recursos']:
                if r['tipo']=='genealogia':
                    resources+='<p><a href="../../assets/genealogias/visor.html#lamina='+r['lamina']+'">Árbol '+r['lamina']+'</a> · después de Gn '+r['ambos']+'</p>'
                elif r['tipo']=='mapa':
                    resources+='<p><a href="../../../p5-cartografia/index.html">'+esc(r['tema'])+'</a> · '+esc(r.get('ambos') or r.get('escritorio'))+'</p>'
                elif r['tipo']=='ilustracion_narrativa':resources+='<p>Ilustración pendiente: '+esc(r['tema'])+' · '+esc(r['escritorio'])+'</p>'
                elif r['tipo'] in ('cronologia','ilustracion_objeto'):
                    resources+='<p>'+esc(r['tema'])+' · '+esc(r['ambos'])+'</p>'
                else:resources+='<p>'+esc(r['tema'])+' · '+esc(r.get('ambos'))+'</p>'
            resources+='</section>'
            page=page.replace('</article>',notes+'</article>',1).replace('</main>',resources+'</main>',1).replace('BORRADOR P2','BORRADOR P6 LOTE '+str(next(i for i,plan in enumerate(plans,1) if any(x['numero']==s['numero'] for x in plan['escenas']))).zfill(2))
        dest=out/'genesis'/s['ruta_p2']/'index.html';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(page,encoding='utf-8')
    # Referencias de retorno desde las fichas: únicamente versículos con enlace
    # efectivo y las llamadas a fichas en notas aprobadas.
    for review in first.values():
        for n in review['notas']:
            if n.get('estado')=='literal_editor_aprobado':
                for eid in n.get('enlaces',[]):
                    stats['por_ficha'].setdefault(eid,[]).append(n['ref'])
    returns=0
    for eid,rs in sorted(stats['por_ficha'].items()):
        path=out/'apendices'/eid/'index.html'
        assert path.is_file(),eid
        text=path.read_text(encoding='utf-8')
        groups=collections.defaultdict(list)
        for c,v in sorted({tuple(map(int,r.split(':'))) for r in rs}):
            groups[verse_routes[c,v]].append((c,v))
        count=sum(map(len,groups.values()))
        returns+=count
        content='<details class="p6-backlinks"><summary>Referencias enlazadas en Génesis 25–50 ('+str(count)+')</summary>'
        for route,points in groups.items():
            content+='<p><strong>'+esc(scene_titles[route])+'</strong> · '+', '.join('<a data-p6-backref="gn-'+str(c)+'-'+str(v)+'" href="../../../genesis/'+esc(route)+'/index.html#gn-'+str(c)+'-'+str(v)+'">Gn '+str(c)+':'+str(v)+'</a>' for c,v in points)+'</p>'
        content+='</details>'
        assert '</main>' in text,eid
        path.write_text(text.replace('</main>',content+'</main>',1),encoding='utf-8')
    stats['fichas_con_retornos']=len(stats['por_ficha'])
    stats['retornos']=returns
    (out/'genesis/index.html').write_text(p2.index_html(scenes,expected),encoding='utf-8')
    (out/'assets/p2-prose.css').write_text(p2.PROSE_CSS,encoding='utf-8')
    (root/'control-p6-lote01.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
    assert len(stats['por_versiculo'])==874
    assert stats['enlaces']==sum(stats['por_versiculo'].values())
    print('P6_RESULTADO',json.dumps({k:v for k,v in stats.items() if k not in ('por_versiculo','por_ficha')},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
