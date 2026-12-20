# Santa Head V01

## Releases

| Release | Size | Files |
|---|---|---|
| **12** | 60 mm | [Stiffer base ring](releases/12-stiffer-base-ring/README.md) · [Orca project](releases/12-stiffer-base-ring/santa_60mm_r12_vyper.3mf) |
| 11 | 60 mm | [Reinforced nose cutter](releases/11-reinforced-nose-cutter/README.md) · [Orca project](releases/11-reinforced-nose-cutter/santa_60mm_r11_vyper.3mf) |
| 10 | 60 mm | [Reinforced hat cutter](releases/10-reinforced-hat-cutter/README.md) · [Orca project](releases/10-reinforced-hat-cutter/santa_60mm_r10_vyper.3mf) |
| 09 | 60 mm | [Blade-profile embosser](releases/09-blade-relief/README.md) · [Orca project](releases/09-blade-relief/santa_60mm_r09_vyper.3mf) |
| 08 | 60 mm | [Tapered embossing walls](releases/08-tapered-relief/README.md) · [Orca project](releases/08-tapered-relief/santa_60mm_r08_vyper.3mf) |
| 07 | 60 mm | [Scoring edges](releases/07-scoring-edges/README.md) · [Orca project](releases/07-scoring-edges/santa_60mm_r07_vyper.3mf) |
| 06 | 60 mm | [Original temple curve](releases/06-original-temple-curve/README.md) · [Orca project](releases/06-original-temple-curve/santa_60mm_r06_vyper.3mf) |
| 05 | 60 mm | [Direct temple join](releases/05-direct-temple-join/README.md) · [Orca project](releases/05-direct-temple-join/santa_60mm_r05_vyper.3mf) |
| 04 | 60 mm | [Joined grooves](releases/04-joined-grooves/README.md) · [Orca project](releases/04-joined-grooves/santa_60mm_r04_vyper.3mf) |
| 03 | 60 mm | [Cap and nose pockets](releases/03-cap-and-nose-pockets/README.md) · [Orca project](releases/03-cap-and-nose-pockets/santa_60mm_r03_vyper.3mf) |
| 02 · 2026-12-11 | 60 mm | [Nose pocket release](releases/02-nose-pocket/README.md) · [Orca project](releases/02-nose-pocket/santa_60mm_r02_vyper.3mf) |
| 01 · 2026-12-11 | 60 mm | [Release notes](releases/01-original/README.md) · [Orca project](releases/01-original/santa_60mm_r01_vyper.3mf) |

The four tools are the base cutter, base embosser, cap cutter, and nose cutter. The set also includes a glue-on handle and one flat-faced pusher for each red overlay. The latest lipless stamp has a 3 mm backing, 3 mm face relief, and two smooth 3.5 mm pocket bosses. The raised decorative walls have tapered tips. Impression depth is hand-controlled.

## Artwork

- [Selected reference](approved_reference.png)
- [Original design brief](santa_head_design_spec.md)
- [Approved cookie artwork](previews/finished-cookie-artwork.svg)
- [Reference and proposed cookie](previews/design-review.png)
- [Three dough components](previews/dough-components.png)
- [Measured artwork dimensions](previews/preview-measurements.json)
- [Release 06 manufacturing SVG](inputs/santa_head_v01/santa_head_v01_r06_combined.svg)

The finished cookie is 51.21 × 60.00 mm with a continuous golden base, plain red cap, and plain red nose. The approved artwork drops the cap fold from the original brief. The hat band ends at the temples, the temple grooves reach the moustache, and the mouth uses the shortened curve.

## Rebuild

Run the following from the workshop root with the CAD environment.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B santa-head-v01/build_santa.py
& '.\parametric-cad\.venv\Scripts\python.exe' -B santa-head-v01/build_orca_project.py
```

The CAD builder derives the manufacturing vectors from the approved artwork. The Orca builder creates the editable project. Slice all plates and save a 3MF with embedded G-code, then run [audit_orca_project.py](audit_orca_project.py) with that 3MF path to verify and publish the sliced project.







