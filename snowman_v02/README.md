# Snowman V02 — overlay and inlay tooling

## Release history

| Revision | Files | Configuration |
|---|---|---|
| 01 | [Original exports](releases/01-depth-stop/) | Three matched cutter and depth-stop embosser pairs |
| 02 | [Previous Orca project](releases/02-lipless/snowman_v02_v2_toolset.3mf) | Nine parts with lipless embossers and separate handles |
| 03 | [45 mm Orca project](releases/03-chamfered-embossers/snowman_45mm_r03_vyper.3mf) · [Replacement embossers](releases/03-chamfered-embossers/README.md) | Wider chamfered relief, 0.70 mm sliding clearance, and Vyper ABS+ raft profile |
| 04 | [65 mm overlay project](releases/04-larger/65mm/snowman_65mm_r04_vyper.3mf) · [Assembly and verification](releases/04-larger/65mm/README.md) | Nine new parts, full chamfers, 0.15 mm layers, six scarf ribs and three fringe marks |
| **05** | [Current 65 mm inlay project](releases/05-inlays/65mm/snowman_65mm_r05_vyper.3mf) · [Instructions](releases/05-inlays/65mm/README.md) | Recessed hat and scarf, five replacement parts, 0.15 mm layers |

The revision 02 folder includes a [standalone hat cutter Orca project](releases/02-lipless/snowman_hat_v02_v2_toolset.3mf). The complete 1h 53m ABS slice and earlier slices are together in [revision 02 print jobs](releases/02-lipless/print-jobs/). The depth-stop numbers below describe revision 01.

The manufacturing master is [inputs/snowman_v02_combined.svg](inputs/snowman_v02_combined.svg). The [design specification](docs/snowman_design_spec.md) and [supplied planar validation](docs/validation.json) belong together. The report records V01 artwork provenance. Use the V02 SVG for manufacturing. The local handoff contains these three originals. The referenced ZIP, concept image and previews were not present at intake.

## Original overlay CAD setup

The master contains six named tool groups on a 1:1 millimetre canvas. Build three independent cutter–embosser pairs using the vanilla, cocoa and red group prefixes. Each embosser has its own backing and detail layers. The current Gingerbread CLI expects a single main embosser with optional inlay cutters. For this design, read each matched pair in its shared local coordinates and reuse the cutter and embosser builders. Remove each top-level layout translation in both axes. All six profiles are already in tool-face orientation. Reflect once for a finished-cookie preview.

| Pair | Dough | Cutter height | Backing face above worktop at stop | Stop underside to backing face | Guide behind 4 mm backing | Impression | Dough below deepest mark |
|---|---:|---:|---:|---:|---:|---:|---:|
| Vanilla body | 5 mm | 15 mm | 5.3 mm | 9.7 mm | 5.7 mm | 0.7 mm | 4.3 mm |
| Cocoa hat | 1.5 mm | 10 mm | 2.1 mm | 7.9 mm | 3.9 mm | 0.4 mm | 1.1 mm |
| Red scarf | 1.5 mm | 10 mm | 2.1 mm | 7.9 mm | 3.9 mm | 0.4 mm | 1.1 mm |

All three detail groups project 1 mm from their backings. The stop sets the different impressions. Cut and stamp each colour separately, then place the two overlays on the continuous vanilla silhouette. Preserve the shared exposed edges with zero deliberate outline. Raw assembled thickness reaches 6.5 mm over the overlays.

## Checks for the first build

Reproduce the supplied planar measurements from the master, including overlay support, hat–scarf overlap, relief containment and approximately 0.45 mm sliding clearance for each pair. Check the narrowest scarf and hat relief near the backing edge (reported setbacks of 0.2045 mm and 0.3510 mm respectively). Inspect sliced toolpaths there. Verify stop contact and guide travel for each matching cutter, then export six connected solids individually as STEP and STL. Check that the print plate contains six separate objects and the impression preview has the intended handedness.

The CAD build, independent geometry regression and offline slicer checks passed. Physical trials are pending. Physical trials should assess release of the thin overlays, adhesion and differential spread during baking.

## Reproduce the digital build

Run the commands below from the 3D Printables workshop root. The builder uses the common cookie-tooling CAD and section checks on each registered pair. It measures the untouched SVG first, then simplifies the working contours within a checked 0.001 mm boundary tolerance for CAD sewing. Exact end Z supplies the compatibility height field. The overlay grip offset is 2.5 mm. Pair-level reports, STEP/STL exports and section views are under releases/01-depth-stop/vanilla, releases/01-depth-stop/cocoa and releases/01-depth-stop/red. The revision 01 release folder holds the six-object plate and colour impression diagram.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B snowman_v02/build_snowman.py
foreach ($pair in 'vanilla','cocoa','red') {
    & '.\parametric-cad\.venv\Scripts\python.exe' -B cookie-tooling/audit.py --out "snowman_v02/releases/01-depth-stop/$pair" --cura 'C:/Program Files/UltiMaker Cura 5.12.0' --blender 'F:/Program Files/SteamLibrary/steamapps/common/Blender/blender.exe'
    if ($LASTEXITCODE) { throw "Export audit failed for $pair" }
}
```


## Rebuild revision 03

Run the builders from the workshop root with the CAD environment. The Orca builder uses the saved Vyper process profile. Slice all three plates in Orca and pass the sliced 3MF to the audit script.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B snowman_v02/build_snowman_r03.py
& '.\parametric-cad\.venv\Scripts\python.exe' -B snowman_v02/build_snowman_r03_orca.py
& '.\parametric-cad\.venv\Scripts\python.exe' -B snowman_v02/audit_snowman_r03_orca.py <saved-sliced-3mf>
```


