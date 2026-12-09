# Gingerbread Man V05 handoff review

The eight files in the ZIP define a three-tool prototype. The project root holds the original README and AGENTS instructions. The original ZIP and a copy of the accompanying brief are in `handoff/`.

## How the inputs fit together

- `inputs/gingerbread-v05/gingerbread_combined_grayscale.svg` supplies the outlines and exact relief levels. Its SHA-256 matches `docs/source-validation.json`. The 165 × 50 mm canvas has a matching viewBox. Its three tool groups use horizontal display offsets of 0, 55 and 110 mm. Removing those translations aligns all three tools in their original coordinates.
- The SVG uses six compound or simple paths with even-odd fill. The cutter paths each contain two closed loops. The embosser has one backing outline, ten body details, one bow boss and four bow details. Preserve the cutter inner loops throughout the blade taper.
- `embosser_heightmap_16bit.png` is a 2048 × 2048 grayscale reference. The 1650 × 500 `preview.png` shows the three SVG groups side by side. Use SVG millimetres and Z metadata for CAD.
- `config/gingerbread-v05.json` sets the manufacturing dimensions. `docs/engineering-spec.md` defines how the tools meet, which ends face the print bed and how the bow insert is used. The supplied validation JSON records the planar regression targets.

## Independent planar measurements

Measurements use the original local SVG coordinates, bounding boxes and minimum Euclidean distances between closed polygon boundaries. All values agree with the supplied targets within the specified 0.002 mm tolerance.

| Measurement | Measured (mm) |
| --- | --- |
| Main cutter opening | 38.9406 × 45.0000 |
| Embosser backing | 38.0400 × 44.0996 |
| Minimum backing clearance | 0.448803 |
| Bow cutter opening | 13.8000 × 6.9217 |
| Bow boss | 14.1000 × 7.2215 |
| Minimum insert clearance | 0.149729 |
| Minimum main / bow source wall thickness | 1.198448 / 1.199909 |

The backing fits inside the main opening. The bow insert fits inside the boss footprint. Body details and boss lie inside the backing, and all four bow details lie inside the boss. The body details and boss are disjoint, giving zero overlap area.

## Mechanical interpretation

The main cutter is 15 mm tall and the bow cutter is 10 mm tall. Both call for a 1.2 mm nominal wall tapering outward from a fixed opening to a 0.6 mm edge. The main taper spans 3 mm and the bow taper 2 mm. Both print rim-down. Each rim is 3 mm thick axially, with total outward offsets of 3 mm for the main cutter and 2.5 mm for the bow.

The embosser prints on its rear flange. In use, the flange seats on the main cutter rim. With the blade seated on the work surface, the backing face sits at 15 − 9.7 = 5.3 mm. Over 5 mm dough that leaves a 0.3 mm gap. Relief projections of 1.0, 1.8 and 2.5 mm therefore give impressions of 0.7 mm for the body, 1.5 mm for the bow pocket and 2.2 mm for the bow detail. The 3 mm flange, 5.7 mm guide, 4 mm backing and 2.5 mm maximum relief give a total height of 15.2 mm.

The bow cutter makes a separate 1.5 mm dough insert. The specified workflow removes it from the cutter and pre-stamps it before placing it in the pocket. The boss is larger than the bow opening. Recess depth and insert thickness match nominally, while dough release, alignment and fit after baking need a prototype.

## Implementation implications

The configuration duplicates some dimensions already encoded in the artwork. For the baseline build, preserve the measured XY outlines and check the configured nominal clearances and relief endpoints against the SVG. Derive the guide length from the stop distance and backing thickness, or validate the redundant inputs together when parameters change. The annotated Z start and end values are absolute offsets from the rear of the plate. For example, bow detail spans 5.8–6.5 mm and adds 0.7 mm above the boss.

The next engineering milestone is three connected CAD solids, with full-stroke interference and stop-contact checks, independent STL mesh validation and a section through the seated assembly. The archive supplies planar evidence only. CAD exports, 3D previews, slicer results, print tests and dough trials are pending.
