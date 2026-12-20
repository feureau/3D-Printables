# Santa R07 · 60 mm · Pocket scoring edges

[Orca project](santa_60mm_r07_vyper.3mf) · [Embosser face](stamp-contact-face.png) · [CAD checks](geometry-validation.json) · [Slice audit](slice-audit.json)

Replace the base cutter and body embosser. The cap and nose cutters, pushers and glue-on handle carry over from R06.

| Dimension | R07 |
|---|---:|
| Main cutter wall | 1.6 mm |
| Grip rim offset from opening | 3.2 mm |
| Cutter blade edge | 0.6 mm |
| Pocket floor depth | 1.5 mm |
| Scored perimeter depth | 1.7 mm |

Each boss has a 0.55 mm land, a 0.30 mm inward bevel and a 0.20 mm raised scoring edge. The edge drops back to the pocket face at the existing groove joins. Use 5 mm base dough and line up the 15 mm cutter rim with a mark 5 mm above the handle glue plane as a visual depth reference.

The three plates sliced at 0.15 mm with an 8 mm outer brim, a 0.10 mm gap, zero raft layers and By object sequencing. All three raised edge segments received toolpaths. Estimated top coverage was 83–96%. Inspect the areas near the small joins on the first print and check the impression and release in dough.

Rebuild with build_santa_r07.py using the workshop Python environment. Slice all plates into print-jobs/santa_r07.gcode.3mf and run audit_r07.py.
