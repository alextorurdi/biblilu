"""RT-05 bibliography overlay, preserving the approved HTML and return links."""
# Historical mutation is only permitted in a pre-HOM checkout.
from pathlib import Path as _HomPath
_hom_editorial = _HomPath(__file__).resolve().parents[1] / 'editorial/hom-menciones'
if any(p.exists() or p.is_symlink() for p in (_hom_editorial/'hom06c-plan.json', _hom_editorial/'hom06c-candidato.json')):
    raise SystemExit('HOM: procedimiento histórico bloqueado; usar un snapshot anterior aislado.')

from pathlib import Path
import shutil
from check_rt05 import validate_bibliography
R=Path(__file__).resolve().parents[1]
src=R/'editorial/rt-tribus/rt05-bibliografia-template.html'
validate_bibliography(src)
dst=R/'docs/bibliografia/index.html'
dst.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile(src,dst)
print('Bibliografía RT-05: 261 registros APA 7 y retornos preservados.')
