"""Build, validate, and render Reindeer V01 (Seated Rudolph) with a lipless thin embosser and 45°-flared glue-on handle."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import build123d as bd
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import PathPatch
from matplotlib.path import Path as PlotPath
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "cookie-tooling"))

from build import dimensions, mesh_checks
from fixture import NS, check, path_region, polygons
from inspection import new_figure, section
from render import orthographic
from solid import Boundary, cutter, offset

COLORS = ["#b97844", "#368b82", "#c94a44", "#6b7c93", "#d98276"]


def simplify_region(region, tol=0.0005):
    simplified = region.simplify(tol, preserve_topology=True)
    err = region.boundary.hausdorff_distance(simplified.boundary)
    check(err <= 0.00101, f"Simplification deviation too large: {err}")
    return simplified, float(err)


def bezier(ctrl, n=24):
    """Sample a quadratic or cubic Bezier curve defined by control points."""
    pts = [np.asarray(p, dtype=float) for p in ctrl]
    out = []
    for t in np.linspace(0.0, 1.0, n):
        work = pts
        while len(work) > 1:
            work = [(1.0 - t) * a + t * b for a, b in zip(work, work[1:])]
        out.append((float(work[0][0]), float(work[0][1])))
    return out


def build_simplified_detail(orig_detail, backing_s, nose_opening):
    """Build a clean, open-stroke relief (eyes, smile, round cheek/muzzle, single-stroke antlers, open paws)."""
    kept = []
    for p in polygons(orig_detail):
        cx, cy = p.centroid.x, p.centroid.y
        w = p.bounds[2] - p.bounds[0]
        if (
            (-18.0 < cy < -14.0 and p.area < 5.0)
            or (abs(cx) < 1.0 and -26.5 < cy < -23.0 and w < 10.0)
            or (abs(cx) < 1.0 and -26.0 < cy < -22.0 and w > 15.0)
        ):
            kept.append(p)
    check(len(kept) == 4, f"Expected 2 eyes + smile + cheek/muzzle from original SVG, got {len(kept)}")

    right_strokes = [
        bezier([(4.2, -10.5), (5.6, -8.2), (6.6, -5.8), (7.5, -3.5)], n=16),    # antler main stem
        bezier([(5.8, -7.8), (5.0, -6.1), (4.3, -4.4)], n=12),                 # antler inner tine
        bezier([(6.6, -6.1), (8.1, -5.6), (9.5, -4.9)], n=12),                 # antler outer tine
        bezier([(4.8, -33.2), (4.8, -37.5), (4.5, -40.8), (2.1, -41.5)], n=24),  # front leg/paw
        bezier([(8.3, -34.8), (11.2, -36.2), (11.3, -39.2), (9.3, -40.9)], n=24),  # hind paw
    ]
    strokes = []
    for pts in right_strokes:
        strokes.append(LineString(pts).buffer(0.55, cap_style="round", join_style="round", quad_segs=12))
        strokes.append(LineString([(-x, y) for x, y in pts]).buffer(0.55, cap_style="round", join_style="round", quad_segs=12))

    combined = unary_union([*kept, *strokes]).simplify(0.0005, preserve_topology=True)
    check(backing_s.contains_properly(combined), "Simplified detail relief exceeds inset backing")
    check(combined.intersection(nose_opening).area == 0.0, "Simplified detail overlaps red nose")
    check(all(len(p.interiors) == 0 for p in polygons(combined)), "Simplified detail should have zero closed holes")
    return combined


def build_lipless_embosser(
    backing,
    detail,
    backing_height=3.0,
    relief_height=3.0,
):
    check(backing.contains_properly(detail), "Detail relief exceeds backing")

    b = Boundary()
    b.flat(backing, 0.0)
    b.sides(backing, 0.0, backing_height)
    b.flat(backing - detail, backing_height)
    b.sides(detail, backing_height, backing_height + relief_height)
    b.flat(detail, backing_height + relief_height)
    return b.finish()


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


def build_nose_pusher(nose_opening_s, clearance=0.55, grip_r=5.0, grip_h=24.0, taper_h=3.0, shaft_h=13.0, segs=64):
    """Build a one-piece flat-faced oval nose pusher with an integrated round grip."""
    oval = offset(nose_opening_s, -clearance).simplify(0.0005, preserve_topology=True)
    cx, cy = nose_opening_s.centroid.x, nose_opening_s.centroid.y
    oval = shapely.affinity.translate(oval, xoff=-cx, yoff=-cy)
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    grip = Polygon([(grip_r * math.cos(a), grip_r * math.sin(a)) for a in angles])
    check(grip.contains_properly(oval), "Nose pusher oval exceeds grip diameter")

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


def render_grid(ax, meshes, elev, azim, title):
    ax.imshow(orthographic(meshes, COLORS, elev, azim), interpolation="lanczos")
    ax.set_axis_off()
    ax.set_facecolor("#faf8f4")
    ax.set_title(title, fontsize=12)


def paint_region(ax, region, color):
    for p in polygons(region):
        rings = [orient(p).exterior, *orient(p).interiors]
        paths = [PlotPath(np.array(r.coords) * [-1, 1], closed=True) for r in rings]
        ax.add_patch(PathPatch(PlotPath.make_compound_path(*paths), facecolor=color, edgecolor="none"))


def make_views(meshes, cutter_h, emb_total_h, handle_center, out):
    plate = []
    x = 0.0
    for m in meshes:
        p = m.copy()
        p.apply_translation([x - p.bounds[0, 0], -p.bounds[0, 1], 0.0])
        plate.append(p)
        x += p.extents[0] + 6.0

    fig = new_figure((12, 5))
    render_grid(fig.add_subplot(), plate, 48, -72, "Reindeer V01 Toolset  •  print orientation")
    fig.savefig(out / "preview.png", dpi=160)

    # Use-orientation assembly:
    # Cutter inverted so cutting edge is at Z=0, rim top at Z=cutter_h (15 mm).
    # Embosser inverted with flat back at Z=emb_back_z; handle sits flush on the flat back.
    emb_back_z = 3.5 + emb_total_h  # 9.5 mm above worktop (1.5 mm impression into 5 mm dough with 3 mm relief)
    cutter_use = meshes[0].copy()
    cutter_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    cutter_use.apply_translation([0.0, 0.0, cutter_h])

    emb_use = meshes[1].copy()
    emb_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    emb_use.apply_translation([0.0, 0.0, emb_back_z])

    handle_use = meshes[3].copy()
    handle_use.apply_translation([handle_center[0], -handle_center[1], emb_back_z])

    asm_meshes = [cutter_use, emb_use, handle_use]
    asm_colors = [COLORS[0], COLORS[1], COLORS[3]]

    fig = new_figure((12, 9))
    for i, (e, a, title) in enumerate([(90, -90, "Tool faces"), (0, -90, "Side"), (-85, -90, "Underside (flat)")]):
        render_grid(fig.add_subplot(2, 2, i + 1), plate, e, a, title)
    exploded = [
        cutter_use.copy(),
        emb_use.copy().apply_translation([0.0, 0.0, 10.0]),
        handle_use.copy().apply_translation([0.0, 0.0, 20.0]),
    ]
    ax4 = fig.add_subplot(2, 2, 4)
    ax4.imshow(orthographic(exploded, asm_colors, 21, -57), interpolation="lanczos")
    ax4.set_axis_off()
    ax4.set_facecolor("#faf8f4")
    ax4.set_title("Exploded  •  use orientation", fontsize=12)
    fig.savefig(out / "tool-views.png", dpi=135)

    fig = new_figure((12, 6))
    ax_left = fig.add_subplot(1, 2, 1)
    ax_left.imshow(orthographic(asm_meshes, asm_colors, 19, -65), interpolation="lanczos")
    ax_left.set_axis_off()
    ax_left.set_facecolor("#faf8f4")
    ax_left.set_title("Assembled  •  3 mm relief", fontsize=12)

    ax = fig.add_subplot(1, 2, 2)
    # Section plane X = 0 (YZ slice) shows flat back, handle flare, embosser, and cutter
    for m, color in zip(asm_meshes, asm_colors):
        segs = trimesh.intersections.mesh_plane(m, [1, 0, 0], [0, 0, 0])
        if len(segs):
            ax.add_collection(LineCollection(segs[:, :, [1, 2]], colors=color, linewidths=1.5))
    ax.autoscale()
    ax.axhline(5.0, color="#876655", ls="--", lw=0.9, label="Original dough top (5 mm)")
    ax.axhline(cutter_h, color="#4c5754", ls=":", lw=0.9, label="Cutter rim top (15 mm)")
    ax.axhline(0.0, color="#817e76", lw=1.0)
    ax.set(aspect="equal", xlabel="Y (mm)", ylabel="Height above work surface (mm)", title="Section at X = 0 (flat back & handle)")
    ax.legend(fontsize=8)
    fig.savefig(out / "assembly-section.png", dpi=150)


def main():
    svg_path = ROOT / "inputs/reindeer_v01_overlay_handoff/reindeer_v01_combined.svg"
    val_path = ROOT / "inputs/reindeer_v01_overlay_handoff/validation.json"
    out = ROOT / "releases/01-original/45mm"
    out.mkdir(exist_ok=True)

    expected = json.loads(val_path.read_text())
    svg_root = ET.parse(svg_path).getroot()
    groups = {g.attrib["id"]: g for g in svg_root.findall(NS + "g")}

    base_wall = path_region(groups["caramel_cutter"][0])
    base_opening = Polygon(base_wall.interiors[0])
    backing = path_region(groups["caramel_embosser"][0][0])
    detail = path_region(groups["caramel_embosser"][1][0])
    nose_wall = path_region(groups["red_cutter"][0])
    nose_opening = Polygon(nose_wall.interiors[0])

    # 1. Untouched 2D regression checks against validation.json
    tol = 0.002
    measured_2d = {
        "base_opening_mm": dimensions(base_opening),
        "nose_opening_mm": dimensions(nose_opening),
        "main_embosser_mm": dimensions(backing),
        "main_embosser_min_clearance_mm": float(base_opening.boundary.distance(backing)),
        "minimum_detail_to_backing_edge_mm": float(backing.boundary.distance(detail)),
        "nose_overlay_min_setback_from_base_edge_mm": float(base_opening.boundary.distance(nose_opening)),
        "nose_and_relief_overlap_mm2": float(nose_opening.intersection(detail).area),
        "minimum_wall_mm": float(base_wall.exterior.distance(base_opening)),
        "nose_minimum_wall_mm": float(nose_wall.exterior.distance(nose_opening)),
    }
    for key, val in measured_2d.items():
        np.testing.assert_allclose(val, expected[key], atol=tol, rtol=0)
    check(base_opening.contains_properly(backing), "Base opening does not contain backing")
    check(backing.contains_properly(detail), "Backing does not contain detail")
    check(base_opening.contains_properly(nose_opening), "Base opening does not contain nose overlay")

    # 2. Working contour simplification & 0.70 mm clearance inset
    base_wall_s, d_bw = simplify_region(base_wall)
    base_opening_s, d_bo = simplify_region(base_opening)
    backing_s, d_bk = simplify_region(backing)
    _, d_dt = simplify_region(detail)
    nose_wall_s, d_nw = simplify_region(nose_wall)
    nose_opening_s, d_no = simplify_region(nose_opening)

    source_clearance = 0.45
    target_clearance = 0.70
    backing_s = offset(backing_s, -(target_clearance - source_clearance))
    backing_s = backing_s.simplify(0.0005, preserve_topology=True)
    measured_clearance = float(base_opening_s.boundary.distance(backing_s))
    check(abs(measured_clearance - target_clearance) < 0.01, f"Unexpected clearance: {measured_clearance}")

    detail_s = build_simplified_detail(detail, backing_s, nose_opening_s)
    measured_detail_margin = float(backing_s.boundary.distance(detail_s))
    check(measured_detail_margin > 0.45, f"Detail margin too tight: {measured_detail_margin}")

    # 3. Cookie preview (finished-cookie orientation with simplified relief)
    fig_c, ax_c = plt.subplots(figsize=(4.2, 5.6))
    paint_region(ax_c, base_opening, "#c48a4f")
    paint_region(ax_c, detail_s, "#8c572b")
    paint_region(ax_c, nose_opening, "#c93b3b")
    ax_c.autoscale()
    ax_c.set_aspect("equal")
    ax_c.axis("off")
    ax_c.set_title("Reindeer V01 • finished-cookie orientation")
    fig_c.savefig(out / "cookie-preview.png", dpi=180, bbox_inches="tight")
    plt.close(fig_c)

    # 4. Build 4 solids
    main_spec = dict(height=15.0, wall=1.2, edge=0.6, taper_height=3.0, rim_height=3.0, rim_outer_offset_from_opening=3.0, source_wall=1.2)
    nose_spec = dict(height=10.0, wall=1.2, edge=0.6, taper_height=2.0, rim_height=3.0, rim_outer_offset_from_opening=2.0, source_wall=1.2)
    handle_center = (0.0, -20.0)
    backing_height = 3.0
    relief_height = 3.0

    print("Building 01_caramel_cutter...", flush=True)
    solid_main = cutter(base_opening_s, base_wall_s, main_spec, 0.0)
    print("Building 02_caramel_embosser (lipless, 3+3mm, flat back)...", flush=True)
    solid_emb = build_lipless_embosser(
        backing_s, detail_s, backing_height=backing_height, relief_height=relief_height,
    )
    print("Building 03_red_cutter...", flush=True)
    solid_nose = cutter(nose_opening_s, nose_wall_s, nose_spec, 0.0)
    print("Building 04_embosser_handle (Ø16x2 -> 45° flare -> Ø10x40)...", flush=True)
    solid_handle = build_handle(base_r=8.0, base_h=2.0, flare_h=3.0, grip_r=5.0, grip_h=40.0, segs=96)
    print("Building 05_red_pusher (Ø10x24 grip -> 3mm taper -> flat oval x13)...", flush=True)
    solid_pusher, pusher_oval = build_nose_pusher(nose_opening_s, clearance=0.55, grip_r=5.0, grip_h=24.0, taper_h=3.0, shaft_h=13.0, segs=64)

    names = ["01_caramel_cutter", "02_caramel_embosser", "03_red_cutter", "04_embosser_handle", "05_red_pusher"]
    solids = [solid_main, solid_emb, solid_nose, solid_handle, solid_pusher]

    # 5. Export individual STEP/STL + plate layout STEP/3MF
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

    bd.export_step(bd.Compound(children=plate), out / "reindeer_v01_toolset.step")
    package.write(out / "reindeer_v01_toolset.3mf")
    reopened_plate = bd.import_step(out / "reindeer_v01_toolset.step")
    check(reopened_plate.is_valid and len(reopened_plate.solids()) == 5, "Combined STEP plate check failed")

    # 6. Cross-section checks
    for idx, (opening_s, spec, name) in enumerate([(base_opening_s, main_spec, names[0]), (nose_opening_s, nose_spec, names[2])]):
        mesh = meshes[0 if idx == 0 else 2]
        heights = [spec["rim_height"] / 2, spec["height"] - spec["taper_height"] - 0.01,
                   spec["height"] - spec["taper_height"] / 2, spec["height"] - 0.0001]
        rows = []
        for z in heights:
            ring = section(mesh, z)
            check(isinstance(ring, Polygon) and len(ring.interiors) == 1, f"Broken cutter section for {name} at z={z}")
            actual = Polygon(ring.interiors[0])
            dev = float(actual.boundary.hausdorff_distance(opening_s.boundary))
            check(dev < tol, f"Opening deviated along blade for {name}: {dev}")
            rows.append(dict(z_mm=z, opening_max_error_mm=dev, min_wall_mm=float(ring.exterior.distance(actual))))
        check(abs(rows[-1]["min_wall_mm"] - spec["edge"]) < tol, f"Incorrect blade width for {name}")
        parts_report[name]["sections"] = rows

    # Embosser sections (plain flat back)
    sec_back = section(meshes[1], 0.2)
    check(isinstance(sec_back, Polygon) and len(sec_back.interiors) == 0, "Unexpected hole in flat back at z=0.2")
    check(backing_s.symmetric_difference(sec_back).area < 0.005, "Embosser flat-back section mismatch at z=0.2")
    sec_backing = section(meshes[1], 1.7)
    check(backing_s.symmetric_difference(sec_backing).area < 0.005, "Embosser backing section mismatch at z=1.7")
    sec_relief = section(meshes[1], backing_height + relief_height / 2)
    check(detail_s.symmetric_difference(sec_relief).area < 0.005, "Embosser relief section mismatch at z=4.5")

    # Handle sections & flat-back fit
    sec_h_base = section(meshes[3], 1.0)
    sec_h_flare = section(meshes[3], 3.5)
    sec_h_grip = section(meshes[3], 13.0)
    check(all(abs(v - 16.0) < 0.05 for v in dimensions(sec_h_base)), "Handle base section mismatch")
    check(all(abs(v - 13.0) < 0.05 for v in dimensions(sec_h_flare)), "Handle mid-flare section mismatch")
    check(all(abs(v - 10.0) < 0.05 for v in dimensions(sec_h_grip)), "Handle grip section mismatch")

    handle_positioned = shapely.affinity.translate(sec_h_base, xoff=handle_center[0], yoff=handle_center[1])
    check(backing_s.contains_properly(handle_positioned), "Handle base does not fit inside flat back")
    handle_min_wall_margin = float(backing_s.boundary.distance(handle_positioned))

    # Nose pusher sections & clearance inside red cutter
    sec_p_grip = section(meshes[4], 12.0)
    sec_p_shaft = section(meshes[4], 33.5)
    check(all(abs(v - 10.0) < 0.05 for v in dimensions(sec_p_grip)), "Nose pusher grip section mismatch")
    check(pusher_oval.symmetric_difference(sec_p_shaft).area < 0.005, "Nose pusher shaft section mismatch")
    nose_centered = shapely.affinity.translate(nose_opening_s, xoff=-nose_opening_s.centroid.x, yoff=-nose_opening_s.centroid.y)
    check(nose_centered.contains_properly(sec_p_shaft), "Nose pusher shaft exceeds red cutter opening")
    pusher_clearance = float(nose_centered.boundary.distance(sec_p_shaft))
    check(abs(pusher_clearance - 0.55) < 0.01, f"Unexpected nose pusher clearance: {pusher_clearance}")

    # Pass-through clearance across 5 axial travel positions (0..15 mm)
    # In use orientation: cutter spans Z in [0, 15]. Embosser (inverted) has flat back at Z_back.
    # Handle sits flush on the flat back at Z_back and extends upward.
    cutter_h = main_spec["height"]
    emb_total_h = backing_height + relief_height
    emb_use_mesh = meshes[1].copy()
    emb_use_mesh.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    handle_use_mesh = meshes[3].copy()
    handle_use_mesh.apply_translation([handle_center[0], -handle_center[1], 0.0])
    glued_assembly = trimesh.util.concatenate([emb_use_mesh, handle_use_mesh])
    cutter_use_mesh = meshes[0].copy()
    cutter_use_mesh.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    cutter_use_mesh.apply_translation([0.0, 0.0, cutter_h])

    travel_checks = []
    for z_back in [6.0, 9.0, 12.0, 15.0, 19.0]:
        shifted = glued_assembly.copy()
        shifted.apply_translation([0.0, 0.0, z_back])
        z_samples = np.linspace(0.25, cutter_h - 0.25, 12)
        max_overlap = 0.0
        for zs in z_samples:
            c_sec = section(cutter_use_mesh, float(zs))
            a_sec = section(shifted, float(zs))
            if not c_sec.is_empty and not a_sec.is_empty:
                max_overlap = max(max_overlap, float(c_sec.intersection(a_sec).area))
        check(max_overlap < 1e-6, f"Pass-through interference at z_back={z_back}: {max_overlap}")
        travel_checks.append(dict(embosser_back_z_mm=z_back, max_section_overlap_mm2=max_overlap))

    # 7. Engineering views
    make_views(meshes, cutter_h, emb_total_h, handle_center, out)

    report = {
        "source_sha256": sha256(svg_path.read_bytes()).hexdigest(),
        "source_2d": measured_2d,
        "simplification_max_delta_mm": {
            "caramel_wall": d_bw,
            "caramel_opening": d_bo,
            "caramel_backing": d_bk,
            "caramel_detail": d_dt,
            "red_wall": d_nw,
            "red_opening": d_no,
        },
        "embosser_design": {
            "lipless": True,
            "flat_back": True,
            "simplified_relief": True,
            "detail_islands": len(polygons(detail_s)),
            "detail_holes": 0,
            "target_clearance_per_side_mm": target_clearance,
            "measured_clearance_per_side_mm": measured_clearance,
            "detail_to_backing_edge_mm": measured_detail_margin,
            "backing_dimensions_mm": dimensions(backing_s),
            "backing_thickness_mm": backing_height,
            "relief_height_mm": relief_height,
            "total_height_mm": emb_total_h,
            "handle_glue_center_cad_mm": list(handle_center),
            "handle_min_wall_margin_mm": handle_min_wall_margin,
        },
        "handle_design": {
            "base_diameter_mm": 16.0,
            "base_height_mm": 2.0,
            "flare_height_mm": 3.0,
            "flare_angle_deg": 45.0,
            "grip_diameter_mm": 10.0,
            "grip_height_mm": 40.0,
            "total_height_mm": 45.0,
        },
        "nose_pusher_design": {
            "flat_face": True,
            "target_clearance_per_side_mm": 0.55,
            "measured_clearance_per_side_mm": pusher_clearance,
            "oval_dimensions_mm": dimensions(pusher_oval),
            "grip_diameter_mm": 10.0,
            "grip_height_mm": 24.0,
            "taper_height_mm": 3.0,
            "shaft_height_mm": 13.0,
            "total_height_mm": 40.0,
        },
        "pass_through_travel": travel_checks,
        "parts": parts_report,
    }
    (out / "validation.json").write_text(json.dumps(report, indent=2))
    print("Build and validation succeeded:", out)


if __name__ == "__main__":
    main()
