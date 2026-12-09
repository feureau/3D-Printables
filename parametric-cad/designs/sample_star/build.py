"""Sample parametric 5-point star cookie cutter design."""

from __future__ import annotations

import math

import build123d as bd

from cad_toolkit.params import CookieCutterParams


def _star_face(outer_r: float, inner_r: float, points: int = 5) -> bd.Face:
    """Create a symmetric 2D star Face centered at origin."""
    coords: list[tuple[float, float]] = []
    step = 180.0 / points
    for i in range(points * 2):
        r = outer_r if i % 2 == 0 else inner_r
        ang = math.radians(i * step - 90.0)
        coords.append((r * math.cos(ang), r * math.sin(ang)))

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(*coords, close=True)
        bd.make_face()
    return sk.face()


def make_outline(params: CookieCutterParams) -> tuple[bd.Face, list[bd.Face]]:
    """Return outer cutter outline and optional inner stamp detail faces."""
    outer = _star_face(outer_r=40.0, inner_r=18.0, points=5)
    inner_star = _star_face(outer_r=16.0, inner_r=7.5, points=5)
    return outer, [inner_star]
