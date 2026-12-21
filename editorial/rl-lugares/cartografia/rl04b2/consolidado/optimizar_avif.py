"""Encode the approved AVIF Q85 distribution files from verified V3 PNGs."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

EXPECTED = {
    "oriente-proximo": "6a2ac8529ade02ef56ee053c874416ea65cd763c7d41c9746f4888170c792ec7",
    "canaan": "44a0d4599f049ac3f84c488bc35de73b34a36f8d7a5290810b2921cd9b554198",
    "delta-nilo": "dbee2c7e6b7c59ad80687540a50f8e6e035e0ff97793ec9b20695f6614fdb0f7",
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--png-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("manifest.json"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    args.out.mkdir(parents=True, exist_ok=True)
    results = []
    for region, expected in EXPECTED.items():
        name = region + "-v3.png"
        source = args.png_dir / name
        if sha(source) != manifest["regions"][region]["expected"][name]:
            raise ValueError(f"PNG source differs: {name}")
        dest = args.out / (region + "-v3.avif")
        with Image.open(source) as im:
            im.save(dest, format="AVIF", quality=85, subsampling="4:4:4", speed=6)
        actual = sha(dest)
        results.append({"region": region, "bytes": dest.stat().st_size, "sha256": actual, "match": actual == expected})
    (args.out / "reproducibilidad-avif.json").write_text(json.dumps(results, indent=2) + "\n")
    if not all(row["match"] for row in results):
        raise ValueError("AVIF differs from reference environment; review report")
    print("3/3 AVIF exact matches")

if __name__ == "__main__":
    main()
