"""Restore original face spacing and redraw Gingerbread's icing waves."""
from math import pi, sin

from shapely import LineString, affinity

from build_gingerbread_r03 import OUT as PREVIOUS, ROOT, main, simplify_region
from fixture import check, polygons

OUT = ROOT / "releases/04-eye-spacing-and-wiggles"


def wave(start, end, amplitude):
    x0, y0 = start
    dx, dy = end[0]-x0, end[1]-y0
    length = (dx*dx+dy*dy)**.5
    points = []
    for i in range(81):
        t = i/80
        sway = amplitude*sin(2*pi*t)
        points.append((x0+dx*t-dy/length*sway, y0+dy*t+dx/length*sway))
    return simplify_region(LineString(points).buffer(.8, quad_segs=16))


def revise_faces(original, tips, backing, *, gap_target=None, cuff_amplitude=.80, ankle_amplitude=.78):
    prior = polygons(original)
    smile_index, = [i for i, p in enumerate(prior) if p.area>5 and p.bounds[1]>-17]
    smile = tips[smile_index]
    prior_smile = prior[smile_index]
    revised = list(tips)
    eyes = []
    for i, p in enumerate(prior):
        if p.bounds[1] > -13:
            original_gap = p.distance(prior_smile)
            target = original_gap if gap_target is None else gap_target
            low, high = 0., 1.
            check(affinity.translate(tips[i], yoff=high).distance(smile) > target, "Eye movement exceeds 1 mm")
            for _ in range(32):
                mid = (low+high)/2
                if affinity.translate(tips[i], yoff=mid).distance(smile) < target:
                    low = mid
                else:
                    high = mid
            revised[i] = affinity.translate(tips[i], yoff=high)
            eyes.append({"rise_mm": high, "revision_02_gap_mm": original_gap, "target_gap_mm": target,
                         "revision_03_gap_mm": tips[i].distance(smile),
                         "eye_to_smile_gap_mm": revised[i].distance(smile)})
        elif p.area > 5 and p.bounds[1] < -17:
            ankle = p.bounds[1] < -35
            # One broad wave along the original cuff or ankle direction.
            if ankle:
                tip = wave((12.80, -39.63), (20.12, -41.85), -ankle_amplitude)
            else:
                tip = wave((10.15, -19.95), (10.40, -25.85), cuff_amplitude)
            revised[i] = affinity.scale(tip, xfact=-1, origin=(25, 0)) if p.centroid.x > 25 else tip
    check(len(eyes)==2 and all(abs(row["target_gap_mm"]-row["eye_to_smile_gap_mm"]) < .001 for row in eyes),
          "Eye-to-smile gap missed its target")
    check(all(backing.contains_properly(p) for p in revised), "Revised detail exceeds backing")
    return revised, {"eyes": eyes, "waves": {"cycles_per_stroke": 1, "face_width_mm": 1.6,
                                             "cuff_amplitude_mm": cuff_amplitude, "ankle_amplitude_mm": ankle_amplitude}}


if __name__ == "__main__":
    main(out=OUT, previous=PREVIOUS, revise_faces=revise_faces, revisions=("Revision 03", "Revision 04"))
