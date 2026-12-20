"""Verify each sequential Orca plate and all stamped details after slicing."""
from collections import defaultdict
from itertools import groupby
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from shapely import MultiLineString, affinity
from shapely.ops import unary_union
import trimesh

from build_snowman_r03_orca import CONFIG, LAYOUT, OUT, POSITIONS, PROFILE, PROJECT
from fixture import check, polygons
from inspection import section

AXES = re.compile(r"\b([XYE])(-?(?:\d+(?:\.\d*)?|\.\d+))")
STAMP_FEATURES = {"02_vanilla_embosser": 2, "05_cocoa_embosser": 2, "08_red_embosser": 10}


def read_gcode(code):
    order = []
    raft = defaultdict(set)
    sparse = defaultdict(set)
    models = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    settings = {}
    position = dict.fromkeys("XYE", 0.0)
    obj, z, width, role = None, 0., .4, ""
    for line in code.splitlines():
        if line.startswith("; printing object "):
            obj = line.split()[3]
            order.append(obj)
        elif line.startswith("; stop printing object "):
            obj = None
        elif line.startswith(";Z:"):
            z = float(line[3:])
        elif line.startswith(";TYPE:"):
            role = line[6:]
        elif line.startswith(";WIDTH:"):
            width = float(line[7:])
        elif line.startswith("; ") and " = " in line:
            k, v = line[2:].split(" = ", 1)
            settings[k] = v
        elif line.startswith(("G0 ", "G1 ", "G92 ")):
            next_position = {**position, **{a: float(v) for a, v in AXES.findall(line.split(";")[0])}}
            a = position["X"], position["Y"]
            b = next_position["X"], next_position["Y"]
            if obj and line.startswith("G1 ") and next_position["E"] > position["E"] and a != b:
                if role.startswith("Support"):
                    raft[obj].add(z)
                else:
                    models[obj][z][width].append((a, b))
                    if role == "Sparse infill":
                        sparse[obj].add(z)
            position = next_position
        elif obj and line.startswith(("M83", "G2 ", "G3 ")):
            raise ValueError("Unsupported G-code extrusion mode in audit")
    return [name for name, _ in groupby(order)], models, raft, sparse, settings


def verify(path, *, project=PROJECT, layout=LAYOUT, positions=POSITIONS,
           stamp_features=STAMP_FEATURES, detail_sections=None):
    expected = {"raft_layers": "2", "raft_contact_distance": "0.2", "raft_expansion": "1.5",
                "raft_first_layer_density": "90%", "raft_first_layer_expansion": "2",
                "brim_type": "no_brim", "enable_support": "0", "print_sequence": "by object",
                "layer_height": "0.15", "curr_bed_type": "High Temp Plate", "use_relative_e_distances": "0"}
    results = {"settings": expected, "plates": []}
    with ZipFile(path) as package:
        profile = json.loads(package.read(PROFILE))
        for key, value in expected.items():
            check(profile[key] == value, f"Saved process lost {key}: {profile[key]}")
        for key, temperature in (("hot_plate_temp", 105), ("hot_plate_temp_initial_layer", 105),
                                 ("nozzle_temperature", 240), ("nozzle_temperature_initial_layer", 240)):
            check(int(profile[key][0]) == temperature, f"Unexpected {key}")
        config = ET.fromstring(package.read(CONFIG))
        check(len(config.findall("plate")) == len(layout)
              and len(config.findall("object")) == sum(len(names) for _, _, names in layout), "Incorrect project layout")
        overrides = {}
        for node in config.findall("object"):
            meta = {m.get("key"): m.get("value") for m in node.findall("metadata")}
            if "sparse_infill_density" in meta:
                overrides[meta["name"]] = meta["sparse_infill_density"]
        check(overrides == dict.fromkeys(stamp_features, "100%"), "Solid infill must apply to the three embossers only")
        for index, (title, _, names) in enumerate(layout, 1):
            order, models, raft, sparse, settings = read_gcode(package.read(f"Metadata/plate_{index}.gcode").decode())
            check(tuple(order) == names, f"Unexpected object order: {order}")
            check(all(settings[key] == value for key, value in expected.items()), "G-code lost the saved ABS+ defaults")
            records = {}
            for name, (x, y) in zip(names, positions[:len(names)], strict=True):
                mesh = trimesh.load_mesh(project.parent / (name + ".stl"))
                heights = sorted(models[name])
                check(len(raft[name]) == 2 and max(raft[name]) < heights[0], f"Expected exactly two raft layers under {name}")
                check(max(b-a for a, b in zip(heights, heights[1:])) <= .151, f"{name} has a missing extrusion layer")
                check(abs((heights[-1]-heights[0]+.15)-mesh.extents[2]) < .15, f"{name} spans the wrong model height")
                cx, cy = mesh.bounds.mean(axis=0)[:2]
                def section_coverage(section_z, slice_z):
                    target = affinity.translate(section(mesh, section_z), xoff=x-cx, yoff=y-cy)
                    paths = unary_union([MultiLineString(lines).buffer(w/2) for w, lines in models[name][slice_z].items()])
                    cover = [region.intersection(paths).area/region.area for region in polygons(target)]
                    check(min(cover) > .82, f"{name} has low detail coverage at {section_z} mm: {cover}")
                    return [round(v, 4) for v in cover]

                coverage = section_coverage(mesh.bounds[1, 2]-.1, heights[-1])
                if name in stamp_features:
                    check(len(coverage) == stamp_features[name] and not sparse[name], f"{name} lost detail or has sparse infill")
                records[name] = {"model_layers": len(heights), "raft_z_mm": sorted(raft[name]),
                                 "sparse_infill_layers": len(sparse[name]), "top_coverage_by_feature": coverage}
                if detail_sections and name in detail_sections:
                    checks = {}
                    for nominal_z, expected_features in detail_sections[name].items():
                        datum = heights[0]-.15
                        actual_z = min(heights, key=lambda z: abs(z-datum-nominal_z))
                        inspected = section_coverage(nominal_z-.1, actual_z)
                        check(len(inspected) == expected_features, f"{name} lost features at {nominal_z} mm")
                        checks[str(nominal_z)] = {"layer_z_mm": actual_z, "coverage_by_feature": inspected}
                    records[name]["intermediate_sections"] = checks
            results["plates"].append({"title": title, "order": order, "parts": records})
    return results




if __name__=='__main__':
    from build_snowman_r05 import out,project,jobs
    sliced=jobs/'snowman_65mm_r05.gcode.3mf'
    audit=verify(sliced,project=project,detail_sections={"02_vanilla_embosser":{6:8}})
    (out/'slice.json').write_text(json.dumps(audit,indent=2))
    with ZipFile(sliced) as z:
        for i in range(1,4):
            (jobs/f'snowman_r05_{i}.gcode').write_bytes(z.read(f'Metadata/plate_{i}.gcode'))
    print('Verified all plates')

