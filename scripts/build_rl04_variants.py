"""Reproduce the local V3 web assets from the approved, lossless WebP files."""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image, features, __version__ as pillow

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "editorial/rl-lugares/cartografia/rl04b2/consolidado"
SRC = ROOT / "docs/apendices/cartografia-detalle/v3"
# Every scale uses integer dimensions and the original aspect ratio.
LEVELS = {"oriente-proximo": (5, 2, 1), "canaan": (2, 1), "delta-nilo": (2, 1)}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build(directory):
    import sys
    sys.path.insert(0, str(META))
    from optimizar_avif import EXPECTED
    manifest = json.loads((META/"manifest.json").read_text(encoding="utf-8"))
    directory.mkdir(exist_ok=True, parents=True)
    records = []
    for name, levels in LEVELS.items():
        spec = manifest["regions"][name]
        original = SRC / (name+"-v3.webp")
        if digest(original) != spec["expected"][original.name]:
            raise ValueError(f"WebP de referencia alterado en {name}")
        with Image.open(original) as image:
            if list(image.size) != spec["size"] or image.mode != "RGB":
                raise ValueError(name)
            for factor in levels:
                size = tuple(i//factor for i in image.size)
                if tuple(i*factor for i in size) != image.size:
                    raise ValueError(size)
                reduced = image.resize(size, Image.Resampling.LANCZOS) if factor > 1 else image
                stem = name + "-v3" + ("-" + str(size[0]) if factor > 1 else "")
                for ext in ("avif","webp"):
                    path = directory/(stem+"."+ext)
                    if ext == "avif":
                        reduced.save(path, format="AVIF", quality=85, subsampling="4:4:4", speed=6)
                        if factor == 1 and digest(path) != EXPECTED[name]:
                            raise ValueError(f"AVIF distinto de la referencia en {name}")
                    elif factor == 1:
                        path = original   # never write over a source
                    else:
                        reduced.save(path, format="WEBP", lossless=True, method=6)
                    with Image.open(path) as check:
                        check.load()
                        if check.size != size or check.format.lower() != ext:
                            raise ValueError(path.name)
                        if ext == "webp" and check.convert("RGB").tobytes() != reduced.tobytes():
                            raise ValueError(f"Pérdida RGB en {path.name}")
                    records.append(dict(region=name, file=path.name, size=size, divisor=factor,
                                        bytes=path.stat().st_size, sha256=digest(path)))
    return {"pillow":pillow, "libavif":features.version("avif"), "libwebp":features.version("webp"),
            "AVIF":{"quality":85,"subsampling":"4:4:4","speed":6}, "WebP":"lossless",
            "reduccion":"Lanczos, sin ampliación ni alteración de la extensión", "files":records}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True, help="Directorio de salida para los once derivados")
    parser.add_argument("--check", action="store_true", help="Comparar también con los derivados en Git")
    args = parser.parse_args()
    if args.check and args.out.resolve() == SRC.resolve():
        parser.error("Para el cotejo, elija una carpeta temporal aparte")
    evidence = build(args.out)
    if args.check:
        for record in evidence["files"]:
            if digest(SRC/record["file"]) != record["sha256"]:
                raise ValueError(record["file"])
    print(json.dumps(evidence, indent=2, ensure_ascii=False))
