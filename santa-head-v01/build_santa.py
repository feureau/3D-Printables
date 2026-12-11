"""Build the approved 60 mm Santa tooling in contact-face orientation."""
import json
import sys
import xml.etree.ElementTree as ET
from hashlib import sha256

from pathlib import Path

import build123d as bd
import shapely
import trimesh
from shapely import LineString, Polygon, affinity, box
from shapely.ops import polylabel, unary_union

from derive_manufacturing_svg import SVG_INPUT, parse_subpath, region_from_loops, polygon_to_path_data

ROOT = Path(__file__).resolve().parent
for folder in ("cookie-tooling", "reindeer_v01"):
    sys.path.insert(0, str(ROOT.parent / folder))

from build import dimensions, mesh_checks
from build_chamfered_relief import build_stamp_from_roots
from build_reindeer import build_handle, build_nose_pusher, paint_region
from build_reindeer_3x import build_nose_pusher_3x
from fixture import NS, check, path_region, polygons
from inspection import new_figure, section
from render import orthographic
from solid import Boundary, cutter, offset

OUT = ROOT / "releases/06-original-temple-curve"
CONFIG = ROOT / "config/santa-head-v01.json"
SVG_OUTPUT = ROOT / "inputs/santa_head_v01/santa_head_v01_r06_combined.svg"
POCKETS = {"cap_pocket": 1, "nose_pocket": 2}
CUTTER_NAMES = ("base_cutter", "red_cap_cutter", "red_nose_cutter")
# Cross sections of the existing curl, in contact-face SVG millimetres.
TEMPLE_STROKE_X = (42.75, 42.25)
TEMPLE_EXTENSION_END_X = 40.0


def artwork(cfg):
    nodes = ET.parse(SVG_INPUT).findall(f".//{NS}path")
    tagged = [(n.get("data-region"), region_from_loops(parse_subpath(n.get("d")))) for n in nodes]
    outlines = [next(region for tag, region in tagged if tag == name) for name in ("base", "Cap", "Nose")]
    base, cap, nose = outlines
    check(all(isinstance(p, Polygon) and p.is_valid and not p.interiors for p in outlines),
          "Artwork must have three single, solid dough outlines")
    check(base.contains_properly(cap) and base.contains_properly(nose) and cap.disjoint(nose), "Overlay fit failed")
    report = json.loads((ROOT / "previews/preview-measurements.json").read_text())
    check(max(abs(a-b) for a, b in zip(dimensions(base), report["provisional_finished_size_mm"])) <= .002,
          "The approved silhouette dimensions changed")
    for outline, record in zip((cap, nose), report["red_components"]):
        check(max(abs(a-b) for a, b in zip(dimensions(outline), (record["width_mm"], record["height_mm"]))) <= .002,
              "An overlay size changed")
        check(abs(base.boundary.distance(outline)-record["edge_setback_mm"]) <= .002, "Overlay setback changed")
    center = (base.bounds[0]+base.bounds[2])/2

    def contact(region):
        return affinity.scale(region, xfact=-1, origin=(center, 0)).simplify(.001, preserve_topology=True)

    stamp = unary_union([region for tag, region in tagged if tag == "gold-stamp-detail"])
    stamp = stamp.difference(cap.union(nose))
    cuts = list(map(contact, outlines))
    backing = offset(cuts[0], -cfg["embosser"]["clearance"]).simplify(.001, preserve_topology=True)
    bosses = {
        name: offset(cuts[index], cfg[name]["clearance"]).simplify(.001, preserve_topology=True)
        for name, index in POCKETS.items()
    }
    original_relief = contact(stamp)
    face = max(polygons(original_relief), key=lambda region: region.area)
    nose = bosses["nose_pocket"]
    x_min, _, x_max, _ = nose.bounds
    cy = nose.centroid.y
    extensions = []
    for edge_x, direction in ((x_min, 1), (x_max, -1)):
        anchor = edge_x-.9*direction
        before = anchor-.4*direction

        def stroke_edges(x):
            section = face.intersection(LineString([(x, cy-4), (x, cy+2)]))
            check(section.geom_type == "LineString" and section.length > 1.4,
                  "Unable to follow the inner moustache stroke")
            return section.bounds[1], section.bounds[3]

        lo, hi = stroke_edges(anchor)
        before_lo, before_hi = stroke_edges(before)
        end = edge_x+1.35*direction
        drift = ((lo+hi)-(before_lo+before_hi))/2 * (end-anchor)/(anchor-before)
        extensions.append(Polygon([(before, before_lo), (anchor, lo), (end, lo+drift),
                                   (end, hi+drift), (anchor, hi), (before, before_hi)]))
    cap_join, _ = temple_extension(face)
    # Preserve the exterior curve and open its full-width tip into the
    # cap. The narrow blend allowance avoids a pinched seam from rounding
    # the exported outlines.
    cap_join = cap_join.intersection(cuts[1].union(offset(face, .08)))
    pocket_keepouts = unary_union([offset(boss, cfg[name]["tip_gap"]) for name, boss in bosses.items()])
    other_details = original_relief.difference(face).difference(pocket_keepouts)
    relief = unary_union([face, other_details, cap_join, *extensions]).simplify(.001, preserve_topology=True)
    check(len(polygons(original_relief)) == len(polygons(relief)), "Joining the pockets broke an approved detail")
    return cuts, backing, relief, bosses, center


