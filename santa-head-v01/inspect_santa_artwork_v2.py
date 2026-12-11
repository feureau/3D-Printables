"""Inspect approved Santa artwork geometry and print a concise report."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent
SVG_PATH = ROOT / "previews" / "finished-cookie-artwork.svg"
NS = {"svg": "http://www.w3.org/2000/svg"}


def parse_subpath(d: str):
    """Parse absolute M/L/Z paths with 'x,y' pairs and whitespace separators."""
    tokens = re.findall(r"[MLZ]|-?\d+(?:\.\d+)?", d)
    loops = []
    current = []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t == "M":
            if current:
                loops.append(current)
            current = []
            i += 1
            # Collect x,y pairs until M/L/Z
            while i < len(tokens) and tokens[i] not in ("M", "L", "Z"):
                x = float(tokens[i]); y = float(tokens[i+1])
                current.append((x, y))
                i += 2
        elif t == "L":
            i += 1
            while i < len(tokens) and tokens[i] not in ("M", "L", "Z"):
                x = float(tokens[i]); y = float(tokens[i+1])
                current.append((x, y))
                i += 2
        elif t == "Z":
            if current:
                loops.append(current)
            current = []
            i += 1
        else:
            i += 1
    if current:
        loops.append(current)
    return loops


def region_from_loops(loops):
    """Combine loops by even-odd (symmetric difference)."""
    polys = []
    for loop in loops:
        if len(loop) >= 3:
            polys.append(Polygon(loop))
    if not polys:
        return None
    result = polys[0]
    for p in polys[1:]:
        result = result.symmetric_difference(p)
    return result


def main():
    tree = ET.parse(SVG_PATH)
    root = tree.getroot()
    paths = root.findall(".//svg:path", NS)
    print(f"Found {len(paths)} paths in SVG\n")

    for idx, path in enumerate(paths):
        data_region = path.get("data-region", "unnamed")
        fill = path.get("fill", "none")
        fill_rule = path.get("fill-rule", "nonzero")
        d = path.get("d", "")
        loops = parse_subpath(d)
        region = region_from_loops(loops)

        print(f"[{idx}] data-region={data_region!r} fill={fill} fill-rule={fill_rule}")
        print(f"    subpaths: {len(loops)}, total points: {sum(len(l) for l in loops)}")
        if region:
            if isinstance(region, Polygon):
                print(f"    area: {region.area:.3f} mm²")
                print(f"    bounds: {region.bounds}")
                print(f"    centroid: ({region.centroid.x:.3f}, {region.centroid.y:.3f})")
                print(f"    exterior points: {len(region.exterior.coords)}")
                print(f"    interiors: {len(region.interiors)}")
            else:
                print(f"    MultiPolygon with {len(region.geoms)} parts")
                print(f"    total area: {region.area:.3f} mm²")
                print(f"    bounds: {region.bounds}")
        print()


if __name__ == "__main__":
    main()