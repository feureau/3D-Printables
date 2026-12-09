"""Read the polygonal, millimetre SVG contract and build exact planar regions."""
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass

from shapely import Polygon, MultiPolygon, affinity
from shapely.ops import unary_union

NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
NS = "{http://www.w3.org/2000/svg}"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def polygons(region):
    return [region] if isinstance(region, Polygon) else list(region.geoms)


def path_region(node):
    check(node.tag == NS + "path" and node.get("fill-rule") == "evenodd", "Expected an even-odd path")
    data = node.attrib["d"].strip()
    loops = []
    while data:
        match = re.match(r"M([^MZ]+)Z\s*", data)
        check(match, "Only absolute M/L/Z polygon paths are supported")
        segment = match[1].strip()
        points = []
        for pair in re.split(r"\s*L\s*", segment):
            xy = re.fullmatch(fr"({NUMBER})[\s,]+({NUMBER})", pair.strip())
            check(xy, "Expected explicit x,y pair")
            points.append((float(xy[1]), -float(xy[2])))
        loop = Polygon(points)
        check(loop.is_valid and loop.area > 0, "Invalid source loop")
        loops.append(loop)
        data = data[match.end():].strip()
    result = Polygon()
    for loop in loops:
        check(result.is_empty or result.boundary.disjoint(loop.boundary), "Intersecting source contours")
        result = result.symmetric_difference(loop)
    return result


@dataclass
class Layer:
    name: str
    start: float
    end: float
    region: object


def load_svg(path, cfg):
    root = ET.parse(path).getroot()
    dims = [float(root.attrib[k].removesuffix("mm")) for k in ("width", "height")]
    check(all(root.attrib[k].endswith("mm") for k in ("width", "height")) and
          list(map(float, root.attrib["viewBox"].split())) == [0, 0, *dims], "Expected a 1:1 mm viewBox")
    groups = {}
    for group in root:
        if group.tag in (NS + "title", NS + "desc"):
            continue
        check(group.tag == NS + "g", "Expected named top-level tool groups")
        name = group.attrib["id"]
        check(name not in groups, "Duplicate tool ID")
        if "transform" in group.attrib:
            check(re.fullmatch(fr"translate\(\s*{NUMBER}(?:[ ,]+{NUMBER})?\s*\)", group.attrib["transform"]), "Unsupported layout transform")
        for element in group.iter():
            check(not any(k in element.attrib for k in ("style","clip-path","mask","display")) and
                  (element is group or "transform" not in element.attrib), "Unsupported SVG styling or transform")
        groups[name] = group

    cutters = []
    for spec in [cfg["main_cutter"], *cfg["inlays"]]:
        group = groups.pop(spec["group_id"])
        check(len(group) == 1, "Cutter needs one compound path")
        wall = path_region(group[0])
        check(isinstance(wall, Polygon) and len(wall.interiors) == 1, "Cutter needs a single opening")
        cutters.append((Polygon(wall.interiors[0]), wall))
    layers = []
    for group in groups.pop(cfg["embosser"]["group_id"]):
        start, end = (float(group.attrib[k]) for k in ("data-z-start-mm","data-z-end-mm"))
        check(0 <= start < end and float(group.attrib["data-height-mm"]) == end, "Invalid Z metadata")
        region = unary_union([path_region(p) for p in group])
        layers.append(Layer(group.attrib["id"], start, end, region))
    check(not groups, "Unconfigured tool groups")
    layers.sort(key=lambda l: l.start)
    check(len({l.name for l in layers}) == len(layers) and layers[0].start == 0, "Invalid layer IDs or backing")
    return cutters, layers


def configure_geometry(cutters, layers, cfg):
    """Apply manufacturing overrides to derived regions, keeping the master intact."""
    from dataclasses import replace
    from shapely import Polygon

    es = cfg["embosser"]
    layers = list(layers)
    cutters = list(cutters)
    mapping = cfg.get("relief_parameter_map", {})
    check(set(mapping).issubset({l.name for l in layers}), "Unknown relief group")
    zmap = {0.:0., layers[0].end:es["backing"]}
    for layer in layers:
        if layer.name in mapping:
            target = es[mapping[layer.name]]
            check(layer.end not in zmap or zmap[layer.end]==target, "Conflicting Z parameters")
            zmap[layer.end] = target
    for i,layer in enumerate(layers):
        start,end = zmap.get(layer.start,layer.start),zmap.get(layer.end,layer.end)
        check(end>start, "Relief height override collapses a layer")
        layers[i] = replace(layer,start=start,end=end)
    delta = es.get("source_clearance_per_side",es["clearance_per_side"])-es["clearance_per_side"]
    if delta:
        layers[0] = replace(layers[0],region=layers[0].region.buffer(delta,quad_segs=32))
        check(isinstance(layers[0].region,Polygon) and not layers[0].region.is_empty,"Backing offset splits or collapses")
    for i,spec in enumerate(cfg["inlays"],1):
        delta = spec.get("source_clearance_per_side",spec["clearance_per_side"])-spec["clearance_per_side"]
        if delta:
            opening,wall = cutters[i]
            opening = opening.buffer(delta,quad_segs=32)
            outer = Polygon(wall.exterior).buffer(delta,quad_segs=32)
            check(isinstance(opening,Polygon) and not opening.is_empty and isinstance(outer,Polygon)
                  and outer.contains_properly(opening),"Inlay offset splits or collapses")
            cutters[i] = opening,outer-opening
    return cutters,layers
