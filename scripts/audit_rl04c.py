"""Cotejar los 106 referentes y 26 mapas. Python 3.11+ y Pillow.

Sin argumentos comprueba contra el expediente guardado. Con --out DIR
escribe la simulación en una carpeta nueva. Nunca sustituye docs ni P5.
"""
import argparse
from collections import Counter
import copy
from functools import lru_cache
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, parse_qs, urlencode
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
RL = ROOT / "editorial/rl-lugares"
DOCS = ROOT / "docs"
MAPS = DOCS / "apendices/mapas/index.html"
P5 = ROOT / "editorial/p5-genesis-25-50"
EVIDENCE = RL / "cartografia/rl04c"
CAT = DOCS / "assets/mapas/catalogo.json"


def check(ok, *msg):
    if not ok:
        raise ValueError(msg)


@lru_cache(maxsize=None)
def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


def keyed(rows):
    result = {x["id"]: x for x in rows}
    check(len(result) == len(rows), "ID duplicado")
    return result


@lru_cache(maxsize=None)
def blob(path):
    raw = (ROOT / path).read_bytes()
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()


def asset(record):
    path = ROOT / record["path"]
    check(path.stat().st_size == record["bytes"] and blob(path) == record["sha"], path)
    return path


class Anchors(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.in_main = False
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True
        if tag == "a" and self.in_main:
            self.links.append(dict(attrs).get("href", ""))

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False


def records(protocol, proposals):
    matrix = keyed(proposals["registros"])
    db = keyed(protocol["registros"])
    prior = keyed(read(RL / 'rl04c-b-cotejo-preparatorio.json')['registros'])
    history = keyed(read(RL / 'rl03n4-candidato-consolidado.json')['registros'])
    html = keyed(read(RL / 'rl04a2-inventario-grafico-fichas.json')['registros'])
    check(106 == len(matrix) and matrix.keys() == db.keys() == history.keys() == html.keys(), "fichas")
    lots = protocol["subfases"][2]["lotes"]
    expected = [(i, f"{lot['id']}.{n}") for lot in lots for n, i in enumerate(lot['fichas'], 1)]
    check(len(lots) == 12 and len(prior) == 8 and expected ==
          [(r["id"], r["propuesta"]) for r in matrix.values()], "lotes")
    check(not proposals["publicacion"], "candidato privado")
    returns = set()
    for i, row in matrix.items():
        base, draft, page = db[i], history[i], html[i]
        source = base["fuente_academica"]
        check(row["fuente_academica"] == source == draft['redaccion'] and
              blob(source["archivo"]) == source["sha"], i, "origen")
        book = read(source["archivo"])
        matches = [r for r in book.get("registros", [book]) if r.get("id_ficha", r.get("id")) == i]
        check(len(matches) == 1 and matches[0]["titulo"] == row["titulo"] == base["titulo"] ==
              draft["titulo"], i, "referente")
        check(row["tipo"] == base["tipo"] == draft["tipo"] and row["menciones_BES"] ==
              draft["menciones_BES"] and row["destino"] == base["principal"] == draft["principal"] and
              row["destino"] in db, i, "identidad")
        check(row['estado'] == 'propuesta_pendiente' and all(row[k] for k in [
            "certeza_identidad","certeza_ubicacion","decision","precision","justificacion"]), i, "decisión")
        if i in prior:
            check(all(prior[i][key] == row[key] for key in ["propuesta", "certeza_identidad",
                  "certeza_ubicacion", "precision", "geometria", "decision", "justificacion"]), i, "lote b")
        if row['representacion'] == 'remision':
            check(row["destino"] != i and not row["geometria"], i, "remisión")
        else:
            check(row["destino"] == i, i, "destino")
        check(row['temas_a_evaluar_RL04e'] == base['temas_graficos'] and
              row['mapas_base'] == [m['mapa'] for m in base['mapas']] and
              row['contextos'] == [m['mapa'] for m in base['contextos']], i, "mapas")
        path = ROOT / page["path"]
        check(path == DOCS / "apendices" / i / "index.html" and
              blob(path) == page["sha_actual"], i, "HTML")
        for href in Anchors(path).links:
            u = urlsplit(href)
            if not u.fragment.startswith("mapa="):
                continue
            q = parse_qs(u.fragment)
            mid, = q["mapa"]
            param = "contexto" if mid in row["contextos"] else "lugar"
            check(q.get(param) == [i] and (path.parent / u.path).resolve() == MAPS and
                  (i, mid) not in returns, i, href)
            returns.add((i, mid))
    return db, matrix, returns


def detail(db, matrix):
    # P4 consigna dos nombres de Belén en la misma ubicación. Probar ambos.
    p4 = read('editorial/p4-genesis-25-50/coordenadas.json')['registros']
    duplicates = {k:n for k,n in Counter(x['id'] for x in p4).items() if n > 1}
    check(duplicates == {'lugares/belen':2}, 'variantes P4')
    p5 = keyed(read(P5/'lugares.json')['registros'])
    decision = keyed(read(P5/'aprobaciones.json')['decisiones'])
    geo = keyed(read(P5/'lugares.geojson')['features'])
    check('P5-AP-02' in decision and len(p5) == 31 and len(geo) == 20 and
          p5.keys() == {i for i in db if db[i]['detalle']} and
          geo.keys() == {i for i in p5 if p5[i]['coordenadas']}, "inventario P5")
    check(all(r['estado'] == 'aprobado_editorialmente' and r['aprobacion'] ==
              'P5-AP-02' for r in p5.values()), "P5-AP-02")
    viewer = DOCS / "apendices/cartografia-detalle/visor-v3-candidato.html"
    check(blob(viewer) == read(RL/'rl04b2-cierre.json')['distribucion']['sha_visor'], "V3")
    points = json.loads(re.search('const markers=(.*);', viewer.read_text(encoding='utf-8'))[1])
    places = {m[5]: m for m in points if m[0] == 0}
    atlas = read(DOCS/'assets/atlas/pentateuco.geojson')["features"]
    tribes = {r['properties']['id'] for r in atlas}
    check(len(tribes) == len(atlas) == 44 and all(t.startswith("tribus/") for t in tribes)
          and len(points) == 39 and len(places) == 20 and places.keys() == geo.keys() and
          sum(m[5] in tribes for m in points) == 19, "V3 o Tribus")
    outdated, result, comparison = [], [], []
    for i, row in matrix.items():
        item = row["detalle_P5"]
        if i not in geo:
            check(not item and row["geometria"] is None, i, "coordenada nueva")
            continue
        coords = geo[i]["geometry"]["coordinates"]
        props = geo[i]['properties']
        check(geo[i]["geometry"]["type"] == 'Point' and coords == item["coordenadas"] ==
              db[i]["geojson_p5"][0]["coordenadas"] == p5[i]["coordenadas"] and
              props["source"] == item["origen"], i, "P5")
        if item["origen"].startswith("editorial/"):
            references = {(x["lon"],x["lat"]) for x in p4 if x['id']==i}
            check(references == {tuple(coords)}, i, "P4")
        if props.get('estado') == 'propuesta_P5_no_aprobada':
            outdated.append(i)
        lon, lat = coords
        dx = (lon-24)*40-places[i][1]
        dy = (44-lat)*40-places[i][2]
        check(max(abs(dx),abs(dy)) <= .005001, i, "deriva V3")
        mode = item['tratamiento']
        expected = {'ciudad':'conservar_referencia','sitio':'conservar_referencia',
                    'sitio_probable':'indicar_hipotesis'}.get(row["representacion"],'sustituir_punto_por_contexto')
        check(mode == expected and row['geometria'] ==
              (None if expected.startswith('sustituir') else geo[i]['geometry']), i, "presentación")
        if row["geometria"]:
            check(item["contraste"]["url"].startswith('https://'), i, "contraste")
        if item['origen'].startswith('editorial/'):
            comparison.append(i)
        result.append({'id':i,'tratamiento':mode,'error_maximo_svg':round(max(abs(dx),abs(dy)),6)})
    check(len(comparison)==17 and set(outdated)=={'lugares/bosra','lugares/dotan','lugares/rameses'},
          "procedencia o estado P5")
    rules = read(RL / 'cartografia/rl04b2/consolidado/manifest.json')
    physical = {i:x["capa_fisica"] for i,x in matrix.items() if x["capa_fisica"]}
    check(len(physical) == 6, "hidrografía")
    for i, ref in physical.items():
        features = read(ref["archivo"])["features"]
        if i == 'lugares/jaboc':
            p = next(f["properties"] for f in features if f["properties"]["id"] == i)
            check(p['relacion_osm'] == ref['relacion_osm'] and p['atribucion']==ref['url'], i)
        else:
            group = Path(ref['archivo']).stem
            for key, role in [('indices', 'referencia'), ('auxiliares','auxiliar')]:
                for n in ref[key]:
                    check(features[n]['geometry'] and rules[group][str(n)] == role, i, n, role)
    return {"variantes_P4":duplicates,"filas_P5":len(p5),"puntos_P4":len(comparison),"puntos_adicionales_P5":len(result)-len(comparison),
            "estados_desfasados":sorted(outdated),"tribus_atlas":len(tribes),"anclajes_tribales":19,
            "capas_fisicas":sorted(physical),"puntos":result}


def svg_text(path):
    return ["".join(el.itertext()) for el in ET.parse(path).getroot().iter("{http://www.w3.org/2000/svg}text")]


def maps(db, proposals):
    inv = read(RL / 'rl04a3-inventario-archivos-fuentes.json')
    for shared in inv['archivos_compartidos']:
        if shared["path"] in ["docs/assets/mapas/catalogo.json", "docs/assets/mapas/visor.js",
                              "docs/assets/atlas/pentateuco.geojson", "docs/apendices/mapas/index.html",
                              "docs/apendices/cartografia-detalle/rios-modernos-propuestos.geojson"]:
            asset(shared)
    raw = read(CAT)
    catalog = copy.deepcopy(raw)
    ids = keyed(catalog)
    check(len(ids)==26 and ids.keys()==keyed(inv["mapas"]).keys(), "inventario de mapas")
    direct = Anchors(MAPS).links
    audit = []
    for src in inv["mapas"]:
        mid = src["id"]
        m = ids[mid]
        path = asset(src["publicado"])
        check(path == DOCS/'assets'/m['asset'] and m["scene"]==src["escena"] and
              any((MAPS.parent/urlsplit(h).path).resolve()==path for h in direct),mid,"índice")
        scene = DOCS / 'genesis' / m['scene'] / 'index.html'
        check(any(urlsplit(h).fragment == 'mapa='+mid and (scene.parent/urlsplit(h).path).resolve()==MAPS
                  for h in Anchors(scene).links),mid,"escena")
        row = dict(id=mid,escena=m['scene'],formato=src['formato'],sha_publicado=blob(path),
                   rotulos_base=len(m['labels']),sha_escena=blob(scene))
        check(len({l['index'] for l in m['labels']}) == src['rotulos'] == len(m['labels']), mid)
        if src["formato"] == 'svg':
            texts = svg_text(path)
            for label in m["labels"]:
                check(texts[label['index']]==label['label'],mid,label)
            row['fuente'] = 'sin_copia_en_assets'
            if src['fuente']:
                origin = asset(src['fuente'])
                old = svg_text(origin)
                same = blob(origin)==blob(path)
                check(same == src['fuente_igual'],mid)
                row.update(fuente='idéntica' if same else 'diferente',sha_fuente=blob(origin),
                           solo_en_fuente=list((Counter(old)-Counter(texts)).elements()),
                           solo_en_publicado=list((Counter(texts)-Counter(old)).elements()))
        else:
            path_png = asset(src['original_png'])
            meta = src['procedencia']
            check(hashlib.sha256(path_png.read_bytes()).hexdigest() == meta['sha256_png'],mid,"PNG")
            with Image.open(path) as pic, Image.open(path_png) as png:
                check(m['kind']=='raster' and pic.format=='WEBP' and png.format=='PNG' and pic.size ==
                      png.size == (m['width'],m['height']) == (meta['ancho'],meta['alto']),mid,"píxeles")
                diff = ImageChops.difference(pic.convert("RGB"),png.convert("RGB"))
                rms = max(ImageStat.Stat(diff).rms)
                check(rms < 2,mid,"diferencia RGB")
                row.update(sha_png=blob(path_png),pixeles=list(pic.size),max_rms_rgb=round(rms,3))
        audit.append(row)
    links = Counter((m["id"],l["label"],i) for m in raw for l in m['labels'] for i in l['entries'])
    expected = Counter((m["mapa"],m["rotulo"],i) for i in db for m in db[i]["mapas"])
    check(links == expected + Counter({('familia','Tigris','lugares/tigris'):1}), "RL-04a")
    check([(m['id'],c['id']) for m in raw for c in m.get('contextos',[])] ==
          [('viaje-1','lugares/encina-de-more')], "contexto")
    for change in proposals["alternativas_navegacion"]:
        m = ids[change['mapa']]
        ix, text, dest = change['indice'], change['rotulo'], change['ficha']
        if change['operacion']=='retirar':
            label, = [l for l in m['labels'] if l['index']==ix and l['label']==text]
            label['entries'].remove(dest)
            check(len(label['entries'])==1,change)
        else:
            check(change['operacion']=='añadir' and m['kind']=='raster' and ix==len(m['labels'])
                  and dest in db,change)
            m['labels'].append(dict(index=ix,label=text,entries=[dest]))
    return raw, catalog, audit


def pairs(catalog):
    return {(i,m['id']) for m in catalog for l in m['labels'] for i in l['entries']} | {
        (c['id'],m['id']) for m in catalog for c in m.get('contextos',[])}


def simulate():
    protocol = read(RL / 'rl04a4-protocolo-revision-individual.json')
    proposals = read(RL / 'rl04c-propuestas.json')
    db, matrix, returns = records(protocol,proposals)
    detail_report = detail(db,matrix)
    raw, catalog, inventory = maps(db,proposals)
    before = {(i,m) for i,m in pairs(raw) if i in db}
    missing = before - returns
    check(not (returns - before) and len(missing)==27 and len({i for i,m in missing})==19 and
          all(m.startswith("p6-") for i,m in missing),"retornos heredados")
    proposed = pairs(catalog)
    check(before-proposed == {('lugares/save','guerra-2')} and proposed-before ==
          {('lugares/bosra','p6-26-1'),('lugares/beerseba','p6-31-10')}, "alcance")
    plan = []
    for i,mid in sorted(returns | proposed):
        mode = "retirar" if (i,mid) not in proposed else "añadir" if (i,mid) not in returns else "conservar"
        kind = 'contexto' if mid in matrix[i]['contextos'] else 'lugar'
        param = urlencode({'mapa':mid, kind:i})
        plan.append(dict(ficha=i,mapa=mid,accion=mode,ancla='#'+param,
                         modulo_externo=i=='lugares/egipto' and mode=='añadir'))
    check(sum(r['modulo_externo'] for r in plan)==2, "excepción Egipto")
    summary = {"fichas":len(matrix),"familias":12,"mapas":len(inventory),
               "escenas":len({m["scene"] for m in catalog}),"formatos":Counter(m["formato"] for m in inventory),
               "rotulos_svg":sum(m['rotulos_base'] for m in inventory if m['formato']=='svg'),
               "webp_y_png":sum('sha_png' in m for m in inventory),
               "representaciones":Counter(r["representacion"] for r in matrix.values()),
               "tratamientos_P5":Counter(r["tratamiento"] for r in detail_report["puntos"]),
               "asociaciones_por_rotulo_base":sum(len(l['entries']) for m in raw for l in m['labels']),
               "asociaciones_por_rotulo_candidatas":sum(len(l['entries']) for m in catalog for l in m['labels']),
               "contextos":1,"retornos_existentes_en_106":len(returns),"retornos_ausentes":len(missing),
               "fichas_con_ausencias":len({i for i,m in missing}),"operaciones":Counter(r['accion'] for r in plan),
               "parejas_candidatas":len(proposed),"fichas_con_mapa_candidato":len({i for i,m in proposed})}
    report = {"fase":"RL-04c","estado":"simulacion_sin_publicar","control":summary,
              "detalle":detail_report,"mapas":inventory,"retornos":plan}
    return catalog, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    catalog, report = simulate()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=False)
    for name,obj in [('catalogo-candidato.json',catalog),('control.json',report)]:
        if args.out:
            (args.out/name).write_bytes(encode(obj))
        else:
            check((EVIDENCE/name).read_bytes()==encode(obj),name,"resultado divergente")
    print(json.dumps(report['control'],ensure_ascii=False))


if __name__ == "__main__":
    main()
