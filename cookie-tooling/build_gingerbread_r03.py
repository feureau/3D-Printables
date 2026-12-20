"""Upgrade Gingerbread V05's lipless stamp while retaining the bow tooling."""
from hashlib import sha256
import json
import shutil

import build123d as bd
import shapely
from shapely import Polygon, affinity
from shapely.ops import polylabel, unary_union
import trimesh

from build import dimensions, mesh_checks
from build_gingerbread_v2 import ROOT, simplify_region
from fixture import check, load_svg, polygons
from inspection import new_figure, section
from render import orthographic
from solid import Boundary, offset

PREVIOUS = ROOT / "releases/02-gingerbread-v05"
OUT = ROOT / "releases/03-chamfered-gingerbread"
EMBOSSER = "02_integrated_embosser"


def faces(body, bow):
    details = []
    for feature in polygons(body):
        y_min = feature.bounds[1]
        if feature.area > 5:
            # The smile was nominally 1.10 mm. The four cuff
            # and ankle strokes were nominally 0.95 mm.
            feature = offset(feature, .25 if y_min > -17 else .325)
        details.append(simplify_region(feature))
    bow_marks = sorted(polygons(bow), key=lambda p: p.centroid.x)
    revised_bow = []
    for i, feature in enumerate(bow_marks):
        if i in (0, 3):
            feature = affinity.translate(feature, xoff=-.65 if i == 0 else .65)
            feature = offset(feature, .43)
        else:
            feature = offset(feature, .23)
        revised_bow.append(simplify_region(feature))
    check(len(details) == 10 and len(revised_bow) == 4, "Expected the ten body and four bow details")
    return details, revised_bow


def roots(backing, features, options, fixed=None):
    output = []
    for i, feature in enumerate(features):
        check(backing.contains_properly(feature), "Raised detail escapes its backing")
        gap = min((feature.distance(other) for j, other in enumerate(features) if i != j), default=10)
        limit = min((gap-.13)/2, feature.distance(backing.boundary)-.04)
        if fixed is not None:
            limit = min(limit, feature.distance(fixed)-.14)
        run, rise = next(((run, rise) for run, rise in options if run <= limit), (0, 0))
        check(run > 0, "Insufficient room for a cleaning chamfer")
        foot = simplify_region(feature.buffer(run, quad_segs=8))
        output.append((feature, foot, rise, run))
    combined = unary_union([foot for _, foot, _, _ in output])
    check(len(polygons(combined)) == len(features), "Chamfer roots merge")
    return output


def loft_band(b, feature, foot, z, rise, top):
    low_vertices = set(map(tuple, shapely.get_coordinates(foot)))
    for tri in shapely.constrained_delaunay_triangles(foot-feature).geoms:
        b.panel([(x, y, z if (x, y) in low_vertices else z+rise)
                 for x, y in list(tri.exterior.coords)[:-1]])
    b.sides(feature, z+rise, top)


def make_stamp(backing, body, pocket, marks):
    # A single sewn shell keeps the pocket and its smaller top detail
    # properly supported without coincident surfaces or internal seams.
    b = Boundary()
    b.flat(backing, 0)
    b.sides(backing, 0, 3)
    b.flat(backing - unary_union([row[1] for row in (*body, pocket)]), 3)
    for feature, foot, rise, _ in body:
        loft_band(b, feature, foot, 3, rise, 6)
        b.flat(feature, 6)
    boss, boss_root, rise, _ = pocket
    loft_band(b, boss, boss_root, 3, rise, 6.8)
    b.flat(boss - unary_union([row[1] for row in marks]), 6.8)
    for feature, foot, rise, _ in marks:
        loft_band(b, feature, foot, 6.8, rise, 7.5)
        b.flat(feature, 7.5)
    return b.finish()


def run_summary(rows):
    return [{"run_mm": run, "rise_mm": rise,
             "root_gap_mm": min(foot.distance(peer[1]) for peer in rows if peer[1] is not foot)}
            for _, foot, rise, run in rows]


