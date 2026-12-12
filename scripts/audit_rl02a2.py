from pathlib import Path
from collections import Counter
import json, re, difflib, unicodedata
from bs4 import BeautifulSoup
R=Path(".")
def load(p): return json.loads((R/p).read_text(encoding="utf-8"))
root="editorial/rl-lugares/"
inv=load(root+"rl02a1-inventario-estructural.json")
idx=load(root+"rl01e-controles-indice.json")
source={x["id"]:x for x in load("data/entries.json")}
modal=load("docs/assets/entries.json")
ix={x["id"]:x for x in idx["registros"]}
def tokens(s):
    return re.findall(r"[^\W_]+",unicodedata.normalize("NFC",s).casefold(),re.UNICODE)
def plain_source(s):
    return re.sub(r"\[\[([^|\]]+)(?:\|([^\]]+))?\]\]",lambda m:m.group(2) or m.group(1),s)
def heading(h): return h.get_text(" ",strip=True)
def links(soup, pattern):
    return [{"href":a["href"],"texto":a.get_text(" ",strip=True)} for a in soup.select("a[href]") if re.search(pattern,a["href"])]
rows=[]
for r in inv["registros"]:
    id=r["id"]; p=R/"docs"/"apendices"/id/"index.html"; h=p.read_text(encoding="utf-8")
    soup=BeautifulSoup(h,"html.parser"); body=soup.select_one(".entry-body"); assert body is not None,id
    s=source[id]; m=modal[id]; title=soup.select_one("h1"); assert title is not None,id
    heads=[heading(x) for x in body.select("h2,h3,h4")]
    other=[heading(x) for x in soup.select("h2,h3,h4") if body not in x.parents]
    maps=body.select_one(".map-links")
    pos=None
    if maps:
        before=maps.find_previous(["h2","h3","h4"]); after=maps.find_next(["h2","h3","h4"])
        pos={"anterior":heading(before) if before and body in before.parents else None,
             "siguiente":heading(after) if after and body in after.parents else None}
    bodyclean=BeautifulSoup(str(body),"html.parser")
    for x in bodyclean.select(".map-links,.backlinks,.related-entries,.related-articles,.bibliography-links,script,style"): x.decompose()
    a=tokens(plain_source(s["body"])); b=tokens(bodyclean.get_text(" ",strip=True))
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    diff=[{"accion":op,"fuente":a[i:j],"html":b[k:l]} for op,i,j,k,l in sm.get_opcodes() if op!="equal"]
    n=sum(block.size for block in sm.get_matching_blocks())
    row={"id":id,"ruta":str(p),"formato_fuente":r["formato_fuente"],"titulo_html":heading(title),
         "titulo_fuente":s["title"],"titulo_modal":m["title"],"titulo_proyectado":r["titulo_proyectado"],
         "subtitulo_explicito":bool(title.select('[class*="title-secondary"],[class*="transliter"]')),
         "marcadores_fuente":r["marcadores_fuente"],"encabezados_cuerpo":heads,"encabezados_externos":other,
         "parrafos":len(bodyclean.select("p")),"modal_identico_fuente":s["body"]==m["body"],
         "menciones_fuente":s.get("mentions",[]),
         "comparacion":{"tokens_fuente":len(a),"tokens_html":len(b),"coincidentes":n,"cobertura":round(n/len(a),4) if a else 1,"diferencias":diff},
         "mapa":{"bloque":bool(maps),"asociaciones_catalogo":ix[id]["asociaciones"],"ubicacion":pos,"enlaces":links(soup,r"mapa=")},
         "enlaces_biblicos":links(soup,r"genesis/[^#]*#gn-"),"fichas_relacionadas":links(soup,r"apendices/(lugares|onomastico|tribus|animales|objetos|materiales|medidas|instrumentos)/"),
         "articulos":links(soup,r"articulos/[^/]+/"),"bibliografia":links(soup,r"bibliografia/.*#"),
         "residuo_timnat":"Fichas nuevas 064–073" in h,"reserva":r.get("reserva")}
    rows.append(row)
assert len(rows)==106 and len({r["id"] for r in rows})==106
assert all(r["modal_identico_fuente"] for r in rows)
def geographic(x):
    return bool(re.match(r"^(Ubicación|Localización|Identificación)",x,re.I))
def proper_map(r):
    return bool(r["mapa"]["ubicacion"] and geographic(r["mapa"]["ubicacion"]["anterior"] or ""))
summary={"registros":len(rows),"titulos_html_fuente_iguales":sum(r["titulo_html"]==r["titulo_fuente"] for r in rows),
 "modal_identico_fuente":sum(r["modal_identico_fuente"] for r in rows),"subtitulos":sum(r["subtitulo_explicito"] for r in rows),
 "sin_encabezado_cuerpo":sum(not r["encabezados_cuerpo"] for r in rows),"encabezados_cuerpo":dict(Counter(h for r in rows for h in set(r["encabezados_cuerpo"]))),
 "bloques_mapas":sum(r["mapa"]["bloque"] for r in rows),"mapas_tras_ubicacion":sum(proper_map(r) for r in rows),
 "mapas_asociados_sin_bloque":[r["id"] for r in rows if r["mapa"]["asociaciones_catalogo"] and not r["mapa"]["bloque"]],
 "mapas_sin_asociacion":[r["id"] for r in rows if r["mapa"]["bloque"] and not r["mapa"]["asociaciones_catalogo"]],
 "enlaces_biblicos":sum(len(r["enlaces_biblicos"]) for r in rows),"fichas_con_articulos":sum(bool(r["articulos"]) for r in rows),
 "texto_token_identico":sum(not r["comparacion"]["diferencias"] for r in rows),
 "texto_con_diferencias":sum(bool(r["comparacion"]["diferencias"]) for r in rows),
 "residuos":[r["id"] for r in rows if r["residuo_timnat"]]}
out=Path("build/rl02a2");out.mkdir(parents=True,exist_ok=True)
report={"fase":"RL-02a.2","base":inv["base"],"metodo":"Cotejo estructural HTML por BeautifulSoup y comparación secuencial de tokens mediante SequenceMatcher. No valida semántica, anclajes ni diseño en navegador; diferencias de puntuación y formato ignoradas.", "control":summary,"registros":rows}
(out/"inventario.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print("RL02A2_SUMMARY "+json.dumps(summary,ensure_ascii=False))
for r in rows:
    d=r["comparacion"]
    print("RL02A2_ROW "+json.dumps({"id":r["id"],"encabezados":r["encabezados_cuerpo"],"mapa":r["mapa"]["ubicacion"],"cobertura":d["cobertura"],"diferencias":len(d["diferencias"]),"omitidos":sum(len(x["fuente"]) for x in d["diferencias"]),"adicionales":sum(len(x["html"]) for x in d["diferencias"])},ensure_ascii=False))
print("RL02A2_OK")
