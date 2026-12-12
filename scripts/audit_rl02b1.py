from pathlib import Path
import json,re,copy
from bs4 import BeautifulSoup
R=Path(".")
root=R/"editorial/rl-lugares"
c=json.loads((root/"rl02b1-candidato.json").read_text())
source={x["id"]:x for x in json.loads((R/"data/entries.json").read_text())}
modal=json.loads((R/"docs/assets/entries.json").read_text())
audit=json.loads((root/"rl02a2-propuestas.json").read_text())
a={x["id"]:x for x in audit["registros"]}
out=Path("build/rl02b1");out.mkdir(parents=True,exist_ok=True)
def norm(x): return re.sub(r"\s+"," ",x).strip()
def serialize(x): return str(x)
def block_after(h):
    nodes=[]
    for n in h.next_siblings:
        if getattr(n,"name",None) in ("h2","h3","h4"): break
        if getattr(n,"name",None): nodes.append(n)
        elif str(n).strip(): nodes.append(n)
    return nodes
records=[]
for r in c["registros"]:
    id=r["id"]; orig=source[id]["body"]; assert orig==r["original"]==modal[id]["body"]
    trimmed=orig
    if r["control"]["residuo_retirado"]:
        suffix=r["control"]["residuo_retirado"];assert id=="lugares/timnat" and trimmed.endswith(suffix)
        trimmed=trimmed[:-len(suffix)]
    assert norm(re.sub(r"###\s+(Hechos bíblicos|Localización|Ubicación|Etimología|Referencias)\s+"," ",trimmed))==norm(" ".join([r["introduccion"]]+[v for s in r["secciones"] for v in [s["texto"]]+(r["relaciones_explicitas_fuente"] if s["titulo"]=="Etimología" else [])]))
    path=R/"docs"/"apendices"/id/"index.html"; soup=BeautifulSoup(path.read_text(),"html.parser")
    body=soup.select_one(".entry-body"); assert body
    sections=[]; extras=[]
    for h in body.select("h2"):
        title=h.get_text(" ",strip=True); nodes=block_after(h)
        d={"titulo_original":title,"titulo_propuesto":{"Ubicación":"Ubicación e identificación","Localización":"Ubicación e identificación","Fuentes citadas":"Bibliografía de apoyo"}.get(title,title),"html":[serialize(x) for x in nodes],"texto":" ".join(x.get_text(" ",strip=True) if getattr(x,"name",None) else str(x) for x in nodes)}
        sections.append(d)
        if title in ("Fuentes citadas","Fichas relacionadas"): extras.append(d)
    blocks=[]
    for sel in (".backlinks",".related-articles",".related-entries",".map-links"):
        for el in soup.select(sel): blocks.append({"clase":sel,"html":serialize(el)})
    # Preserve exact legacy HTML including sections, links and navigation for integration.
    row={"id":id,"secciones_html":sections,"adiciones_html":extras,"bloques_auxiliares":blocks,
         "html_original_cuerpo":str(body),"tokens_adicionales_auditoria":a[id]["adicionales"],
         "enlaces_biblicos": [x["href"] for x in soup.select('a[href*="#gn-"]')],
         "mapa":r["mapas"],"residuo_presente": "Fichas nuevas 064–073" in str(body)}
    records.append(row)
    print("RL02B1_ROW "+json.dumps({"id":id,"extras":[{"titulo":d["titulo_original"],"texto":d["texto"],"html":d["html"]} for d in extras],"adicionales":a[id]["adicionales"],"bloques":[b["clase"] for b in blocks],"links":len(row["enlaces_biblicos"]),"residuo":row["residuo_presente"]},ensure_ascii=False))
assert len(records)==34
assert all(not x["tokens_adicionales_auditoria"] or x["adiciones_html"] for x in records)
assert sum(x["residuo_presente"] for x in records)==1
(out/"cotejo-html.json").write_text(json.dumps(records,ensure_ascii=False,indent=2))
summary={"fichas":len(records),"con_adiciones":sum(bool(x["tokens_adicionales_auditoria"]) for x in records),"bloques_bibliografia":sum(any(e["titulo_original"]=="Fuentes citadas" for e in x["adiciones_html"]) for x in records),"bloques_relaciones":sum(any(e["titulo_original"]=="Fichas relacionadas" for e in x["adiciones_html"]) for x in records),"enlaces_biblicos":sum(len(x["enlaces_biblicos"]) for x in records),"reconstruccion_fuente":34,"residuo_timnat":1}
print("RL02B1_SUMMARY "+json.dumps(summary,ensure_ascii=False))
