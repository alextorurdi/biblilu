#!/usr/bin/env python3
"""Auditoría de navegador de las maquetas T2. Solo lectura; no despliega."""
from pathlib import Path
import json
from urllib.parse import unquote, urlsplit
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
DRAFT=ROOT/"editorial/t2-genesis-1-24/borradores"
OUT=ROOT/"build/t2-browser"
OUT.mkdir(parents=True, exist_ok=True)
source=json.loads((ROOT/"data/genesis_1_24_bes.json").read_text(encoding="utf-8"))
fmt=json.loads((ROOT/"data/genesis_1_24_bes_formato.json").read_text(encoding="utf-8"))
expected={f"gn-{v['chapter']}-{v['verse']}":v["text"] for v in source}
assert len(expected)==len(source)==len(fmt)==659
assert all("".join(p["text"] for p in v["parts"])==expected[f"gn-{v['chapter']}-{v['verse']}"] for v in fmt)
assert all(not v["revisado"] for v in fmt)
report={"fase":"T2","alcance":"maquetas autónomas; no diseño final, recursos reservados", "viewports":{}, "errors":[]}
def ck(ok,msg):
    if not ok: report["errors"].append(msg)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for label,width,height in [("escritorio",1280,900),("movil",390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height},device_scale_factor=1)
        seen=set(); totals=dict(versiculos=0,exactos=0,anclas_historicas=0,notas=0,destinos_notas=0,parrafos=0,cortes=0,rayas=0,incisos=0,href_sin_destino=0); per=[]
        for i in range(1,16):
            path=DRAFT/f"{i:02}"/"index.html"
            page.goto(path.as_uri(),wait_until="load")
            result=page.evaluate("""() => {
              const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
              const verses=[...document.querySelectorAll('.verse-inline')].map(v=>{
                const b=v.querySelector('.bes-text').cloneNode(true);
                b.querySelectorAll('[data-source-char]').forEach(x=>x.replaceWith(document.createTextNode(x.dataset.sourceChar)));
                return [v.id,b.textContent];
              });
              const dashes=[...document.querySelectorAll('.p2-spoken-dash')];
              const badDash=dashes.filter(x=>{
                if(x.previousElementSibling?.classList.contains('p2-dialogue-break'))return false;
                const v=x.closest('.verse-inline');
                if(!v)return true;
                const t=v.querySelector('.bes-text');
                if(t?.textContent?.trim().startsWith('—'))return false;
                if(v.previousElementSibling?.classList.contains('p2-inline-narrator-mark')||v.querySelector('.p2-inline-narrator-mark'))return false;
                return true;
              }).map(x=>x.closest('.verse-inline')?.id);
              const noTarget=[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash);
              return {ids,verses, badDash, noTarget, width:document.documentElement.scrollWidth,
                noteRefs:ids.filter(x=>/^fnref-\d+$/.test(x)).length,
                notes:ids.filter(x=>/^fn-\d+$/.test(x)).length,
                legacy:ids.filter(x=>/^v\d+(?:-\d+)?$/.test(x)).length,
                paragraphs:document.querySelectorAll('.prose-paragraph').length,
                cuts:document.querySelectorAll('.resource-slot').length,
                dashes:dashes.length, incisos:document.querySelectorAll('.p2-inline-narrator-mark').length,
                otherHrefs:[...document.querySelectorAll('a[href]:not([href^="#"])')].map(a=>a.getAttribute('href'))};
            }""")
            ck(len(result["ids"])==len(set(result["ids"])),f"{label} escena {i}: ID duplicado")
            ck(result["width"]<=width+1,f"{label} escena {i}: overflow horizontal {result['width']}")
            ck(not result["badDash"],f"{label} escena {i}: rayas sin salto o inciso {result['badDash']}")
            ck(not result["noTarget"],f"{label} escena {i}: destino local ausente")
            for href in result["otherHrefs"]:
                u=urlsplit(href)
                if not u.scheme and u.path:
                    ck((path.parent/unquote(u.path)).resolve().is_file(),f"{label} escena {i}: ruta no existe {href}")
            exact=0
            for key,txt in result["verses"]:
                ck(key not in seen,f"{label}: duplicado {key}");seen.add(key)
                ck(expected.get(key)==txt,f"{label}: texto distinto {key}")
                exact+=int(expected.get(key)==txt)
            for k,v in [("versiculos",len(result["verses"])),("exactos",exact),("anclas_historicas",result["legacy"]),("notas",result["noteRefs"]),("destinos_notas",result["notes"]),("parrafos",result["paragraphs"]),("cortes",result["cuts"]),("rayas",result["dashes"]),("incisos",result["incisos"]),("href_sin_destino",len(result["noTarget"]))]:
                totals[k]+=v
            page.screenshot(path=str(OUT/f"{i:02}-{label}.png"),full_page=True,animations="disabled")
            per.append({"escena":i,"versiculos":len(result["verses"]),"exactos":exact,"ancho_scroll":result["width"],"rayas":result["dashes"],"incisos":result["incisos"],"parrafos":result["paragraphs"]})
        ck(seen==set(expected),f"{label}: cobertura incompleta")
        for k,v in {"versiculos":659,"exactos":659,"anclas_historicas":114,"notas":153,"destinos_notas":153,"parrafos":307,"cortes":47,"rayas":185,"href_sin_destino":0}.items():ck(totals[k]==v,f"{label}: {k}={totals[k]} esperado {v}")
        # Comprobar color semántico y oración sin raya en casos testigo.
        def visit(n): page.goto((DRAFT/f"{n:02}"/"index.html").as_uri())
        visit(13)
        ck(page.locator("#gn-18-15 .speech .divine").count()==1,f"{label}: Gn 18:15 color")
        visit(15)
        ck(page.locator("#gn-24-12 .thought").count()==1 and page.locator("#gn-24-12 .p2-spoken-dash").count()==0,f"{label}: Gn 24:12 pensamiento")
        ck(page.locator("#gn-24-7 .speech .divine").count()>=1,f"{label}: Gn 24:7 cita divina")
        report["viewports"][label]={"totales":totals,"escenas":per}
        page.close()
    browser.close()
(OUT/"informe.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))
if report["errors"]: raise SystemExit(1)
