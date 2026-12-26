"""Reconstruir RL y aplicar el manifiesto RON sin escribir en la web."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RON = Path("editorial/ron-onomastico")
BASE = "324498f96d501d496434483ef412c3f367f8efef"
RELEASE = "d5c999bc797aa1176ad67fcb4190bb2f9bd80db0"
DIGEST = "928a6b16cf5173f98a3cfea003e39ed302af71354b0e4415f60a36626ecc0d41"

def check(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def inventory(ref):
    rows = git("ls-tree", "-r", "-z", ref, "docs", "data").decode().rstrip("\0").split("\0")
    return {row.split("\t", 1)[1]: row.split()[2] for row in rows}

def verify_release():
    meta = ROOT / RON / "ron07"
    auth = json.loads((meta / "autorizacion.json").read_text(encoding="utf-8"))
    rows = json.loads((meta / "manifiesto.json").read_text(encoding="utf-8"))["filas"]
    check(auth["publicacion_autorizada"] is True and auth["base"] == BASE and auth["revision"] == RELEASE, "Acta RON")
    check(hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(",",":")).encode()).hexdigest() == DIGEST == auth["sha256"], "Inventario RON")
    previous, actual = inventory(BASE), inventory(RELEASE)
    changed = {p for p in actual if previous.get(p) != actual[p]}
    check(set(actual) == set(previous) and changed == {r[0] for r in rows} and len(changed) == len(rows) == 340, "Alcance RON")
    check(inventory("HEAD") == actual, "Cambios posteriores en docs o data")
    for p,n,h in rows:
        raw = (ROOT / p).read_bytes()
        check(len(raw)==n and hashlib.sha256(raw).hexdigest()==h, p)
    return rows

def main():
    rows = verify_release()
    with tempfile.TemporaryDirectory(prefix="ron07-") as tmp:
        folder = Path(tmp) / "base"
        subprocess.run(["git","clone","--quiet","--shared","--no-checkout",str(ROOT),str(folder)],check=True)
        def run(*cmd):
            subprocess.run(cmd,cwd=folder,check=True)
        run("git","-c","core.autocrlf=false","checkout",BASE,"--","docs","data","scripts","editorial/rl-lugares")
        run("python3","scripts/stage_rl07.py")
        shutil.copytree(ROOT / RON,folder / RON,ignore=shutil.ignore_patterns("candidato"))
        run("node",str(RON / "ron06/ejecutar.mjs"),"--exportar")
        prepared = folder / RON / "ron06/candidato"
        check({p.relative_to(prepared).as_posix() for p in prepared.rglob("*") if p.is_file()} == {r[0] for r in rows},"Rutas generadas")
        for p,n,h in rows:
            check((prepared / p).read_bytes()==(ROOT / p).read_bytes(), "Reproducción "+p)
        run("git","diff","--exit-code",BASE,"--","docs","data")
    print("RON-07 OK: 340 archivos reconstruidos desde RL. Sin modificar la edición.")
if __name__=="__main__":
    main()
