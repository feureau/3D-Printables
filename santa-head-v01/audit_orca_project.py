"""Verify the saved Orca project and each object's last extrusion layer."""
from collections import defaultdict
from itertools import groupby
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from shapely import MultiLineString, Point, affinity, box
from shapely.ops import unary_union
import trimesh

from build_orca_project import LAYOUT, PROFILE, SETTINGS, TARGET
from build_santa import CONFIG, OUT, read_manufacturing, temple_centerline
from fixture import check, polygons
from inspection import section


def read_paths(code):
    objects = []
    layers = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    position = dict.fromkeys("XYE", 0.0)
    settings = {}
    width, layer_z, obj, kind = .4, 0, None, ""
    for line in code.splitlines():
        if line.startswith("; printing object "):
            obj = line.split()[3]
            objects.append(obj)
        elif line.startswith("; stop printing object "):
            obj = None
        elif line.startswith(";Z:"):
            layer_z = float(line[3:])
        elif line.startswith(";TYPE:"):
            kind = line[6:]
            check(not kind.startswith("Support"), "Unexpected support or raft extrusion")
        elif line.startswith(";WIDTH:"):
            width = float(line[7:])
        elif line.startswith("; ") and " = " in line:
            key, value = line[2:].split(" = ", 1)
            settings[key] = value
        elif line.startswith(("G1 ", "G0 ", "G92 ")):
            axes = {a: float(v) for a, v in re.findall(r"\b([XYE])(-?(?:\d+(?:\.\d*)?|\.\d+))", line.split(";")[0])}
            new = {**position, **axes}
            if (obj and line.startswith("G1 ") and new["E"] > position["E"]
                    and (new["X"], new["Y"]) != (position["X"], position["Y"]) and kind != "Brim"):
                layers[obj][layer_z][width].append(((position["X"], position["Y"]), (new["X"], new["Y"])))
            position = new
        elif obj and line.startswith(("M83", "G2 ", "G3 ")):
            raise ValueError(f"Unsupported extrusion mode in audit: {line}")
    return [name for name, _ in groupby(objects)], layers, settings


def verify(project):
    report = {"plates": []}
    with ZipFile(project) as archive:
        config = json.loads(archive.read(PROFILE))
        doc = ET.fromstring(archive.read(SETTINGS))
        check(len(doc.findall("object")) == 7 and len(doc.findall("plate")) == 3, "Missing parts or plates")
        stamp, = [o for o in doc.findall("object") if o.find("./metadata[@key='name']").get("value") == "02_base_embosser"]
        check(stamp.find("./metadata[@key='sparse_infill_density']").get("value") == "100%", "Stamp infill changed")
        properties = ("print_sequence", "brim_type", "brim_width", "raft_layers", "enable_support", "layer_height",
                      "nozzle_diameter", "printer_settings_id", "filament_settings_id", "printable_area",
                      "extruder_clearance_radius")
        report["settings"] = {key: config[key] for key in properties}
        for index, (title, _, placements) in enumerate(LAYOUT, 1):
            code = archive.read(f"Metadata/plate_{index}.gcode").decode()
            order, layers, path_settings = read_paths(code)
            check(path_settings["print_sequence"] == "by object" and path_settings["raft_layers"] == "0"
                  and path_settings["brim_width"] == "10" and path_settings["use_relative_e_distances"] == "0",
                  "Generated G-code settings changed")
            check(sorted(order) == sorted(placements), f"Objects missing or interleaved on plate {index}")
            parts = {}
            for obj in order:
                obj_layers = layers[obj]
                mesh = trimesh.load_mesh(OUT / f"{obj}.stl")
                top = max(obj_layers)
                target = mesh.bounds[1, 2]
                check(abs(top-target) <= .14 and max(b-a for a, b in zip(sorted(obj_layers), sorted(obj_layers)[1:])) <= .201,
                      f"Extrusion layer missing on {obj}")
                x, y = placements[obj]
                cx, cy = mesh.bounds.mean(axis=0)[:2]

                def footprints_at(z):
                    return unary_union([MultiLineString(segs).buffer(width/2)
                                        for width, segs in obj_layers[z].items()])

                def coverage_at(z, paths):
                    expected = section(mesh, min(z-.10, target-.001))
                    expected = affinity.translate(expected, xoff=x-cx, yoff=y-cy)
                    coverage = [region.intersection(paths).area/region.area for region in polygons(expected)]
                    check(min(coverage) > .7, f"Missing top-surface toolpaths on {obj} at {z} mm: {coverage}")
                    return [round(value, 4) for value in coverage]

                result = {"extrusion_layers": len(obj_layers), "top_z_mm": top,
                          "top_surface_coverage_by_island": coverage_at(top, footprints_at(top))}
                if obj == "02_base_embosser":
                    stamp_config = json.loads(CONFIG.read_text())["embosser"]
                    detail_z = stamp_config["backing"] + stamp_config["relief"]
                    face_layer = max(z for z in obj_layers if z <= detail_z+.05)
                    face_paths = footprints_at(face_layer)
                    face_coverage = coverage_at(face_layer, face_paths)
                    check(len(face_coverage) == 6 and len(result["top_surface_coverage_by_island"]) == 2,
                          "Expected six detail regions with connected pocket bases and two separate pocket tips")
                    _, _, _, relief, bosses = read_manufacturing()
                    nose_x = bosses["nose_pocket"].centroid.x
                    nose_joins = bosses["nose_pocket"].boundary.intersection(relief)
                    joins = {
                        "temple_to_cap": bosses["cap_pocket"].boundary.intersection(relief),
                        "moustache_to_nose_stamp_left": nose_joins.intersection(box(0, -65, nose_x, 0)),
                        "moustache_to_nose_stamp_right": nose_joins.intersection(box(nose_x, -65, 55, 0)),
                    }
                    local_coverage = {}
                    for name, join in joins.items():
                        join = affinity.translate(join, xoff=x-cx, yoff=y-cy)
                        ratio = face_paths.intersection(join).length/join.length
                        check(ratio > .8, f"Missing extrusion at {name}")
                        local_coverage[name] = round(ratio, 4)
                    temple_line = affinity.translate(temple_centerline(relief),
                                                     xoff=x-cx, yoff=y-cy)
                    temple_coverage = face_paths.intersection(temple_line).length/temple_line.length
                    # At the T-junction, perimeters can stay joined while
                    # the centreline crosses a small gap between roads.
                    corridor = face_paths.intersection(temple_line.buffer(.6))
                    endpoints = [Point(temple_line.coords[i]) for i in (0, -1)]
                    continuous = any(all(region.distance(end) < .15 for end in endpoints)
                                     for region in polygons(corridor))
                    check(continuous and temple_coverage >= .95, "Extrusion breaks along the temple tip extension")
                    result["temple_tip_extension_continuous"] = continuous
                    result["temple_tip_extension_extrusion_coverage"] = round(temple_coverage, 4)
                    result["groove_join_extrusion_coverage"] = local_coverage
                    result["facial_detail_layer_z_mm"] = face_layer
                    result["facial_detail_and_boss_coverage_by_island"] = face_coverage
                parts[obj] = result
            report["plates"].append({"title": title, "order": order, "parts": parts})
    return report


if __name__ == "__main__":
    saved = Path(sys.argv[1])
    results = verify(saved)
    TARGET.write_bytes(saved.read_bytes())
    (OUT / "orca-slice-audit.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


