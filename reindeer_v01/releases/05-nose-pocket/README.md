# Reindeer revision 05 — 45 mm recessed nose

- [Full OrcaSlicer project](45mm/reindeer_45mm_r05_nose_pocket.3mf)
- [Embosser and handle OrcaSlicer plate](45mm/reindeer_45mm_r05_nose_pocket_embosser_plate.3mf)
- [Replacement embosser STL](45mm/02_caramel_embosser_nose_pocket.stl), [STEP](45mm/02_caramel_embosser_nose_pocket.step), and [validation](45mm/validation.json)

Cut a 5 mm caramel base and press the new embosser. Aim for a 1.5 mm impression. The lipless stamp sets depth by hand. Cut the red nose from 1.5 mm dough with the existing cutter, release it with the pusher, and seat it before baking.

The pocket allows 0.15 mm per side around the 7.30 × 4.90 mm nose. The muzzle tips are shorter to clear the projection. The closest relief gap at the nose root is about 0.08 mm. Both OrcaSlicer plates passed an offline slice with solid embossers. Dough fit and release need a physical trial.

Rebuild from the workshop root with the existing CAD environment.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_nose_pocket.py
```
