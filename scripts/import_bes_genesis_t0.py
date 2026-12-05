#!/usr/bin/env python3
"""T0: importar exclusivamente Gn 1–24 BES desde el ZIP oficial, sin publicar."""
from pathlib import Path
from hashlib import sha256
from urllib.request import Request, urlopen
import json
import re
from import_bes_genesis import find_book, parse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/genesis_1_24_bes.json"
META = ROOT / "editorial/procedencia-bes-genesis-1-24.json"
URL = "https://ebible.org/Scriptures/spabes_usfm.zip"
EXPECTED_HASH = "45c412d35fd1cbcf51ad4405ed0c3dea840cb7db39b157c0bbebd244fe51c578"
LENGTHS = [31,25,24,26,32,22,24,22,29,32,32,20,18,24,21,16,27,33,38,18,34,24,20,67]

def main():
    with urlopen(Request(URL, headers={"User-Agent":"BIBLILU/1.0 editorial source importer"}), timeout=60) as response:
        blob = response.read()
    digest = sha256(blob).hexdigest()
    print("SHA256 ZIP:", digest)
    name, usfm = find_book(blob)
    found = parse(usfm)
    approved = json.loads((ROOT / "data/genesis_25_50_bes.json").read_text(encoding="utf-8"))
    assert len(approved) == 874
    old = {(v["chapter"],v["verse"]):v["text"] for v in approved}
    assert len(old) == 874
    mismatch = [f"{c}:{v}" for (c,v),t in old.items() if found.get((c,v)) != t]
    if mismatch:
        raise ValueError(f"El paquete no coincide con {len(mismatch)} versículos BES de Gn 25–50: {mismatch[:20]}")
    if digest != EXPECTED_HASH:
        raise ValueError("ZIP distinto al de P2 aunque los 874 textos coinciden. Requiere decisión editorial.")
    expected = [(c,v) for c,n in enumerate(LENGTHS,1) for v in range(1,n+1)]
    assert len(expected) == 659
    actual = sorted(k for k in found if 1 <= k[0] <= 24)
    if actual != expected:
        raise ValueError("Referencias faltantes o adicionales: "+str(sorted(set(actual)^set(expected))))
    verses = []
    for c,v in expected:
        t = found[(c,v)]
        if not t.strip() or "|strong=" in t or re.search(r'\\[A-Za-z]+',t) or re.search(r'[«¿¡]\s',t):
            raise ValueError(f"Revisar texto o marcado residual en {c}:{v}")
        verses.append({"chapter":c,"verse":v,"source_label":f"{c}-{v}","text":t,"revisado":False})
    # El archivo histórico y la fuente ya publicada son entradas de solo lectura.
    OUT.write_text(json.dumps(verses, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    meta = {"edicion":"La Biblia en Español Sencillo 2026 (BES)", "identificador":"spabes","fuente_oficial":URL,"licencia_declarada":"Public Domain","licencia_url":"https://ebible.org/spabes/copyright.htm","archivo_usfm_genesis":name,"sha256_zip":digest,"sha256_zip_p2":EXPECTED_HASH,"coincidencias_literal_gn25_50":874,"capitulos":24,"versiculos":659,"sha256_datos":sha256(OUT.read_bytes()).hexdigest(),"datos":"data/genesis_1_24_bes.json","estado":"importado, pendiente de aprobación T0 y revisión T1–T2"}
    META.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("T0: 659 referencias completas; ZIP idéntico a P2; 874 textos de control coinciden.")

if __name__ == "__main__":
    main()
