"""Build the thicker, centred smile on the 45 mm Reindeer R07 embosser."""
import json

import build123d as bd
import matplotlib.pyplot as plt
import numpy as np
from shapely import Polygon
from shapely.affinity import translate
from shapely.ops import unary_union
import trimesh

import build_chamfered_relief as cad
from build import mesh_checks
from fixture import check, polygons
from inspection import section

PRIOR = cad.ROOT / "releases/06-open-smile/45mm"
OUT = cad.ROOT / "releases/07-thicker-relief/45mm"
ROOT_RUN = .60
ROOT_RISE = 1.30
STROKE_OFFSET = .12
MIN_CHIN_ROOT = 2.02


def widen(region):
    return region.buffer(STROKE_OFFSET, quad_segs=8).simplify(.0001)


def recenter(detail, boss, backing):
    smile, muzzle = cad.mouth_pair(detail, 1)
    fixed = unary_union([widen(p) for p in polygons(detail) if p not in (boss, smile, muzzle)])
    smile = widen(smile)
    check(backing.contains_properly(fixed), "A thicker detail reaches the backing edge")

    for lowering in np.arange(0, 3.01, .05):
        def lower_chin(ring):
            return [(x, y-lowering*max(0, 1-(x/7)**2)**2*min(1,max(0,(-y-24)/2)))
                    for x,y in ring.coords]

        lowered = widen(Polygon(lower_chin(muzzle.exterior), [lower_chin(r) for r in muzzle.interiors]))
        if not backing.contains_properly(lowered) or lowered.distance(fixed) < .12:
            continue
        lo, hi = 0., 3.
        for _ in range(24):
            shift = (lo+hi)/2
            moved = translate(smile, yoff=-shift)
            if moved.distance(boss) < moved.distance(lowered):
                lo = shift
            else:
                hi = shift
        if min(moved.distance(lowered), moved.distance(boss)) >= 2.59 and moved.distance(fixed) > .50:
            return unary_union([fixed, boss, moved, lowered]), moved, lowered, shift, float(lowering)

    raise ValueError("Could not centre the thicker smile with the required clearance")


def relief_roots(art, smile, muzzle, boss, backing):
    features = polygons(art)
    outline = backing.buffer(-.08, quad_segs=8)
    smile_keepout = smile.buffer(MIN_CHIN_ROOT+.27, quad_segs=16)
    roots = []
    for feature in features:
        is_smile = feature.equals(smile)
        root = feature.buffer(.27 if is_smile else ROOT_RUN, quad_segs=16).intersection(outline)
        if feature.equals(boss) or feature.equals(muzzle):
            root = root.difference(smile_keepout)
        for neighbor in features:
            if neighbor is feature:
                continue
            distance = feature.distance(neighbor)
            if distance < 2 * ROOT_RUN + .12:
                root = root.difference(neighbor.buffer((distance+.12)/2, quad_segs=16))
        check(root.geom_type == "Polygon" and root.contains_properly(feature), "Chamfer no longer surrounds its relief")
        check(all(root.disjoint(existing) for _, existing, _ in roots), "Neighboring relief roots touch")
        roots.append((feature, root, ROOT_RISE))
    return roots


def main():
    prior_stl = PRIOR/"02_caramel_embosser_r06.stl"
    prior = trimesh.load_mesh(prior_stl)
    backing, detail = cad.back_and_relief(prior_stl, 3)
    stock = cad.ROOT/"releases/01-original/45mm"
    nose = trimesh.load_mesh(stock/"03_red_cutter.stl")
    body = trimesh.load_mesh(stock/"01_caramel_cutter.stl")
    insert = Polygon(section(nose, 2).interiors[0])
    opening = Polygon(section(body, 2).interiors[0])
    boss, = [p for p in polygons(detail) if p.contains(insert.representative_point())]
    art, smile, muzzle, shift, lowering = recenter(detail, boss, backing)
    print(f"Centred smile {shift:.3f} mm lower, chin relief {lowering:.3f} mm lower", flush=True)
    cad.CHAMFER_HEIGHT = ROOT_RISE
    solid = cad.build_stamp_from_roots(backing, 3, relief_roots(art, smile, muzzle, boss, backing))
    OUT.mkdir(parents=True, exist_ok=True)
    stl = OUT/"02_caramel_embosser_r07.stl"
    step = OUT/"02_caramel_embosser_r07.step"
    bd.export_stl(solid, stl)
    bd.export_step(solid, step)
    reopened = bd.import_step(step)
    check(reopened.is_valid and len(reopened.solids()) == 1, "Invalid exported STEP")
    mesh = trimesh.load_mesh(stl)
    report = mesh_checks(mesh, solid)
    for height, key in [(3.001,"root"), (4.5,"face")]:
        pieces = polygons(section(mesh, height))
        new_nose, new_smile, new_muzzle = [next(p for p in pieces if p.covers(f.representative_point()))
                                             for f in (boss, smile, muzzle)]
        gap_nose = new_smile.distance(new_nose)
        gap_chin = new_smile.distance(new_muzzle)
        check(abs(gap_nose-gap_chin)<.025 and min(gap_nose,gap_chin)>=2, f"Unbalanced {key} gaps")
        report[f"smile_clearances_at_{key}_mm"] = {"nose":gap_nose,"muzzle":gap_chin}
    clearance = new_nose.boundary.distance(insert)
    check(new_nose.contains_properly(insert) and abs(clearance-.15)<.002, "Nose insert clearance failed")
    check(opening.contains_properly(section(mesh, 1.5)), "Stamp does not clear the main cutter")
    report.update(stroke_width_increase_mm=2*STROKE_OFFSET, smile_lowered_mm=shift,
                  lower_muzzle_max_displacement_mm=lowering, nose_insert_clearance_per_side_mm=clearance,
                  max_chamfer_run_mm=ROOT_RUN, smile_chamfer_run_mm=.27, chamfer_rise_mm=ROOT_RISE)
    (OUT/"validation.json").write_text(json.dumps(report, indent=2))
    for suffix in ("", "_embosser_plate"):
        cad.write_project(PRIOR/f"reindeer_45mm_r06_open_smile{suffix}.3mf",
                          OUT/f"reindeer_45mm_r07_thicker_relief{suffix}.3mf", mesh, prior)
    fig, axes = plt.subplots(1, 2, figsize=(8, 5), layout="constrained")
    for ax, drawing, title in zip(axes, (detail, art), ("Revision 06", "Revision 07")):
        for region, color in [(opening, "#c48a4f"), (drawing, "#8c572b"), (insert, "#c93b3b")]:
            for p in polygons(region):
                x,y = p.exterior.xy
                ax.fill([-v for v in x], y, color=color)
        ax.set(aspect="equal",title=title)
        ax.axis("off")
    fig.savefig(OUT/"face-comparison.png",dpi=160)
    print(json.dumps(report,indent=2),flush=True)


if __name__ == "__main__":
    main()



