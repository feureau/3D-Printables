# Donut · 45 mm

## 02 · Lipless · 2026-12-12

[Latest release](releases/02-lipless/45mm/) · [Orca project](releases/02-lipless/45mm/donut_45mm_r02_vyper.3mf) · [Sliced project](releases/02-lipless/45mm/print-jobs/donut_r02_sliced.3mf)

![Manual pushers](releases/02-lipless/45mm/sections.png)

Plate 1 contains the filled pusher and handle. Plate 2 contains the ring pusher and handle. Plate 3 is the original cutter, verified byte-identical. Centre each 16 mm handle foot on its pusher's flat back and glue it in place. Allow the bond to cure per the adhesive instructions. Both handles are interchangeable.

The flange is removed. Press manually. At the nominal 7 mm cookie height the 3 mm backing ends 5 mm below the cutter rim. The ring boss still projects 2.5 mm. Both forming faces retain V01 geometry. The 44.1 mm head leaves 0.45 mm clearance per side. The nominal 4.5 mm floor now depends on pressing depth.

STEP and mesh checks passed for all five parts. Blender reported zero self-intersections. The assembled tools cleared the cutter in 116 section positions and five CAD positions including 3 mm past nominal. All three Orca plates passed sequential path and two-layer raft checks. The Vyper ABS+ settings below carry over, with solid pushers and process infill for handles. Orca produces 43 layers (6.45 mm) on each 6.55 mm head, truncating the tapered edge by 0.10 mm. Physical fit, bonding, food-contact suitability and dough performance remain untested.

To rebuild R02 use the environment below. Keep R01 available as source. Run build_donut_r02.py and donut_r02_views.py under cookie-tooling, then run donut_r02_orca.py. Use the R02 folder for the Blender check and Orca output. Slice all plates with --slice 0 and pass the resulting donut_r02_sliced.3mf to donut_r02_orca.py for verification.

## V01 archive
[Original release](releases/01-original/45mm/) · [Orca project](releases/01-original/45mm/donut_45mm_r01_vyper.3mf) · [Sliced project](releases/01-original/45mm/print-jobs/donut_r01_sliced.3mf) · [Original brief](donut_v01_codex_handoff/donut_v01_handoff/donut_design_spec.md)

![Nominal cookies](releases/01-original/45mm/cookie-preview.png)
![Axial sections](releases/01-original/45mm/sections.png)

## 01 · Original · 2026-12-12

Print one shared cutter and either or both pushers. STL files are bed oriented with the rim or palm flange down. STEP parts use the board as Z zero. The two seated STEP assemblies show alternative combinations. The toolset STEP places all three side by side.

Cut a disk and keep the cutter seated on the board. Try 6.33 mm dough for filled or 6.15 mm for ring. Press slowly to the flange stop without forcing, lift the pusher, then release the cutter. Inspect for flash, sticking, incomplete shoulders and trapped air. Measure after baking. Physical fit, food-contact suitability, release and baking remain untested.

The 45 mm constant bore has a 1.2 mm wall tapering externally over 3 mm to 0.6 mm. Both 44.1 mm guides have 0.45 mm radial play. The 53.4 mm flange stops at 15 mm. Insertion from lip entry is 11.55 mm. The flat face is 8 mm below the stop and the ring boss reaches 10.5 mm below it, leaving 4.5 mm of dough. The 45 degree shoulder ends at 3.45 mm on the tool. The ideal 3 mm sidewall depends on dough flow across the clearance.

## Digital checks

Exact section coordinates and cubic controls agree with the handoff to within 0.00001 mm. Both guides stay within the bore throughout coaxial travel and flanges stay at or above the stop. Checked 101 section positions and five CAD positions per variant. Individual STEP solids reopened successfully. All three STL files passed volume, winding, closure and connectivity checks. Blender found zero nonadjacent triangle intersections. See validation.json, intersections.json and slice.json in the release. Six Gingerbread regression tests passed.

OrcaSlicer 2.5.3, Anycubic Vyper ABS+, 0.4 mm nozzle, 240/105 C, 0.15 mm layers for this project, Arachne, three walls, two raft layers, no brim or regular supports. By object on one plate. Cutter uses process infill and both pushers use 100%. Actual paths show 100 cutter layers and 96 layers per pusher with no sparse pusher fill. The sharp outer lip loses one 0.15 mm layer in slicing, giving 14.40 mm printed path height versus 14.55 mm CAD. Check lip definition on the first print. Estimated 4 h 35 min and 44.58 g. Check machine and clearance before printing.

## Rebuild from the 3D Printables root

Use the workshop Python 3.13 environment with build123d 0.13.0, trimesh 5.2.0, numpy 2.5.4, shapely 2.2.0 and matplotlib 3.11.2. Keep the Snowman helper scripts and Gingerbread R02 and R05 project templates. The reusable profiles function derives geometry from the supplied JSON. The release checks pin the V01 dimensions and SVG. For another size update the reference and release targets together.

~~~powershell
$py = '.\parametric-cad\.venv\Scripts\python.exe'
$d = 'donut/releases/01-original/45mm'
& $py -B cookie-tooling/build_donut.py
& $py -B cookie-tooling/donut_views.py
& $py -B cookie-tooling/test_build.py
& 'F:/Program Files/SteamLibrary/steamapps/common/Blender/blender.exe' -b -P cookie-tooling/blender_intersections.py -- $d "$d/intersections.json"
& $py -B cookie-tooling/donut_orca.py
& 'C:/Program Files/OrcaSlicer/orca-slicer.exe' --slice 1 --outputdir "$d/print-jobs" --export-3mf donut_r01_sliced.3mf "$d/donut_45mm_r01_vyper.3mf"
& $py -B cookie-tooling/donut_orca.py "$d/print-jobs/donut_r01_sliced.3mf"
~~~

