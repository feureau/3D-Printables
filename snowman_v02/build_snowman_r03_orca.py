"""Package the Snowman tools in the saved Vyper ABS+ process."""
import json
import os
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import trimesh

from build_snowman_r03 import OUT, PREVIOUS

TEMPLATE = PREVIOUS / "snowman_v02_v2_toolset.3mf"
PROJECT = OUT / "snowman_45mm_r03_vyper.3mf"
MODEL = "3D/3dmodel.model"
CONFIG = "Metadata/model_settings.config"
PROFILE = "Metadata/project_settings.config"
CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
PRODUCTION = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}"
MATRIX = "1 0 0 0 1 0 0 0 1"
LAYOUT = (
    ("Vanilla base", (0, 0), ("02_vanilla_embosser", "01_vanilla_cutter", "03_vanilla_handle")),
    ("Cocoa hat", (1, 0), ("05_cocoa_embosser", "04_cocoa_cutter", "06_cocoa_handle")),
    ("Red scarf", (0, -1), ("08_red_embosser", "07_red_cutter", "09_red_handle")),
)
POSITIONS = ((44, 46), (175, 162), (44, 190))


def meta(parent, key, value):
    ET.SubElement(parent, "metadata", key=key, value=str(value))


def xml(node):
    ET.indent(node)
    return ET.tostring(node, encoding="utf-8", xml_declaration=True)


def load_process(profile, explicit):
    if explicit is None:
        presets = Path(os.environ["APPDATA"]) / "OrcaSlicer/user"
        explicit, = presets.glob(f"*/process/{profile['print_settings_id']}.json")
    saved = json.loads(explicit.read_text(encoding="utf-8-sig"))
    metadata = {"from", "inherits", "name", "version", "instantiation"}
    saved_options = {key: value for key, value in saved.items() if key in profile and key not in metadata}
    changed = {key for key, value in saved_options.items() if profile[key] != value}
    profile.update(saved_options)
    process_differences = profile["different_settings_to_system"][0].split(";")
    profile["different_settings_to_system"][0] = ";".join(sorted(changed.union(process_differences)))
    if (profile["brim_type"], profile["raft_layers"], profile["print_sequence"]) != ("no_brim", "2", "by object"):
        raise ValueError("Expected the workshop Vyper ABS+ process with a two-layer raft")
    return profile


def generate(preset=None, *, template_path=TEMPLATE, project=PROJECT, layout=LAYOUT,
             positions=POSITIONS, profile_template=None):
    with ZipFile(template_path) as template:
        config = ET.fromstring(template.read(CONFIG))
        profile = json.loads(template.read(PROFILE))
        model = ET.fromstring(template.read(MODEL))
        package = {name: template.read(name) for name in template.namelist()
                   if name in ("[Content_Types].xml", "_rels/.rels", "3D/_rels/3dmodel.model.rels")
                   or name.startswith("3D/Objects/")}

    if profile_template is not None:
        with ZipFile(profile_template) as source:
            profile = json.loads(source.read(PROFILE))
    profile = load_process(profile, preset)

    ET.register_namespace("", CORE[1:-1])
    ET.register_namespace("p", PRODUCTION[1:-1])
    model.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
    for node in list(model):
        if node.get("name", "").startswith("Thumbnail"):
            model.remove(node)
    original_items = {item.get("objectid"): item for item in model.find(CORE + "build")}
    build = model.find(CORE + "build")
    build[:] = []
    resources = {obj.get("id"): obj for obj in model.find(CORE + "resources")}
    objects = {o.find("./metadata[@key='name']").get("value"): o for o in config.findall("object")}
    for old_plate in config.findall("plate"):
        config.remove(old_plate)
    for old_assembly in config.findall("assemble"):
        config.remove(old_assembly)
    assembly = ET.Element("assemble")

    bed = [tuple(map(float, point.split("x"))) for point in profile["printable_area"]]
    width, height = (max(v)-min(v) for v in zip(*bed))
    for plate_idx, (title, (ox, oy), names) in enumerate(layout, 1):
        plate = ET.SubElement(config, "plate")
        meta(plate, "plater_id", plate_idx)
        meta(plate, "plater_name", title)
        meta(plate, "locked", "false")
        for name, (x, y) in zip(names, positions[:len(names)], strict=True):
            obj = objects[name]
            obj_id = obj.get("id")
            file = resources[obj_id].find(f"{CORE}components/{CORE}component").get(PRODUCTION + "path")[1:]
            child = ET.fromstring(package[file])
            mesh = trimesh.load_mesh(project.parent / (name + ".stl"))
            if name.endswith("_embosser"):
                meta(obj, "sparse_infill_density", "100%")
            mesh_node = child.find(f".//{CORE}mesh")
            mesh_node[:] = []
            vertices = ET.SubElement(mesh_node, CORE + "vertices")
            for vertex in mesh.vertices-mesh.bounds.mean(axis=0):
                ET.SubElement(vertices, CORE + "vertex", dict(zip("xyz", (f"{v:.9g}" for v in vertex))))
            triangles = ET.SubElement(mesh_node, CORE + "triangles")
            for face in mesh.faces:
                ET.SubElement(triangles, CORE + "triangle", dict(zip(("v1", "v2", "v3"), map(str, face))))
            package[file] = xml(child)

            transform = f"{MATRIX} {x+ox*width*1.2:g} {y+oy*height*1.2:g} {mesh.extents[2]/2:.9g}"
            item = original_items[obj_id]
            item.set("transform", transform)
            build.append(item)
            instance = ET.SubElement(plate, "model_instance")
            meta(instance, "object_id", obj_id)
            meta(instance, "instance_id", 0)
            meta(instance, "identify_id", 600+int(obj_id))
            ET.SubElement(assembly, "assemble_item", object_id=obj_id, instance_id="0",
                          transform=transform, offset="0 0 0")

    config.append(assembly)
    package[MODEL] = xml(model)
    package[CONFIG] = xml(config)
    package[PROFILE] = json.dumps(profile, indent=2)
    with ZipFile(project, "w", ZIP_DEFLATED) as output:
        for filename, data in package.items():
            output.writestr(filename, data)
    print(project, flush=True)


if __name__ == "__main__":
    generate(Path(sys.argv[1]) if len(sys.argv) > 1 else None)


