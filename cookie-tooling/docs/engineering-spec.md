# Engineering specification — prototype 01

## Input contract
One SVG with units in mm, 1:1 scale and named physical tool groups in side-by-side arrangement. V05 canvas 165 × 50 mm. Main cutter translated (0,0), embosser (55,0), bow cutter (110,0). Undo only layout translations for alignment; preserve all shape coordinates, holes and fill rules. SVG coordinates are viewed from the tool's food-contact face. Decide the CAD world orientation explicitly and check non-symmetric designs for correct mirror transfer. V05 is symmetric. The source uses polygonal M/L/Z paths and even-odd fill. Future parser should support curves or explicitly reject unsupported features.

Black cutters are closed annular regions. The inner contour is authoritative. Embosser groups contain `data-z-start-mm`, `data-z-end-mm`, and `data-height-mm` (exact heights). Grayscale is an 8-bit visual encoding of absolute height over 0–6.5 mm, not a substitute for exact metadata. Preserve all relief footprints. For 3D, use the exact Z intervals, union the regions, and keep one solid. Black empty space on the displacement PNG is zero height, but black cutter shapes in the combined SVG are cutting walls, not a zero-height embosser region.

## Main cutter
- Source opening approximately 38.9406 × 45.0000 mm; wall nominal 1.2 mm outward.
- Total height 15 mm, cutting edge 0.6 mm outward, taper over final 3 mm. Inner wall vertical and fixed.
- Proposed grip rim: total outward offset 3 mm from inner contour, axial thickness 3 mm, at opposite end from blade. This explicitly defines the otherwise ambiguous rim extension; configurable and subject to testing.
- Print with rim on bed and blade upward; transition from grip to wall should not need supports.

## Integrated embosser
- Backing inset nominal 0.45 mm from main opening, plate 4 mm thick.
- Exact relief Z intervals from plate rear: backing 0–4; body details 4–5; solid bow boss 4–5.8; bow detail 5.8–6.5. Relief therefore extends 1.0, 1.8, and 2.5 mm beyond the backing face.
- Add a silhouette-shaped guide body behind backing and a broad plunger flange that stops against cutter rim. No separate handle, boss or bow stamp.
- Target 5 mm base dough, 0.3 mm backing clearance above original dough top, 0.7 mm body impression, 1.5 mm bow pocket. Deepest bow groove is 2.2 mm below the original dough top when pressed into base dough.
- In use, cutter top = 15 mm above work surface; backing face = 5.3 mm above surface. Flange underside to backing face = 9.7 mm. With 4 mm backing, guide length behind backing = 5.7 mm. Flange thickness 3 mm; overall embosser height = 15.2 mm (including deepest relief). Flange outline should overlap the cutter top sufficiently for a stable stop; proposed default total outward offset from main opening 3 mm, subject to CAD and usability checks. Guide should not extend beyond backing footprint unless independently verified against full cutter opening.
- Print with flat rear flange down, relief face up. Keep exact relative relief heights. Propose accessible lifting geometry without a separate part, if needed.

## Bow cutter
- Opening 13.8000 × 6.9217 mm, actual inner profile in SVG; nominal 0.15 mm inset from bow boss. Cut 1.5 mm-thick dough.
- Wall 1.2 mm outward; cutting edge 0.6 mm outward; total height 10 mm; blade taper 2 mm; grip rim 3 mm axial thickness, proposed total outward offset 2.5 mm from inner contour.
- Open back for dough release. No decorative relief. Boss does not fit inside this cutter; remove dough before pre-stamping.

## Validation and tolerances
Use exact input shapes to measure minimum boundary distance. A numeric tolerance of 0.002 mm may be used for the 2D polygon regression checks (source coordinates rounded to four decimals); do not confuse this with real printer tolerances. Default XY printer compensation = 0. Verify cutter inner profiles through height, stop travel, noninterference, grip contact, inlay clearance, relief containment and dimensions. Check all 3D solids and exported meshes independently. A digital pass is not a physical test.

## Proposed printing assumptions
FDM, 0.4 mm nozzle, 0.12–0.16 mm layers, 3–4 perimeters where practical. Inspect slicer toolpaths for the 0.6 mm edges and small details; these are not guaranteed to print identically on all machines. Materials, nozzle contamination, cleaning and the complete manufacturing process determine food-contact suitability. No food-contact certification is implied.

## Open engineering questions
Dough displacement and adhesion, inlay seam allowance, pre-stamping ergonomics, depth-stop performance with variable dough thickness, practical removal of the tight bow insert, cutter release, actual printer compensation and food-contact requirements. Physical prototypes and bake/fit tests are required before commercial use. Preserve V05 baseline while exploring alternatives.
