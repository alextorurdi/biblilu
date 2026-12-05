#!/usr/bin/env python3
"""PA-09e: restore the floating scene navigation, preserving canonical order."""
import json,re,hashlib,html
from renumber_genesis_pa09a import ROOT,HIST,OVERLAY as PREVIOUS,SCENES,NEW,audit
from unify_genesis_notes_pa09b import OVERLAY as VISUAL
from remove_genesis_note_prefixes_pa09c import OVERLAY as PREFIXES
from fix_genesis_note_margins_pa09d import OVERLAY as MARGINS
OVERLAY=ROOT/'editorial/pa-09e-genesis/manifest.json'
CSS='assets/style.css'
STYLE=r'''
/* PA-09e: retain the common floating navigation at narrow viewport widths. */
@media(max-width:700px){
 .scene-float-nav a{min-width:0;white-space:normal;text-align:center}
 .scene-float-nav a>span:not([aria-hidden=true]){min-width:0;overflow-wrap:anywhere}
 .scene-float-nav a>span[aria-hidden=true]{flex:none}
}
@media(max-width:360px){.scene-float-nav a{gap:4px;padding:7px 5px;font-size:11px}.scene-float-nav a>span[aria-hidden=true]{font-size:16px}}
'''
NAV=re.compile(r'<nav\b[^>]*class="[^"]*\bscene-float-nav\b[^"]*"[^>]*>[\s\S]*?</nav>')
CHAPTER=re.compile(r'<nav\b[^>]*class="[^"]*\bchapter-nav\b[^"]*"[^>]*>[\s\S]*?</nav>')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def route(rel):return '../'+rel.split('/')[1]+'/index.html'
def title(s):
    m=re.search(r'<h1[^>]*>([\s\S]*?)</h1>',s)
    assert m
    return html.unescape(re.sub(r'<[^>]+>','',m[1])).strip()
def links(nav):return re.findall(r'<a\b[^>]*href="([^"]+)"',nav)
def expected(i):
    return ([route(SCENES[i-1])] if i else [])+['../index.html']+([route(SCENES[i+1])] if i+1<len(SCENES) else [])
def build_nav(i,titles):
    def esc(s):return html.escape(s,quote=True)
    a=[]
    if i:
        t=esc(titles[i-1]);a.append(f'<a aria-label="Escena anterior: {t}" href="{route(SCENES[i-1])}"><span aria-hidden="true">←</span><span>{t}</span></a>')
    a.append('<a aria-label="Ver todas las escenas" href="../index.html" title="Índice de escenas"><span aria-hidden="true">☰</span><span>Escenas</span></a>')
    if i+1<len(SCENES):
        t=esc(titles[i+1]);a.append(f'<a aria-label="Escena siguiente: {t}" href="{route(SCENES[i+1])}"><span>{t}</span><span aria-hidden="true">→</span></a>')
    return '<nav aria-label="Navegación flotante entre escenas" class="scene-float-nav">'+''.join(a)+'</nav>'
def check(site):
    report=[]
    for i,rel in enumerate(SCENES):
        s=(site/rel).read_bytes().decode('utf-8')
        matches=NAV.findall(s)
        assert len(matches)==1,(rel,len(matches))
        assert links(matches[0])==expected(i),(rel,links(matches[0]),expected(i))
        report.append({'ruta':rel,'titulo':title(s),'enlaces':expected(i)})
    return report
def apply(site):
    audit(site,NEW)
    changed={};restored=[]
    titles=[title((site/p).read_bytes().decode('utf-8')) for p in SCENES]
    for i,rel in enumerate(SCENES):
        p=site/rel;before=p.read_bytes().decode('utf-8')
        assert len(CHAPTER.findall(before))==1,rel
        navs=NAV.findall(before)
        if i<15:
            assert len(navs)==1,rel
            after=before
        else:
            assert not navs,rel
            after=CHAPTER.sub(lambda m:m[0]+build_nav(i,titles),before,count=1)
            assert NAV.sub('',after)==before,rel
            restored.append(rel)
        after,n=re.subn(r'(href="../../assets/style\.css)\?v=pa09d-20261205(")',r'\1?v=pa09e-20261205\2',after)
        assert n==1,rel
        p.write_bytes(after.encode('utf-8'));changed[rel]=sha(p)
    p=site/CSS
    before=p.read_bytes().decode('utf-8');assert 'PA-09e:' not in before
    p.write_bytes((before+STYLE).encode('utf-8'));changed[CSS]=sha(p)
    assert len(restored)==19,restored
    audit(site,NEW)
    return changed,check(site),restored
def prepare():
    base=json.loads(HIST.read_text(encoding='utf-8'))
    expected_hashes=dict(base['sha256_sitio'])
    for p in (PREVIOUS,VISUAL,PREFIXES,MARGINS):
        expected_hashes.update(json.loads(p.read_text(encoding='utf-8'))['sha256_sitio_modificado'])
    site=ROOT/'docs'
    assert all(sha(site/p)==d for p,d in expected_hashes.items()),'Base PA-09d no coincide'
    changes,report,restored=apply(site)
    assert len(changes)==35
    assert all(sha(site/p)==changes.get(p,d) for p,d in expected_hashes.items())
    m={'decision':'PA-09e','fecha':'2026-12-05','estado':'candidato_validado_estatico','autorizacion':'Restaurar la barra de navegación flotante desde la escena 16 según el modelo existente.','base_commit':'d5a008531fe2cb46b182c7f65caf9487f50708fb','base_pa09d_sha256':sha(MARGINS),'escenas':report,'restauradas':restored,'sha256_sitio_modificado':changes,'control':'34 barras, 19 restauradas, secuencia canónica e índice; contenido y notas preservados.'}
    OVERLAY.parent.mkdir(parents=True,exist_ok=True)
    OVERLAY.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PA-09e ESTATICO',json.dumps({'escenas':len(report),'restauradas':len(restored),'archivos_modificados':len(changes)},ensure_ascii=False))
if __name__=='__main__':prepare()
