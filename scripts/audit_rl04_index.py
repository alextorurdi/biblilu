"""Simular los iconos de mapa desde los rótulos del catálogo candidato.

No escribe el índice. La relación de contexto sin rótulo se trata aparte.
"""
from html.parser import HTMLParser
from pathlib import Path
import json

from audit_rl04c import ROOT, RL, EVIDENCE, read, blob, check, keyed, encode


class Index(HTMLParser):
    def __init__(self):
        super().__init__()
        self.row = None
        self.entries = {}

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        classes = info.get("class", "").split()
        if tag == 'a' and {'entry-row','lugares'}.issubset(classes):
            self.row = "lugares/" + info["href"].removesuffix("/index.html")
            check(self.row not in self.entries,"fila duplicada",self.row)
            self.entries[self.row] = False
        elif self.row and 'map-index-mark' in classes:
            check(not self.entries[self.row],"icono duplicado",self.row)
            self.entries[self.row] = True

    def handle_endtag(self, tag):
        if tag == "a":
            self.row = None


def plan():
    path = Path("docs/apendices/lugares/index.html")
    sha = next(x['sha'] for x in read(RL/"rl04a1-inventario-cartografico.json")["base"]
               if x["path"] == path.as_posix())
    check(blob(path)==sha, "índice de partida")
    db = keyed(read(RL/"rl04c-propuestas.json")['registros'])
    original = Index()
    original.feed((ROOT/path).read_text(encoding="utf-8"))
    original.close()
    alias = "lugares/tigris"
    check(set(original.entries)==set(db)|{alias}, "filas del índice")
    current = {i for i,v in original.entries.items() if v}
    maps = read(EVIDENCE/"catalogo-candidato.json")
    future = {i for m in maps for l in m["labels"] for i in l["entries"]}
    contextual = {c['id'] for m in maps for c in m.get('contextos',[])} - future
    check(future.issubset(db) and contextual=={'lugares/encina-de-more'} and
          (len(current),len(future))==(56,67), "criterio de iconos")
    remove = current - future
    check(remove == {'lugares/paran','lugares/save',alias},"bajas")
    result = {
        "propuesta":"RL-04c.N6","estado":"propuesta_pendiente","sha_indice":sha,
        "regla":"Icono para las fichas que tienen un rótulo en el catálogo narrativo. Los vínculos de contexto se conservan como tales.",
        "filas_heredadas":len(original.entries),"filas_candidatas":len(db),
        "iconos_heredados":len(current),"iconos_candidatos":len(future),
        "añadir":sorted(future-current),"retirar":sorted(remove),"contexto_sin_icono":sorted(contextual),
        "alias":{"anterior":alias,"conservar":"lugares/hidekel","titulo":db['lugares/hidekel']['titulo']},
        "filas":[{"id":i,"icono":i in future} for i in sorted(db)]
    }
    return result


if __name__=="__main__":
    result = plan()
    check((RL/"rl04c-indice-candidato.json").read_bytes()==encode(result),"plan de iconos")
    print(json.dumps({k:v for k,v in result.items() if k not in ('filas','regla')},ensure_ascii=False))
