# Reindeer revision 06 — 45 mm open smile and larger chamfers

- [Full OrcaSlicer project](45mm/reindeer_45mm_r06_open_smile.3mf)
- [Embosser and handle OrcaSlicer plate](45mm/reindeer_45mm_r06_open_smile_embosser_plate.3mf)
- [Embosser STL](45mm/02_caramel_embosser_r06.stl) and [STEP](45mm/02_caramel_embosser_r06.step)
- [Face and chamfer section](45mm/face-and-chamfer.png) and [measured geometry](45mm/validation.json)

The smile is a single rounded groove between the nose and lower muzzle. The centre of the chin is 0.90 mm lower to fit the larger chamfers while keeping the 2 mm minimum smile-to-chin gap. Relief roots use a 0.60 mm run and 1.30 mm rise, including the nose boss. The run tapers where it approaches the backing edge. The narrowest root clearance is between the nose and eyes. Inspect those gaps on the first print.

Use the same nose cutter and pusher. Press the lipless stamp by hand to about 1.5 mm into 5 mm dough and seat the 1.5 mm red dough nose. Physical release and fit need a print and dough trial.

Rebuild from the workshop root with the local CAD environment.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_open_smile.py
```
