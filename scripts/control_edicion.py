"""Verifica los bytes de la edición antes de consultar el despliegue."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
RON = "697973379b380053e0ec2ad427b8576cb8ee56c21e899f7d02b240b876681b1f"
HET = "afb8cb656d4722bd1ec5f032d7f68c0211af2896d7b3e99305050601bd35c951"
# Fauna y flora R5 · origen 8bfad2905dd354281f6996af53e150df0e2ca4e4
R5 = "dd1ec235b1a944e5b02371c63ca7ef3e689c50310b032f2b214cdb206c8f146d"
DI_CB = "105149ef7276c72ab64bd5e4414ea722f7cbe7bf2ba3dae7d2588f5255b5f7fb"
DI_LINK = "019c93fdbec262433e10719cbb8c5ddd066b2f527d53411488da723984c0f060"
DI_IM = "687bf78e75783dc9732431adcdad84d7724184414051a0b341eaf72c1ff850dd"
DI_FF = "a5bae930d386f3749424ad8ae62abceac12e32b7bfa6c4f39584e9c467b64e32"
DI_UM = "a4b673ce7a6f9420ae0e92eb37dffd6bacba9713b47c2d823dc00df4e7aacd99"
EDICIONES = {DI_UM: "DI-UM", DI_FF: "DI-FF", DI_IM: "DI-IM", RON: "RON", HET: "HET", R5: "R5", DI_CB: "DI-CB-09", DI_LINK: "DI-CB-10"}
DATA = "9ba84719eaac1982320b34f7e0ed9185c715c292c1aeaa63ca9f3824c5632644"

def inventory(folder):
    result = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Enlace simbólico en {path}")
        if path.is_file():
            result[path.relative_to(folder).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result

def digest(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def verify():
    if digest(inventory(ROOT/"data")) != DATA:
        raise ValueError("Ha cambiado data")
    files = inventory(ROOT/"docs")
    version = digest(files)
    if version not in EDICIONES:
        raise ValueError("Inventario de docs sin certificar")
    return version, files
