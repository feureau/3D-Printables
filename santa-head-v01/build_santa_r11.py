import json, shutil
import trimesh
import build_santa_r09 as r09
from build_santa_r09 import santa,orca
previous=r09.OUT.parent/"10-reinforced-hat-cutter"
out=previous.parent/"11-reinforced-nose-cutter"
out.mkdir(parents=True,exist_ok=True)
cfg=json.loads(santa.CONFIG.read_text())
cuts,_,_,_,bosses=santa.read_manufacturing()
opening=cuts[2]
spec={**cfg["cutter"],**cfg["overlay_cutter"],"wall":1.6,"source_wall":1.6,"rim_outer_offset_from_opening":3.2}
tool=santa.cutter(opening,opening.buffer(1.6).simplify(.002),spec,0)
stem="05_red_nose_cutter"
step=out/(stem+".step")
santa.bd.export_step(tool,step)
santa.bd.export_stl(tool,step.with_suffix(".stl"))
check=santa.bd.import_step(step)
assert check.is_valid and len(check.solids())==1
mesh=trimesh.load_mesh(step.with_suffix(".stl"))
result=santa.mesh_checks(mesh,check)
for z in (1,4,9.99):
    bore,=santa.section(mesh,z).interiors
    santa.planar_delta(santa.Polygon(bore),opening)
result.update(wall_mm=1.6,rim_offset_mm=3.2,edge_mm=.6,insert_clearance_mm=bosses["nose_pocket"].boundary.distance(opening))
for p in previous.glob("0*.*"):
    if p.stem!=stem and p.suffix in (".stl",".step"):
        shutil.copyfile(p,out/p.name)
(out/"geometry-validation.json").write_text(json.dumps(result,indent=2))
orca.OUT=out
orca.TARGET=out/"santa_60mm_r11_vyper.3mf"
# Apply the saved adhesion preset to the existing compatible Vyper template.
import os
from pathlib import Path
preset,=Path(os.environ["APPDATA"]).glob("OrcaSlicer/user/*/process/*Vyper - ABS+ Adhesion.json")
data=json.loads(preset.read_text(encoding="utf-8-sig"))
from zipfile import ZipFile
with ZipFile(orca.TEMPLATE) as z:
    base=json.loads(z.read(orca.PROFILE))
orca.overrides={k:v for k,v in data.items() if k in base and k not in ("different_settings_to_system","print_settings_id")}
orca.overrides["print_settings_id"]=data["name"]
orca.main()

