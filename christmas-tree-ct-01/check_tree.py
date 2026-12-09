"""Inspect exported cutter profiles, full-stroke clearance and actual sliced layers."""
from pathlib import Path
import sys,json,os,subprocess,tempfile
import numpy as np
import trimesh
from shapely import Polygon
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'cookie-tooling'))
from inspection import section
from audit import verify_3mf,inspect_gcode
out=root/'releases/01-original'
report={'packages':verify_3mf(out),'cutters':{},'slices':{}}
for name in ['main','star','pot']:
    m=trimesh.load_mesh(out/(name+'.stl'))
    h=m.extents[2];ref=Polygon(section(m,1).interiors[0])
    near=section(m,h-.002)
    profiles=[Polygon(section(m,z).interiors[0]) for z in [2,4,h-1,h-.002]]
    err=max(p.boundary.hausdorff_distance(ref.boundary) for p in profiles)
    edge=near.exterior.distance(Polygon(near.interiors[0]))
    assert err<.002 and abs(edge-.6)<.005
    report['cutters'][name]=dict(height_mm=h,opening_error_mm=err,edge_mm=edge)
main=trimesh.load_mesh(out/'main.stl');stamp=trimesh.load_mesh(out/'embosser.stl')
opening=Polygon(section(main,1).interiors[0]);guide=section(stamp,8)
assert opening.contains_properly(guide)
report['minimum_clearance_mm']=opening.boundary.distance(guide)
report['stop_contact_mm2']=section(main,1).intersection(section(stamp,1)).area
with tempfile.TemporaryDirectory() as d:
    tmp=Path(d)
    blender='F:/Program Files/SteamLibrary/steamapps/common/Blender/blender.exe'
    subprocess.run([blender,'--background','--factory-startup','--python-exit-code','1','--python',root.parent/'cookie-tooling/blender_intersections.py','--',out,tmp/'pairs.json'],check=True)
    report['intersecting_nonadjacent_triangles']=json.loads((tmp/'pairs.json').read_text())
    cura=Path('C:/Program Files/UltiMaker Cura 5.12.0');defs=cura/'share/cura/resources/definitions'
    for f in sorted(out.glob('*.stl')):
        cmd=[cura/'CuraEngine.exe','slice','-m4','-j',defs/'fdmprinter.def.json']
        for kv in ['layer_height=0.15','layer_height_0=0.15','machine_nozzle_size=0.4','wall_line_count=3','support_enable=false','adhesion_type=none','roofing_layer_count=0','flooring_layer_count=0']:
            cmd+=['-s',kv]
        subprocess.run(cmd+['-e0','-j',defs/'fdmextruder.def.json','-l',f,'-o',tmp/'test.gcode'],env={**os.environ,'CURA_ENGINE_SEARCH_PATH':str(defs)},stdout=subprocess.DEVNULL,check=True)
        layers=inspect_gcode(tmp/'test.gcode')
        report['slices'][f.stem]=dict(layers=len(layers),last_printed_z_mm=layers[max(layers)]['z'],model_height_mm=trimesh.load_mesh(f).extents[2])
(out/'export-audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
