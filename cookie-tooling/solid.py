"""Construct planar-faced OpenCascade solids from horizontal contours."""
import shapely
import build123d as bd
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace,
                                BRepBuilderAPI_Sewing)
from OCP.gp import gp_Pnt
from OCP.TopoDS import TopoDS
from OCP.ShapeFix import ShapeFix_Solid
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from fixture import check, polygons


def wire(points):
    maker = BRepBuilderAPI_MakePolygon()
    for p in points:
        maker.Add(gp_Pnt(*p))
    maker.Close()
    return maker.Wire()


def ring3(ring, z):
    return [(x, y, z) for x, y in list(ring.coords)[:-1]]


class Boundary:
    def __init__(self):
        self.sew = BRepBuilderAPI_Sewing(1e-7)

    def flat(self, region, z):
        for poly in polygons(region):
            if poly.is_empty:
                continue
            poly = orient(poly)
            face = BRepBuilderAPI_MakeFace(wire(ring3(poly.exterior, z)), True)
            for hole in poly.interiors:
                face.Add(wire(ring3(hole, z)))
            self.sew.Add(face.Face())

    def sides(self, region, low, high):
        for p in polygons(region):
            for ring in [p.exterior, *p.interiors]:
                coords = list(ring.coords)
                for a,b in zip(coords, coords[1:]):
                    self.panel([(*a,low), (*b,low), (*b,high), (*a,high)])

    def panel(self, points):
        self.sew.Add(BRepBuilderAPI_MakeFace(wire(points), True).Face())

    def finish(self):
        self.sew.Perform()
        check(self.sew.NbFreeEdges() == 0 and self.sew.NbMultipleEdges() == 0, "Open or nonmanifold CAD boundary")
        shell = TopoDS.Shell(self.sew.SewedShape())
        solid = bd.Solid(ShapeFix_Solid().SolidFromShell(shell))
        check(solid.is_valid and solid.volume > 0, "Invalid CAD solid")
        return solid


def offset(region, amount):
    return region.buffer(amount, quad_segs=32) if amount else region


def cutter(opening, source_wall, spec, compensation):
    from shapely import Polygon
    from fixture import check
    h,r,t = (spec[k] for k in ("height","rim_height","taper_height"))
    check(0 < r < h-t < h and 0 < spec["edge"] < spec["wall"] < spec["rim_outer_offset_from_opening"], "Invalid cutter dimensions")
    outer = Polygon(source_wall.exterior)
    # The fixture's nominal source wall can be overridden per design.
    nominal = spec.get("source_wall", 1.2)
    outer = offset(outer, spec["wall"]-nominal+compensation)
    opening = offset(opening, compensation)
    rim = offset(opening,spec["rim_outer_offset_from_opening"])
    edge = offset(opening,spec["edge"])
    check(rim.contains_properly(outer) and outer.contains_properly(edge), "Taper or rim contours intersect")
    b = Boundary()
    b.flat(rim-opening,0)
    b.sides(rim,0,r)
    b.flat(rim-outer,r)
    b.sides(outer,r,h-t)
    # Constrained triangles tile the XY annulus without crossings. Lift their
    # boundary vertices to the corresponding shoulder or cutting-edge plane.
    lower = set(outer.exterior.coords)
    for triangle in shapely.constrained_delaunay_triangles(outer-edge).geoms:
        b.panel([(x,y,h-t if (x,y) in lower else h) for x,y in list(triangle.exterior.coords)[:-1]])
    b.flat(edge-opening,h)
    b.sides(opening,0,h)
    return b.finish()


def embosser(flange, layers, spec):
    f,g = spec["flange_thickness"],spec["guide_length"]
    check(f > 0 and g >= 0, "Invalid flange or guide dimensions")
    slabs = [(0,f,flange),(f,f+g,layers[0].region)]
    levels = sorted({z for l in layers for z in (l.start,l.end)})
    for a,b in zip(levels,levels[1:]):
        region = unary_union([l.region for l in layers if l.start <= a and l.end >= b])
        check(not region.is_empty, "Gap in relief stack")
        slabs.append((f+g+a,f+g+b,region))
    slabs = [s for s in slabs if s[1]>s[0]]
    boundary = Boundary()
    boundary.flat(flange,0)
    for i,(a,b,region) in enumerate(slabs):
        boundary.sides(region,a,b)
        if i+1 < len(slabs):
            above = slabs[i+1][2]
            check(region.covers(above), "Unsupported overhanging relief")
            boundary.flat(region-above,b)
        else:
            boundary.flat(region,b)
    return boundary.finish()

