"""Inspect the approved Santa cookie-view artwork before deriving tooling geometry.

Parses previews/finished-cookie-artwork.svg (bare <path data-region> elements,
absolute M/L/Z polylines, "x y" pairs separated by commas) and reports, per region:
  - subpath count, point count, bbox, area, winding
  - left-right and up-down symmetry about the region centroid
  - overlap / containment against the base silhouette, cap and nose openings
This is a read-only development helper; it writes nothing.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from shapely.geometry import Polygon
from shapely.ops import transform

ROOT = Path(__file__).resolve().parent
SVG = ROOT / "previews" / "finished-cookie-artwork.svg"


def parse_subpaths(d: str) -> list[list[tuple[float, float]]]:
    toks = [t for t in re.split(r"[\s,]+", d.strip()) if t]
    subs: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] | None = None
    i = 0
    while i < len(toks):
        t = toks[i]
        u = t.upper()
        if u == "Z":
            if cur:
                subs.append(cur)
                cur = None
            i += 1
        elif u in ("M", "L"):
            if u == "M" and cur:
                subs.append(cur)
                cur = None
            i += 1
        else:
            x, y = float(t), float(toks[i + 1])
            i += 2
            if cur is None:
                cur = []
            cur.append((x, y))
    if cur:
        subs.append(cur)
    return subs


def region_of(pts_list: list[list[tuple[float, float]]]):
    """Combine subpaths into one geometry using even-odd semantics.

    Returns (geometry, list_of_subpath_areas). Largest-|area| subpath is the shell;
    the rest are treated as holes (valid for the ring regions in this artwork).
    """
    polys = []
    for pts in pts_list:
        if len(pts) >= 3:
            polys.append(Polygon(pts))
    areas = []
    for p in polys:
        # signed area via shoelace
        a = 0.0
        c = list(p.exterior.coords)
        for j in range(len(c) - 1):
            a += c[j][0] * c[j + 1][1] - c[j + 1][0] * c[j][1]
        areas.append(a / 2.0)
    if not polys:
        return None, areas
    order = sorted(range(len(polys)), key=lambda k: -abs(areas[k]))
    shell = polys[order[0]]
    holes = [polys[k] for k in order[1:]]
    # even-odd combination: symmetric_difference accumulates holes correctly
    geom = shell
    for h in holes:
        geom = geom.symmetric_difference(h)
    return geom, areas


def symmetry_report(geom) -> dict:
    if geom is None or geom.is_empty:
        return {}
    cx, cy = geom.centroid.x, geom.centroid.y
    out = {}
    # left-right mirror about the vertical line x=cx; up-down about y=cy
    lr = transform(lambda x, y, z=None: (2 * cx - x, y), geom)
    ud = transform(lambda x, y, z=None: (x, 2 * cy - y), geom)
    for name, m in (("left_right", lr), ("up_down", ud)):
        inter = geom.intersection(m)
        union = geom.union(m)
        iou = inter.area / union.area if union.area else 0.0
        out[name] = round(iou, 4)
    return out


def main() -> int:
    tree = ET.parse(SVG)
    root = tree.getroot()
    ns = {"s": "http://www.w3.org/2000/svg"}
    print(f"svg tag: {root.tag}")
    print(f"width={root.get('width')} height={root.get('height')} viewBox={root.get('viewBox')}")
    print(f"top-level children: {[c.tag.split('}')[-1] for c in root]}")
    print("=" * 78)

    regions = {}
    for idx, path in enumerate(root.findall("s:path", ns)):
        name = path.get("data-region")
        attrs = dict(path.attrib)
        d = path.get("d", "")
        subs = parse_subpaths(d)
        geom, areas = region_of(subs)
        regions[f"{idx}:{name}"] = geom
        if geom is None:
            print(f"[{name}] NO GEOMETRY")
            continue
        minx, miny, maxx, maxy = geom.bounds
        sy = symmetry_report(geom)
        print(f"[{idx}] data-region={name!r} other_attrs="
              f"{ {k: v for k, v in attrs.items() if k != 'd'} }")
        print(f"  subpaths={len(subs)} points={[len(s) for s in subs]}")
        print(f"  signed_areas={[round(a,3) for a in areas]}")
        print(f"  bbox=({minx:.3f},{miny:.3f})-({maxx:.3f},{maxy:.3f}) "
              f"w={maxx-minx:.3f} h={maxy-miny:.3f}")
        print(f"  area={geom.area:.3f} valid={geom.is_valid} geoms={geom.geom_type}")
        print(f"  symmetry_IoU: {sy}")
    print("=" * 78)

    # Overlap / containment matrix against key openings
    base = regions.get("0:base")
    cap = regions.get("1:Cap")
    nose = regions.get("2:Nose")
    relief_keys = [k for k in regions if k.split(":", 1)[1] != "base"
                   and k.split(":", 1)[1] != "Cap" and k.split(":", 1)[1] != "Nose"]
    print("=" * 78)
    print("Containment / overlap checks:")
    if base is not None:
        for rk in relief_keys:
            r = regions.get(rk)
            if r is None:
                continue
            inside = base.contains(r)
            inter = base.intersection(r)
            print(f"  {rk}: inside_base={inside} overlap_with_base={inter.area:.3f} "
                  f"(relief_area={r.area:.3f})")
    if cap is not None:
        for rk in relief_keys:
            r = regions.get(rk)
            if r is None:
                continue
            inter = cap.intersection(r)
            if inter.area > 1e-6:
                print(f"  {rk} INTERSECTS Cap: area={inter.area:.3f} bbox={tuple(round(v,2) for v in inter.bounds)}")
        if nose is not None:
            cn = cap.intersection(nose)
            print(f"  Cap+nose area={cn.area:.3f}")
    if base is not None and cap is not None:
        bc = base.intersection(cap)
        print(f"  base+Cap area={bc.area:.3f} (cap should sit within base)")
        if nose is not None:
            bn = base.intersection(nose)
            print(f"  base+Nose area={bn.area:.3f}")
    # relief-vs-relief overlaps (union correctness)
    print("Relief-vs-relief overlaps (area>0.01):")
    for i in range(len(relief_keys)):
        for j in range(i + 1, len(relief_keys)):
            a = regions.get(relief_keys[i])
            b = regions.get(relief_keys[j])
            if a is None or b is None:
                continue
            inter = a.intersection(b)
            if inter.area > 0.01:
                print(f"  {relief_keys[i]} x {relief_keys[j]}: {inter.area:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())