def main(out=OUT, previous=PREVIOUS, revise_faces=None, revisions=("Revision 02", "Revision 03")):
    cfg = json.loads((ROOT/"config/gingerbread-v05.json").read_text())
    source = ROOT/cfg["source_svg"]
    cuts, layers = load_svg(source, cfg)
    opening = simplify_region(cuts[0][0])
    backing = simplify_region(offset(opening, -.70))
    boss = simplify_region(layers[2].region)
    body_tips, bow_tips = faces(layers[1].region, layers[3].region)
    revision_details = {}
    if revise_faces is not None:
        body_tips, revision_details = revise_faces(layers[1].region, body_tips, backing)
    boss_root = simplify_region(boss.buffer(.35, quad_segs=8))
    check(backing.contains_properly(boss_root), "Bow root reaches the backing edge")
    body = roots(backing, body_tips, ((.60, 1.30), (.35, .70), (.25, .55), (.18, .45)), fixed=boss_root)
    marks = roots(boss, bow_tips, ((.25, .38), (.15, .32), (.12, .28), (.08, .24)))
    stamp = make_stamp(backing, body, (boss, boss_root, .70, .35), marks)
    stamp.label = EMBOSSER

    out.mkdir(parents=True, exist_ok=True)
    step = out/(EMBOSSER+".step")
    bd.export_step(stamp, step)
    reopened = bd.import_step(step)
    check(reopened.is_valid and len(reopened.solids()) == 1 and abs(reopened.volume-stamp.volume) < .001,
          "Stamp STEP round trip failed")
    bd.export_stl(stamp, step.with_suffix(".stl"), tolerance=.001, angular_tolerance=.1)
    mesh = trimesh.load_mesh(step.with_suffix(".stl"))

    def previous_mesh(name):
        return trimesh.load_mesh(previous/(name+".stl"))

    measured_backing, measured_body, measured_pocket, measured_bow = [section(mesh, z) for z in (2, 5.9, 6.7, 7.4)]
    for actual, expected in ((measured_backing, backing), (measured_body, unary_union([boss,*body_tips])),
                             (measured_pocket, boss), (measured_bow, unary_union(bow_tips))):
        check(actual.hausdorff_distance(expected) < .002 and len(polygons(actual)) == len(polygons(expected)),
              "Export changes a relief section")
    main_cutter = previous_mesh("01_main_cutter")
    bow_opening = Polygon(section(previous_mesh("03_bow_cutter"), 5).interiors[0])
    clearance = measured_pocket.boundary.distance(bow_opening)
    check(measured_pocket.contains_properly(bow_opening) and abs(clearance-.15) < .003, "Bow insert fit failed")
    centre = polylabel(backing, tolerance=.05)
    handle = previous_mesh("04_embosser_handle")
    handle_base = affinity.translate(section(handle, 1), xoff=centre.x, yoff=centre.y)
    check(backing.contains_properly(handle_base), "Handle base does not fit")
    slide = opening.boundary.distance(measured_backing)
    for z in (1, 4, main_cutter.extents[2]-.1):
        opening_mesh = Polygon(section(main_cutter, z).interiors[0])
        check(opening_mesh.hausdorff_distance(opening) < .002 and opening_mesh.contains_properly(backing),
              "Stamp or handle interferes with cutter travel")
    report = {"source_sha256": sha256(source.read_bytes()).hexdigest(), "cookie_size_mm": dimensions(opening),
              "stamp": mesh_checks(mesh, stamp), "backing_mm": 3,
              "body_projection_mm": 3, "bow_pocket_projection_mm": 3.8, "bow_detail_projection_mm": 4.5,
              "body_nominal_ridge_mm": 1.6, "bow_outer_nominal_ridge_mm": 1.6, "bow_centre_nominal_ridge_mm": 1.2,
              "stamp_sliding_clearance_mm": slide, "bow_inlay_clearance_mm": clearance,
              "minimum_bow_to_body_root_gap_mm": min(boss_root.distance(row[1]) for row in body),
              "handle_glue_center_xy_mm": [centre.x, centre.y],
              "body_chamfers": run_summary(body), "bow_detail_chamfers": run_summary(marks),
              "bow_root_chamfer_mm": [0.35, 0.70], **revision_details}

    for file in previous.glob("0*.*"):
        if file.suffix in (".stl", ".step") and file.stem != EMBOSSER:
            shutil.copyfile(file, out/file.name)
    package = bd.Mesher()
    plate = []
    x = 0
    for file in sorted(OUT.glob("0*.step")):
        solid = stamp if file.stem == EMBOSSER else bd.import_step(file)
        bounds = solid.bounding_box()
        placed = solid.moved(bd.Location((x-bounds.min.X, -bounds.min.Y, -bounds.min.Z)))
        placed.label = file.stem
        plate.append(placed)
        package.add_shape(placed, linear_deflection=.001, angular_deflection=.1)
        x += bounds.size.X+5
    bd.export_step(bd.Compound(children=plate), out/"complete_toolset.step")
    package.write(out/"complete_toolset.3mf")
    (out/"geometry-validation.json").write_text(json.dumps(report, indent=2)+"\n")
    fig = new_figure((10, 5))
    for ax, model, label in zip(fig.subplots(1, 2), (previous_mesh(EMBOSSER), mesh), revisions):
        ax.imshow(orthographic([model], ["#bf854f"], 73, -90, pixels=850))
        ax.set_title(label)
        ax.axis("off")
    fig.savefig(out/"embosser-preview.png", dpi=165, bbox_inches="tight")
    print(f"{revisions[-1]} Gingerbread geometry and fit verified.", flush=True)


if __name__ == "__main__":
    main()

