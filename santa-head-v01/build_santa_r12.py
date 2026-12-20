import json, shutil
import trimesh
import build_santa_r09 as r09
from build_santa_r09 import santa,orca
previous=r09.OUT.parent/"11-reinforced-nose-cutter"
out=previous.parent/"12-stiffer-base-ring"
out.mkdir(parents=True,exist_ok=True)
cfg=json.loads(santa.CONFIG.read_text())
cuts,_,_,_,bosses=santa.read_manufacturing()
opening=cuts[0]
spec={**cfg["cutter"],**cfg["base_cutter"],"wall":2.4,"source_wall":2.4,"rim_outer_offset_from_opening":4.0}
tool=santa.cutter(opening,opening.buffer(2.4).simplify(.002),spec,0)
stem="01_base_cutter"
step=out/(stem+".step")
santa.bd.export_step(tool,step)
santa.bd.export_stl(tool,step.with_suffix(".stl"))
check=santa.bd.import_step(step)
assert check.is_valid and len(check.solids())==1
mesh=trimesh.load_mesh(step.with_suffix(".stl"))
result=santa.mesh_checks(mesh,check)
original = trimesh.load_mesh(previous / "01_base_cutter.stl")
stamp = trimesh.load_mesh(previous / "02_base_embosser.stl")
back = santa.section(stamp, 2)
result.update(wall_mm=2.4, rim_offset_mm=4.0, edge_mm=.6, sections=[])
for z in (1, 3.1, 8, 11.99, 13.5, 14.99):
    bore, = santa.section(mesh,z).interiors
    old, = santa.section(original,z).interiors
    hole = santa.Polygon(bore)
    santa.planar_delta(hole, opening)
    deviation = hole.boundary.hausdorff_distance(old)
    clearance = hole.boundary.distance(back)
    assert deviation < .001 and hole.contains(back) and clearance > .695
    result["sections"].append(dict(z=z, deviation=deviation, clearance=clearance))
print(result,flush=True)
for p in previous.glob("0*.*"):
    if p.stem!=stem and p.suffix in (".stl",".step"):
        shutil.copyfile(p,out/p.name)
(out/"geometry-validation.json").write_text(json.dumps(result,indent=2))
orca.OUT=out
orca.TARGET=out/"santa_60mm_r12_vyper.3mf"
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
machine, = Path(os.environ["APPDATA"]).glob("OrcaSlicer/user/*/machine/Anycubic Vyper 0.4 nozzle - Absolute Extrusion.json")
orca.overrides["machine_start_gcode"] = json.loads(machine.read_text(encoding="utf-8-sig"))["machine_start_gcode"]
orca.main()


