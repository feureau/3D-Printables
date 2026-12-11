"""Build a sloped root on Reindeer relief and export the numbered revision."""
from pathlib import Path
import json
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET

import numpy as np
import shapely
from shapely import Polygon
from shapely.ops import unary_union
import trimesh
import build123d as bd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "cookie-tooling"))
from fixture import check, polygons
from solid import Boundary
from build import mesh_checks
from inspection import section

RELEASE = ROOT / "releases/03-chamfered-relief"
CHAMFER = 0.30
CHAMFER_HEIGHT = 0.30
REVISION = "03"


def mouth_pair(detail, scale):
    pair = [p for p in polygons(detail)
            if p.bounds[0] < 0 < p.bounds[2] and -27 < p.centroid.y / scale < -22]
    check(len(pair) == 2, "Could not identify the smile and muzzle")
    return sorted(pair, key=lambda p: p.area)


def back_and_relief(source, backing_height):
    mesh = trimesh.load_mesh(source)
    return section(mesh, backing_height / 2).simplify(.0001), section(mesh, backing_height + 1.5).simplify(.0001)


def build_stamp(backing, detail, backing_height, chamfer, extra_relief=None, backing_margin=None):
    original_holes = [Polygon(ring) for p in polygons(detail) for ring in p.interiors]
    expanded = detail.buffer(chamfer, quad_segs=8)
    if backing_margin is not None:
        expanded = expanded.intersection(backing.buffer(-backing_margin))
        check(expanded.contains_properly(detail), "Clipped chamfer must surround each feature")
    # Adjacent sides can seal off a tiny new pocket at the root. Fill that pocket.
    foot = unary_union([Polygon(p.exterior, [ring.coords for ring in p.interiors
                                            if any(h.covers(Polygon(ring).representative_point()) for h in original_holes)])
                        for p in polygons(expanded)])
    check(backing.contains_properly(foot), "Chamfer overtakes the backing edge")
    check(len(polygons(foot)) == len(polygons(detail)), "Chamfer joins adjacent details")
    transitions = [(detail, foot, CHAMFER_HEIGHT)]
    if extra_relief is not None:
        boss, boss_run, boss_rise = extra_relief
        boss_foot = boss.buffer(boss_run, quad_segs=8)
        check(backing.contains_properly(boss_foot), "Nose root exceeds backing")
        check(foot.disjoint(boss_foot), "Nose root touches existing relief")
        transitions.append((boss, boss_foot, boss_rise))

    return build_stamp_from_roots(backing, backing_height, transitions)


def build_stamp_from_roots(backing, backing_height, transitions, projections=None):
    boundary = Boundary()
    boundary.flat(backing, 0)
    boundary.sides(backing, 0, backing_height)
    boundary.flat(backing - unary_union([root for _, root, _ in transitions]), backing_height)
    if projections is None:
        projections = [3] * len(transitions)
    for (feature, root, rise), projection in zip(transitions, projections, strict=True):
        check(0 < rise < projection, "Relief chamfer rise must be below its tip")
        lower_points = set(map(tuple, shapely.get_coordinates(root)))
        for triangle in shapely.constrained_delaunay_triangles(root - feature).geoms:
            boundary.panel([(x, y, backing_height if (x, y) in lower_points else backing_height + rise)
                            for x, y in list(triangle.exterior.coords)[:-1]])
        boundary.sides(feature, backing_height + rise, backing_height + projection)
        boundary.flat(feature, backing_height + projection)
    return boundary.finish()