def temple_extension(relief):
    before_x, anchor_x = TEMPLE_STROKE_X
    end_x = TEMPLE_EXTENSION_END_X
    before = relief.intersection(LineString([(before_x, 14), (before_x, 22)]))
    anchor = relief.intersection(LineString([(anchor_x, 14), (anchor_x, 22)]))
    check(before.geom_type == anchor.geom_type == "LineString" and anchor.length > 1.5,
          "Unable to follow the original temple curve")
    _, low, _, high = anchor.bounds
    _, before_low, _, before_high = before.bounds
    drift = (anchor.centroid.y-before.centroid.y)*(end_x-anchor_x)/(anchor_x-before_x)
    extension = Polygon([(before_x, before_low), (anchor_x, low), (end_x, low+drift),
                         (end_x, high+drift), (anchor_x, high), (before_x, before_high)])
    axis = LineString([before.centroid.coords[0], anchor.centroid.coords[0],
                       (end_x, anchor.centroid.y+drift)])
    return extension, axis


def temple_centerline(relief):
    _, axis = temple_extension(affinity.scale(relief, yfact=-1, origin=(0, 0)))
    return affinity.scale(axis, yfact=-1, origin=(0, 0))


def manufacturing_svg(cfg, cuts, backing, relief, bosses, center):
    ET.register_namespace("", NS[1:-1])
    doc = ET.Element(NS + "svg", {
        "version": "1.1", "data-height-max-mm": "6.5", "data-orientation": "contact-face-view",
        "data-construction": "cap-and-nose-inlays", "data-cookie-mirror-axis-x-mm": str(center),
    })
    x = 5
    bottom = 0

    def group(name, region, tool):
        nonlocal x, bottom
        lo_x, lo_y, hi_x, hi_y = region.bounds
        node = ET.SubElement(doc, NS + "g", id=name, transform=f"translate({x-lo_x:.7f} {5-lo_y:.7f})")
        node.set("data-tool", tool)
        node.set("data-dough-thickness-mm", "5" if name.startswith("base_") else "1.5")
        x += hi_x - lo_x + 5
        bottom = max(bottom, hi_y - lo_y)
        return node

    def path(node, region, color):
        ET.SubElement(node, NS + "path", fill=color, d=polygon_to_path_data(region), **{"fill-rule": "evenodd"})


    for name, opening in zip(CUTTER_NAMES, cuts):
        wall = offset(opening, cfg["cutter"]["wall"]) - opening
        node = group(name, wall, "cutter")
        path(node, wall, "#000000")


    node = group("base_embosser", backing, "embosser")
    back_z = cfg["embosser"]["backing"]
    top_z = back_z + cfg["embosser"]["relief"]
    layers = [("backing", 0, back_z, backing), ("detail", back_z, top_z, relief)]
    layers.extend((name + "_boss", back_z, back_z + cfg[name]["projection"], boss)
                  for name, boss in bosses.items())
    for name, lo, hi, region in layers:
        layer = ET.SubElement(node, NS + "g", id=name, **{
            "data-z-start-mm": str(lo), "data-z-end-mm": str(hi), "data-height-mm": str(hi),
        })
        gray = round(255 * hi / 6.5)
        path(layer, region, "#" + f"{gray:02X}" * 3)

    doc.set("width", f"{x:.7f}mm")
    doc.set("height", f"{bottom+10:.7f}mm")
    doc.set("viewBox", f"0 0 {x:.7f} {bottom+10:.7f}")
    SVG_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(doc)
    ET.ElementTree(doc).write(SVG_OUTPUT, encoding="utf-8", xml_declaration=True)


