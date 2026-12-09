"""Build, validate, and render Snowman V02 v2 (1x, 3 lipless flat-back 3+3mm embossers, looser clearances, 3 45°-flared handles)."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import build123d as bd
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.ops import polylabel
import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "cookie-tooling"))

from build import dimensions, mesh_checks
from fixture import NS, check, path_region
from inspection import new_figure, section
from render import orthographic
from solid import Boundary, cutter, offset

COLORS = [
    "#b97844", "#368b82", "#6b7c93",  # vanilla
    "#8c5a3c", "#4b7b73", "#5c6d82",  # cocoa
    "#c94a44", "#2e7a70", "#7c8ca0",  # red
]


def simplify_region(region, tol=0.0005):
    s = region.simplify(tol, preserve_topology=True)
    check(region.boundary.hausdorff_distance(s.boundary) <= 0.00101, "Simplification deviation too large")
    return s


def build_lipless_embosser(backing, detail, backing_height=3.0, relief_height=3.0):
    check(backing.contains_properly(detail), "Detail relief exceeds backing")
    b = Boundary()
    b.flat(backing, 0.0)
    b.sides(backing, 0.0, backing_height)
    b.flat(backing - detail, backing_height)
    b.sides(detail, backing_height, backing_height + relief_height)
    b.flat(detail, backing_height + relief_height)
    return b.finish()


def build_handle(base_r, base_h, flare_h, grip_r, grip_h, segs=96):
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


def main():
    svg_path = ROOT / "inputs/snowman_v02_combined.svg"
    out = ROOT / "releases/02-lipless"
    out.mkdir(exist_ok=True)
    root = ET.parse(svg_path).getroot()

    configs = [
        ("vanilla", 15.0, 3.0, 3.0, 0.25, 0.70, (8.0, 2.0, 3.0, 5.0, 40.0)),
        ("cocoa",   10.0, 2.0, 2.5, 0.10, 0.55, (4.5, 2.0, 1.5, 3.0, 30.0)),
        ("red",     10.0, 2.0, 2.5, 0.05, 0.50, (3.75, 2.0, 1.0, 2.75, 30.0)),
    ]

    names = []
    solids = []
    pair_reports = {}
    idx = 1

    for name, ch, th, rim, inset_amt, target_clr, h_dims in configs:
        nodes = [g for g in root.findall(NS + "g") if g.attrib["id"].startswith(name + "_")]
        wall = simplify_region(path_region(nodes[0][0]))
        opening = simplify_region(Polygon(wall.interiors[0]))
        backing = offset(simplify_region(path_region(nodes[1][0][0])), -inset_amt).simplify(0.0005, preserve_topology=True)
        detail = simplify_region(path_region(nodes[1][1][0]))

        clr = float(opening.boundary.distance(backing))
        check(abs(clr - target_clr) < 0.01, f"{name} clearance mismatch: {clr}")
        check(backing.contains_properly(detail), f"{name} detail exceeds inset backing")

        spec = dict(height=ch, wall=1.2, edge=0.6, taper_height=th, rim_height=3.0, rim_outer_offset_from_opening=rim, source_wall=1.2)
        print(f"Building {name} cutter, embosser, handle...", flush=True)
        s_cut = cutter(opening, wall, spec, 0.0)
        s_emb = build_lipless_embosser(backing, detail, backing_height=3.0, relief_height=3.0)
        s_hnd = build_handle(*h_dims, segs=96)

        n_cut = f"{idx:02d}_{name}_cutter"; idx += 1
        n_emb = f"{idx:02d}_{name}_embosser"; idx += 1
        n_hnd = f"{idx:02d}_{name}_handle"; idx += 1
        names.extend([n_cut, n_emb, n_hnd])
        solids.extend([s_cut, s_emb, s_hnd])

        pair_reports[name] = {
            "opening": opening,
            "backing": backing,
            "cutter_h": ch,
            "clearance_per_side_mm": clr,
            "detail_to_backing_edge_mm": float(backing.boundary.distance(detail)),
            "handle_dims": h_dims,
        }

    # Export individual STEP/STL + single-row plate
    plate = []
    package = bd.Mesher()
    meshes = []
    parts_report = {}
    x = 0.0
    gap = 5.0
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
        x += box.size.X + gap
        plate.append(placed)
        package.add_shape(placed)

    plate_w = x - gap
    plate_h = max(s.bounding_box().size.Y for s in solids)
    check(plate_w <= 245.0 and plate_h <= 245.0, f"Plate {plate_w:.1f}x{plate_h:.1f} exceeds 245x245 mm")

    bd.export_step(bd.Compound(children=plate), out / "snowman_v02_v2_toolset.step")
    package.write(out / "snowman_v02_v2_toolset.3mf")
    reopened_plate = bd.import_step(out / "snowman_v02_v2_toolset.step")
    check(reopened_plate.is_valid and len(reopened_plate.solids()) == 9, "Combined STEP plate check failed")

    # Per-pair handle fit & pass-through travel checks
    pair_summary = {}
    for p_idx, name in enumerate(["vanilla", "cocoa", "red"]):
        pr = pair_reports[name]
        m_cut, m_emb, m_hnd = meshes[p_idx * 3: p_idx * 3 + 3]
        lic = polylabel(pr["backing"], tolerance=0.05)
        hc = (float(lic.x), float(lic.y))
        sec_h_base = section(m_hnd, 1.0)
        h_pos = shapely.affinity.translate(sec_h_base, xoff=hc[0], yoff=hc[1])
        check(pr["backing"].contains_properly(h_pos), f"{name} handle base does not fit inside backing")
        h_margin = float(pr["backing"].boundary.distance(h_pos))

        ch = pr["cutter_h"]
        emb_use = m_emb.copy()
        emb_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
        hnd_use = m_hnd.copy()
        hnd_use.apply_translation([hc[0], -hc[1], 0.0])
        glued = trimesh.util.concatenate([emb_use, hnd_use])
        cut_use = m_cut.copy()
        cut_use.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0]))
        cut_use.apply_translation([0.0, 0.0, ch])

        travel = []
        for z_back in [6.0, ch, ch + 4.0]:
            shifted = glued.copy()
            shifted.apply_translation([0.0, 0.0, z_back])
            max_ov = 0.0
            for zs in np.linspace(0.25, ch - 0.25, 10):
                c_sec = section(cut_use, float(zs))
                a_sec = section(shifted, float(zs))
                if not c_sec.is_empty and not a_sec.is_empty:
                    max_ov = max(max_ov, float(c_sec.intersection(a_sec).area))
            check(max_ov < 1e-6, f"{name} pass-through interference at z_back={z_back}: {max_ov}")
            travel.append(dict(embosser_back_z_mm=z_back, max_section_overlap_mm2=max_ov))

        pair_summary[name] = {
            "clearance_per_side_mm": pr["clearance_per_side_mm"],
            "detail_to_backing_edge_mm": pr["detail_to_backing_edge_mm"],
            "handle_glue_center_cad_mm": list(hc),
            "handle_min_wall_margin_mm": h_margin,
            "pass_through_travel": travel,
        }

    # Preview render
    plate_meshes = []
    px = 0.0
    for m in meshes:
        pm = m.copy()
        pm.apply_translation([px - pm.bounds[0, 0], -pm.bounds[0, 1], 0.0])
        plate_meshes.append(pm)
        px += pm.extents[0] + gap
    fig = new_figure((14, 4.5))
    ax = fig.add_subplot()
    ax.imshow(orthographic(plate_meshes, COLORS, 48, -72), interpolation="lanczos")
    ax.set_axis_off()
    ax.set_facecolor("#faf8f4")
    ax.set_title("Snowman V02 v2  •  print orientation (9 parts)", fontsize=12)
    fig.savefig(out / "preview.png", dpi=160)

    report = {
        "source_sha256": sha256(svg_path.read_bytes()).hexdigest(),
        "plate_dimensions_mm": [plate_w, plate_h],
        "pairs": pair_summary,
        "parts": parts_report,
    }
    (out / "validation.json").write_text(json.dumps(report, indent=2))
    print(f"Snowman v2 succeeded: {out} (plate {plate_w:.1f} x {plate_h:.1f} mm)")


if __name__ == "__main__":
    main()
