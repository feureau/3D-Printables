"""Upgrade the Snowman V02 stamp relief and retain the six matching tools."""
from hashlib import sha256
import json
import shutil
import sys
import xml.etree.ElementTree as ET

import build123d as bd
from shapely import Polygon, affinity
from shapely.ops import polylabel, unary_union
import trimesh

from build_snowman_v2 import ROOT, simplify_region

sys.path.insert(0, str(ROOT.parent / "reindeer_v01"))
from build import dimensions, mesh_checks
from build_chamfered_relief import build_stamp_from_roots
from build_reindeer import paint_region
from fixture import NS, check, path_region, polygons
from inspection import new_figure, section
from render import orthographic
from solid import offset

PREVIOUS = ROOT / "releases/02-lipless"
OUT = ROOT / "releases/03-chamfered-embossers"
SOURCE = ROOT / "inputs/snowman_v02_combined.svg"
COLORS = [("#efddbb", "#b07a47"), ("#73503b", "#3e291d"), ("#bb3944", "#7f202f")]


def wide_relief(name, detail, backing):
    features = sorted(polygons(detail), key=lambda p: -p.area)
    tips = []
    # The narrow stroke core retains its path. Restrict it before
    # regrowing the face, so close-to-edge details keep round ends.
    edge_inset = .8 + .35 + .05
    interior = offset(backing, -edge_inset)
    for index, source in enumerate(features):
        if name == "vanilla":
            if source.interiors:
                hole, = source.interiors
                inner = offset(Polygon(hole), -.15)
                tip = offset(Polygon(source.exterior), .65) - inner
            elif index == 1:
                tip = affinity.translate(offset(source, .4), yoff=-1.15)
            else:
                tip = offset(source, .045) if source.area < 2 else source
                if index == 5:
                    tip = affinity.translate(tip, xoff=-.25, yoff=.45)
        else:
            core = offset(source, -.35)
            if name == "cocoa":
                core = affinity.translate(core, yoff=.42 if index == 0 else -.42)
            else:
                # Offset the affected scarf folds and stitches in area order.
                # All marks keep their original orientation and spacing order.
                shifts = {0: (0, -.15), 2: (0, .28), 8: (-.30, -.15), 9: (-.30, -.45),
                          10: (-.30, -.60), 11: (0, .30), 12: (.15, 0), 13: (-.30, .15)}
                dx, dy = shifts.get(index, (0, 0))
                core = affinity.translate(core, xoff=dx, yoff=dy)
            core = core.intersection(interior)
            check(core.geom_type == "Polygon" and core.area > .02, f"{name} lost a stroke at the edge")
            tip = offset(core, .752)
        tip = simplify_region(tip)
        check(tip.geom_type == "Polygon" and tip.is_valid and not tip.buffer(-.79).is_empty,
              f"{name} embossed feature {index+1} is too narrow")
        tips.append(tip)
    check(all(backing.contains_properly(tip) for tip in tips), f"{name} tip outside backing")
    return tips


def chamfers(name, features, backing):
    rows = []
    report = []
    for feature in features:
        nearest = min(feature.distance(peer) for peer in features if peer is not feature)
        # Split the available space equally between adjacent chamfers.
        # The residual gap gives the dough somewhere to release.
        limit = min((nearest-.14)/2, feature.distance(backing.boundary)-.045)
        check(limit >= .06, f"{name} detail crowding: face gap {nearest:.3f} mm")
        run, rise = next(((r, h) for r, h in ((.60, 1.30), (.35, .70), (.25, .55), (.15, .40))
                          if r <= limit), (round(limit-.005, 3), .30))
        root = simplify_region(feature.buffer(run, quad_segs=8))
        # Offset can close a tiny remnant at the point of the carrot
        # outline. Its main opening must still be accessible at the root.
        check(len(root.interiors) == len(feature.interiors), f"{name} chamfer closes a detail opening")
        check(backing.contains_properly(root) and root.contains_properly(feature), f"{name} chamfer escapes backing")
        rows.append((feature, root, rise))
        report.append({"run_mm": run, "rise_mm": rise, "tip_gap_mm": nearest})
    for row, record in zip(rows, report):
        root = row[1]
        gap = min(root.distance(peer[1]) for peer in rows if peer is not row)
        check(gap >= .13, f"{name} chamfers meet")
        record["root_gap_mm"] = gap
    return rows, report


