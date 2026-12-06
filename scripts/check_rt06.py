"""Independent RT-06 static validation of approved modal content and data."""
import json,re,subprocess
from pathlib import Path
from apply_rt06 import model,plain
R=Path(__file__).resolve().parents[1];D=R/'docs';E=R/'editorial/rt-tribus'
BASE='3234d35ae52913cacf38cd9870681bd3584c025c'
def read(p):return p.read_text(encoding='utf-8')
def load(p):return json.loads(read(p))
def old(p):return json.loads(subprocess.check_output(['git','show',BASE+':'+p.relative_to(R).as_posix()]))
def byid(a):return {x['id']:x for x in a}
def main():
    m=model();assert m==load(E/'rt06-modelo-integrado.json')['model']
    mp=D/'assets/entries.json';sp=R/'data/entries.json';rp=R/'data/registro_maestro.json'
    data=load(mp);source=byid(load(sp));registry=byid(load(rp)['entidades'])
    olddata=old(mp);oldsource=byid(old(sp));oldregistry=byid(old(rp)['entidades'])
    assert len(data)==597 and len(source)==len(registry)==598
    for cur,prev in [(data,olddata),(source,oldsource),(registry,oldregistry)]:
        assert set(cur)==set(prev)
        assert all(cur[k]==v for k,v in prev.items() if not k.startswith('tribus/'))
    assert {k for k in data if k.startswith('tribus/')}==set(m)-{'tribus/amorreo'}
    assert len([x for x in m.values() if not x['redirect']])==44
    assert sum(len(x['reference_links']) for x in m.values())==232
    assert sum(len(x['related']) for x in m.values() if not x['redirect'])==84
    for id,x in m.items():
        s=source[id];r=registry[id]
        assert s.get('mentions')==oldsource[id].get('mentions')
        assert r['menciones_registradas']==oldregistry[id]['menciones_registradas']
        assert s['modal_body']==x['body'] and s['body'].startswith(x['body'])
        assert s['references']==r['referencias_biblicas']==x['references']
        assert s['reference_links']==r['enlaces_referencias']==x['reference_links']
        assert s['canonical']==r['ficha_principal']==x['canonical']
        assert r['es_remision']==x['redirect']
        if not x['redirect']:
            assert r['relaciones_fichas']==x['related']
            assert r['atlas_pueblos']['id']==id and r['atlas_pueblos']['delimitacion']==x['atlas_kind']
            assert r['atlas_pueblos']['representacion_geografica']==x['geographic']
            assert r['remisiones_entrantes']==sorted(k for k,v in m.items() if v['redirect'] and v['canonical']==id)
        for link in x['reference_links']:
            path,anchor=link.split('#')
            assert 'id="'+anchor+'"' in read(D/path),(id,link)
        if id in data:
            y=data[id];assert y['body']==x['body'] and y['mentions']==olddata[id]['mentions']
            assert y['tribe_modal']=={k:x[k] for k in ('name','transliteration','canonical','atlas_label','redirect')}
            assert y['title']==x['name']+(' ('+x['transliteration']+')' if x['transliteration'] else '')
    assert read(R/'assets/app.js')==read(D/'assets/app.js')
    assert 'url=../amorreos/index.html' in read(D/'apendices/tribus/amorreo/index.html')
    paths=list((D/'genesis').glob('*/index.html'))
    real={}
    for p in paths:
        for id in re.findall(r'data-entry="(tribus/[^"]+)"',read(p)):
            assert id in data or id=='tribus/amorreo',(p,id)
            real.setdefault(id,str(p.relative_to(D)))
    report={'modales_totales':len(data),'principales':44,'remisiones_visibles':2,'rutas_fuente_registro':47,'referencias':232,'relaciones':84,'categorias_ajenas_intactas':True,'menciones_preservadas':True,'entradas_con_disparador_real':real,'modales_sin_disparador_real':sorted(set(data)&set(m)-set(real))}
    out=R/'build/rt06-control';out.mkdir(parents=True,exist_ok=True)
    (out/'estatico.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print('RT06 STATIC',json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
