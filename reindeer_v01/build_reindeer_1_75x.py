"""Build, validate, and render 1.75x medium Reindeer V01 (Seated Rudolph) using the full original detailed artwork."""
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
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "cookie-tooling"))

from build import dimensions, mesh_checks
from fixture import NS, check, path_region, polygons
from inspection import new_figure, section
from render import orthographic
from solid import Boundary, cutter, offset

COLORS = ["#b97844", "#368b82", "#c94a44", "#6b7c93", "#d98276"]


def build_lipless_embosser(backing, detail, backing_height=3.0, relief_height=3.0):
    check(backing.contains_properly(detail), "Detail relief exceeds backing")
    b = Boundary()
    b.flat(backing, 0.0)
    b.sides(backing, 0.0, backing_height)
    b.flat(backing - detail, backing_height)
    b.sides(detail, backing_height, backing_height + relief_height)
    b.flat(detail, backing_height + relief_height)
    return b.finish()


def build_handle(base_r=11.0, base_h=2.5, flare_h=4.0, grip_r=7.0, grip_h=40.0, segs=96):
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


def build_nose_pusher(nose_opening_175, clearance=0.60, grip_r=7.0, grip_h=24.0, taper_h=3.0, shaft_h=13.0, segs=64):
    """One-piece flat-faced oval nose ejector printed handle-down at Z=0."""
    oval = offset(nose_opening_175, -clearance).simplify(0.001, preserve_topology=True)
    cx, cy = nose_opening_175.centroid.x, nose_opening_175.centroid.y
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
    render_grid(fig.add_subplot(), plate, 48, -72, "Reindeer V01 1.75x Toolset  •  print orientation")
    fig.savefig(out / "preview.png", dpi=160)

    emb_back_z = 3.5 + emb_total_h  # 9.5 mm above worktop (1.5 mm impression into 5 mm dough)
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
        emb_use.copy().apply_translation([0.0, 0.0, 12.0]),
        handle_use.copy().apply_translation([0.0, 0.0, 24.0]),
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
    ax_left.set_title("Assembled 1.75x  •  original detailed relief", fontsize=12)

    ax = fig.add_subplot(1, 2, 2)
    for m, color in zip(asm_meshes, asm_colors):
        segs = trimesh.intersections.mesh_plane(m, [1, 0, 0], [0, 0, 0])
        if len(segs):
            ax.add_collection(LineCollection(segs[:, :, [1, 2]], colors=color, linewidths=1.5))
    ax.autoscale()
    ax.axhline(5.0, color="#876655", ls="--", lw=0.9, label="Original dough top (5 mm)")
    ax.axhline(cutter_h, color="#4c5754", ls=":", lw=0.9, label=f"Cutter rim top ({cutter_h:.0f} mm)")
    ax.axhline(0.0, color="#817e76", lw=1.0)
    ax.set(aspect="equal", xlabel="Y (mm)", ylabel="Height above work surface (mm)", title="Section at X = 0 (flat back & handle)")
    ax.legend(fontsize=8)
    fig.savefig(out / "assembly-section.png", dpi=150)


