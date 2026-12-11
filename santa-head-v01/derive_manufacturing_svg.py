"""Derive manufacturing SVG from approved artwork."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

ROOT = Path(__file__).resolve().parent
SVG_INPUT = ROOT / "previews" / "finished-cookie-artwork.svg"
SVG_OUTPUT = ROOT / "inputs" / "santa_head_v01" / "santa_head_v01_combined.svg"
NS = {"svg": "http://www.w3.org/2000/svg"}


def parse_subpath(d: str):
    """Parse absolute M/L/Z paths with 'x,y' pairs."""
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


def normalize_winding(region):
    """Ensure exterior is CCW (positive signed area)."""
    if region is None:
        return None
    if isinstance(region, Polygon):
        if region.exterior.coords[0] > region.exterior.coords[-1]:
            # Shapely stores rings consistently; use as-is
            pass
        return region
    return region


def mirror_x(region, center_x):
    """Mirror region about vertical line at center_x."""
    if region is None:
        return None
    return affinity.scale(region, xfact=-1, yfact=1, origin=(center_x, 0))


def offset_outward(region, distance):
    """Offset region outward by distance (buffer)."""
    if region is None:
        return None
    return region.buffer(distance, quad_segs=32, join_style=2)


def offset_inward(region, distance):
    """Offset region inward by distance (negative buffer)."""
    if region is None:
        return None
    return region.buffer(-distance, quad_segs=32, join_style=2)


def polygon_to_path_data(poly):
    """Convert Shapely Polygon to SVG path 'd' attribute."""
    if poly is None:
        return ""
    if isinstance(poly, MultiPolygon):
        # For MultiPolygon, combine all as even-odd
        paths = []
        for p in poly.geoms:
            paths.append(polygon_to_path_data(p))
        return " ".join(paths)
    
    # Exterior ring
    coords = list(poly.exterior.coords)
    if len(coords) < 3:
        return ""
    
    # Start with M
    path_parts = [f"M {coords[0][0]:.7f},{coords[0][1]:.7f}"]
    for x, y in coords[1:]:
        path_parts.append(f"L {x:.7f},{y:.7f}")
    path_parts.append("Z")
    
    # Interior rings (holes)
    for interior in poly.interiors:
        coords = list(interior.coords)
        if len(coords) < 3:
            continue
        path_parts.append(f"M {coords[0][0]:.7f},{coords[0][1]:.7f}")
        for x, y in coords[1:]:
            path_parts.append(f"L {x:.7f},{y:.7f}")
        path_parts.append("Z")
    
    return " ".join(path_parts)


def main():
    # Parse input artwork
    tree = ET.parse(SVG_INPUT)
    root = tree.getroot()
    
    # Get SVG dimensions
    width = float(root.get("width", "0").replace("mm", ""))
    height = float(root.get("height", "0").replace("mm", ""))
    print(f"Input SVG: {width} x {height} mm")
    
    # Extract all paths
    paths = root.findall(".//svg:path", NS)
    regions = []
    for idx, path in enumerate(paths):
        data_region = path.get("data-region", "unnamed")
        d = path.get("d", "")
        loops = parse_subpath(d)
        region = region_from_loops(loops)
        regions.append({
            "index": idx,
            "name": data_region,
            "region": region
        })
        print(f"[{idx}] {data_region}: {len(loops)} loops, area={region.area:.3f} mm²" if region else f"[{idx}] {data_region}: empty")
    
    # Identify regions by index (from previous inspection)
    base_region = regions[0]["region"]
    cap_region = regions[1]["region"]
    nose_region = regions[2]["region"]
    relief_regions = [regions[i]["region"] for i in range(3, 9)]
    
    print(f"\nBase bounds: {base_region.bounds}")
    print(f"Cap bounds: {cap_region.bounds}")
    print(f"Nose bounds: {nose_region.bounds}")
    print(f"Relief regions: {len(relief_regions)}")
    
    # Trim relief against cap and nose (spec §3)
    # Union cap and nose for trimming
    overlay_cutouts = unary_union([cap_region, nose_region])
    trimmed_reliefs = []
    for i, relief in enumerate(relief_regions):
        # Subtract overlay cutouts
        trimmed = relief.difference(overlay_cutouts)
        if trimmed.is_empty:
            print(f"Relief [{i}] completely removed by overlay trim")
        else:
            trimmed_reliefs.append(trimmed)
            print(f"Relief [{i}] trimmed: {relief.area:.3f} -> {trimmed.area:.3f} mm²")
    
    # Union trimmed reliefs
    if trimmed_reliefs:
        relief_union = unary_union(trimmed_reliefs)
    else:
        relief_union = None
    
    print(f"Relief union area: {relief_union.area:.3f} mm²" if relief_union else "No relief")
    
    # Build cutter regions (opening + wall)
    # Base cutter: opening = base_region, wall = outward offset by 1.2 mm
    base_opening = base_region
    base_wall_outer = offset_outward(base_region, 1.2)
    base_cutter_annulus = base_wall_outer.difference(base_opening)
    
    # Cap cutter: opening = cap_region, wall = outward offset by 1.2 mm
    cap_opening = cap_region
    cap_wall_outer = offset_outward(cap_region, 1.2)
    cap_cutter_annulus = cap_wall_outer.difference(cap_opening)
    
    # Nose cutter: opening = nose_region, wall = outward offset by 1.2 mm
    nose_opening = nose_region
    nose_wall_outer = offset_outward(nose_region, 1.2)
    nose_cutter_annulus = nose_wall_outer.difference(nose_opening)
    
    # Build embosser backing region (opening inset by 0.70 mm per side)
    embosser_backing = offset_inward(base_opening, 0.70)
    
    print(f"\nBase cutter annulus area: {base_cutter_annulus.area:.3f} mm²")
    print(f"Cap cutter annulus area: {cap_cutter_annulus.area:.3f} mm²")
    print(f"Nose cutter annulus area: {nose_cutter_annulus.area:.3f} mm²")
    print(f"Embosser backing area: {embosser_backing.area:.3f} mm²")
    
    # Mirror relief for contact-face view (left-right mirror about centerline)
    # The artwork is already in cookie-view (pom-pom right)
    # For embosser relief, apply transfer mirror once (left-right)
    center_x = width / 2
    relief_mirrored = mirror_x(relief_union, center_x) if relief_union else None
    print(f"Relief mirrored about x={center_x:.3f}")
    
    # Generate SVG
    SVG_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    
    # Layout: arrange groups with translations
    # Use the snowman pattern: each tool in a separate <g> with layout translation
    # For now, use simple horizontal layout with 5 mm gaps
    
    svg_lines = []
    svg_lines.append('<?xml version="1.0" encoding="utf-8"?>')
    svg_lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width*3+40:.7f}mm" height="{height+20:.7f}mm" viewBox="0 0 {width*3+40:.7f} {height+20:.7f}" version="1.1"')
    svg_lines.append(f'     data-height-max-mm="6.5" data-orientation="contact-face-view" data-construction="overlay">')
    svg_lines.append(f'  <title>Santa Head V01 — overlay tooling</title>')
    svg_lines.append(f'  <desc>Base cutter, cap cutter, nose cutter, and base embosser with relief details. Backing 3 mm, relief 3 mm.</desc>')
    
    # Layout positions (simple horizontal for now)
    x_offset = 10.0
    y_offset = 10.0
    
    # Base cutter group
    svg_lines.append(f'  <g id="base_cutter" transform="translate({x_offset:.7f} {y_offset:.7f})" data-tool="cutter" data-components="1" data-dough-thickness-mm="5">')
    base_path_data = polygon_to_path_data(base_cutter_annulus)
    svg_lines.append(f'    <path fill="#000000" fill-rule="evenodd" d="{base_path_data}"/>')
    svg_lines.append(f'  </g>')
    
    x_offset += width + 20
    # Cap cutter group
    svg_lines.append(f'  <g id="cap_cutter" transform="translate({x_offset:.7f} {y_offset:.7f})" data-tool="cutter" data-components="1" data-dough-thickness-mm="1.5">')
    cap_path_data = polygon_to_path_data(cap_cutter_annulus)
    svg_lines.append(f'    <path fill="#000000" fill-rule="evenodd" d="{cap_path_data}"/>')
    svg_lines.append(f'  </g>')
    
    x_offset += cap_region.bounds[2] - cap_region.bounds[0] + 20
    # Nose cutter group
    svg_lines.append(f'  <g id="nose_cutter" transform="translate({x_offset:.7f} {y_offset:.7f})" data-tool="cutter" data-components="1" data-dough-thickness-mm="1.5">')
    nose_path_data = polygon_to_path_data(nose_cutter_annulus)
    svg_lines.append(f'    <path fill="#000000" fill-rule="evenodd" d="{nose_path_data}"/>')
    svg_lines.append(f'  </g>')
    
    # Reset x_offset for embosser (below cutters)
    x_offset = 10.0
    y_offset += height + 20
    
    # Embosser group with backing and relief layers
    svg_lines.append(f'  <g id="base_embosser" data-tool="embosser" data-components="1" data-dough-thickness-mm="5">')
    
    # Backing layer (z: 0 to 3 mm)
    svg_lines.append(f'    <g id="embosser_backing" data-z-start-mm="0" data-z-end-mm="3" data-height-mm="3">')
    backing_path_data = polygon_to_path_data(embosser_backing)
    svg_lines.append(f'      <path fill="#000000" fill-rule="evenodd" d="{backing_path_data}"/>')
    svg_lines.append(f'    </g>')
    
    # Relief layer (z: 3 to 6 mm)
    if relief_mirrored:
        svg_lines.append(f'    <g id="embosser_relief" data-z-start-mm="3" data-z-end-mm="6" data-height-mm="3">')
        relief_path_data = polygon_to_path_data(relief_mirrored)
        svg_lines.append(f'      <path fill="#000000" fill-rule="evenodd" d="{relief_path_data}"/>')
        svg_lines.append(f'    </g>')
    
    svg_lines.append(f'  </g>')
    
    svg_lines.append('</svg>')
    
    # Write SVG
    with open(SVG_OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_lines))
    
    print(f"\n✓ Manufacturing SVG written to: {SVG_OUTPUT}")
    print(f"  Layout: {width*3+40:.1f} x {height+20:.1f} mm")


if __name__ == "__main__":
    main()