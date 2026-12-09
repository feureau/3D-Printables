"""Build, validate, and render Christmas Tree CT-01 v2 (1x, lipless flat-back 3+3mm sculpted embosser, 0.70mm clearance, 45°-flared handle)."""
import json
import math
from pathlib import Path
import sys

import build123d as bd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from scipy.interpolate import make_interp_spline
from scipy.ndimage import binary_fill_holes, gaussian_filter
import shapely
from shapely import LineString, Point, Polygon
from shapely.ops import polylabel
import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "cookie-tooling"))

from build import dimensions, mesh_checks
from fixture import check
from inspection import new_figure, section
from render import orthographic
from solid import Boundary, cutter

COLORS = ["#b97844", "#368b82", "#c99444", "#9e6b4b", "#6b7c93", "#d98276", "#b87a68"]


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


def build_flat_pusher(opening, clearance=0.55, shaft_h=13.0, taper_h=3.0, grip_r=3.5, grip_h=24.0, segs=64):
    """One-piece flat-faced pusher printed pusher-face down at Z=0."""
    shaft = opening.buffer(-clearance).simplify(0.001, preserve_topology=True)
    lic = polylabel(shaft, tolerance=0.05)
    cx, cy = float(lic.x), float(lic.y)
    shaft = shapely.affinity.translate(shaft, xoff=-cx, yoff=-cy)
    angles = [2.0 * math.pi * i / segs for i in range(segs)]
    grip = Polygon([(grip_r * math.cos(a), grip_r * math.sin(a)) for a in angles])
    check(shaft.contains_properly(grip), "Pusher grip exceeds inset shaft")

    z_taper_top = shaft_h + taper_h
    z_top = z_taper_top + grip_h
    b = Boundary()
    b.flat(shaft, 0.0)
    b.sides(shaft, 0.0, shaft_h)
    lower = set(shaft.exterior.coords)
    for tri in shapely.constrained_delaunay_triangles(shaft - grip).geoms:
        b.panel([(x, y, shaft_h if (x, y) in lower else z_taper_top) for x, y in list(tri.exterior.coords)[:-1]])
    b.sides(grip, z_taper_top, z_top)
    b.flat(grip, z_top)
    return b.finish(), shaft, (cx, cy)


