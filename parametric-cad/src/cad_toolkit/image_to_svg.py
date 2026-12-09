"""Reference image preprocessing and SVG vectorization utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tempfile
from typing import Iterable

import build123d as bd
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from shapely.geometry import Polygon
import vtracer


@dataclass
class TracedGeometry:
    """Normalized 2D CAD geometry extracted from an SVG or raster image."""

    outer_face: bd.Face
    inner_faces: list[bd.Face]


def preprocess_raster_image(
    image_path: str | Path,
    out_path: str | Path,
    *,
    threshold: int = 180,
    invert: bool = False,
    blur_radius: float = 0.8,
    max_dim_px: int = 1024,
) -> Path:
    """Convert a raster reference image into a clean high-contrast binary PNG."""
    src = Path(image_path)
    dst = Path(out_path)
    dst.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA") or ("transparency" in img.info):
            rgba = img.convert("RGBA")
            white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            img = Image.alpha_composite(white_bg, rgba).convert("L")
        else:
            img = img.convert("L")

        if max(img.size) > max_dim_px:
            img.thumbnail((max_dim_px, max_dim_px), Image.Resampling.LANCZOS)

        img = ImageOps.autocontrast(img)
        if blur_radius > 0:
            img = img.filter(ImageFilter.GaussianBlur(radius=blur_radius))

        if invert:
            img = ImageOps.invert(img)

        binary = img.point(lambda p: 0 if p < threshold else 255, mode="1").convert("L")
        # Add white padding so shapes touching image edges still form closed contours
        padded = ImageOps.expand(binary, border=24, fill=255)
        padded.save(dst)

    return dst


def trace_image_to_svg(
    image_path: str | Path,
    svg_out_path: str | Path,
    *,
    threshold: int = 180,
    invert: bool = False,
    blur_radius: float = 0.8,
    filter_speckle: int = 6,
    corner_threshold: int = 60,
    splice_threshold: int = 45,
) -> Path:
    """Trace a raster reference image (PNG/JPG/WebP) into a spline SVG."""
    svg_target = Path(svg_out_path)
    svg_target.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        mask_path = Path(tmpdir) / "binary_mask.png"
        preprocess_raster_image(
            image_path,
            mask_path,
            threshold=threshold,
            invert=invert,
            blur_radius=blur_radius,
        )
        vtracer.convert_image_to_svg_py(
            str(mask_path),
            str(svg_target),
            colormode="binary",
            mode="spline",
            filter_speckle=filter_speckle,
            corner_threshold=corner_threshold,
            splice_threshold=splice_threshold,
        )

    return svg_target


def _to_faces(shapes: Iterable[bd.Shape]) -> list[bd.Face]:
    """Normalize imported SVG Wires/Faces into valid planar Faces."""
    faces: list[bd.Face] = []
    for item in shapes:
        if isinstance(item, bd.Face):
            if item.area > 1e-4:
                faces.append(item)
        elif isinstance(item, bd.Wire):
            try:
                face = bd.Face(item)
                if face.area > 1e-4:
                    faces.append(face)
            except Exception:
                continue
    return faces


def normalize_geometry(
    outer_face: bd.Face,
    target_size_mm: float,
    inner_faces: list[bd.Face] | None = None,
) -> TracedGeometry:
    """Scale and center outer and inner faces around (0, 0) to match target_size_mm."""
    bbox = outer_face.bounding_box()
    max_extent = max(bbox.size.X, bbox.size.Y)
    if max_extent <= 0:
        raise ValueError("Outer geometry has zero extent.")

    scale_factor = target_size_mm / max_extent
    center = bbox.center()

    def _transform(face: bd.Face) -> bd.Face:
        shifted = bd.Pos(-center.X, -center.Y, 0) * face
        scaled = bd.scale(shifted, scale_factor, about=(0, 0, 0))
        if isinstance(scaled, bd.Face):
            return scaled
        faces = scaled.faces() if hasattr(scaled, "faces") else []
        if not faces:
            raise ValueError("Scaled geometry produced no valid faces.")
        return max(faces, key=lambda f: f.area)

    norm_outer = _transform(outer_face)
    norm_inner = [_transform(f) for f in (inner_faces or [])]
    return TracedGeometry(outer_face=norm_outer, inner_faces=norm_inner)


def _clean_face_via_shapely(
    face: bd.Face,
    *,
    sample_count: int = 320,
    simplify_tol_mm: float = 0.2,
) -> bd.Face:
    """Resample and simplify a traced SVG Face to eliminate micro-spline artifacts."""
    wire = face.outer_wire()
    pts = [(p.X, p.Y) for p in wire.positions(np.linspace(0.0, 1.0, sample_count, endpoint=False))]
    if len(pts) < 3:
        return face

    poly = Polygon(pts).buffer(0)
    if poly.is_empty:
        return face
    if poly.geom_type == "MultiPolygon":
        poly = max(poly.geoms, key=lambda g: g.area)

    simplified = poly.simplify(simplify_tol_mm, preserve_topology=True)
    coords = list(simplified.exterior.coords)[:-1]
    if len(coords) < 3:
        return face

    with bd.BuildSketch() as sk:
        with bd.BuildLine():
            bd.Polyline(*coords, close=True)
        bd.make_face()
    return sk.face()


def load_svg_geometry(
    svg_path: str | Path,
    target_size_mm: float,
    *,
    min_detail_area_ratio: float = 0.002,
    simplify_tol_mm: float = 0.2,
) -> TracedGeometry:
    """Import an SVG and extract the primary outer cutter face plus inner stamp faces."""
    raw = bd.import_svg(Path(svg_path), flip_y=True, align=(bd.Align.CENTER, bd.Align.CENTER))
    faces = _to_faces(raw)
    if not faces:
        raise ValueError(f"No closed shapes found in SVG: {svg_path}")

    # Pick the shape with the largest outer perimeter footprint as the main cutter outline
    def _outer_area(f: bd.Face) -> float:
        return bd.Face(f.outer_wire()).area

    faces_sorted = sorted(faces, key=_outer_area, reverse=True)
    primary = faces_sorted[0]
    outer_only = bd.Face(primary.outer_wire())
    outer_area = outer_only.area

    inner_faces: list[bd.Face] = []
    # Interior holes of the primary traced face (e.g., from line drawings) become inner details
    for hole_wire in primary.inner_wires():
        hole_face = bd.Face(hole_wire)
        if hole_face.area >= outer_area * min_detail_area_ratio:
            inner_faces.append(hole_face)

    # Secondary disconnected shapes inside the SVG also become inner stamp details
    for extra in faces_sorted[1:]:
        extra_outer = bd.Face(extra.outer_wire())
        if extra_outer.area >= outer_area * min_detail_area_ratio:
            inner_faces.append(extra_outer)

    norm = normalize_geometry(outer_only, target_size_mm=target_size_mm, inner_faces=inner_faces)
    if simplify_tol_mm > 0:
        clean_outer = _clean_face_via_shapely(norm.outer_face, simplify_tol_mm=simplify_tol_mm)
        clean_inner = [
            _clean_face_via_shapely(f, sample_count=180, simplify_tol_mm=simplify_tol_mm)
            for f in norm.inner_faces
        ]
        return TracedGeometry(outer_face=clean_outer, inner_faces=clean_inner)
    return norm
