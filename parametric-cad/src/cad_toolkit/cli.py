"""Command-line interface for cad_toolkit."""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
import sys
from typing import Any

import build123d as bd

from cad_toolkit.cookie_cutter import build_cookie_cutter
from cad_toolkit.exporter import export_cookie_cutter
from cad_toolkit.image_to_svg import load_svg_geometry, trace_image_to_svg
from cad_toolkit.params import CookieCutterParams, VALID_STYLES


def _load_builder_module(script_path: Path) -> Any:
    """Dynamically load a design's build.py module."""
    spec = importlib.util.spec_from_file_location("design_build", script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load design script: {script_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _cmd_trace(args: argparse.Namespace) -> int:
    svg_out = trace_image_to_svg(
        args.image,
        args.output,
        threshold=args.threshold,
        invert=args.invert,
        filter_speckle=args.speckle,
    )
    print(f"Traced SVG -> {svg_out}")
    return 0


def _cmd_build(args: argparse.Namespace) -> int:
    target = Path(args.target)

    if target.is_dir():
        params_path = Path(args.params) if args.params else (target / "params.json")
        params = CookieCutterParams.load_json(params_path) if params_path.exists() else CookieCutterParams()
    else:
        params = CookieCutterParams.load_json(args.params) if args.params else CookieCutterParams()

    params = params.with_overrides(
        target_size_mm=args.target_size,
        cutter_height_mm=args.cutter_height,
        wall_thickness_mm=args.wall_thickness,
        edge_thickness_mm=args.edge_thickness,
        bevel_height_mm=args.bevel_height,
        flange_width_mm=args.flange_width,
        flange_height_mm=args.flange_height,
        inner_fillet_mm=args.inner_fillet,
        cutter_style=args.style,
        stamp_recess_mm=args.stamp_recess,
    )

    inner_faces: list[bd.Face] = []
    if target.is_dir():
        build_py = target / "build.py"
        svg_file = target / "outline.svg"
        if build_py.exists():
            mod = _load_builder_module(build_py)
            geometry = mod.make_outline(params)
            if isinstance(geometry, tuple):
                outer_face, inner_faces = geometry
            else:
                outer_face = geometry
        elif svg_file.exists():
            traced = load_svg_geometry(svg_file, target_size_mm=params.target_size_mm)
            outer_face, inner_faces = traced.outer_face, traced.inner_faces
        else:
            raise FileNotFoundError(
                f"Expected build.py or outline.svg inside design directory: {target}"
            )
        out_dir = Path(args.output_dir) if args.output_dir else (target / "output")
        name = args.name or target.name
    elif target.suffix.lower() == ".svg":
        traced = load_svg_geometry(target, target_size_mm=params.target_size_mm)
        outer_face, inner_faces = traced.outer_face, traced.inner_faces
        out_dir = Path(args.output_dir) if args.output_dir else (target.parent / "output")
        name = args.name or target.stem
    elif target.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".bmp"}:
        out_dir = Path(args.output_dir) if args.output_dir else (target.parent / "output")
        svg_path = out_dir / f"{target.stem}_traced.svg"
        trace_image_to_svg(target, svg_path)
        traced = load_svg_geometry(svg_path, target_size_mm=params.target_size_mm)
        outer_face, inner_faces = traced.outer_face, traced.inner_faces
        name = args.name or target.stem
    else:
        raise ValueError(f"Unsupported build target: {target}")

    result = build_cookie_cutter(outer_face, params, inner_faces=inner_faces, normalize=True)
    artifacts = export_cookie_cutter(result, output_dir=out_dir, name=name)
    params.save_json(out_dir / f"{name}_params.json")

    print(f"Built '{name}' ({params.cutter_style}, {params.target_size_mm:.1f} mm):")
    print(f"  STL:     {artifacts.stl}")
    print(f"  3MF:     {artifacts.threemf}")
    print(f"  STEP:    {artifacts.step}")
    print(f"  Preview: {artifacts.preview_png}")
    if artifacts.stamp_stl:
        print(f"  Stamp:   {artifacts.stamp_stl}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cad_toolkit", description="Parametric build123d cookie-cutter CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_trace = sub.add_parser("trace", help="Trace a raster image (PNG/JPG) into an SVG outline")
    p_trace.add_argument("image", help="Input raster image path")
    p_trace.add_argument("-o", "--output", required=True, help="Output SVG path")
    p_trace.add_argument("--threshold", type=int, default=180, help="Binary threshold 0-255")
    p_trace.add_argument("--invert", action="store_true", help="Invert light/dark before tracing")
    p_trace.add_argument("--speckle", type=int, default=6, help="Speckle filter pixel size")
    p_trace.set_defaults(func=_cmd_trace)

    p_build = sub.add_parser("build", help="Build a parametric cookie cutter from a design folder, SVG, or image")
    p_build.add_argument("target", help="Design folder (with build.py or outline.svg), .svg file, or raster image")
    p_build.add_argument("--params", help="Path to params.json")
    p_build.add_argument("--output-dir", help="Output directory (defaults to <target>/output)")
    p_build.add_argument("--name", help="Output filename stem")
    p_build.add_argument("--target-size", type=float, default=None)
    p_build.add_argument("--cutter-height", type=float, default=None)
    p_build.add_argument("--wall-thickness", type=float, default=None)
    p_build.add_argument("--edge-thickness", type=float, default=None)
    p_build.add_argument("--bevel-height", type=float, default=None)
    p_build.add_argument("--flange-width", type=float, default=None)
    p_build.add_argument("--flange-height", type=float, default=None)
    p_build.add_argument("--inner-fillet", type=float, default=None)
    p_build.add_argument("--style", choices=VALID_STYLES, default=None)
    p_build.add_argument("--stamp-recess", type=float, default=None)
    p_build.set_defaults(func=_cmd_build)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