def read_manufacturing():
    doc = ET.parse(SVG_OUTPUT)
    walls = [path_region(doc.find(f".//{NS}g[@id='{name}']/{NS}path")) for name in CUTTER_NAMES]
    cuts = [Polygon(wall.interiors[0]) for wall in walls]
    def region(name):
        return path_region(doc.find(f".//{NS}g[@id='{name}']/{NS}path"))

    bosses = {name: region(name + "_boss") for name in POCKETS}
    return cuts, walls, region("backing"), region("detail"), bosses


def chamfer_transitions(backing, relief, settings):
    transitions = []
    runs = []
    # Reserve the smaller chamfer around every other feature, so a larger
    # chamfer is selected only where the extra width leaves a clean gap.
    features = polygons(relief)
    options = settings["root_chamfer_options"]
    minimum_run = options[-1][0]
    for i, feature in enumerate(features):
        peers = features[:i] + features[i+1:]
        for run, rise in options:
            foot = feature.buffer(run, quad_segs=8).simplify(.001, preserve_topology=True)
            if (backing.buffer(-.05).contains_properly(foot)
                    and all(foot.distance(p) > minimum_run+.04 for p in peers)
                    and all(foot.distance(prior) > .04 for _, prior, _ in transitions)):
                transitions.append((feature, foot, rise))
                runs.append(run)
                break
        else:
            raise ValueError(f"No chamfer fits relief component {i + 1}")
    return transitions, [{"run_mm": run, "rise_mm": t[2]} for run, t in zip(runs, transitions)]


def joined_stamp(backing, transitions, bosses, back_z, detail_z, pocket_z):
    """Fuse the two taller bosses into the already connected chamfered relief."""
    lower = build_stamp_from_roots(backing, back_z, transitions, [detail_z-back_z] * len(transitions))
    bosses_to_fuse = []
    for boss in bosses.values():
        boundary = Boundary()
        low = detail_z-.25
        boundary.flat(boss, low)
        boundary.sides(boss, low, pocket_z)
        boundary.flat(boss, pocket_z)
        bosses_to_fuse.append(boundary.finish())
    stamp = lower.fuse(*bosses_to_fuse)
    check(stamp.is_valid and len(stamp.solids()) == 1, "Pocket bosses failed to fuse to the stamp")
    return stamp


def planar_delta(actual, expected):
    check(actual.hausdorff_distance(expected) < .002, "Manufacturing vector changed the approved outline")


def previews(meshes, placed, cuts, backing, relief, bosses, impression):
    colors = ["#bf8445", "#c58c51", "#ba844e", "#af373a", "#af373a", "#dc6565", "#dc6565"]
    orthographic(placed, colors, 68, -86).save(OUT / "toolset-preview.png")
    orthographic([meshes[1]], [colors[1]], 79, -89).save(OUT / "stamp-contact-face.png")
    # Draw the finished cookie orientation with the exact red cutouts
    # over the transferred relief so the actual temple junction is visible.
    closeup = new_figure((8, 5))
    ax = closeup.add_subplot()
    for region, color in ((cuts[0], "#f3cb88"), (relief, "#8c4b24"),
                          (cuts[1], "#bc2832"), (cuts[2], "#bc2832")):
        paint_region(ax, region, color)
    ax.set(xlim=(-49, -31), ylim=(-32, -9), aspect="equal")
    ax.axis("off")
    closeup.savefig(OUT / "temple-to-cap-closeup.png", dpi=180, bbox_inches="tight", pad_inches=.1)

    line_x = bosses["nose_pocket"].centroid.x
    figure = new_figure((10, 3.6))
    ax = figure.add_subplot()
    segments = trimesh.intersections.mesh_plane(meshes[1], [1, 0, 0], [line_x, 0, 0])
    profile = shapely.polygonize(shapely.linestrings(segments[:, :, 1:].round(6)))
    for polygon in profile.geoms:
        y, z = polygon.exterior.xy
        ax.fill([-value for value in y], [5+meshes[1].bounds[1, 2]-impression-value for value in z], color="#b58555")
    _, y0, _, y1 = backing.bounds
    ax.fill_between([-y1, -y0], 0, 5, color="#efc57e", alpha=.45, label="5 mm golden dough")
    ax.plot([], [], color="#b58555", linewidth=6, label="Stamp section")
    for name, label in (("cap_pocket", "Cap pocket"), ("nose_pocket", "Nose pocket")):
        boss = bosses[name]
        probe = shapely.LineString([(line_x, -65), (line_x, 5)]).intersection(boss)
        check(not probe.is_empty, f"Cross-section misses {label}")
        y = -probe.centroid.y
        ax.annotate(label, xy=(y, 5-impression), xytext=(y+8, 1.5),
                    arrowprops={"arrowstyle": "->"}, ha="center")
    ax.set(xlabel="Position from top of Santa (mm)", ylabel="Height (mm)", ylim=(0, 12))
    ax.set_aspect("equal")
    ax.legend(loc="upper right")
    figure.savefig(OUT / "press-cross-section.png", dpi=145, bbox_inches="tight")