def main():
    svg_path = ROOT / "inputs/reindeer_v01_overlay_handoff/reindeer_v01_combined.svg"
    out = ROOT / "releases/01-original/78p75mm"
    out.mkdir(exist_ok=True)

    svg_root = ET.parse(svg_path).getroot()
    groups = {g.attrib["id"]: g for g in svg_root.findall(NS + "g")}

    base_wall_1x = path_region(groups["caramel_cutter"][0])
    base_opening_1x = Polygon(base_wall_1x.interiors[0])
    detail_1x = path_region(groups["caramel_embosser"][1][0])
    nose_wall_1x = path_region(groups["red_cutter"][0])
    nose_opening_1x = Polygon(nose_wall_1x.interiors[0])

    # 1. Scale 1.75x in XY and simplify
    scale_xy = 1.75
    base_opening_175 = shapely.affinity.scale(base_opening_1x, xfact=scale_xy, yfact=scale_xy, origin=(0, 0)).simplify(0.001, preserve_topology=True)
    detail_175 = shapely.affinity.scale(detail_1x, xfact=scale_xy, yfact=scale_xy, origin=(0, 0)).simplify(0.001, preserve_topology=True)
    nose_opening_175 = shapely.affinity.scale(nose_opening_1x, xfact=scale_xy, yfact=scale_xy, origin=(0, 0)).simplify(0.001, preserve_topology=True)

    main_wall_t = 1.4
    nose_wall_t = 1.2
    base_wall_175 = offset(base_opening_175, main_wall_t).simplify(0.001, preserve_topology=True) - base_opening_175
    nose_wall_175 = offset(nose_opening_175, nose_wall_t).simplify(0.001, preserve_topology=True) - nose_opening_175

    clearance_175 = 0.75
    backing_175 = offset(base_opening_175, -clearance_175).simplify(0.001, preserve_topology=True)
    measured_clearance = float(base_opening_175.boundary.distance(backing_175))
    measured_detail_margin = float(backing_175.boundary.distance(detail_175))
    check(abs(measured_clearance - clearance_175) < 0.01, f"Unexpected 1.75x clearance: {measured_clearance}")
    check(backing_175.contains_properly(detail_175), "Original 1.75x detail exceeds backing")
    check(detail_175.intersection(nose_opening_175).area == 0.0, "Detail overlaps nose overlay")

    # 2. Cookie preview (finished-cookie orientation)
    fig_c, ax_c = plt.subplots(figsize=(4.2, 5.6))
    paint_region(ax_c, base_opening_175, "#c48a4f")
    paint_region(ax_c, detail_175, "#8c572b")
    paint_region(ax_c, nose_opening_175, "#c93b3b")
    ax_c.autoscale()
    ax_c.set_aspect("equal")
    ax_c.axis("off")
    ax_c.set_title("Reindeer V01 1.75x • original detailed artwork")
    fig_c.savefig(out / "cookie-preview.png", dpi=180, bbox_inches="tight")
    plt.close(fig_c)

    # 3. Build 5 solids
    main_spec = dict(height=16.0, wall=main_wall_t, edge=0.6, taper_height=3.0, rim_height=3.5, rim_outer_offset_from_opening=3.5, source_wall=main_wall_t)
    nose_spec = dict(height=10.0, wall=nose_wall_t, edge=0.6, taper_height=2.0, rim_height=3.0, rim_outer_offset_from_opening=2.5, source_wall=nose_wall_t)
    handle_center = (0.0, -35.0)
    backing_height = 3.0
    relief_height = 3.0

    print("Building 01_caramel_cutter (1.75x)...", flush=True)
    solid_main = cutter(base_opening_175, base_wall_175, main_spec, 0.0)
    print("Building 02_caramel_embosser (1.75x original detail, lipless 3+3mm, flat back)...", flush=True)
    solid_emb = build_lipless_embosser(backing_175, detail_175, backing_height=backing_height, relief_height=relief_height)
    print("Building 03_red_cutter (1.75x)...", flush=True)
    solid_nose = cutter(nose_opening_175, nose_wall_175, nose_spec, 0.0)
    print("Building 04_embosser_handle (Ø22x2.5 -> 45° flare -> Ø14x40)...", flush=True)
    solid_handle = build_handle(base_r=11.0, base_h=2.5, flare_h=4.0, grip_r=7.0, grip_h=40.0, segs=96)
    print("Building 05_red_pusher (Ø14x24 grip -> 3mm taper -> flat oval x13)...", flush=True)
    solid_pusher, pusher_oval = build_nose_pusher(
        nose_opening_175, clearance=0.60, grip_r=7.0, grip_h=24.0, taper_h=3.0, shaft_h=13.0, segs=64,
    )

    names = ["01_caramel_cutter", "02_caramel_embosser", "03_red_cutter", "04_embosser_handle", "05_red_pusher"]
    solids = [solid_main, solid_emb, solid_nose, solid_handle, solid_pusher]

    # 4. Export individual STEP/STL + single-row plate layout STEP/3MF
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
    check(plate_w <= 245.0 and plate_h <= 245.0, f"Plate {plate_w:.1f}x{plate_h:.1f} exceeds 245x245 mm Vyper bed")

    bd.export_step(bd.Compound(children=plate), out / "reindeer_v01_1_75x_toolset.step")
    package.write(out / "reindeer_v01_1_75x_toolset.3mf")
    reopened_plate = bd.import_step(out / "reindeer_v01_1_75x_toolset.step")
    check(reopened_plate.is_valid and len(reopened_plate.solids()) == 5, "Combined STEP plate check failed")

    # 5. Cross-section checks
    tol = 0.002
    for idx, (opening_s, spec, name) in enumerate([(base_opening_175, main_spec, names[0]), (nose_opening_175, nose_spec, names[2])]):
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

    sec_back = section(meshes[1], 0.2)
    check(isinstance(sec_back, Polygon) and len(sec_back.interiors) == 0, "Unexpected hole in flat back at z=0.2")
    check(backing_175.symmetric_difference(sec_back).area < 0.01, "Embosser flat-back section mismatch at z=0.2")
    sec_backing = section(meshes[1], 1.7)
    check(backing_175.symmetric_difference(sec_backing).area < 0.01, "Embosser backing section mismatch at z=1.7")
    sec_relief = section(meshes[1], 4.5)
    check(detail_175.symmetric_difference(sec_relief).area < 0.01, "Embosser relief section mismatch at z=4.5")

    sec_h_base = section(meshes[3], 1.25)
    sec_h_flare = section(meshes[3], 4.5)
    sec_h_grip = section(meshes[3], 25.0)
    check(all(abs(v - 22.0) < 0.05 for v in dimensions(sec_h_base)), "Handle base section mismatch")
    check(all(abs(v - 18.0) < 0.05 for v in dimensions(sec_h_flare)), "Handle mid-flare section mismatch")
    check(all(abs(v - 14.0) < 0.05 for v in dimensions(sec_h_grip)), "Handle grip section mismatch")

    handle_positioned = shapely.affinity.translate(sec_h_base, xoff=handle_center[0], yoff=handle_center[1])
    check(backing_175.contains_properly(handle_positioned), "Handle base does not fit inside flat back")
    handle_min_wall_margin = float(backing_175.boundary.distance(handle_positioned))

    sec_p_grip = section(meshes[4], 12.0)
    sec_p_shaft = section(meshes[4], 33.5)
    check(all(abs(v - 14.0) < 0.05 for v in dimensions(sec_p_grip)), "Nose pusher grip section mismatch")
    check(pusher_oval.symmetric_difference(sec_p_shaft).area < 0.01, "Nose pusher shaft section mismatch")
    nose_centered = shapely.affinity.translate(nose_opening_175, xoff=-nose_opening_175.centroid.x, yoff=-nose_opening_175.centroid.y)
    check(nose_centered.contains_properly(sec_p_shaft), "Nose pusher shaft exceeds red cutter opening")
    pusher_clearance = float(nose_centered.boundary.distance(sec_p_shaft))
    check(abs(pusher_clearance - 0.60) < 0.01, f"Unexpected nose pusher clearance: {pusher_clearance}")

    # Pass-through travel check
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
    for z_back in [6.0, 9.5, 13.0, 16.5, 20.0]:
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

    make_views(meshes, cutter_h, emb_total_h, handle_center, out)

    report = {
        "source_sha256": sha256(svg_path.read_bytes()).hexdigest(),
        "scale_xy": scale_xy,
        "plate_dimensions_mm": [plate_w, plate_h],
        "cookie_dimensions_mm": dimensions(base_opening_175),
        "nose_dimensions_mm": dimensions(nose_opening_175),
        "embosser_design": {
            "original_detailed_artwork": True,
            "detail_islands": len(polygons(detail_175)),
            "lipless": True,
            "flat_back": True,
            "target_clearance_per_side_mm": clearance_175,
            "measured_clearance_per_side_mm": measured_clearance,
            "detail_to_backing_edge_mm": measured_detail_margin,
            "backing_dimensions_mm": dimensions(backing_175),
            "backing_thickness_mm": backing_height,
            "relief_height_mm": relief_height,
            "total_height_mm": emb_total_h,
            "handle_glue_center_cad_mm": list(handle_center),
            "handle_min_wall_margin_mm": handle_min_wall_margin,
        },
        "handle_design": {
            "base_diameter_mm": 22.0,
            "base_height_mm": 2.5,
            "flare_height_mm": 4.0,
            "flare_angle_deg": 45.0,
            "grip_diameter_mm": 14.0,
            "grip_height_mm": 40.0,
            "total_height_mm": 46.5,
        },
        "nose_pusher_design": {
            "flat_face": True,
            "printed_handle_down": True,
            "target_clearance_per_side_mm": 0.60,
            "measured_clearance_per_side_mm": pusher_clearance,
            "oval_dimensions_mm": dimensions(pusher_oval),
            "grip_diameter_mm": 14.0,
            "grip_height_mm": 24.0,
            "taper_height_mm": 3.0,
            "shaft_height_mm": 13.0,
            "total_height_mm": 40.0,
        },
        "pass_through_travel": travel_checks,
        "parts": parts_report,
    }
    (out / "validation.json").write_text(json.dumps(report, indent=2))
    print(f"1.75x build and validation succeeded: {out} (plate {plate_w:.1f} x {plate_h:.1f} mm)")


if __name__ == "__main__":
    main()
