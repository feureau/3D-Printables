"""Export the 45 mm Reindeer R06 stamp with an open smile and larger root bevels."""
import json

import build123d as bd
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
from shapely import LineString, Polygon

import trimesh

import build_chamfered_relief as cad
from build import mesh_checks
from fixture import check, polygons
from inspection import section

PRIOR = cad.ROOT / "releases/05-nose-pocket/45mm"
OUT = cad.ROOT / "releases/06-open-smile/45mm"
RUN = .60
RISE = 1.30
EDGE_MARGIN = .08


def revised_face(detail, boss, backing):
    smile, muzzle = cad.mouth_pair(detail.difference(boss), 1)
    other = detail.difference(smile.union(muzzle))
    nose_root = boss.buffer(RUN)
    center_x = boss.centroid.x
    for shift in np.arange(0, 2.01, .05):
        def lower_chin(ring):
            return [(x, y-shift*max(0,1-(x/7)**2)**2*min(1,max(0,(-y-24)/2))) for x,y in ring.coords]
        shifted_muzzle = Polygon(lower_chin(muzzle.exterior), [lower_chin(r) for r in muzzle.interiors])
        # Clear the nose around the two open ends while retaining the chin arc.
        trimmed = shifted_muzzle.difference(boss.buffer(2 * RUN + .34))
        trimmed = trimmed.buffer(-.075, quad_segs=8).buffer(.075, quad_segs=8)
        muzzle_root = trimmed.buffer(RUN)
        if not backing.contains_properly(trimmed) or muzzle_root.intersects(other.buffer(RUN)):
            continue
        for y in np.arange(-26, -22, .025):
            xs = np.linspace(-2.45, 2.45, 49)
            arc = LineString([(center_x+x, y+.64*(x/2.45)**2) for x in xs]).buffer(.45, quad_segs=8)
            root = arc.buffer(RUN)
            if root.distance(nose_root) >= .42 and root.distance(muzzle_root) >= 2.02:
                return other.union(trimmed).union(arc), arc, trimmed, float(shift)
    raise ValueError("Could not place smile between nose and chin")


def main():
    prior_stl = PRIOR / "02_caramel_embosser_nose_pocket.stl"
    original = trimesh.load_mesh(prior_stl)
    backing, detail = cad.back_and_relief(prior_stl, 3)
    cutters = cad.ROOT / "releases/01-original/45mm"
    nose = trimesh.load_mesh(cutters / "03_red_cutter.stl")
    body = trimesh.load_mesh(cutters / "01_caramel_cutter.stl")
    insert = Polygon(section(nose, 2).interiors[0])
    opening = Polygon(section(body, 2).interiors[0])
    boss, = [p for p in polygons(detail) if p.contains(insert.representative_point())]
    artwork, smile, muzzle, shift = revised_face(detail, boss, backing)
    cad.CHAMFER_HEIGHT = RISE
    print(f"Building R06 with {shift:.2f} mm muzzle adjustment", flush=True)
    solid = cad.build_stamp(backing, artwork, 3, RUN, backing_margin=EDGE_MARGIN)
    OUT.mkdir(parents=True, exist_ok=True)
    stl = OUT / "02_caramel_embosser_r06.stl"
    step = OUT / "02_caramel_embosser_r06.step"
    bd.export_stl(solid, stl)
    bd.export_step(solid, step)
    reopened = bd.import_step(step)
    check(reopened.is_valid and len(reopened.solids()) == 1, "Invalid exported STEP")
    mesh = trimesh.load_mesh(stl)
    report = mesh_checks(mesh, solid)
    roots = list(polygons(section(mesh, 3.001)))
    tips = list(polygons(section(mesh, 4.5)))
    boss_root, smile_root, muzzle_root = [next(p for p in roots if p.covers(f.representative_point())) for f in (boss, smile, muzzle)]
    boss_tip, smile_tip = [next(p for p in tips if p.covers(f.representative_point())) for f in (boss, smile)]
    chin_gap = smile_root.distance(muzzle_root)
    nose_gap = smile_root.distance(boss_root)
    closest_face = min(boss_root.distance(p) for p in roots if p is not boss_root)
    clearance = boss_tip.boundary.distance(insert)
    check(chin_gap >= 2 and nose_gap >= .4 and closest_face > .15, "Exported facial clearance failed")
    check(boss_tip.contains_properly(insert) and abs(clearance-.15)<.002, "Nose insert clearance failed")
    check(opening.contains_properly(section(mesh, 1.5)), "Stamp does not clear cutter")
    report.update(chamfer_run_mm=RUN, chamfer_rise_mm=RISE, rim_margin_mm=EDGE_MARGIN,
                  smile_to_chin_at_root_mm=chin_gap, smile_to_nose_at_root_mm=nose_gap,
                  smile_to_nose_at_tip_mm=smile_tip.distance(boss_tip),
                  nose_to_nearest_detail_at_root_mm=closest_face,
                  nose_insert_clearance_per_side_mm=clearance, muzzle_lowering_mm=shift)
    (OUT/"validation.json").write_text(json.dumps(report, indent=2))

    for suffix in ("", "_embosser_plate"):
        cad.write_project(PRIOR/f"reindeer_45mm_r05_nose_pocket{suffix}.3mf",
                          OUT/f"reindeer_45mm_r06_open_smile{suffix}.3mf", mesh, original)
    fig, axes = plt.subplots(1, 2, figsize=(8, 4), layout="constrained")
    ax = axes[0]
    for region, color in [(opening, "#c48a4f"), (artwork, "#8c572b"), (insert, "#c93b3b")]:
        for polygon in polygons(region):
            x, y = polygon.exterior.xy
            ax.fill([-v for v in x], y, color=color)
    ax.set(aspect="equal", title="Reindeer R06")
    ax.axis("off")
    ax = axes[1]
    for part, color, label in [(original, "#b08a59", "R05"), (mesh, "#276c62", "R06")]:
        segments = trimesh.intersections.mesh_plane(part, [1, 0, 0], [.05, 0, 0])
        ax.add_collection(LineCollection(segments[:,:,[1,2]], colors=color, linewidths=1.5, label=label))
    ax.set(xlim=(-29,-17), ylim=(2.8,6.2), aspect="equal", xlabel="Position along face (mm)",
           ylabel="Height (mm)", title="Section through nose and smile")
    ax.legend()
    fig.savefig(OUT / "face-and-chamfer.png", dpi=160)
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()


