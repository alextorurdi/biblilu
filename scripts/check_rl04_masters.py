"""Verificar el archivo externo de RL-04b.2 sin extraer ni publicar los maestros."""
from argparse import ArgumentParser
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tarfile
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / "editorial" / "rl-lugares"

def check(path):
    ref = json.loads((ROOT / "rl04b2d15f-visor-custodia.json").read_text(encoding="utf-8"))["custodia"]
    terrain = json.loads((ROOT / "cartografia/rl04b2/consolidado/manifest.json").read_text(encoding="utf-8"))["etopo_sha256"]
    with path.open('rb') as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    if digest!=ref["sha256"] or path.stat().st_size!=ref["bytes"]:
        raise ValueError("El ZIP difiere de la copia registrada en RL-04b.2d.15f")
    report={"paquete":ref["paquete"],"bytes":path.stat().st_size,"sha256":digest,"archivos":[]}
    with zipfile.ZipFile(path) as archive:
        manifest=json.loads(archive.read("manifest.json"))
        required=set(terrain)|{"Jerusalem.tar.gz","Jerico.tar.gz","Nilo.tar.gz"}
        if (len(required)!=9 or len(archive.infolist())!=10 or set(archive.namelist())!=required|{"manifest.json"}
            or len(manifest["files"])!=9 or {r["file"] for r in manifest["files"]}!=required):
            raise ValueError("Inventario de maestros incompleto o duplicado")
        for r in manifest["files"]:
            name=r["file"]
            raw=archive.read(name)  # comprueba también el CRC del miembro
            sha=hashlib.sha256(raw).hexdigest()
            if sha!=r["sha256"] or len(raw)!=r["bytes"] or (name in terrain and terrain[name]!=sha):
                raise ValueError(name)
            item={"nombre":name,"bytes":len(raw),"sha256":sha}
            if name in terrain:
                item["origen"]="ETOPO 2022 v1, 15 segundos, surface"
            else:
                with tarfile.open(fileobj=BytesIO(raw),mode='r:gz') as tar:
                    if tar.getnames()!=["output_be.tif"] or not tar.getmember("output_be.tif").isfile():
                        raise ValueError(name)
                    data=tar.extractfile("output_be.tif").read()
                    with Image.open(BytesIO(data)) as im:
                        tag=im.tag_v2
                        keys=tag[34735]
                        geo={keys[i]:keys[i+3] for i in range(4,len(keys),4) if keys[i+1]==0}
                        if geo.get(2048)!=4326 or abs(tag[33550][0]*3600-1)>1e-8:
                            raise ValueError("Revisar referencia horizontal")
                        if geo.get(4096) or geo.get(4098):
                            raise ValueError("Revisar metadatos verticales")
                        item.update(tif_sha256=hashlib.sha256(data).hexdigest(),dimensiones=list(im.size),
                                    horizontal="EPSG:4326",paso_segundos=1,crs_vertical_declarado=None,
                                    uso="Excluido de V3. Producto y datum vertical sin acreditar.")
            report["archivos"].append(item)
    return report

if __name__=="__main__":
    cli=ArgumentParser()
    cli.add_argument("zip",type=Path)
    print(json.dumps(check(cli.parse_args().zip),indent=2,ensure_ascii=False))