def main():
    cfg = json.loads(CONFIG.read_text())
    approved, intended_backing, intended_relief, intended_bosses, _ = data = artwork(cfg)
    manufacturing_svg(cfg, *data)
    cuts, walls, backing, relief, bosses = read_manufacturing()
    for actual, expected in zip([*cuts, backing, relief, *bosses.values()],
                                [*approved, intended_backing, intended_relief, *intended_bosses.values()]):
        planar_delta(actual, affinity.scale(expected, yfact=-1, origin=(0, 0)))

    clearance = cuts[0].boundary.distance(backing)
    check(cuts[0].contains_properly(backing) and abs(clearance-cfg["embosser"]["clearance"]) < .002,
          "Incorrect backing fit")
    check(backing.contains_properly(relief), "Relief extends beyond the backing")
    back_z = cfg["embosser"]["backing"]
    detail_z = back_z + cfg["embosser"]["relief"]
    pocket_z = back_z + cfg["nose_pocket"]["projection"]
    check(cfg["cap_pocket"]["projection"] == cfg["nose_pocket"]["projection"], "Pocket heights must match")
    pocket_geometry = unary_union(list(bosses.values()))
    joined_relief = relief.union(pocket_geometry)
    check(len(polygons(joined_relief)) == 6, "Pocket bosses must join the face without merging the other details")
    transitions, chamfers = chamfer_transitions(backing, joined_relief, cfg["embosser"])
    stamp = joined_stamp(backing, transitions, bosses, back_z, detail_z, pocket_z)

    handle = build_handle(**cfg["handle"])
    center = polylabel(backing, tolerance=.01)
    handle_base = center.buffer(cfg["handle"]["base_r"])
    check(backing.contains_properly(handle_base), "Handle base extends beyond the backing")

    # The cap pusher is printed with its working face already down. The
    # matching cutter is printed rim-down and flipped before cutting.
    cap_opening = affinity.scale(cuts[1], xfact=-1, origin="centroid")
    cap, cap_face, cap_grip = build_nose_pusher_3x(cap_opening, clearance=cfg["pusher_clearance"], **cfg["cap_pusher"])
    nose, nose_face = build_nose_pusher(cuts[2], clearance=cfg["pusher_clearance"], **cfg["nose_pusher"])
    cutter_height = cfg["overlay_cutter"]["height"]
    pushers = []
    for opening, face, config in zip((cap_opening, cuts[2]), (cap_face, nose_face), (cfg["cap_pusher"], cfg["nose_pusher"])):
        aligned = affinity.translate(face, xoff=opening.centroid.x, yoff=opening.centroid.y)
        gap = opening.boundary.distance(aligned)
        check(opening.contains_properly(aligned) and abs(gap-cfg["pusher_clearance"]) < .002,
              "Pusher interference or excessive clearance")
        check(config["shaft_h"] > cutter_height, "Pusher grip hits the cutter before the face clears")
        pushers.append({"face_size_mm": dimensions(face), "clearance_mm": gap,
                        "straight_travel_past_edge_mm": config["shaft_h"]-cutter_height})
    check(cap_face.contains_properly(cap_grip), "Cap grip does not fit within the cap shaft")

    cutters = [cutter(o, w, {**cfg["cutter"], **cfg[kind]}, 0)
               for o, w, kind in zip(cuts, walls, ("base_cutter", "overlay_cutter", "overlay_cutter"))]
    solids = [cutters[0], stamp, handle, cutters[1], cutters[2], cap, nose]
    names = ["01_base_cutter", "02_base_embosser", "03_base_handle", "04_red_cap_cutter",
             "05_red_nose_cutter", "06_cap_pusher", "07_nose_pusher"]
    OUT.mkdir(parents=True, exist_ok=True)
    package = bd.Mesher()
    meshes, placed, plate = [], [], []
    report = {"artwork_sha256": sha256(SVG_INPUT.read_bytes()).hexdigest(),
              "manufacturing_svg_sha256": sha256(SVG_OUTPUT.read_bytes()).hexdigest(),
              "cookie_size_mm": dimensions(cuts[0]), "coloured_dough_sizes_mm": list(map(dimensions, cuts[1:])),
              "stamp_clearance_mm": clearance, "relief_islands": len(transitions),
              "relief_to_backing_edge_mm": backing.boundary.distance(relief),
              "chamfers": chamfers, "handle_center_cad_xy_mm": [center.x, center.y],
              "pushers": pushers, "parts": {}}
    x = 0
    for name, solid in zip(names, solids):
        print(f"Exporting {name}", flush=True)
        solid.label = name
        step = OUT / (name + ".step")
        stl = step.with_suffix(".stl")
        bd.export_step(solid, step)
        reopened = bd.import_step(step)
        check(len(reopened.solids()) == 1 and reopened.is_valid and abs(reopened.volume-solid.volume) < .001,
              f"{name} STEP round trip failed")
        bd.export_stl(solid, stl, tolerance=.001, angular_tolerance=.1)
        mesh = trimesh.load_mesh(stl)
        report["parts"][name] = mesh_checks(mesh, solid)
        meshes.append(mesh)
        lo = mesh.bounds[0]
        delta = (x-lo[0], -lo[1], -lo[2])
        moved = solid.moved(bd.Location(delta))
        moved.label = name
        plate.append(moved)
        package.add_shape(moved, linear_deflection=.001, angular_deflection=.1)
        placed.append(mesh.copy().apply_translation(delta))
        x += mesh.extents[0] + 5

    for mesh, opening, depth in zip((meshes[0], meshes[3], meshes[4]), cuts, (15, 10, 10)):
        for z in (1, 4, depth-.1):
            section_wall = section(mesh, z)
            hole, = section_wall.interiors
            planar_delta(Polygon(hole), opening)
    # These sections verify that the joins survive export and are present
    # through the shared working height, with both pocket tips still exact.
    joined_section = section(meshes[1], detail_z-.1)
    planar_delta(joined_section, joined_relief)
    connected = max(polygons(joined_section), key=lambda region: region.area)
    check(len(polygons(joined_section)) == 6 and connected.buffer(.002).covers(pocket_geometry),
          "Exported stamp leaves a gap between a pocket and the face")
    stamp_top = meshes[1].bounds[1, 2]
    top_bosses = polygons(section(meshes[1], stamp_top-.1))
    check(len(top_bosses) == len(bosses), "Pocket tips must reach the same depth")
    planar_delta(unary_union(top_bosses), pocket_geometry)
    for name, cutter_mesh in zip(POCKETS, (meshes[3], meshes[4]), strict=True):
        settings = cfg[name]
        opening = Polygon(section(cutter_mesh, 5).interiors[0])
        actual_boss, = [boss for boss in top_bosses if boss.contains_properly(opening)]
        gap = actual_boss.boundary.distance(opening)
        check(abs(gap-settings["clearance"]) < .002, f"{name} does not fit the printed pocket")
        report[name] = {
            "insert_size_mm": dimensions(opening), "pocket_size_mm": dimensions(actual_boss),
            "clearance_per_side_mm": gap, "projection_mm": settings["projection"],
            "connected_to_face": True,
            "target_impression_mm": settings["impression"],
            "face_impression_at_target_mm": settings["impression"]-(stamp_top-detail_z),
        }
    centreline = temple_centerline(relief)
    check(joined_section.buffer(.002).covers(centreline), "Temple tip extension is disconnected in the exported stamp")
    check(cuts[1].intersection(centreline).length >= 1
          and connected.covers(cuts[1].boundary.intersection(centreline)),
          "The temple line must cross the actual red cap edge")
    x_mid = bosses["nose_pocket"].centroid.x
    for name, boss in bosses.items():
        joins = boss.boundary.intersection(relief)
        if name == "nose_pocket":
            join_widths = [joins.intersection(box(lo, -65, hi, 0)).length
                           for lo, hi in ((0, x_mid), (x_mid, 55))]
        else:
            join_widths = [joins.length]
        check(min(join_widths) >= 1.5, f"{name} has a narrow groove connection")
        report[name]["groove_join_widths_mm"] = join_widths
    check(section(meshes[1], 3.01).within(backing.buffer(.002)), "Chamfer overhangs backing")
    for mesh, face, z in ((meshes[5], cap_face, 1), (meshes[6], nose_face, 39)):
        planar_delta(section(mesh, z), face)

    bd.export_step(bd.Compound(children=plate), OUT / "complete_toolset.step")
    package.write(OUT / "complete_toolset.3mf")
    (OUT / "geometry-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    previews(meshes, placed, cuts, backing, relief, bosses, cfg["nose_pocket"]["impression"])
    print("Santa CAD exports and geometry validation complete", flush=True)


if __name__ == "__main__":
    main()




