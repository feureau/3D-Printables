"""Build Santa R07 from the approved R06 manufacturing geometry."""
import json
import shutil
import shapely
import trimesh
import build_santa as santa
import build_orca_project as orca

OLD = santa.OUT
OUT = OLD.parent / "07-scoring-edges"
EDGE_HEIGHT = .2
LAND = .55
BEVEL = .30

def build_stamp(backing, transitions, bosses, relief):
    lower = santa.build_stamp_from_roots(backing, 3, transitions)
    raised = []
    for boss in bosses.values():
        inner = boss.buffer(-LAND).simplify(.002)
        floor = boss.buffer(-LAND-BEVEL).simplify(.002)
        assert all(p.geom_type == "Polygon" and not p.interiors for p in (inner, floor))
        assert boss.contains_properly(inner) and inner.contains_properly(floor)
        b = santa.Boundary()
        b.flat(boss, 5.75)
        b.sides(boss, 5.75, 6.7)
        b.flat(boss-inner, 6.7)
        upper = set(inner.exterior.coords)
        for tri in shapely.constrained_delaunay_triangles(inner-floor).geoms:
            b.panel([(x,y,6.7 if (x,y) in upper else 6.5) for x,y in list(tri.exterior.coords)[:-1]])
        b.flat(floor, 6.5)
        # Ease the rim down to the pocket face where the existing grooves enter.
        rim = b.finish()
        for p in santa.polygons(relief.intersection(boss.buffer(.12))):
            if p.is_empty or p.area < .001:
                continue
            notch = p.buffer(.12).simplify(.003)
            cut = santa.Boundary()
            cut.flat(notch, 6.5)
            cut.sides(notch, 6.5, 7)
            cut.flat(notch, 7)
            rim = rim.cut(cut.finish())
        raised.append(rim)
    return lower.fuse(*raised)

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
            santa.planar_delta(santa.section(mesh,5.99),joined)
            santa.planar_delta(santa.section(mesh,6.49),shapely.union_all(list(bosses.values())))
            edge = santa.section(mesh,6.69)
            assert edge.area>0 and edge.area < sum(p.area for p in bosses.values())*.6
            assert abs(mesh.bounds[1,2]-6.7)<.001
            santa.orthographic([mesh],["#468296"],74,-89).save(OUT/"stamp-contact-face.png")
    for src in OLD.glob("0*.*"):
        if src.name[:2] not in ("01","02") and src.suffix in (".stl",".step"):
            shutil.copyfile(src,OUT/src.name)
    result.update(edge_height_mm=EDGE_HEIGHT,land_mm=LAND,rim_offset_mm=3.2,wall_mm=1.6,
                  pocket_depth_mm=1.5,score_depth_mm=1.7,insert_clearance_mm=[
                      p.boundary.distance(c) for p,c in zip(bosses.values(),cuts[1:])])
    (OUT/"geometry-validation.json").write_text(json.dumps(result,indent=2))
    orca.OUT=OUT
    orca.TARGET=OUT/"santa_60mm_r07_vyper.3mf"
    orca.overrides=dict(layer_height="0.15",brim_width="8",brim_type="outer_only",brim_object_gap="0.1",raft_layers="0")
    orca.main()

if __name__ == "__main__":
    main()
