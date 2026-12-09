# Reindeer revision 04 — larger relief chamfer

The chamfer at the foot of each raised detail is 0.35 mm wide and 0.70 mm high. The facial geometry targets at least 2 mm of clearance between the smile and muzzle at the chamfer root. The 45 mm Orca project includes the five-part set and keeps the embosser at 100% infill.

- [45 mm Orca project](45mm/reindeer_45mm_r04_solid_embosser.3mf)
- [78.75 mm replacement embosser](78p75mm/)
- [135 mm replacement embosser](135mm/)

See the [Reindeer revision history](../../README.md) for earlier versions. Rebuild from F:\3D with the local CAD environment.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_larger_chamfer.py
```
