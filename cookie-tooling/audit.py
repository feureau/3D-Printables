"""Validate exported files with Blender and CuraEngine. No printer connection."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import numpy as np
import trimesh
import build123d as bd

from fixture import check

ROOT = Path(__file__).resolve().parent


def inspect_gcode(path):
    layers = {}
    layer = None
    pos = dict(X=0.,Y=0.,Z=0.,E=0.)
    relative_e = False
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith(";LAYER:"):
            layer = int(line[7:])
            continue
        words = line.partition(";")[0].split()
        if not words:
            continue
        cmd = words[0]
        if cmd in ("M82","M83"):
            relative_e = cmd=="M83"
        if cmd not in ("G0","G1","G92"):
            continue
        coords = {w[0]:float(w[1:]) for w in words[1:] if w[0] in pos}
        after = {**pos,**coords}
        if relative_e and "E" in coords and cmd!="G92":
            after["E"] += pos["E"]
        length = np.hypot(after["X"]-pos["X"],after["Y"]-pos["Y"])
        if cmd=="G1" and layer is not None and after["E"]>pos["E"] and length>0:
            entry = layers.setdefault(layer,dict(z=after["Z"],path_mm=0.,segments=[]))
            entry["path_mm"] += float(length)
            entry["segments"].append(((pos["X"],pos["Y"]),(after["X"],after["Y"])))
        pos = after
    check(bool(layers),"No extrusion found")
    return layers


def verify_3mf(folder):
    with ZipFile(folder/"complete_toolset.3mf") as package:
        doc = ET.fromstring(package.read(next(n for n in package.namelist() if n.lower().endswith(".model"))))
    ns = {"m":doc.tag[1:].split("}")[0]}
    check(doc.get("unit","millimeter")=="millimeter","Unexpected 3MF units")
    objects = {o.attrib["id"]:o for o in doc.findall(".//m:object",ns)}
    boxes=[]
    for item in doc.findall("m:build/m:item",ns):
        ob=objects[item.attrib["objectid"]]
        verts=np.array([[float(v.attrib[k]) for k in "xyz"] for v in ob.findall(".//m:vertex",ns)])
        faces=np.array([[int(t.attrib[k]) for k in ("v1","v2","v3")] for t in ob.findall(".//m:triangle",ns)])
        transform=np.array(list(map(float,item.get("transform","1 0 0 0 1 0 0 0 1 0 0 0").split()))).reshape(4,3)
        mesh=trimesh.Trimesh(vertices=verts@transform[:3]+transform[3],faces=faces)
        check(mesh.is_volume and abs(mesh.bounds[0,2])<.001,"Invalid 3MF mesh or bed placement")
        boxes.append(mesh.bounds)
    boxes.sort(key=lambda b:b[0,0])
    gaps=[float(b[0,0]-a[1,0]) for a,b in zip(boxes,boxes[1:])]
    count=len(list(folder.glob("*.stl")))
    check(len(boxes)==count and all(g>0 for g in gaps),"3MF plate layout failed")
    step=bd.import_step(folder/"complete_toolset.step")
    check(step.is_valid and len(step.solids())==count,"Combined STEP validation failed")
    return dict(objects=count,plate_gaps_mm=gaps)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT/"releases/01-gingerbread-v05")
    parser.add_argument("--cura",type=Path,required=True,help="Cura installation directory")
    parser.add_argument("--blender",type=Path,required=True)
    args=parser.parse_args()
    folder=args.out.resolve()
    report=dict(packages=verify_3mf(folder),slicer={})
    with TemporaryDirectory() as work:
        tmp=Path(work)
        subprocess.run([args.blender,"--background","--factory-startup","--python-exit-code","1","--python",
                        ROOT/"blender_intersections.py","--",folder,tmp/"bvh.json"],check=True)
        report["nonadjacent_intersecting_triangle_pairs"]=json.loads((tmp/"bvh.json").read_text())
        check(not any(report["nonadjacent_intersecting_triangle_pairs"].values()),"Intersecting STL faces")
        defs=args.cura/"share/cura/resources/definitions"
        env={**os.environ,"CURA_ENGINE_SEARCH_PATH":str(defs)}
        for file in sorted(folder.glob("*.stl")):
            settings={"roofing_layer_count":0,"flooring_layer_count":0,"layer_height":.15,"layer_height_0":.15,"machine_nozzle_size":.4,"line_width":.4,
                      "wall_line_width_0":.4,"wall_line_width_x":.4,"wall_line_count":3,"support_enable":"false",
                      "adhesion_type":"none","mesh_position_x":0,"mesh_position_y":0,"center_object":"true",
                      "magic_mesh_surface_mode":"normal","machine_center_is_zero":"true","machine_gcode_flavor":"RepRap (Marlin)"}
            command=[args.cura/"CuraEngine.exe","slice","-m4","-j",defs/"fdmprinter.def.json"]
            for k,v in settings.items():
                command.extend(["-s",f"{k}={v}"])
            command.extend(["-e0","-j",defs/"fdmextruder.def.json"])
            gcode=tmp/"inspection.gcode"
            res=subprocess.run([*command,"-l",file,"-o",gcode],env=env,capture_output=True,text=True,errors="replace")
            check(res.returncode==0,"CuraEngine failed: "+(res.stdout+res.stderr)[-3000:])
            layers=inspect_gcode(gcode)
            mesh=trimesh.load_mesh(file)
            last=layers[max(layers)]
            check(abs(last["z"]-mesh.extents[2])<=.16,"Missing top layer")
            check(sorted(layers)==list(range(max(layers)+1)),"Missing extrusion layer")
            from shapely import MultiLineString
            from inspection import section
            # Cura is asked to centre the model. Align XY midpoints of the last
            # layer to remove build-plate translation, then check every island.
            expected=section(mesh,min(last["z"]-.075,mesh.extents[2]-.0001))
            paths=MultiLineString(last["segments"])
            from shapely.affinity import translate
            eb,pb=np.array(expected.bounds),np.array(paths.bounds)
            delta=((eb[:2]+eb[2:])-(pb[:2]+pb[2:]))/2
            paths=translate(paths,*delta)
            islands=list(expected.geoms) if expected.geom_type=="MultiPolygon" else [expected]
            coverage=[p.intersection(paths.buffer(.22)).area/p.area for p in islands]
            check(min(coverage)>.65,"Top-layer toolpaths miss cutting edge or relief islands")
            report["slicer"][file.stem]=dict(layers=len(layers),last_z_mm=last["z"],top_path_mm=last["path_mm"],
                                              top_footprint_coverage_by_island=coverage)
    report["profile"]="Generic CuraEngine planar slicing, 0.4 mm nozzle, 0.15 mm layers, 3 requested walls, supports off. Coverage estimates use a 0.44 mm swept width."
    (folder/"export-audit.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()

