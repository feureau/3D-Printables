# Santa Head V01 · Release 01 · 60 mm

Built 2026-12-11 from the approved [cookie artwork](../../previews/finished-cookie-artwork.svg). The cookie measures 51.21 × 60.00 mm.

## Print files

Open [Santa 60 mm for OrcaSlicer](santa_60mm_r01_vyper.3mf). This is the saved, sliced Vyper project. It uses Cold White ABS+, a 0.4 mm nozzle, 0.20 mm layers, a 10 mm outer brim, and By object print sequencing. The stamp has 100% infill. The custom Vyper profile reports a 250 × 255 mm printable area. All parts and their brims fit within the planned 220 × 220 mm area on their individual plates.

| Plate | Parts in print order |
|---|---|
| Base tools | Base embosser, base cutter, glue-on handle |
| Overlay cutters and cap pusher | Red cap cutter, red nose cutter, cap pusher |
| Nose pusher | Nose pusher |

| Part | STL | STEP |
|---|---|---|
| Base cutter | [STL](01_base_cutter.stl) | [STEP](01_base_cutter.step) |
| Base embosser | [STL](02_base_embosser.stl) | [STEP](02_base_embosser.step) |
| Glue-on handle | [STL](03_base_handle.stl) | [STEP](03_base_handle.step) |
| Cap cutter | [STL](04_red_cap_cutter.stl) | [STEP](04_red_cap_cutter.step) |
| Nose cutter | [STL](05_red_nose_cutter.stl) | [STEP](05_red_nose_cutter.step) |
| Cap pusher | [STL](06_cap_pusher.stl) | [STEP](06_cap_pusher.step) |
| Nose pusher | [STL](07_nose_pusher.stl) | [STEP](07_nose_pusher.step) |

The [combined STEP](complete_toolset.step) and [geometry-only 3MF](complete_toolset.3mf) contain the seven parts in a single row for CAD inspection. Use the three-plate Orca file for the saved print settings. The [manufacturing SVG](../../inputs/santa_head_v01/santa_head_v01_combined.svg) uses contact-face orientation.

## Use

1. Attach the flat end of the separate handle to the centre of the stamp’s flat back.
2. Use the hollow base cutter on 5 mm golden dough. With the cutter still in place, line up the stamp and press by hand. The stamp has a 3 mm backing and 3 mm relief. Start with a light test press to reach the intended 0.7 mm impression.
3. Cut the plain cap and nose from 1.5 mm red dough. Push each piece straight through its cutter with its matching pusher, then place it on the golden base. The [dough layout](../../previews/dough-components.png) shows their positions.

The stamp has about 0.70 mm sliding clearance per side, and the overlay pushers have about 0.55 mm per side. Most stamp roots use a 0.60 × 1.30 mm chamfer. The tighter face and smile roots use runs of 0.35 and 0.30 mm to retain a gap. The cap pusher uses a centred 6 mm grip because the curved pusher face falls short of taking a 10 mm circular grip.

## Verification

- [Toolset preview](toolset-preview.png), [stamp contact face](stamp-contact-face.png), and [press cross-section](press-cross-section.png).
- [Geometry validation](geometry-validation.json) records fit and clearances. The STEP files passed round-trip checks. [Blender and CuraEngine audit](export-audit.json) confirmed seven watertight parts with zero nonadjacent triangle intersections, and sliced every part.
- [Orca slice audit](orca-slice-audit.json) confirms three sequential plates and top-layer extrusion for all six relief regions. Estimated top-layer coverage for those regions was 94–99%.
- Physical printing, dough release, overlay adhesion, and baking tests are pending.

