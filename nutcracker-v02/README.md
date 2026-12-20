# Royal Hussar V02 · 45 mm

## 02 · Separate red stamps · Current release

[Open the complete Orca project](releases/02-split-stamps/45mm/nutcracker_r02_vyper.3mf) · [Parts](releases/02-split-stamps/45mm/) · [Tool view](releases/02-split-stamps/45mm/tools.png)

One project contains three plates. Each plate has a cutter, its own lipless embosser and a glue-on handle. Plate 1 is the body, plate 2 the hat and plate 3 the jacket. If you already printed R01, keep the body set and both red cutters. Print only 05, 06, 08 and 09. Retire the shared finishing stamp.

1. Press the base as in R01. Cut the two 1.5 mm red pieces separately. Keep each on a flat surface inside its own 10 mm cutter.
2. Stamp each red piece **before seating it**. Target a 0.4 mm impression. The backing face should be 2.1 mm above the board, with the flat back at 5.1 mm. A mark 4.9 mm up the handle from the glue plane should line up with the cutter rim. These are manual guides. Avoid pressing the entire backing into the dough.
3. Withdraw vertically, release and seat the two decorated inserts in their matching pockets. Keep the stamped sides up. The R01 second-press section and handle marks for the full-size finishing stamp no longer apply.

Centre the large foot on the body. The two smaller handles are identical, 35 mm tall with 8 mm feet. Centre the hat foot on the back. On the jacket back, locate the foot centre on the vertical centreline **4.30 mm up from the straight bottom hem**, towards the shoulders. Dry-fit before gluing. Keep glue within the footprint. The jacket foot has only 0.30 mm margin to the backing edge. Both stamps use a nominal 0.45 mm side clearance and 3 mm backing. Artwork and working heights are unchanged. Root bevels taper locally near edges.

For rebuilds run build_r02.py using the same CAD environment as R01. Slice all plates into print-jobs/r02.gcode.3mf using Orca CLI and run audit_r02.py. See validation.json and slice.json in the release. Physical fit, print quality, dough release and food-contact suitability remain unverified.

## 01 · Lipless prototype (archived)

[Release folder](releases/01-lipless/45mm/) · [Transfer](releases/01-lipless/45mm/preview.png) · [Section](releases/01-lipless/45mm/section.png) · [Tools](releases/01-lipless/45mm/tools.png)

Open nutcracker_r01_tools.3mf for the three tool plates, and nutcracker_r01_handles.3mf for the pair of identical handles. Each part has a STEP and bed-oriented STL. toolset.step shows all seven parts separated. Source art and original engineering handoff remain in royal_hussar_v02. V01 remains separate.

### Print and use

- Vyper ABS+ project inherited from the recent Donut build. 0.4 mm nozzle, 0.15 mm nominal layers, two raft layers, no brim, by object. Check active hardware, material, raft separation, temperatures and head clearance before printing. Print-jobs contains local CLI slices for inspection. Reslice after any changes.
- Glue one 16 mm flared foot centred on the flat back of each stamp (SVG centre 16, 22.5 mm). Keep adhesive clear of food surfaces. Mark the hat direction on each handle and cutter grip. The hat end is narrower than the jacket. Both stamps slide inside the body cutter. Use the cutting edge down and keep the cutter seated, upright and stationary through both presses.
- Target a 5 mm natural surface. Press 02 into the backing to form the face and boots 0.7 mm deep plus two 1.5 mm pockets. Cut 1.5 mm red dough with 04 and 05, seat both pieces flush and press 03 for 0.4 mm impressions. Remove vertically. The miniature nose is a stroke as drawn in the manufacturing SVG.
- These lipless stamps have no mechanical stops. With the cutting edge on the board, the 15 mm rim should line up with a mark 6.7 mm above the flat back of 02 and 6.4 mm above the back of 03, measured along the handle from the glue plane. These are visual references only. Adjust to actual measured print and dough heights. The finishing plate clears a nominal 5 mm face by 0.6 mm.
- Pockets displace about 724 cubic mm or 12.8% of the nominal slab. Trial portions equivalent to 4.36–5 mm, checking for bulging, underfill, sticking and remaining floor. Avoid forcing a press. Confirm release, bake spread and surface detail on test pieces. Check material, adhesive and process suitability for food contact independently. Clean and dry grooves thoroughly and inspect for trapped residue and damaged surfaces.

### Geometry and verification

Retained supplied mirrored manufacturing contours, simplified below 0.005 mm boundary deviation. Main cutter 15 mm, small cutters 10 mm, vertical openings, nominal 1.2 mm walls tapering externally to 0.6 mm. Flat backs 3 mm replace the proposed flanged plungers. Projection 1 mm on details and 1.8 mm on solid pockets. Root bevels run 0.35 mm and rise 0.26 mm on the first stamp and 0.55 mm on the finishing stamp to keep the bevel above the intended dough surface. Some roots are only 0.19 mm apart. Inspect cleaning access.

The eyes are 1.6 mm. The original finer strokes were retained because a blanket increase to 1.6 mm would crowd the teeth, buckle and other small details. Separate working motifs have at least 0.89 mm spacing. Guide clearance about 0.446 mm per side and pocket clearance about 0.146 mm. The vertical bore and contained root footprints allow straight travel. Check real sliding fit before attaching handles.

validation.json records STEP and STL checks and contour measurements. slice.json records layer counts, raft and sparse layers, plus estimated fractional coverage by motif at the tip layer from buffered extrusion paths. Both stamps have zero sparse layers. Lowest estimated coverage 93.3% on the fleur-de-lis. Inspect small tips and blade edges on the print. These checks do not establish actual extrusion quality, exhaustive local stroke widths, mesh self-intersection freedom or physical fit.

### Rebuild from 3D Printables in PowerShell

Run each script with parametric-cad/.venv/Scripts/python.exe in order. build_r01.py generates geometry, views_r01.py renders previews and package_r01.py generates Orca projects. From the release folder run OrcaSlicer CLI with --slice 0 --export-3mf print-jobs/nutcracker_r01_tools.gcode.3mf nutcracker_r01_tools.3mf and repeat with handles replacing tools in both names. Then run audit_r01.py. The build uses the sibling cookie-tooling and snowman_v02 libraries and existing profile templates.

