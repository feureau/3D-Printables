"""Create a By object Vyper project from the seven Santa print meshes."""
import json
import xml.etree.ElementTree as ET
from uuid import uuid5, NAMESPACE_URL
from zipfile import ZipFile, ZIP_DEFLATED

import trimesh

from build_santa import OUT, ROOT

TEMPLATE = ROOT.parent / "reindeer_v01/releases/07-thicker-relief/45mm/reindeer_45mm_r07_thicker_relief.3mf"
TARGET = OUT / "santa_60mm_r06_vyper.3mf"
MODEL = "3D/3dmodel.model"
OBJECT_LINKS = "3D/_rels/3dmodel.model.rels"
SETTINGS = "Metadata/model_settings.config"
PROFILE = "Metadata/project_settings.config"
CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
PRODUCTION = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}"
LAYOUT = (
    ("Base tools", (0, 0), {
        "02_base_embosser": (44, 46), "01_base_cutter": (175, 162), "03_base_handle": (44, 179),
    }),
    ("Overlay cutters and cap pusher", (1, 0), {
        "04_red_cap_cutter": (35, 45), "05_red_nose_cutter": (178, 45), "06_cap_pusher": (105, 176),
    }),
    ("Nose pusher", (0, -1), {"07_nose_pusher": (110, 110)}),
)


def metadata(parent, key, value):
    ET.SubElement(parent, "metadata", key=key, value=str(value))


def guid(label):
    return str(uuid5(NAMESPACE_URL, f"3d-printables/santa/60mm/06/{label}"))


def xml(node):
    ET.indent(node)
    return ET.tostring(node, encoding="UTF-8", xml_declaration=True)


overrides = {}
 
def main():
    with ZipFile(TEMPLATE) as archive:
        model = ET.fromstring(archive.read(MODEL))
        model.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
        links = ET.fromstring(archive.read(OBJECT_LINKS))
        relationship_tag = links[0].tag
        links.clear()
        ET.register_namespace("", links.tag.split("}")[0][1:])
        rel_type = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
        profile = json.loads(archive.read(PROFILE))
        package_files = {name: archive.read(name) for name in ("[Content_Types].xml", "_rels/.rels")}
        for node in list(model):
            if node.get("name") in ("Title", "Description", "Thumbnail_Middle", "Thumbnail_Small"):
                model.remove(node)

    bed = [tuple(map(float, point.split("x"))) for point in profile["printable_area"]]
    stride_x = (max(x for x, _ in bed)-min(x for x, _ in bed))*1.2
    stride_y = (max(y for _, y in bed)-min(y for _, y in bed))*1.2
    profile.update(print_sequence="by object", brim_type="outer_only", brim_width="10", enable_support="0", raft_layers="0")
    profile.update(overrides)
    if overrides:
        changed = set(profile["different_settings_to_system"][0].split(";")) | overrides.keys()
        profile["different_settings_to_system"][0] = ";".join(sorted(changed))
    stored = model.find(CORE + "resources")
    build = model.find(CORE + "build")
    stored.clear()
    build.clear()
    build.set(PRODUCTION + "UUID", guid("build"))
    settings = ET.Element("config")
    assembly = ET.Element("assemble")
    matrix = "1 0 0 0 1 0 0 0 1"
    ET.register_namespace("p", PRODUCTION[1:-1])
    tasks = []
    plates = []
    for plate_index, (name, origin, placements) in enumerate(LAYOUT, 1):
        plate = ET.Element("plate")
        metadata(plate, "plater_id", plate_index)
        metadata(plate, "plater_name", name)
        metadata(plate, "locked", "false")
        plates.append(plate)
        tasks.extend((part, xy, origin, plate) for part, xy in placements.items())

    for i, (name, (x, y), (ox, oy), plate) in enumerate(tasks, 1):
        part, obj = str(i*2-1), str(i*2)
        filename = f"3D/Objects/{name}.model"
        path = "/" + filename
        ET.SubElement(links, relationship_tag, Target=path, Id=f"rel-{i}", Type=rel_type)
        shape = trimesh.load_mesh(OUT / f"{name}.stl")
        center = shape.bounds.mean(axis=0)
        xyz = shape.vertices - center
        assert min(x-shape.extents[0]/2, y-shape.extents[1]/2) > 10
        assert max(x+shape.extents[0]/2, y+shape.extents[1]/2) < 210
        transform = f"{matrix} {x+ox*stride_x:g} {y+oy*stride_y:g} {shape.extents[2]/2:.9g}"
        child = ET.Element(CORE + "model", unit="millimeter")
        child.set("requiredextensions", "p")
        resource = ET.SubElement(child, CORE + "resources")
        instance = ET.SubElement(resource, CORE + "object", id=part, type="model")
        instance.set(PRODUCTION + "UUID", guid(name + "-mesh"))
        mesh = ET.SubElement(instance, CORE + "mesh")
        vertices = ET.SubElement(mesh, CORE + "vertices")
        for vertex in xyz:
            ET.SubElement(vertices, CORE + "vertex", dict(zip("xyz", (f"{v:.9g}" for v in vertex))))
        triangles = ET.SubElement(mesh, CORE + "triangles")
        for face in shape.faces:
            ET.SubElement(triangles, CORE + "triangle", dict(zip(("v1", "v2", "v3"), map(str, face))))

        ET.register_namespace("", CORE[1:-1])
        package_files[filename] = xml(child)
        model_object = ET.SubElement(stored, CORE + "object", id=obj, type="model")
        model_object.set(PRODUCTION + "UUID", guid(name))
        components = ET.SubElement(model_object, CORE + "components")
        comp = ET.SubElement(components, CORE + "component", objectid=part, transform=matrix + " 0 0 0")
        comp.set(PRODUCTION + "path", path)
        comp.set(PRODUCTION + "UUID", guid(name + "-component"))
        item = ET.SubElement(build, CORE + "item", objectid=obj, transform=transform, printable="1")
        item.set(PRODUCTION + "UUID", guid(name + "-build"))

        config = ET.SubElement(settings, "object", id=obj, auto_drop="1")
        metadata(config, "name", name)
        metadata(config, "extruder", 1)
        if name == "02_base_embosser":
            metadata(config, "sparse_infill_density", "100%")
            metadata(config, "wall_generator", "arachne")
        surface = ET.SubElement(config, "part", id=part, subtype="normal_part")
        metadata(surface, "name", name)
        metadata(surface, "matrix", "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
        metadata(surface, "source_file", f"{name}.stl")
        ET.SubElement(surface, "mesh_stat", edges_fixed="0", degenerate_facets="0",
                      facets_removed="0", facets_reversed="0", backwards_edges="0")
        entry = ET.SubElement(plate, "model_instance")
        metadata(entry, "object_id", obj)
        metadata(entry, "instance_id", 0)
        metadata(entry, "identify_id", 500+i)
        ET.SubElement(assembly, "assemble_item", object_id=obj, instance_id="0",
                      transform=transform, offset="0 0 0")

    settings.extend([*plates, assembly])
    package_files[MODEL] = xml(model)
    ET.register_namespace("", links.tag.split("}")[0][1:])
    package_files[OBJECT_LINKS] = xml(links)
    package_files[PROFILE] = json.dumps(profile, indent=2).encode()
    package_files[SETTINGS] = xml(settings)
    with ZipFile(TARGET, "w", ZIP_DEFLATED) as out:
        for filename, data in package_files.items():
            out.writestr(filename, data)
    print(TARGET)


if __name__ == "__main__":
    main()







