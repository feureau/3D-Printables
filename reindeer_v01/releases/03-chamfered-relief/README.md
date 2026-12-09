# Reindeer revision 03 — chamfered relief

The raised features sit on a 0.30 mm wide by 0.30 mm high chamfer. The sloped transition is intended to make the relief roots easier to clean. Physical dough release and cleaning still need a trial.

- [45 mm complete Orca project](45mm/reindeer_45mm_r03_solid_embosser.3mf) includes the five parts, the chamfered embosser, and its 100% infill override.
- [78.75 mm replacement](78p75mm/) and [135 mm replacement](135mm/) supply STL and STEP embossers for use with their matching full toolsets.

See the [revision history](../../README.md) for earlier files. Rebuild this revision from F:\3D with the existing CAD environment.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_chamfered_relief.py
```
