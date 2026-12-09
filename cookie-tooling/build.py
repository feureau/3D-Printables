"""Build a cookie toolset. Run from any directory; see README for examples."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

import build123d as bd
import numpy as np
import trimesh
from shapely import Polygon

from fixture import load_svg, configure_geometry, check
from solid import cutter, embosser, offset

ROOT = Path(__file__).resolve().parent


def dimensions(region):
    x,y,X,Y = region.bounds
    return [X-x,Y-y]


def source_checks(cfg, cutters, layers):
    tol = cfg["validation"]["planar_regression_tolerance"]
    opening,wall = cutters[0]
    backing = layers[0].region
    es = cfg["embosser"]
    check(opening.contains_properly(backing), "Backing interferes with the main cutter")
    clearance = opening.boundary.distance(backing)
    check(abs(clearance-es["clearance_per_side"]) <= tol, "Backing clearance differs from nominal")
    check(abs(layers[0].end-es["backing"]) < 1e-8, "Backing thickness mismatch")
    check(abs(es["guide_length"]+es["backing"]-es["backing_face_to_stop"]) < 1e-8, "Inconsistent stop stack")
    face_height = cfg["main_cutter"]["height"]-es["backing_face_to_stop"]
    gap = face_height-cfg["dough"]["base_thickness"]
    check(abs(gap-cfg["dough"]["backing_gap"]) < 1e-8, "Stop does not give configured dough gap")
    by_name = {l.name:l for l in layers}
    for name,key in cfg.get("relief_parameter_map",{}).items():
        check(abs(by_name[name].end-es[key]) < 1e-8, "Relief configuration disagrees with SVG")
    for i,layer in enumerate(layers[1:],1):
        for peer in layers[:i]:
            if max(layer.start,peer.start)<min(layer.end,peer.end):
                check(layer.region.intersection(peer.region).area < 1e-12,"Overlapping relief footprints")
    inlays = []
    for spec,(insert,sw) in zip(cfg["inlays"],cutters[1:]):
        boss = by_name[spec["boss_group_id"]].region
        clearance_i = boss.boundary.distance(insert)
        check(boss.contains_properly(insert) and abs(clearance_i-spec["clearance_per_side"])<=tol,"Inlay fit mismatch")
        inlays.append(dict(opening_mm=dimensions(insert),boss_mm=dimensions(boss),clearance_mm=clearance_i))
    return dict(main_opening_mm=dimensions(opening),backing_mm=dimensions(backing),backing_clearance_mm=clearance,
                source_wall_min_mm=[Polygon(w.exterior).boundary.distance(o) for o,w in cutters],inlays=inlays,
                backing_face_above_surface_mm=face_height,impressions_mm={l.name:l.end-es["backing"]-gap for l in layers[1:]})


def mesh_checks(mesh, solid):
    from scipy.sparse.csgraph import connected_components
    from scipy.sparse import coo_matrix
    n = len(mesh.faces)
    pairs = mesh.face_adjacency.T
    graph = coo_matrix((np.ones(len(pairs[0])),pairs),shape=(n,n))
    components = connected_components(graph,directed=False,return_labels=False)
    edge_counts = np.bincount(mesh.edges_unique_inverse)
    check(mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0 and components==1
          and np.all(edge_counts==2) and mesh.area_faces.min()>0,"STL topology check failed")
    check(abs(mesh.volume-solid.volume)<0.001*solid.volume,"CAD and STL volumes disagree")
    return dict(valid_cad=solid.is_valid,watertight=mesh.is_watertight,consistent_winding=mesh.is_winding_consistent,
                components=int(components),triangles=n,cad_volume_mm3=solid.volume,mesh_volume_mm3=float(mesh.volume),
                dimensions_mm=mesh.extents.tolist())


def build(config, root, out):
    cfg = json.loads(config.read_text())
    check(cfg["units"]=="mm" and cfg["schema_version"]==1,"Unsupported config")
    svg = root/cfg["source_svg"]
    cutters,layers = load_svg(svg,cfg)
    cutters,layers = configure_geometry(cutters,layers,cfg)
    report = dict(source_sha256=sha256(svg.read_bytes()).hexdigest(),source=source_checks(cfg,cutters,layers))
    main,es = cfg["main_cutter"], cfg["embosser"]
    comp = cfg["print_assumptions"]["xy_compensation"]
    specs = [main,*cfg["inlays"]]
    print("Building cutter solids",flush=True)
    solids = [cutter(*pair,spec,comp) for pair,spec in zip(cutters,specs)]
    flange = offset(cutters[0][0],es["flange_outer_offset_from_opening"])
    solids.insert(1,embosser(flange,layers,es))
    names = [main["group_id"],es["group_id"],*[s["group_id"] for s in specs[1:]]]
    check(all(re.fullmatch(r"[A-Za-z0-9_-]+",n) for n in names),"Unsafe output name")
    names = [f"{i:02d}_{n}" for i,n in enumerate(names,1)]
    plate = []
    package = bd.Mesher()
    meshes = []
    x = 0
    report["parts"] = {}
    for name,solid in zip(names,solids):
        print(f"Exporting {name}",flush=True)
        solid.label = name
        bd.export_step(solid,out/(name+".step"))
        reopened = bd.import_step(out/(name+".step"))
        check(len(reopened.solids())==1 and reopened.is_valid and abs(reopened.volume-solid.volume)<0.001,"STEP round-trip failed")
        bd.export_stl(solid,out/(name+".stl"),ascii_format=False)
        mesh = trimesh.load_mesh(out/(name+".stl"))
        report["parts"][name] = mesh_checks(mesh,solid)
        meshes.append(mesh)
        box = solid.bounding_box()
        placed = solid.moved(bd.Location((x-box.min.X, -box.min.Y, 0)))
        placed.label = name
        x += box.size.X+6
        plate.append(placed)
        package.add_shape(placed)
    bd.export_step(bd.Compound(children=plate),out/"complete_toolset.step")
    package.write(out/"complete_toolset.3mf")
    from inspection import inspect_build
    inspect_build(cfg,cutters,layers,names,meshes,report,out)
    (out/"validation.json").write_text(json.dumps(report,indent=2))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config",type=Path,nargs="?",default=ROOT/"config/gingerbread-v05.json")
    parser.add_argument("--root",type=Path,default=ROOT,help="base directory for source_svg")
    parser.add_argument("--out",type=Path,default=ROOT/"releases/01-gingerbread-v05")
    args = parser.parse_args()
    args.out.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=args.out.parent) as folder:
        tmp = Path(folder)
        build(args.config,args.root,tmp)
        args.out.mkdir(exist_ok=True)
        for file in tmp.iterdir():
            # Copy into a sibling file to inherit the output directory permissions.
            from tempfile import NamedTemporaryFile
            with NamedTemporaryFile(dir=args.out, delete=False) as dest, file.open("rb") as src:
                shutil.copyfileobj(src,dest)
            Path(dest.name).replace(args.out/file.name)
    print(args.out)


if __name__=="__main__":
    main()