def inputs():
    source = ET.parse(SOURCE).getroot()
    for i, name in enumerate(("vanilla", "cocoa", "red"), 1):
        cut, stamp = [group for group in source.findall(NS + "g") if group.attrib["id"].startswith(name+"_")]
        stem = f"{i*3-1:02d}_{name}_embosser"
        outline = simplify_region(Polygon(path_region(cut[0]).interiors[0]))
        old_stamp = trimesh.load_mesh(PREVIOUS / (stem + ".stl"))
        backing = simplify_region(offset(outline, -.70))
        old_detail = simplify_region(path_region(stamp[1][0]))
        yield i, name, stem, outline, old_stamp, backing, old_detail


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    fits = {}
    models = {}
    before_after = []
    for i, name, stem, opening, old_stamp, backing, old_detail in inputs():
        tips = wide_relief(name, old_detail, backing)
        transitions, roots = chamfers(name, tips, backing)
        solid = build_stamp_from_roots(backing, 3, transitions)
        solid.label = stem
        step = OUT / (stem + ".step")
        bd.export_step(solid, step)
        opened = bd.import_step(step)
        check(opened.is_valid and len(opened.solids()) == 1 and abs(opened.volume-solid.volume) < .001, "STEP round trip failed")
        bd.export_stl(solid, step.with_suffix(".stl"), tolerance=.001)
        mesh = trimesh.load_mesh(step.with_suffix(".stl"))
        models[stem] = solid
        tests = mesh_checks(mesh, solid)
        top = section(mesh, 5.9)
        root_section = section(mesh, 3.001)
        expect = unary_union(tips)
        check(top.hausdorff_distance(expect) < .002 and len(polygons(top)) == len(tips), f"{name} mesh loses a feature")
        check(backing.buffer(.002).covers(root_section), f"{name} root exceeds backing")
        handle = trimesh.load_mesh(PREVIOUS / f"{i*3:02d}_{name}_handle.stl")
        cutter = trimesh.load_mesh(PREVIOUS / f"{i*3-2:02d}_{name}_cutter.stl")
        glue = polylabel(backing, tolerance=.01)
        handle_foot = affinity.translate(section(handle, 1), xoff=glue.x, yoff=glue.y)
        expected_gap = opening.boundary.distance(section(mesh, 2))
        check(abs(expected_gap-.70) < .003 and backing.contains_properly(handle_foot), f"{name} stamp or handle fit failed")
        # Each cutter has a vertical opening. The backing contains every
        # relief and handle section, so its fit also covers the full stroke.
        for z in (1, 4, cutter.extents[2]-.1):
            actual_opening = Polygon(section(cutter, z).interiors[0])
            check(actual_opening.hausdorff_distance(opening) < .002 and actual_opening.contains_properly(backing),
                  f"{name} interference through cutter travel")
        fits[name] = {"mesh": tests, "sliding_clearance_mm": expected_gap,
                      "previous_clearance_mm": opening.boundary.distance(section(old_stamp, 2)),
                      "handle_glue_center_xy_mm": [glue.x, glue.y],
                      "handle_edge_margin_mm": handle_foot.distance(backing.boundary),
                      "feature_count": len(tips), "chamfers": roots,
                      "minimum_root_to_backing_edge_mm": backing.boundary.distance(root_section)}
        before_after.append((opening, old_detail, top, old_stamp, mesh))
        print(f"{name}: {len(tips)} features, minimum root gap {min(item['root_gap_mm'] for item in roots):.3f} mm", flush=True)

    for source in PREVIOUS.glob("0*.*"):
        if source.suffix in (".stl", ".step") and "_embosser" not in source.name:
            shutil.copyfile(source, OUT / source.name)
    plate = []
    package = bd.Mesher()
    x_offset = 0
    for file in sorted(OUT.glob("0*.step")):
        solid = models.get(file.stem)
        if solid is None:
            solid = bd.import_step(file)
        bounds = solid.bounding_box()
        placed = solid.moved(bd.Location((x_offset-bounds.min.X, -bounds.min.Y, -bounds.min.Z)))
        placed.label = file.stem
        package.add_shape(placed, linear_deflection=.001, angular_deflection=.1)
        plate.append(placed)
        x_offset += bounds.size.X+5
    bd.export_step(bd.Compound(children=plate), OUT / "complete_toolset.step")
    package.write(OUT / "complete_toolset.3mf")
    (OUT / "geometry-validation.json").write_text(json.dumps({
        "source_sha256": sha256(SOURCE.read_bytes()).hexdigest(), "pairs": fits,
        "backing_mm": 3, "projection_mm": 3, "nominal_stroke_mm": 1.6,
    }, indent=2)+"\n")
    preview(before_after)


def preview(rows):
    figure = new_figure((10, 6))
    axes = figure.subplots(1, 2)
    for index, ax in enumerate(axes):
        for colors, (opening, before, after, _, _) in zip(COLORS, rows):
            paint_region(ax, opening, colors[0])
            paint_region(ax, (before, after)[index], colors[1])
        ax.autoscale()
        ax.set_aspect("equal")
        ax.set_title(("Revision 02", "Revision 03")[index])
        ax.axis("off")
    figure.savefig(OUT / "cookie-preview.png", dpi=170, bbox_inches="tight")
    figure = new_figure((11, 5))
    axes = figure.subplots(1, 3)
    for ax, name, (_, _, _, _, stamp) in zip(axes, ("Vanilla base", "Cocoa hat", "Red scarf"), rows):
        ax.imshow(orthographic([stamp], ["#aa7950"], 68, -90, pixels=700))
        ax.set_title(name)
        ax.axis("off")
    figure.savefig(OUT / "embosser-preview.png", dpi=160, bbox_inches="tight")


if __name__ == "__main__":
    if "--inspect" in sys.argv:
        for _, name, _, _, _, backing, detail in inputs():
            tips = wide_relief(name, detail, backing)
            for i, tip in enumerate(tips):
                print(name, i, round(tip.area, 3), round(tip.distance(backing.boundary), 3),
                      round(min(tip.distance(peer) for peer in tips if peer is not tip), 3), flush=True)
            chamfers(name, tips, backing)
    else:
        build()



