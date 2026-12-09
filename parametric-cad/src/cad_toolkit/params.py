"""Typed parametric configuration for cookie cutters and stamps."""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields
import json
from pathlib import Path
from typing import Any, Literal

CutterStyle = Literal["outline_only", "single_piece_stamp", "two_piece_stamp"]
VALID_STYLES: tuple[str, ...] = ("outline_only", "single_piece_stamp", "two_piece_stamp")


@dataclass
class CookieCutterParams:
    """Parametric dimensions (in millimeters) for a cookie cutter build."""

    target_size_mm: float = 80.0
    cutter_height_mm: float = 15.0
    wall_thickness_mm: float = 1.2
    edge_thickness_mm: float = 0.5
    bevel_height_mm: float = 3.0
    flange_width_mm: float = 4.0
    flange_height_mm: float = 2.0
    inner_fillet_mm: float = 0.4
    cutter_style: CutterStyle = "outline_only"

    # Stamp / embosser parameters (used by single_piece_stamp & two_piece_stamp)
    stamp_recess_mm: float = 3.0
    stamp_wall_thickness_mm: float = 1.0
    stamp_clearance_mm: float = 0.4
    stamp_backplate_thickness_mm: float = 2.0
    bridge_width_mm: float = 2.5
    bridge_thickness_mm: float = 2.0

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate physical and geometric parameter constraints."""
        positive_fields = (
            "target_size_mm",
            "cutter_height_mm",
            "wall_thickness_mm",
            "edge_thickness_mm",
        )
        for name in positive_fields:
            val = getattr(self, name)
            if val <= 0:
                raise ValueError(f"{name} must be > 0 (got {val})")

        non_negative_fields = (
            "bevel_height_mm",
            "flange_width_mm",
            "flange_height_mm",
            "inner_fillet_mm",
            "stamp_recess_mm",
            "stamp_wall_thickness_mm",
            "stamp_clearance_mm",
            "stamp_backplate_thickness_mm",
            "bridge_width_mm",
            "bridge_thickness_mm",
        )
        for name in non_negative_fields:
            val = getattr(self, name)
            if val < 0:
                raise ValueError(f"{name} must be >= 0 (got {val})")

        if self.edge_thickness_mm > self.wall_thickness_mm:
            raise ValueError(
                f"edge_thickness_mm ({self.edge_thickness_mm}) cannot exceed "
                f"wall_thickness_mm ({self.wall_thickness_mm})"
            )

        if self.flange_height_mm + self.bevel_height_mm > self.cutter_height_mm:
            raise ValueError(
                f"flange_height_mm ({self.flange_height_mm}) + bevel_height_mm "
                f"({self.bevel_height_mm}) cannot exceed cutter_height_mm ({self.cutter_height_mm})"
            )

        if self.cutter_style not in VALID_STYLES:
            raise ValueError(
                f"cutter_style must be one of {VALID_STYLES} (got {self.cutter_style!r})"
            )

        if self.stamp_recess_mm >= self.cutter_height_mm:
            raise ValueError(
                f"stamp_recess_mm ({self.stamp_recess_mm}) must be less than "
                f"cutter_height_mm ({self.cutter_height_mm})"
            )

    def to_dict(self) -> dict[str, Any]:
        """Serialize parameters to a plain dictionary."""
        return asdict(self)

    def save_json(self, path: str | Path) -> Path:
        """Write parameters to a JSON file."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")
        return target

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CookieCutterParams:
        """Create parameters from a dictionary, ignoring unknown keys."""
        valid_names = {f.name for f in fields(cls)}
        filtered = {k: v for k, v in data.items() if k in valid_names}
        return cls(**filtered)

    @classmethod
    def load_json(cls, path: str | Path) -> CookieCutterParams:
        """Load and validate parameters from a JSON file."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(data)

    def with_overrides(self, **kwargs: Any) -> CookieCutterParams:
        """Return a validated copy with specified non-None fields overridden."""
        merged = self.to_dict()
        for key, value in kwargs.items():
            if value is not None:
                merged[key] = value
        return CookieCutterParams.from_dict(merged)
