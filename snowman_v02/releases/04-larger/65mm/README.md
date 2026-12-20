# Snowman R04 · 65 mm

[Open Orca project](snowman_65mm_r04_vyper.3mf) · [Transfer and stamp preview](preview.png) · [Full-size handle guide](handle-guide.pdf)

Print the new nine-part set at 100%. Use plate 1 for vanilla, 2 for cocoa and 3 for red. Each contains a cutter, matching lipless stamp and handle. The previous 45 mm parts belong to a different set. Verify the Vyper ABS+ hardware and material profile before printing. The intended setup uses a 0.4 mm nozzle, 0.15 mm layers, two raft layers, no brim, sequential printing and solid embossers.

## Assembly and use

Dry-fit the parts after removing the raft. Use the A4 guide at actual size. The body, hat and scarf foot diameters are 20, 12 and 10 mm. Check straight travel before bonding. Keep adhesive within each circle. Assess material, process, cleaning and food-contact suitability before use.

Cut and stamp each colour separately on a flat surface with its own cutter still in place. Withdraw straight up. Position the decorated cocoa hat and red scarf on top of the continuous vanilla base with their outside edges aligned. No pockets. Raw thickness is 6.5 mm at overlaps.

| Pair | Dough | Impression target | Cutter height | Rim mark above glue plane |
|---|---:|---:|---:|---:|
| Body | 5 mm | 0.7 mm | 15 mm | 4.7 mm |
| Hat and scarf | 1.5 mm | 0.4 mm | 10 mm | 2.9 mm |

The marks are optional visual references measured from the back of the stamp along the handle. For each mark subtract dough thickness, backing and relief from cutter height and add target impression. Check actual printed heights and dough thickness. These stamps have no stops. Avoid pressing all 3 mm of relief into the dough.

## Design and checks

Scaled the shared outlines to 65 mm and rebuilt the engineering offsets. Cutter walls are 1.2 mm with a 0.6 mm edge, tapering externally over 3 mm on the body and 2 mm on the overlays. Each stamp has 3 mm backing, 3 mm projection and 0.70 mm nominal sliding clearance. The 1.6 mm nominal strokes have 0.60 mm run × 1.30 mm rise at the roots. The carrot opening, eyes and buttons are larger, and the smile and hat grooves are spaced farther apart. Six ribs, two folds and three shortened fringe strokes replace fourteen scarf features. The root gap measurement is between separate motifs, excluding the inside of the carrot outline.

See validation.json for measured dimensions, gaps and handle fit. See slice.json for toolpath coverage estimates. Physical fit, adhesion, release and bake behaviour need testing.

Rebuild from 3D Printables with parametric-cad/.venv/Scripts/python.exe and snowman_v02/build_snowman_r04.py followed by snowman_v02/guide_r04.py. Slice all plates from the release folder with Orca CLI --slice 0 --export-3mf print-jobs/snowman_65mm_r04.gcode.3mf snowman_65mm_r04_vyper.3mf. Run snowman_v02/audit_r04.py with the same Python environment.
