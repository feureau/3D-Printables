"""Build the reinforced Santa base cutter from the R06 opening."""
from build_santa import (
    CONFIG, OUT, bd, check, cutter, json, mesh_checks, offset,
    Polygon, read_manufacturing, section, trimesh,
)


def main():
    cfg = json.loads(CONFIG.read_text())
    openings, _, backing, _, _ = read_manufacturing()
    opening = openings[0]
    settings = {**cfg["cutter"], **cfg["base_cutter"], "wall": 1.6,
                "source_wall": 1.6, "rim_height": 4,
                "rim_outer_offset_from_opening": 3}
    model = cutter(opening, offset(opening, 1.6), settings, 0)
    release = OUT.parent / "07-reinforced-base-cutter"
    release.mkdir(exist_ok=True)
    step = release / "01_base_cutter.step"
    stl = step.with_suffix(".stl")
    bd.export_step(model, step)
    bd.export_stl(model, stl)
    reopened = bd.import_step(step)
    check(reopened.is_valid and len(reopened.solids()) == 1, "Invalid exported STEP")
    mesh = trimesh.load_mesh(stl)
    report = mesh_checks(mesh, reopened)
    measurements = {}
    for z, expected in [(1, 3), (6, 1.6), (14.999, .6)]:
        rim = section(mesh, z)
        hole, = rim.interiors
        bore = Polygon(hole)
        width = bore.boundary.distance(rim.exterior)
        check(bore.hausdorff_distance(opening) < .002 and bore.contains(backing),
              "Opening or stamp fit changed")
        check(abs(width - expected) < .005, "Incorrect wall thickness")
        measurements[str(z)] = width
    report.update(section_minimum_widths_mm=measurements, settings=settings)
    (release / "validation.json").write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == "__main__":
    main()
