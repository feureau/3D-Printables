"""Multi-format CAD exporters (.stl, .3mf, .step) and PNG preview rendering."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import build123d as bd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

from cad_toolkit.cookie_cutter import CookieCutterResult
from cad_toolkit.params import CookieCutterParams


@dataclass
class ExportArtifacts:
    """Paths produced by exporting a cookie cutter result."""

    stl: Path
    threemf: Path
    step: Path
    preview_png: Path
    stamp_stl: Path | None = None
    stamp_threemf: Path | None = None
    stamp_step: Path | None = None


def _export_single_shape(
    shape: bd.Shape,
    output_dir: Path,
    stem: str,
) -> tuple[Path, Path, Path]:
    """Export a single CAD shape to STL, 3MF, and STEP."""
    stl_path = output_dir / f"{stem}.stl"
    threemf_path = output_dir / f"{stem}.3mf"
    step_path = output_dir / f"{stem}.step"

    bd.export_stl(shape, stl_path, tolerance=0.005, angular_tolerance=0.1)
    bd.export_step(shape, step_path)

    mesher = bd.Mesher()
    mesher.add_shape(shape)
    mesher.write(threemf_path)

    return stl_path, threemf_path, step_path


def _plot_face_outline(ax: plt.Axes, face: bd.Face, color: str, linewidth: float = 1.8) -> None:
    """Plot outer and inner wires of a 2D build123d Face onto a matplotlib Axes."""
    wires = [face.outer_wire(), *face.inner_wires()]
    for idx, wire in enumerate(wires):
        pts = wire.positions(np.linspace(0.0, 1.0, 240))
        xs = [p.X for p in pts] + [pts[0].X]
        ys = [p.Y for p in pts] + [pts[0].Y]
        ax.plot(xs, ys, color=color, linewidth=linewidth if idx == 0 else linewidth * 0.7)


def _plot_cross_section(ax: plt.Axes, params: CookieCutterParams) -> None:
    """Draw a labeled cross-section schematic of the cutter wall profile."""
    hw = params.wall_thickness_mm / 2.0
    he = params.edge_thickness_mm / 2.0
    fw = params.flange_width_mm
    fh = params.flange_height_mm
    ch = params.cutter_height_mm
    bh = params.bevel_height_mm
    z_bev = ch - bh

    poly_x = [-hw, -hw, -he, he, hw, hw, hw + fw, hw + fw, -hw]
    poly_z = [0.0, z_bev, ch, ch, z_bev, fh, fh, 0.0, 0.0]

    ax.fill(poly_x, poly_z, color="#3b82f6", alpha=0.25)
    ax.plot(poly_x, poly_z, color="#1d4ed8", linewidth=2.0)
    ax.axvline(0.0, color="#94a3b8", linestyle="--", linewidth=1.0)

    ax.set_title("Wall Cross-Section (mm)", fontsize=10, fontweight="bold")
    ax.set_xlabel("X relative to centerline (mm)", fontsize=8)
    ax.set_ylabel("Height Z (mm)", fontsize=8)
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(True, linestyle=":", alpha=0.5)

    summary = (
        f"Height: {ch:.1f} mm\n"
        f"Wall: {params.wall_thickness_mm:.2f} mm\n"
        f"Tip: {params.edge_thickness_mm:.2f} mm\n"
        f"Bevel: {bh:.1f} mm\n"
        f"Flange: {fw:.1f} x {fh:.1f} mm"
    )
    ax.text(
        0.97,
        0.96,
        summary,
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=7.5,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "alpha": 0.85, "edgecolor": "#cbd5e1"},
    )


def _plot_isometric_mesh(ax: plt.Axes, stl_path: Path, title: str) -> None:
    """Render a shaded 3D isometric mesh from an STL file."""
    mesh = trimesh.load(stl_path, force="mesh")
    verts = mesh.vertices
    faces = mesh.faces

    # Keep render crisp and fast on very dense meshes
    if len(faces) > 12000:
        step = max(1, len(faces) // 10000)
        faces = faces[::step]

    tris = verts[faces]
    normals = mesh.face_normals[: len(faces)] if len(mesh.face_normals) == len(faces) else np.cross(
        tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    )
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(norms, 1e-9)

    light_dir = np.array([0.45, -0.55, 0.70])
    light_dir /= np.linalg.norm(light_dir)
    intensity = np.clip(0.35 + 0.65 * np.abs(normals @ light_dir), 0.2, 1.0)
    base_rgb = np.array([0.23, 0.51, 0.96])
    face_colors = np.column_stack([base_rgb * intensity[:, None], np.ones(len(intensity))])

    poly = Poly3DCollection(tris, facecolors=face_colors, linewidths=0.05, edgecolors=(0.1, 0.2, 0.4, 0.15))
    ax.add_collection3d(poly)

    bmin = verts.min(axis=0)
    bmax = verts.max(axis=0)
    center = (bmin + bmax) / 2.0
    half_span = max((bmax - bmin).max() / 2.0, 1.0)
    ax.set_xlim(center[0] - half_span, center[0] + half_span)
    ax.set_ylim(center[1] - half_span, center[1] + half_span)
    ax.set_zlim(0.0, max(half_span * 1.2, bmax[2] * 1.1))
    ax.view_init(elev=32, azim=-48)
    ax.set_title(title, fontsize=10, fontweight="bold")
    ax.set_xlabel("X", fontsize=7)
    ax.set_ylabel("Y", fontsize=7)
    ax.set_zlabel("Z", fontsize=7)


def render_preview(
    result: CookieCutterResult,
    stl_path: Path,
    preview_path: Path,
) -> Path:
    """Render a 3-panel PNG preview (2D footprint, wall profile, 3D isometric view)."""
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(14, 4.8), dpi=160)

    ax_top = fig.add_subplot(1, 3, 1)
    _plot_face_outline(ax_top, result.outer_face, color="#1d4ed8", linewidth=2.0)
    for inner in result.inner_faces:
        _plot_face_outline(ax_top, inner, color="#ea580c", linewidth=1.4)
    ax_top.set_aspect("equal", adjustable="datalim")
    ax_top.grid(True, linestyle=":", alpha=0.5)
    ax_top.set_title(
        f"2D Footprint ({result.params.target_size_mm:.0f} mm, {result.params.cutter_style})",
        fontsize=10,
        fontweight="bold",
    )
    ax_top.set_xlabel("X (mm)", fontsize=8)
    ax_top.set_ylabel("Y (mm)", fontsize=8)

    ax_sec = fig.add_subplot(1, 3, 2)
    _plot_cross_section(ax_sec, result.params)

    ax_3d = fig.add_subplot(1, 3, 3, projection="3d")
    _plot_isometric_mesh(ax_3d, stl_path, "3D Isometric Preview")

    fig.tight_layout()
    fig.savefig(preview_path, bbox_inches="tight")
    plt.close(fig)
    return preview_path


def export_cookie_cutter(
    result: CookieCutterResult,
    output_dir: str | Path,
    name: str = "cutter",
) -> ExportArtifacts:
    """Export STL, 3MF, STEP, and preview PNG for a built cookie cutter."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    stl_path, threemf_path, step_path = _export_single_shape(result.cutter, out, name)
    preview_path = out / f"{name}_preview.png"
    render_preview(result, stl_path, preview_path)

    stamp_stl = stamp_3mf = stamp_step = None
    if result.stamp is not None:
        stamp_stl, stamp_3mf, stamp_step = _export_single_shape(result.stamp, out, f"{name}_stamp")

    return ExportArtifacts(
        stl=stl_path,
        threemf=threemf_path,
        step=step_path,
        preview_png=preview_path,
        stamp_stl=stamp_stl,
        stamp_threemf=stamp_3mf,
        stamp_step=stamp_step,
    )
