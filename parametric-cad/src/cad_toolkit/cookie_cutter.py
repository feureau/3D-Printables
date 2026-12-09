"""Parametric build123d B-Rep generator for cookie cutters and embosser stamps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import build123d as bd

from cad_toolkit.image_to_svg import normalize_geometry
from cad_toolkit.params import CookieCutterParams


@dataclass
class CookieCutterResult:
    """Generated B-Rep CAD solids and metadata for a cookie cutter build."""

    cutter: bd.Part | bd.Solid | bd.Compound
    stamp: bd.Part | bd.Solid | bd.Compound | None
    params: CookieCutterParams
    outer_face: bd.Face
    inner_faces: list[bd.Face]


def _safe_offset(face: bd.Face, amount: float) -> bd.Face | None:
    """Offset a 2D face cleanly; returns None if an inward offset collapses completely."""
    if abs(amount) < 1e-6:
        return face
    try:
        res = bd.offset(face, amount=amount, kind=bd.Kind.ARC)
    except Exception:
        return None

    if isinstance(res, bd.Face):
        return res if res.area > 1e-4 else None

    if hasattr(res, "faces"):
        faces = [f for f in res.faces() if f.area > 1e-4]
        if not faces:
            return None
        if len(faces) == 1:
            return faces[0]
        return max(faces, key=lambda f: f.area)
    return None


def _as_solid(shape: bd.Shape) -> bd.Part | bd.Solid | bd.Compound:
    """Wrap or return a valid solid/part object."""
    if isinstance(shape, (bd.Part, bd.Solid, bd.Compound)):
        return shape
    return bd.Part(shape)


def _build_cutter_wall(
    base_face: bd.Face,
    params: CookieCutterParams,
) -> bd.Shape:
    """Build the vertical cutter wall plus tapered cutting bevel."""
    half_wall = params.wall_thickness_mm / 2.0
    half_edge = params.edge_thickness_mm / 2.0

    inner_wall = _safe_offset(base_face, -half_wall)
    outer_wall = _safe_offset(base_face, +half_wall)
    if inner_wall is None or outer_wall is None:
        raise ValueError(
            "Outline collapsed during wall offset. Reduce wall_thickness_mm or increase target_size_mm."
        )

    wall_ring = outer_wall - inner_wall
    z_base = params.flange_height_mm
    straight_height = params.cutter_height_mm - params.flange_height_mm - params.bevel_height_mm

    parts: list[bd.Shape] = []
    if straight_height > 1e-4:
        parts.append(bd.extrude(bd.Pos(0, 0, z_base) * wall_ring, amount=straight_height))

    z_bevel_start = z_base + max(straight_height, 0.0)
    z_top = params.cutter_height_mm

    has_taper = (
        params.bevel_height_mm > 1e-4
        and abs(params.wall_thickness_mm - params.edge_thickness_mm) > 1e-4
    )
    if has_taper:
        inner_tip = _safe_offset(base_face, -half_edge)
        outer_tip = _safe_offset(base_face, +half_edge)
        if inner_tip is None or outer_tip is None:
            raise ValueError("Outline collapsed during cutting-edge offset.")

        outer_bevel = bd.loft(
            [bd.Pos(0, 0, z_bevel_start) * outer_wall, bd.Pos(0, 0, z_top) * outer_tip],
            ruled=True,
        )
        inner_cut = bd.loft(
            [bd.Pos(0, 0, z_bevel_start) * inner_wall, bd.Pos(0, 0, z_top) * inner_tip],
            ruled=True,
        )
        parts.append(outer_bevel - inner_cut)
    elif params.bevel_height_mm > 1e-4:
        parts.append(bd.extrude(bd.Pos(0, 0, z_bevel_start) * wall_ring, amount=params.bevel_height_mm))

    combined = parts[0]
    for extra in parts[1:]:
        combined = combined + extra
    return combined


def _build_base_flange(base_face: bd.Face, params: CookieCutterParams) -> bd.Shape | None:
    """Build the reinforced pressing flange around the bottom of the cutter."""
    if params.flange_height_mm <= 1e-4:
        return None

    half_wall = params.wall_thickness_mm / 2.0
    inner_wall = _safe_offset(base_face, -half_wall)
    outer_flange = _safe_offset(base_face, +(half_wall + params.flange_width_mm))
    if inner_wall is None or outer_flange is None:
        return None

    flange_ring = outer_flange - inner_wall
    return bd.extrude(flange_ring, amount=params.flange_height_mm)


def _build_emboss_rib(face: bd.Face, rib_width: float, height: float) -> bd.Shape | None:
    """Create an extruded emboss rib from a 2D detail face (or solid pad if very small)."""
    if height <= 1e-4:
        return None
    half_rib = rib_width / 2.0
    inner = _safe_offset(face, -half_rib)
    outer = _safe_offset(face, +half_rib)
    if outer is None:
        return None
    ring = (outer - inner) if inner is not None else outer
    return bd.extrude(ring, amount=height)


def _build_connecting_bridges(
    outer_face: bd.Face,
    inner_faces: Iterable[bd.Face],
    params: CookieCutterParams,
) -> list[bd.Shape]:
    """Create thin bottom bridges linking inner stamp islands to the outer cutter wall."""
    bridges: list[bd.Shape] = []
    if params.bridge_width_mm <= 1e-4 or params.bridge_thickness_mm <= 1e-4:
        return bridges

    outer_bbox = outer_face.bounding_box()
    span_x = outer_bbox.size.X + params.wall_thickness_mm

    for inner in inner_faces:
        c = inner.bounding_box().center()
        bar = bd.Pos(c.X, c.Y, params.bridge_thickness_mm / 2.0) * bd.Box(
            span_x, params.bridge_width_mm, params.bridge_thickness_mm
        )
        # Trim the bridge so it stays strictly inside the outer cutter wall
        outer_clip = bd.extrude(
            _safe_offset(outer_face, +params.wall_thickness_mm * 0.25) or outer_face,
            amount=params.bridge_thickness_mm + 0.1,
        )
        trimmed = bar & outer_clip
        if trimmed.volume > 1e-4:
            bridges.append(trimmed)
    return bridges


def build_cookie_cutter(
    outer_face: bd.Face,
    params: CookieCutterParams,
    inner_faces: list[bd.Face] | None = None,
    *,
    normalize: bool = True,
) -> CookieCutterResult:
    """Build a parametric cookie cutter (and optional stamp) from 2D faces."""
    if normalize:
        norm = normalize_geometry(outer_face, target_size_mm=params.target_size_mm, inner_faces=inner_faces)
        outer_face = norm.outer_face
        inner_list = norm.inner_faces
    else:
        inner_list = list(inner_faces or [])

    if params.inner_fillet_mm > 1e-4:
        try:
            filleted = bd.fillet(outer_face.vertices(), radius=params.inner_fillet_mm)
            if isinstance(filleted, bd.Face) and filleted.area > 1e-4:
                outer_face = filleted
        except Exception:
            # Keep original geometry if tiny vertices cannot accept full fillet radius
            pass

    cutter = _build_cutter_wall(outer_face, params)
    flange = _build_base_flange(outer_face, params)
    if flange is not None:
        cutter = cutter + flange

    stamp_part: bd.Shape | None = None
    stamp_height = params.cutter_height_mm - params.stamp_recess_mm

    if params.cutter_style == "single_piece_stamp" and inner_list:
        for detail in inner_list:
            rib = _build_emboss_rib(detail, params.stamp_wall_thickness_mm, stamp_height)
            if rib is not None:
                cutter = cutter + rib
        for bridge in _build_connecting_bridges(outer_face, inner_list, params):
            cutter = cutter + bridge

    elif params.cutter_style == "two_piece_stamp":
        plate_inset = (params.wall_thickness_mm / 2.0) + params.stamp_clearance_mm
        plate_face = _safe_offset(outer_face, -plate_inset)
        if plate_face is None:
            raise ValueError(
                "Outline collapsed when creating two-piece stamp clearance plate."
            )
        plate = bd.extrude(plate_face, amount=params.stamp_backplate_thickness_mm)
        stamp_part = plate
        for detail in inner_list:
            rib = _build_emboss_rib(
                detail,
                params.stamp_wall_thickness_mm,
                max(stamp_height - params.stamp_backplate_thickness_mm, 1.0),
            )
            if rib is not None:
                stamp_part = stamp_part + (
                    bd.Pos(0, 0, params.stamp_backplate_thickness_mm) * rib
                )

    cutter_solid = _as_solid(cutter)
    if not cutter_solid.is_valid:
        raise RuntimeError("Generated cutter solid failed B-Rep validity check.")

    stamp_solid = _as_solid(stamp_part) if stamp_part is not None else None
    if stamp_solid is not None and not stamp_solid.is_valid:
        raise RuntimeError("Generated stamp solid failed B-Rep validity check.")

    return CookieCutterResult(
        cutter=cutter_solid,
        stamp=stamp_solid,
        params=params,
        outer_face=outer_face,
        inner_faces=inner_list,
    )
