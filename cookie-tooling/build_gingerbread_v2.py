"""Build, validate, and render Gingerbread Man V05 v2 (1x, lipless flat-back 3+3mm embosser, 0.70mm clearance, 45°-flared handle, bow pusher)."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import build123d as bd
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.ops import polylabel, unary_union
import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from build import dimensions, mesh_checks
from fixture import check, load_svg
from inspection import new_figure, section
from render import orthographic
from solid import Boundary, cutter, offset

COLORS = ["#b97844", "#368b82", "#c99444", "#6b7c93", "#d98276"]


def simplify_region(region, tol=0.0005):
    s = region.simplify(tol, preserve_topology=True)
    check(region.boundary.hausdorff_distance(s.boundary) <= 0.00101, "Simplification deviation too large")
    return s


def build_handle(base_r=8.0, base_h=2.0, flare_h=3.0, grip_r=5.0, grip_h=40.0, segs=96):
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    base_pts = [(base_r * math.cos(a), base_r * math.sin(a)) for a in angles]
    grip_pts = [(grip_r * math.cos(a), grip_r * math.sin(a)) for a in angles]
    base_poly = Polygon(base_pts)
    grip_poly = Polygon(grip_pts)
    z_flare_top = base_h + flare_h
    z_top = z_flare_top + grip_h

    b = Boundary()
    b.flat(base_poly, 0.0)
    b.sides(base_poly, 0.0, base_h)
    for i in range(segs):
        j = (i + 1) % segs
        b.panel([
            (base_pts[i][0], base_pts[i][1], base_h),
            (base_pts[j][0], base_pts[j][1], base_h),
            (grip_pts[j][0], grip_pts[j][1], z_flare_top),
            (grip_pts[i][0], grip_pts[i][1], z_flare_top),
        ])
    b.sides(grip_poly, z_flare_top, z_top)
    b.flat(grip_poly, z_top)
    return b.finish()


def build_gingerbread_embosser_v2(backing, body_relief, bow_boss, bow_detail):
    lvl1 = unary_union([body_relief, bow_boss])
    slabs = [
        (0.0, 3.0, backing),
        (3.0, 6.0, lvl1),
        (6.0, 6.8, bow_boss),
        (6.8, 7.5, bow_detail),
    ]
    b = Boundary()
    b.flat(backing, 0.0)
    for i, (za, zb, reg) in enumerate(slabs):
        b.sides(reg, za, zb)
        if i + 1 < len(slabs):
            above = slabs[i + 1][2]
            check(reg.covers(above), f"Unsupported overhanging relief at z={zb}")
            b.flat(reg - above, zb)
        else:
            b.flat(reg, zb)
    return b.finish()


def build_bow_pusher(bow_opening, clearance=0.55, grip_r=7.0, grip_h=24.0, taper_h=3.0, shaft_h=13.0, segs=64):
    oval = offset(bow_opening, -clearance).simplify(0.0005, preserve_topology=True)
    cx, cy = bow_opening.centroid.x, bow_opening.centroid.y
    oval = shapely.affinity.translate(oval, xoff=-cx, yoff=-cy)
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    grip = Polygon([(grip_r * math.cos(a), grip_r * math.sin(a)) for a in angles])
    check(grip.contains_properly(oval), "Bow pusher shaft exceeds grip diameter")

    z_taper_top = grip_h + taper_h
    z_top = z_taper_top + shaft_h
    b = Boundary()
    b.flat(grip, 0.0)
    b.sides(grip, 0.0, grip_h)
    lower = set(grip.exterior.coords)
    for tri in shapely.constrained_delaunay_triangles(grip - oval).geoms:
        b.panel([(x, y, grip_h if (x, y) in lower else z_taper_top) for x, y in list(tri.exterior.coords)[:-1]])
    b.sides(oval, z_taper_top, z_top)
    b.flat(oval, z_top)
    return b.finish(), oval


def main():
    cfg = json.loads((ROOT / "config/gingerbread-v05.json").read_text())
    svg_path = ROOT / cfg["source_svg"]
    out = ROOT / "releases/02-gingerbread-v05"
    out.mkdir(parents=True, exist_ok=True)

    cutters, layers = load_svg(svg_path, cfg)
    main_opening = simplify_region(cutters[0][0])
    main_wall = simplify_region(cutters[0][1])
    bow_opening = simplify_region(cutters[1][0])
    bow_wall = simplify_region(cutters[1][1])

    backing = offset(simplify_region(layers[0].region), -0.25).simplify(0.0005, preserve_topology=True)
    body_relief = simplify_region(layers[1].region)
    bow_boss = simplify_region(layers[2].region)
    bow_detail = simplify_region(layers[3].region)

    measured_clearance = float(main_opening.boundary.distance(backing))
    check(abs(measured_clearance - 0.70) < 0.01, f"Unexpected clearance: {measured_clearance}")
    check(backing.contains_properly(body_relief) and backing.contains_properly(bow_boss), "Relief exceeds inset backing")

    main_spec = cfg["main_cutter"]
    bow_spec = cfg["inlays"][0]

    print("Building 01_main_cutter...", flush=True)
    solid_main = cutter(main_opening, main_wall, main_spec, 0.0)
    print("Building 02_integrated_embosser (lipless, flat back, 3+3mm body, 4.5mm bow)...", flush=True)
    solid_emb = build_gingerbread_embosser_v2(backing, body_relief, bow_boss, bow_detail)
    print("Building 03_bow_cutter...", flush=True)
    solid_bow = cutter(bow_opening, bow_wall, bow_spec, 0.0)
    print("Building 04_embosser_handle (Ø16x2 -> 45° flare -> Ø10x40)...", flush=True)
    solid_handle = build_handle(base_r=8.0, base_h=2.0, flare_h=3.0, grip_r=5.0, grip_h=40.0, segs=96)
    print("Building 05_bow_pusher (Ø14x24 -> 3mm taper -> flat bow x13)...", flush=True)
    solid_pusher, pusher_oval = build_bow_pusher(bow_opening, clearance=0.55, grip_r=7.0, grip_h=24.0, taper_h=3.0, shaft_h=13.0, segs=64)

    names = ["01_main_cutter", "02_integrated_embosser", "03_bow_cutter", "04_embosser_handle", "05_bow_pusher"]
    solids = [solid_main, solid_emb, solid_bow, solid_handle, solid_pusher]

    plate = []
    package = bd.Mesher()
    meshes = []
    parts_report = {}
    x = 0.0
    for name, solid in zip(names, solids):
        print(f"Exporting {name}...", flush=True)
        solid.label = name
        bd.export_step(solid, out / f"{name}.step")
        reopened = bd.import_step(out / f"{name}.step")
        check(len(reopened.solids()) == 1 and reopened.is_valid and abs(reopened.volume - solid.volume) < 0.001, f"STEP round-trip failed for {name}")
        bd.export_stl(solid, out / f"{name}.stl", ascii_format=False)
        mesh = trimesh.load_mesh(out / f"{name}.stl")
        parts_report[name] = mesh_checks(mesh, solid)
        meshes.append(mesh)
        box = solid.bounding_box()
        placed = solid.moved(bd.Location((x - box.min.X, -box.min.Y, 0.0)))
        placed.label = name
        x += box.size.X + 6.0
        plate.append(placed)
        package.add_shape(placed)

    plate_w = x - 6.0
    plate_h = max(s.bounding_box().size.Y for s in solids)
    check(plate_w <= 245.0 and plate_h <= 245.0, f"Plate {plate_w:.1f}x{plate_h:.1f} exceeds 245x245 mm")

    bd.export_step(bd.Compound(children=plate), out / "gingerbread_v05_v2_toolset.step")
    package.write(out / "gingerbread_v05_v2_toolset.3mf")
    reopened_plate = bd.import_step(out / "gingerbread_v05_v2_toolset.step")
    check(reopened_plate.is_valid and len(reopened_plate.solids()) == 5, "Combined STEP plate check failed")

    # Handle containment at polylabel center
    lic = polylabel(backing, tolerance=0.05)
    handle_center = (float(lic.x), float(lic.y))
    sec_h_base = section(meshes[3], 1.0)
    handle_pos = shapely.affinity.translate(sec_h_base, xoff=handle_center[0], yoff=handle_center[1])
    check(backing.contains_properly(handle_pos), "Handle base does not fit inside backing")
    handle_margin = float(backing.boundary.distance(handle_pos))

    # Bow pusher check
    sec_p_shaft = section(meshes[4], 33.5)
    bow_centered = shapely.affinity.translate(bow_opening, xoff=-bow_opening.centroid.x, yoff=-bow_opening.centroid.y)
    check(bow_centered.contains_properly(sec_p_shaft), "Bow pusher shaft exceeds bow cutter opening")
    pusher_clearance = float(bow_centered.boundary.distance(sec_p_shaft))
    check(abs(pusher_clearance - 0.55) < 0.01, f"Unexpected bow pusher clearance: {pusher_clearance}")

    # Pass-through travel check
    cutter_h = main_spec["height"]
    emb_use = meshes[1].copy()
    emb_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    handle_use = meshes[3].copy()
    handle_use.apply_translation([handle_center[0], -handle_center[1], 0.0])
    glued = trimesh.util.concatenate([emb_use, handle_use])
    cutter_use = meshes[0].copy()
    cutter_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    cutter_use.apply_translation([0.0, 0.0, cutter_h])

    travel = []
    for z_back in [7.5, 11.0, 15.0, 19.0]:
        shifted = glued.copy()
        shifted.apply_translation([0.0, 0.0, z_back])
        max_ov = 0.0
        for zs in np.linspace(0.25, cutter_h - 0.25, 12):
            c_sec = section(cutter_use, float(zs))
            a_sec = section(shifted, float(zs))
            if not c_sec.is_empty and not a_sec.is_empty:
                max_ov = max(max_ov, float(c_sec.intersection(a_sec).area))
        check(max_ov < 1e-6, f"Pass-through interference at z_back={z_back}: {max_ov}")
        travel.append(dict(embosser_back_z_mm=z_back, max_section_overlap_mm2=max_ov))

    # Preview render
    plate_meshes = []
    px = 0.0
    for m in meshes:
        pm = m.copy()
        pm.apply_translation([px - pm.bounds[0, 0], -pm.bounds[0, 1], 0.0])
        plate_meshes.append(pm)
        px += pm.extents[0] + 6.0
    fig = new_figure((12, 5))
    ax = fig.add_subplot()
    ax.imshow(orthographic(plate_meshes, COLORS, 48, -72), interpolation="lanczos")
    ax.set_axis_off()
    ax.set_facecolor("#faf8f4")
    ax.set_title("Gingerbread Man V05 v2  •  print orientation", fontsize=12)
    fig.savefig(out / "preview.png", dpi=160)

    report = {
        "source_sha256": sha256(svg_path.read_bytes()).hexdigest(),
        "plate_dimensions_mm": [plate_w, plate_h],
        "embosser_design": {
            "lipless": True,
            "flat_back": True,
            "clearance_per_side_mm": measured_clearance,
            "backing_thickness_mm": 3.0,
            "body_relief_height_mm": 3.0,
            "bow_boss_height_mm": 3.8,
            "bow_detail_height_mm": 4.5,
            "total_height_mm": 7.5,
            "handle_glue_center_cad_mm": list(handle_center),
            "handle_min_wall_margin_mm": handle_margin,
        },
        "bow_pusher_design": {
            "clearance_per_side_mm": pusher_clearance,
            "oval_dimensions_mm": dimensions(pusher_oval),
            "total_height_mm": 40.0,
        },
        "pass_through_travel": travel,
        "parts": parts_report,
    }
    (out / "validation.json").write_text(json.dumps(report, indent=2))
    print(f"Gingerbread v2 succeeded: {out} (plate {plate_w:.1f} x {plate_h:.1f} mm)")


if __name__ == "__main__":
    main()
