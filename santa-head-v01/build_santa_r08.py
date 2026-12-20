"""Build Santa R07 from the approved R06 manufacturing geometry."""
import json
import shutil
import shapely
import trimesh
import build_santa as santa
import build_orca_project as orca

OLD = santa.OUT
OUT = OLD.parent / "08-tapered-relief"




def build_stamp(backing, transitions, bosses, relief):
    lower = santa.build_stamp_from_roots(backing, 3, transitions, [2.65]*len(transitions))
    parts = []
    for feature, _, _ in transitions:
        tip = feature.buffer(-.45).simplify(.002)
        assert not tip.is_empty and feature.contains_properly(tip)
        boundary = santa.Boundary()
        boundary.flat(feature, 5.6)
        boundary.sides(feature, 5.6, 5.65)
        upper = set(map(tuple, shapely.get_coordinates(tip)))
        for tri in shapely.constrained_delaunay_triangles(feature-tip).geoms:
            boundary.panel([(x,y,6 if (x,y) in upper else 5.65)
                            for x,y in list(tri.exterior.coords)[:-1]])
        boundary.flat(tip, 6)
        parts.append(boundary.finish())
    for boss in bosses.values():
        boundary = santa.Boundary()
        boundary.flat(boss, 5.4)
        boundary.sides(boss, 5.4, 6.5)
        boundary.flat(boss, 6.5)
        parts.append(boundary.finish())
    return lower.fuse(*parts)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cfg = json.loads(santa.CONFIG.read_text())
    cuts, walls, backing, relief, bosses = santa.read_manufacturing()
    joined = relief.union(shapely.union_all(list(bosses.values())))
    transitions, _ = santa.chamfer_transitions(backing, joined, cfg["embosser"])
    stamp = build_stamp(backing, transitions, bosses, relief)
    opening = cuts[0]
    spec = {**cfg["cutter"], **cfg["base_cutter"], "wall":1.6, "rim_outer_offset_from_opening":3.2}
    spec["source_wall"] = 1.6
    cutter = santa.cutter(opening, opening.buffer(1.6).simplify(.002), spec, 0)
    result = {}
    for name, tool in [("01_base_cutter",cutter),("02_base_embosser",stamp)]:
        print(name,flush=True)
        assert tool.is_valid and len(tool.solids()) == 1
        step = OUT/(name+".step")
        santa.bd.export_step(tool, step)
        santa.bd.export_stl(tool, step.with_suffix(".stl"), tolerance=.001)
        check = santa.bd.import_step(step)
        assert check.is_valid and len(check.solids()) == 1
        mesh = trimesh.load_mesh(step.with_suffix(".stl"))
        result[name] = santa.mesh_checks(mesh,check)
        if name.startswith("01"):
            for z in (1,4,14.99):
                bore, = santa.section(mesh,z).interiors
                santa.planar_delta(santa.Polygon(bore),opening)
        else:
            santa.planar_delta(santa.section(mesh,5.63),joined)
            santa.planar_delta(santa.section(mesh,6.49),shapely.union_all(list(bosses.values())))
            assert abs(mesh.bounds[1,2]-6.5)<.001
            tips = santa.section(mesh,5.99).difference(shapely.union_all(list(bosses.values())))
            assert not tips.is_empty
            santa.orthographic([mesh],["#468296"],74,-89).save(OUT/"stamp-contact-face.png")
    for src in OLD.glob("0*.*"):
        if src.name[:2] not in ("01","02") and src.suffix in (".stl",".step"):
            shutil.copyfile(src,OUT/src.name)
    result.update(tip_taper_rise_mm=.35,tip_taper_run_mm=.45,rim_offset_mm=3.2,wall_mm=1.6,
                  pocket_depth_mm=1.5,insert_clearance_mm=[
                      p.boundary.distance(c) for p,c in zip(bosses.values(),cuts[1:])])
    (OUT/"geometry-validation.json").write_text(json.dumps(result,indent=2))
    orca.OUT=OUT
    orca.TARGET=OUT/"santa_60mm_r08_vyper.3mf"
    orca.overrides=dict(layer_height="0.15",brim_width="8",brim_type="outer_only",brim_object_gap="0.1",raft_layers="0")
    orca.main()

if __name__ == "__main__":
    main()

