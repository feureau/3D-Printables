"""Automated verification tests for cad_toolkit."""

from __future__ import annotations

from pathlib import Path

import build123d as bd
from PIL import Image, ImageDraw
import pytest

from cad_toolkit.cookie_cutter import build_cookie_cutter
from cad_toolkit.exporter import export_cookie_cutter
from cad_toolkit.image_to_svg import load_svg_geometry, trace_image_to_svg
from cad_toolkit.params import CookieCutterParams


def _make_circle_face(radius: float = 30.0) -> bd.Face:
    with bd.BuildSketch() as sk:
        bd.Circle(radius)
    return sk.face()


def _make_rounded_square(size: float = 50.0) -> bd.Face:
    with bd.BuildSketch() as sk:
        bd.Rectangle(size, size)
        bd.fillet(sk.vertices(), radius=4.0)
    return sk.face()


def test_params_validation() -> None:
    with pytest.raises(ValueError, match="edge_thickness_mm"):
        CookieCutterParams(wall_thickness_mm=1.0, edge_thickness_mm=1.4)

    with pytest.raises(ValueError, match="cutter_height_mm"):
        CookieCutterParams(cutter_height_mm=4.0, flange_height_mm=2.0, bevel_height_mm=3.0)

    with pytest.raises(ValueError, match="cutter_style"):
        CookieCutterParams(cutter_style="invalid")  # type: ignore[arg-type]


def test_parametric_adjustments_affect_geometry() -> None:
    face = _make_rounded_square(50.0)

    thin = build_cookie_cutter(
        face,
        CookieCutterParams(target_size_mm=60.0, wall_thickness_mm=1.0, cutter_height_mm=14.0),
    )
    thick = build_cookie_cutter(
        face,
        CookieCutterParams(target_size_mm=60.0, wall_thickness_mm=2.0, cutter_height_mm=18.0),
    )

    assert thin.cutter.is_valid
    assert thick.cutter.is_valid
    assert thick.cutter.volume > thin.cutter.volume

    thin_bbox = thin.cutter.bounding_box()
    thick_bbox = thick.cutter.bounding_box()
    assert thin_bbox.max.Z == pytest.approx(14.0, abs=0.05)
    assert thick_bbox.max.Z == pytest.approx(18.0, abs=0.05)
    assert thick_bbox.size.X > thin_bbox.size.X


def test_stamp_modes() -> None:
    outer = _make_circle_face(40.0)
    inner = _make_circle_face(14.0)

    single = build_cookie_cutter(
        outer,
        CookieCutterParams(cutter_style="single_piece_stamp", target_size_mm=80.0),
        inner_faces=[inner],
    )
    assert single.cutter.is_valid
    assert single.stamp is None

    two_piece = build_cookie_cutter(
        outer,
        CookieCutterParams(cutter_style="two_piece_stamp", target_size_mm=80.0),
        inner_faces=[inner],
    )
    assert two_piece.cutter.is_valid
    assert two_piece.stamp is not None
    assert two_piece.stamp.is_valid


def test_image_trace_and_export(tmp_path: Path) -> None:
    img_path = tmp_path / "ref.png"
    svg_path = tmp_path / "ref.svg"
    out_dir = tmp_path / "out"

    img = Image.new("L", (256, 256), 255)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((44, 44, 212, 212), radius=28, fill=0)
    img.save(img_path)

    trace_image_to_svg(img_path, svg_path)
    assert svg_path.exists()

    traced = load_svg_geometry(svg_path, target_size_mm=75.0)
    params = CookieCutterParams(target_size_mm=75.0, wall_thickness_mm=1.2, cutter_height_mm=15.0)
    result = build_cookie_cutter(traced.outer_face, params, inner_faces=traced.inner_faces)
    artifacts = export_cookie_cutter(result, output_dir=out_dir, name="traced_box")

    assert artifacts.stl.exists() and artifacts.stl.stat().st_size > 0
    assert artifacts.threemf.exists() and artifacts.threemf.stat().st_size > 0
    assert artifacts.step.exists() and artifacts.step.stat().st_size > 0
    assert artifacts.preview_png.exists() and artifacts.preview_png.stat().st_size > 0
