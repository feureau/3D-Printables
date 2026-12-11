"""Inspect the approved Santa artwork SVG: region inventory for tool derivation.

Dev helper — prints each <path>'s data-region, subpath count, point count,
bounding box and signed (shoelace) area per subpath, so the region -> tool
mapping can be established without dumping megabytes of polygon coordinates.
"""
import re
from pathlib import Path

SVG = Path(__file__).resolve().parent / "previews" / "finished-cookie-artwork.svg"


def parse_subpaths(d):
    """Split a polygonized d attribute (M/L/Z, uppercase) into subpaths of (x, y)."""
    subpaths = []
    parts = re.split(r"([MmZz])", d)
    cur = []
    for i in range(1, len(parts), 2):
        cmd = parts[i]
        data = parts[i + 1] if i + 1 < len(parts) else ""
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", data)]
        pts = list(zip(nums[0::2], nums[1::2]))
        if cmd in "Mm":
            if cur:
                subpaths.append(cur)
            cur = pts
        else:  # Z closes the current subpath
            if cur:
                subpaths.append(cur)
                cur = []
    if cur:
        subpaths.append(cur)
    return subpaths


def shoelace(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return a / 2.0


def main():
    text = SVG.read_text(encoding="utf-8")
    m = re.search(
        r'<svg[^>]*width="([\d.]+)mm"[^>]*height="([\d.]+)mm"[^>]*viewBox="([^"]*)"', text
    )
    if m:
        print(f"SVG size: {m.group(1)} x {m.group(2)} mm   viewBox: {m.group(3)}")

    paths = re.findall(r"<path\s+([^>]*?)/?>", text, re.S)
    print(f"path count: {len(paths)}\n")
    for pi, attrs in enumerate(paths):
        am = dict(re.findall(r"([\w-]+)=\"([^\"]*)\"", attrs))
        region = am.get("data-region", "?")
        d = am.get("d", "")
        subs = parse_subpaths(d)
        allpts = [p for s in subs for p in s]
        if not allpts:
            print(f"[{pi}] data-region={region!r}  (no points)")
            continue
        xs = [p[0] for p in allpts]
        ys = [p[1] for p in allpts]
        bbox = (min(xs), min(ys), max(xs), max(ys))
        areas = [shoelace(s) for s in subs]
        print(
            f"[{pi}] data-region={region!r}  subpaths={len(subs)}  points={len(allpts)}"
        )
        print(
            f"     bbox x[{bbox[0]:.3f}, {bbox[2]:.3f}]  y[{bbox[1]:.3f}, {bbox[3]:.3f}]"
            f"   w={bbox[2]-bbox[0]:.3f}  h={bbox[3]-bbox[1]:.3f}"
        )
        for si, (s, a) in enumerate(zip(subs, areas)):
            sx = [p[0] for p in s]
            sy = [p[1] for p in s]
            print(
                f"     sub{si}: pts={len(s)}  area={a:+.3f}  "
                f"x[{min(sx):.2f},{max(sx):.2f}] y[{min(sy):.2f},{max(sy):.2f}]"
            )
        print()


if __name__ == "__main__":
    main()