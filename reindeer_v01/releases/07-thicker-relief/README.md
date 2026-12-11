# Reindeer revision 07 — 45 mm thicker relief and centred smile

[Full Orca project](45mm/reindeer_45mm_r07_thicker_relief.3mf) · [Embosser and handle project](45mm/reindeer_45mm_r07_thicker_relief_embosser_plate.3mf) · [Replacement STL](45mm/02_caramel_embosser_r07.stl) · [STEP](45mm/02_caramel_embosser_r07.step)

Decorative strokes are 0.24 mm wider. The smile moved 1.12 mm down and the centre of the muzzle moved 0.95 mm down. Both smile clearances are 2.59 mm at the stamping face and 2.02 mm at the chamfer roots. The same red insert fits the pocket with 0.15 mm clearance per side.

The roots retain a 1.30 mm chamfer rise, with a run up to 0.60 mm. The smile run is 0.27 mm and the neighboring roots taper locally to maintain clearance. Both projects passed an offline Orca slice with zero sparse infill in the embosser. Printed strength and dough release remain to be checked.

[Before-and-after preview](45mm/face-comparison.png) · [Validation measurements](45mm/validation.json)

Rebuild from the workshop root with the local CAD environment.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_thicker_relief.py
```
