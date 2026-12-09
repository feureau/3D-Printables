"""Build the 45 mm R05 nose-pocket embosser from the verified R04 geometry."""
import json

import build123d as bd
import matplotlib.pyplot as plt
from shapely import Polygon
import trimesh

import build_chamfered_relief as chamfer
from build import mesh_checks
from fixture import check, polygons
from inspection import section

ROOT = chamfer.ROOT
PREVIOUS = ROOT / "releases/04-larger-chamfer/45mm"
OUT = ROOT / "releases/05-nose-pocket/45mm"
BACKING_HEIGHT = 3.0
INSERT_CLEARANCE = 0.15
NOSE_ROOT_RUN = 0.08
NOSE_ROOT_RISE = 0.25


def main():
    prior = PREVIOUS / "02_caramel_embosser.stl"
    backing, detail = chamfer.back_and_relief(prior, BACKING_HEIGHT)
    cutters = ROOT / "releases/01-original/45mm"
    nose = trimesh.load_mesh(cutters / "03_red_cutter.stl")
    body = trimesh.load_mesh(cutters / "01_caramel_cutter.stl")
    insert = Polygon(section(nose, 2).interiors[0]).simplify(.0001)
    opening = Polygon(section(body, 2).interiors[0])
    boss = insert.buffer(INSERT_CLEARANCE, quad_segs=8).simplify(.0001)
    _, muzzle = chamfer.mouth_pair(detail, 1)
    # Shorten the two tips so the widened muzzle root clears the nose boss.
    muzzle_clearance = .60
    shortened = muzzle.difference(boss.buffer(muzzle_clearance, quad_segs=8))
    shortened = shortened.buffer(-.08, quad_segs=8).buffer(.08, quad_segs=8)
    detail = detail.difference(muzzle).union(shortened)
    chamfer.CHAMFER_HEIGHT = 0.70
    print("Building the combined face relief and nose boss", flush=True)
    solid = chamfer.build_stamp(backing, detail, BACKING_HEIGHT, .35,
                               extra_relief=(boss, NOSE_ROOT_RUN, NOSE_ROOT_RISE))
    OUT.mkdir(parents=True, exist_ok=True)
    stl = OUT / "02_caramel_embosser_nose_pocket.stl"
    step = OUT / "02_caramel_embosser_nose_pocket.step"
    bd.export_stl(solid, stl)
    bd.export_step(solid, step)
    reopened = bd.import_step(step)
    check(reopened.is_valid and len(reopened.solids()) == 1, "Invalid exported STEP")
    mesh = trimesh.load_mesh(stl)
    report = mesh_checks(mesh, solid)
    lower_section = section(mesh, 3.001)
    upper_section = section(mesh, 4.5)
    lower_boss, = [p for p in polygons(lower_section) if p.contains(insert.representative_point())]
    upper_boss, = [p for p in polygons(upper_section) if p.contains(insert.representative_point())]
    smile, muzzle = chamfer.mouth_pair(lower_section.difference(lower_boss), 1)
    root_gap = smile.distance(muzzle)
    clearance = upper_boss.boundary.distance(insert)
    root_to_details = lower_boss.distance(lower_section.difference(lower_boss))
    check(upper_boss.contains_properly(insert) and abs(clearance-INSERT_CLEARANCE)<.002, "Nose insert fit failed")
    check(opening.contains_properly(section(mesh, 1.5)), "Stamp does not pass through main opening")
    check(root_gap >= 2 and root_to_details > 0, "Root gap failed")
    check(abs(mesh.bounds[1, 2]-6)<.001, "Unexpected stamp height")
    report.update(nose_opening_mm=[insert.bounds[2]-insert.bounds[0], insert.bounds[3]-insert.bounds[1]], nose_clearance_per_side_mm=clearance,
                  minimum_nose_root_to_face_relief_mm=root_to_details,
                  smile_to_muzzle_at_root_mm=root_gap, nose_root_chamfer_run_mm=NOSE_ROOT_RUN,
                  nose_root_chamfer_rise_mm=NOSE_ROOT_RISE, relief_projection_mm=3,
                  intended_impression_depth_mm=1.5, intended_dough_thickness_mm=5)
    (OUT / "validation.json").write_text(json.dumps(report, indent=2))
    for original_name, new_name in [
        ("reindeer_45mm_r04_solid_embosser.3mf", "reindeer_45mm_r05_nose_pocket.3mf"),
        ("reindeer_45mm_r04_solid_embosser_onlyembosser.3mf", "reindeer_45mm_r05_nose_pocket_embosser_plate.3mf"),
    ]:
        chamfer.write_project(PREVIOUS / original_name, OUT / new_name, mesh, trimesh.load_mesh(prior))

    fig, ax = plt.subplots(figsize=(4.5, 5.5))
    for region, color in [(opening, "#c48a4f"), (detail, "#8c572b"), (upper_boss, "#8c572b"), (insert, "#c93b3b")]:
        for piece in polygons(region):
            x, y = piece.exterior.xy
            ax.fill([-v for v in x], y, color=color)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Reindeer R05 · red nose seated in pocket")
    fig.savefig(OUT / "cookie-preview.png", dpi=150, bbox_inches="tight")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()

