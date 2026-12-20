# Snowman 65 mm · R05 · Flush inlays

[Orca project](snowman_65mm_r05_vyper.3mf) · [Transfer](preview.png) · [Body stamp and section](section.png) · [A4 placement guide](handle-guide.pdf)

## Printing

The project includes nine objects on three sequential plates. Plate 1 is the vanilla body, plate 2 the cocoa hat and plate 3 the red scarf. Use 100% scale. Check the Vyper ABS+ profile against the loaded material and printer. Nominal layers are 0.15 mm, with two raft layers, no brim and solid stamp infill. Verify clearance and reslice after changing plate contents.

If you have R04, keep 01 and the three handles (03, 06, 09). Reprint 02, 04, 05, 07 and 08. Handles already bonded to old stamps may need fresh copies. The older hat and scarf cutters produce oversized inserts.

## Assembly and pressing

Dry-fit each stamp and handle through its own cutter. Print the placement guide at actual size, check its 50 mm line, and centre the feet carefully. Only 0.30 mm of backing remains beyond the hat foot at the tightest point. Keep adhesive inside the foot. Assess food-contact and cleaning suitability separately.

1. Start with a nominal 5 mm vanilla surface. Keeping the 15 mm cutter on the board, press 02 to cut both recesses and stamp the face and buttons together. Target 0.7 mm detail impressions, 1.5 mm recesses and a 3.5 mm pocket floor. Lift straight up.
2. Cut the cocoa hat and red scarf from 1.5 mm sheets. Stamp each inside its own cutter on a flat board to about 0.4 mm depth. Release carefully and seat both pieces decorated side up. The assembled target is 5 mm thick before baking.
3. All three stamps are lipless. As visual depth references, mark the handles above the flat glue plane at 4.7 mm for the body and 2.9 mm for both inserts. Align the mark to the cutter rim and check against real measurements.

The two bosses displace approximately 972 cubic mm before counting the facial marks. Check for bulging or raised edges on a test piece. Try a smaller portion if needed. The volume-only equivalent is about 4.47 mm of base dough spread across the silhouette. This is not a proven rolling thickness. Check floor thickness and edge fill before baking.

## Geometry

A narrow vanilla rim (minimum about 1.4 mm) encloses the pockets. Their smooth bosses project 3.8 mm from the backing, 0.8 mm past the 3 mm face details. Nominal insert clearance is 0.15 mm per side and sliding clearance is 0.70 mm. The hat grooves and scarf marks were shortened and repositioned to fit. The scarf has five ribs, two folds and three fringe marks. The 0.60 × 1.30 mm chamfers remain. Root gaps are about 2 mm on the two insert stamps and reach a minimum of 1.05 mm on the body near the pockets. Inspect the narrow gaps after cleaning.

See validation.json for mesh and clearance checks and slice.json for extrusion estimates. Physical printing, dough release, adhesion and baking remain untested.

## Rebuild

Use parametric-cad/.venv/Scripts/python.exe from 3D Printables to run snowman_v02/build_snowman_r05.py, guide_r05.py and section_r05.py in that folder. The generator uses R04 as its template. From this release directory run Orca CLI --slice 0 --export-3mf print-jobs/snowman_65mm_r05.gcode.3mf snowman_65mm_r05_vyper.3mf and then run snowman_v02/audit_r05.py from the workshop root.
