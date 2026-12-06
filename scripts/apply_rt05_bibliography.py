"""RT-05 bibliography overlay, preserving the approved HTML and return links."""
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