def write_project(source, target, revised, original):
    cfg = "Metadata/model_settings.config"
    geom = "3D/Objects/02_caramel_embosser_2.model"
    with ZipFile(source) as original_project:
        settings = ET.fromstring(original_project.read(cfg))
        stamp, = [o for o in settings.findall("object")
                  if o.find("metadata[@key='name']").get("value") == "02_caramel_embosser"]
        check(stamp.find("metadata[@key='sparse_infill_density']").get("value") == "100%",
              "Expected the solid embosser override")
        model = original_project.read(geom).decode()
        coords = np.array([[float(v.get(axis)) for axis in "xyz"]
                           for v in ET.fromstring(model).findall(".//{*}vertex")])
        shift = coords.min(axis=0) - original.bounds[0]
        check(np.allclose(coords.max(axis=0), original.bounds[1] + shift, atol=.001),
              "Archived project mesh has an unexpected transform")
        vertices = "".join(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>' for x, y, z in revised.vertices + shift)
        triangles = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in revised.faces)
        replacement, count = re.subn(r"<mesh>.*?</mesh>", f"<mesh><vertices>{vertices}</vertices><triangles>{triangles}</triangles></mesh>", model, flags=re.S)
        check(count == 1, "Expected one archived embosser mesh")
        with ZipFile(target, "w", ZIP_DEFLATED) as package:
            for item in original_project.namelist():
                package.writestr(item, replacement.encode() if item == geom else original_project.read(item))


def main():
    variants = [
        (1, "45mm", ROOT/"releases/02-mouth-gap/45mm", 3),
        (1.75, "78p75mm", ROOT/"releases/02-mouth-gap/78p75mm", 3),
        (3, "135mm", ROOT/"releases/01-original/135mm", 3.5),
    ]
    for factor, label, previous, backing_height in variants:
        if len(sys.argv) > 1 and label not in sys.argv[1:]:
            continue
        print(f"Building {label}", flush=True)
        out = RELEASE / label
        out.mkdir(parents=True, exist_ok=True)
        source = previous / "02_caramel_embosser.stl"
        backing, detail = back_and_relief(source, backing_height)
        smile, chin = mouth_pair(detail, factor)
        rest = detail.difference(smile)
        original_gap = smile.distance(chin)
        if original_gap < 2.02 + 2*CHAMFER:
            span = max(abs(smile.bounds[0]), abs(smile.bounds[2]))
            for step in range(1, 201):
                lift = step * .01
                edited = Polygon([(x, y + lift*(.35 + .65*(1-(x/span)**2)**2)) for x, y in smile.exterior.coords])
                if edited.distance(chin) >= 2.02 + 2*CHAMFER:
                    check(edited.is_valid and edited.disjoint(rest), "Edited smile overlaps other detail")
                    detail = unary_union([rest, edited])
                    break
            else:
                raise ValueError("Could not preserve 2 mm at the chamfer")
        solid = build_stamp(backing, detail, backing_height, CHAMFER)
        stl = out/"02_caramel_embosser.stl"
        step = out/"02_caramel_embosser.step"
        bd.export_stl(solid, stl)
        bd.export_step(solid, step)
        reopened = bd.import_step(step)
        check(reopened.is_valid and len(reopened.solids()) == 1, "STEP round-trip failed")
        mesh = trimesh.load_mesh(stl)
        report = mesh_checks(mesh, solid)
        at_foot = section(mesh, backing_height + .001)
        at_tip = section(mesh, backing_height + 2)
        foot_gap = mouth_pair(at_foot, factor)
        tip_gap = mouth_pair(at_tip, factor)
        root_gap = foot_gap[0].distance(foot_gap[1])
        check(root_gap >= 2, "Exported mouth gap at root is under 2 mm")
        stock = ROOT / "releases/01-original" / label
        nose_mesh = trimesh.load_mesh(stock / "03_red_cutter.stl")
        nose_opening = Polygon(section(nose_mesh, 1.5).interiors[0])
        nose_gap = foot_gap[0].distance(nose_opening)
        check(nose_gap > 0, "Chamfered smile intersects the nose")
        report.update(chamfer_width_mm=CHAMFER, chamfer_height_mm=CHAMFER_HEIGHT, root_gap_mm=root_gap, tip_gap_mm=tip_gap[0].distance(tip_gap[1]),
                      smile_to_nose_gap_mm=nose_gap)
        (out/"validation.json").write_text(json.dumps(report, indent=2))
        if factor == 1:
            write_project(previous/"reindeer_v01_45mm_solid_embosser.3mf",
                          out/f"reindeer_45mm_r{REVISION}_solid_embosser.3mf", mesh, trimesh.load_mesh(source))
        print(f"{label}: root gap {root_gap:.3f} mm", flush=True)


if __name__ == "__main__":
    main()






