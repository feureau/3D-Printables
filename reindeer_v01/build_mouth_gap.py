"""Export replacement Reindeer embossers with at least 2 mm of chin clearance."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import build_reindeer as base
import build_reindeer_1_75x as medium
import build123d as bd
import matplotlib.pyplot as plt
import trimesh
from shapely import Polygon
from shapely.affinity import scale
from shapely.ops import unary_union

from fixture import NS, check, path_region, polygons
from build import mesh_checks
from inspection import section

root = Path(__file__).resolve().parent
svg = ET.parse(root / "inputs/reindeer_v01_overlay_handoff/reindeer_v01_combined.svg")
groups = {group.attrib["id"]: group for group in svg.getroot().findall(NS + "g")}
opening = Polygon(path_region(groups["caramel_cutter"][0]).interiors[0])
nose = Polygon(path_region(groups["red_cutter"][0]).interiors[0])
backing = path_region(groups["caramel_embosser"][0][0])
art = path_region(groups["caramel_embosser"][1][0])


def facial_profiles(region, factor):
    profiles = [p for p in polygons(region)
                if p.bounds[0] < 0 < p.bounds[2] and -27 < p.centroid.y / factor < -22]
    check(len(profiles) == 2, "Expected an inner smile and an outer muzzle")
    return sorted(profiles, key=lambda p: p.area)


def adjust_smile(detail, nose_profile, factor):
    smile, chin = facial_profiles(detail, factor)
    rest = detail.difference(smile)
    half_width = max(abs(smile.bounds[0]), abs(smile.bounds[2]))
    coords = list(smile.exterior.coords)
    for step in range(1, 201):
        lift = step * .01
        # Shift both sides of the stroke equally at each x coordinate.
        moved = Polygon([(x, y + lift * (1 - (x / half_width)**2)**2) for x, y in coords])
        if moved.distance(chin) >= 2.03:
            check(moved.is_valid and moved.disjoint(rest), "Adjusted smile intersects other relief")
            check(moved.distance(nose_profile) > 0, "Adjusted smile reaches the nose")
            return unary_union([rest, moved]), smile.distance(chin), lift
    raise ValueError("Could not reach target clearance")


for factor, size, builder in [(1, "45mm", base), (1.75, "78p75mm", medium)]:
    folder = root / "releases/02-mouth-gap" / size
    folder.mkdir(parents=True, exist_ok=True)
    cutter_opening = scale(opening, factor, factor, origin=(0, 0))
    overlay = scale(nose, factor, factor, origin=(0, 0))
    if factor == 1:
        stamp_back = base.offset(base.simplify_region(backing)[0], -.25).simplify(.0005, preserve_topology=True)
        original = base.build_simplified_detail(art, stamp_back, base.simplify_region(nose)[0])
    else:
        stamp_back = base.offset(cutter_opening.simplify(.001, preserve_topology=True), -.75).simplify(.001, preserve_topology=True)
        original = scale(art, factor, factor, origin=(0, 0)).simplify(.001, preserve_topology=True)

    detail, old_gap, lift = adjust_smile(original, overlay, factor)
    old_mesh = trimesh.load_mesh(root / "releases/01-original" / size / "02_caramel_embosser.stl")
    original_back = section(old_mesh, 1.5)
    check(stamp_back.symmetric_difference(original_back).area < .001, "Backing profile differs from the original")
    solid = builder.build_lipless_embosser(stamp_back, detail)
    step_file = folder / "02_caramel_embosser.step"
    stl_file = folder / "02_caramel_embosser.stl"
    bd.export_step(solid, step_file)
    bd.export_stl(solid, stl_file)
    reopened = bd.import_step(step_file)
    check(reopened.is_valid and len(reopened.solids()) == 1, "STEP validation failed")
    mesh = trimesh.load_mesh(stl_file)
    measured = mesh_checks(mesh, solid)
    smile, chin = facial_profiles(section(mesh, 4.5), factor)
    gap = smile.distance(chin)
    nose_gap = smile.distance(overlay)
    check(gap >= 2 and nose_gap > 0, "Exported smile clearance failed")
    measured.update(old_chin_gap_mm=old_gap, new_chin_gap_mm=gap,
                    nose_gap_mm=nose_gap, nominal_smile_center_lift_mm=lift)
    (folder / "validation.json").write_text(json.dumps(measured, indent=2))
    fig, axes = plt.subplots(1, 2, figsize=(7, 4))
    for ax, profile, title in zip(axes, (original, detail), ("Original", f"Revised · {gap:.2f} mm gap")):
        builder.paint_region(ax, cutter_opening, "#c48a4f")
        builder.paint_region(ax, profile, "#8c572b")
        builder.paint_region(ax, overlay, "#c93b3b")
        ax.set(xlim=(-12*factor, 12*factor), ylim=(-29*factor, -14*factor), aspect="equal", title=title)
        ax.axis("off")
    fig.savefig(folder / "smile-comparison.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"{factor}x: {old_gap:.3f} -> {gap:.3f} mm; nose gap {nose_gap:.3f} mm", flush=True)