def main():
    out = ROOT / "releases/02-lipless"
    out.mkdir(exist_ok=True)
    ref = np.asarray(Image.open(ROOT / "inputs/matcha_christmas_tree_pot_cookie.png").convert("RGB")).astype(float)
    r, g, b = ref.transpose(2, 0, 1)

    def outline(mask):
        contours = plt.contour(gaussian_filter(binary_fill_holes(mask).astype(float), 4), levels=[0.5])
        p = max((Polygon(v) for v in contours.allsegs[0] if len(v) > 3), key=lambda poly: poly.area)
        plt.close()
        return p.simplify(1.4)

    raw = outline((g - b > 40) & (r - b > 42))
    k = 45.0 / (raw.bounds[3] - raw.bounds[1])

    def mm(p):
        return shapely.affinity.scale(p, k, k, origin=(0, 0))

    C = mm(raw)
    star = mm(outline((r - g > 22) & (g - b > 55) & (np.indices(r.shape)[0] < 395)))
    pot = mm(outline((r - g > 48) & (np.indices(r.shape)[0] > 976)))

    def patch(p):
        return p.union(p.buffer(1.1).difference(C.buffer(-0.05))).buffer(0.06).buffer(-0.06)

    star, pot = patch(star), patch(pot)
    B = C.buffer(-0.70)  # 0.70 mm per-side clearance, lipless

    features = []
    h_scale = 3.0 / 1.24  # scale max bauble projection from 1.24 mm to 3.0 mm

    def curve(points, width, height):
        a = np.array(points)
        t = np.arange(len(a))
        line = LineString(make_interp_spline(t, a, k=min(2, len(a) - 1))(np.linspace(0, t[-1], 42)))
        features.append((mm(line).buffer(width / 2, quad_segs=6), height * h_scale))

    curve([(390, 527), (475, 562), (575, 540), (695, 463), (778, 390)], 1.45, 1.04)
    curve([(401, 580), (495, 642), (650, 695), (790, 706), (870, 669)], 1.45, 1.04)
    curve([(288, 829), (340, 843), (387, 821), (455, 860), (513, 840), (615, 865), (745, 814), (864, 721)], 1.35, 0.96)
    for x, y in [(740, 535), (446, 708), (834, 861)]:
        features.append((mm(Point(x, y)).buffer(2.05, quad_segs=14), 1.24 * h_scale))
        curve([(x, y - 71), (x, y - 48)], 0.72, 0.56)

    def sparkle(x, y, w):
        pts = [(x + dx * w, y + dy * w) for dx, dy in [(0, -1), (0.3, -0.3), (1, 0), (0.3, 0.3), (0, 1), (-0.3, 0.3), (-1, 0), (-0.3, -0.3)]]
        features.append((mm(Polygon(pts)).buffer(0.10), -0.80))

    sparkle(526, 452, 31)
    sparkle(614, 798, 28)
    sparkle(622, 1090, 26)
    curve([(435, 1018), (545, 1023), (700, 1022), (800, 1017)], 1.4, 0.76)

    body = Boundary()
    body.flat(B, 0.0)
    base = 3.0  # 3.0 mm plain flat-back backing
    body.sides(B, 0.0, base)
    occupied = Polygon()

    for p, h in features:
        p = p.intersection(B.buffer(-0.12)).difference(occupied.buffer(0.1)).simplify(0.025)
        if p.is_empty:
            continue
        occupied = occupied.union(p)
        prev = p
        z = base
        for f in [0.78, 0.53, 0.3, 0.12]:
            radius = shapely.maximum_inscribed_circle(p, tolerance=0.04).length
            inner = p.buffer(-radius * (1.0 - f), quad_segs=4).simplify(0.015)
            if inner.is_empty or not prev.contains_properly(inner):
                break
            nz = base + h * np.sqrt(1.0 - f * f)
            high = set(map(tuple, shapely.get_coordinates(inner)))
            for tri in shapely.constrained_delaunay_triangles(prev - inner).geoms:
                face = [(x, y, nz if (x, y) in high else z) for x, y in list(tri.exterior.coords)[:3]]
                body.panel(face)
            prev, z = inner, nz
        body.flat(prev, z)

    body.flat(B - occupied, base)
    stamp = body.finish()

    print("Building cutters and handle...", flush=True)
    solid_main = cutter(C, C.buffer(1.2) - C, dict(height=15, rim_height=3, taper_height=3, edge=0.6, wall=1.2, rim_outer_offset_from_opening=3), 0)
    solid_star = cutter(star, star.buffer(1.2) - star, dict(height=10, rim_height=3, taper_height=2, edge=0.6, wall=1.2, rim_outer_offset_from_opening=2.5), 0)
    solid_pot = cutter(pot, pot.buffer(1.2) - pot, dict(height=10, rim_height=3, taper_height=2, edge=0.6, wall=1.2, rim_outer_offset_from_opening=2.5), 0)
    solid_handle = build_handle(base_r=8.0, base_h=2.0, flare_h=3.0, grip_r=5.0, grip_h=40.0, segs=96)
    print("Building 06_star_pusher and 07_pot_pusher...", flush=True)
    solid_star_p, star_shaft, star_lic = build_flat_pusher(star, clearance=0.55, shaft_h=13.0, taper_h=3.0, grip_r=3.5, grip_h=24.0, segs=64)
    solid_pot_p, pot_shaft, pot_lic = build_flat_pusher(pot, clearance=0.55, shaft_h=13.0, taper_h=3.0, grip_r=3.0, grip_h=24.0, segs=64)

    names = ["01_main_cutter", "02_embosser", "03_star_cutter", "04_pot_cutter", "05_embosser_handle", "06_star_pusher", "07_pot_pusher"]
    solids = [solid_main, stamp, solid_star, solid_pot, solid_handle, solid_star_p, solid_pot_p]

    package = bd.Mesher()
    plate = []
    meshes = []
    parts_report = {}
    x = 0.0
    for name, s in zip(names, solids):
        print(f"Exporting {name}...", flush=True)
        s.label = name
        bd.export_step(s, out / f"{name}.step")
        reopened = bd.import_step(out / f"{name}.step")
        check(len(reopened.solids()) == 1 and reopened.is_valid and abs(reopened.volume - s.volume) < 0.001, f"STEP round-trip failed for {name}")
        bd.export_stl(s, out / f"{name}.stl", ascii_format=False)
        mesh = trimesh.load_mesh(out / f"{name}.stl")
        parts_report[name] = mesh_checks(mesh, s)
        meshes.append(mesh)
        box = s.bounding_box()
        part = s.moved(bd.Location((x - box.min.X, -box.min.Y, 0.0)))
        part.label = name
        plate.append(part)
        package.add_shape(part)
        x += box.size.X + 6.0

    plate_w = x - 6.0
    plate_h = max(s.bounding_box().size.Y for s in solids)
    check(plate_w <= 245.0 and plate_h <= 245.0, f"Plate {plate_w:.1f}x{plate_h:.1f} exceeds 245x245 mm")

    bd.export_step(bd.Compound(children=plate), out / "christmas_tree_ct01_v2_toolset.step")
    package.write(out / "christmas_tree_ct01_v2_toolset.3mf")
    reopened_plate = bd.import_step(out / "christmas_tree_ct01_v2_toolset.step")
    check(reopened_plate.is_valid and len(reopened_plate.solids()) == 7, "Combined STEP plate check failed")

    # Handle containment at polylabel center
    lic = polylabel(B, tolerance=0.05)
    handle_center = (float(lic.x), float(lic.y))
    sec_h_base = section(meshes[4], 1.0)
    handle_pos = shapely.affinity.translate(sec_h_base, xoff=handle_center[0], yoff=handle_center[1])
    check(B.contains_properly(handle_pos), "Handle base does not fit inside backing")
    handle_margin = float(B.boundary.distance(handle_pos))

    # Star and pot pusher clearance checks
    sec_star = section(meshes[5], 6.5)
    star_centered = shapely.affinity.translate(star, xoff=-star_lic[0], yoff=-star_lic[1])
    check(star_centered.contains_properly(sec_star), "Star pusher exceeds star cutter opening")
    star_clr = float(star_centered.boundary.distance(sec_star))
    check(abs(star_clr - 0.55) < 0.01, f"Unexpected star pusher clearance: {star_clr}")

    sec_pot = section(meshes[6], 6.5)
    pot_centered = shapely.affinity.translate(pot, xoff=-pot_lic[0], yoff=-pot_lic[1])
    check(pot_centered.contains_properly(sec_pot), "Pot pusher exceeds pot cutter opening")
    pot_clr = float(pot_centered.boundary.distance(sec_pot))
    check(abs(pot_clr - 0.55) < 0.01, f"Unexpected pot pusher clearance: {pot_clr}")

    # Pass-through check (Note: Tree uses image-down Y in C/B/stamp; cutter uses same coords)
    cutter_h = 15.0
    emb_use = meshes[1].copy()
    emb_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    hnd_use = meshes[4].copy()
    hnd_use.apply_translation([handle_center[0], -handle_center[1], 0.0])
    glued = trimesh.util.concatenate([emb_use, hnd_use])
    cut_use = meshes[0].copy()
    cut_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
    cut_use.apply_translation([0.0, 0.0, cutter_h])

    travel = []
    for z_back in [6.0, 10.0, 15.0, 19.0]:
        shifted = glued.copy()
        shifted.apply_translation([0.0, 0.0, z_back])
        max_ov = 0.0
        for zs in np.linspace(0.25, cutter_h - 0.25, 10):
            c_sec = section(cut_use, float(zs))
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
    ax.set_title("Christmas Tree CT-01 v2  •  print orientation", fontsize=12)
    fig.savefig(out / "preview.png", dpi=160)

    report = {
        "plate_dimensions_mm": [plate_w, plate_h],
        "embosser_design": {
            "lipless": True,
            "flat_back": True,
            "clearance_per_side_mm": float(C.boundary.distance(B)),
            "backing_thickness_mm": base,
            "max_relief_height_mm": 3.0,
            "total_height_mm": float(meshes[1].extents[2]),
            "handle_glue_center_cad_mm": list(handle_center),
            "handle_min_wall_margin_mm": handle_margin,
        },
        "star_pusher_design": {
            "flat_face": True,
            "clearance_per_side_mm": star_clr,
            "shaft_dimensions_mm": dimensions(star_shaft),
            "grip_diameter_mm": 7.0,
            "total_height_mm": 40.0,
        },
        "pot_pusher_design": {
            "flat_face": True,
            "clearance_per_side_mm": pot_clr,
            "shaft_dimensions_mm": dimensions(pot_shaft),
            "grip_diameter_mm": 6.0,
            "total_height_mm": 40.0,
        },
        "pass_through_travel": travel,
        "parts": parts_report,
    }
    (out / "validation.json").write_text(json.dumps(report, indent=2))
    print(f"Christmas Tree v2 succeeded: {out} (plate {plate_w:.1f} x {plate_h:.1f} mm)")


if __name__ == "__main__":
    main()
