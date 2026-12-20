# Cookie Tooling

## Gingerbread release history

| Revision | Files | Configuration |
|---|---|---|
| 01 | [Original exports](releases/01-gingerbread-v05/) | Original three-part fixed-stop design |
| 02 | [Previous Orca project](releases/02-gingerbread-v05/gingerbread_v05_v2_toolset.3mf) | Five parts with a lipless stamp, separate handle, and bow pusher |
| 03 | [Previous Orca project](releases/03-chamfered-gingerbread/gingerbread_45mm_r03_vyper.3mf) · [Replacement embosser](releases/03-chamfered-gingerbread/README.md) | Thicker chamfered relief and the saved ABS+ raft process |
| 04 | [Previous Orca project](releases/04-eye-spacing-and-wiggles/gingerbread_45mm_r04_vyper.3mf) · [Replacement embosser](releases/04-eye-spacing-and-wiggles/README.md) | Restored eye spacing and broader cuff and ankle waves |
| **05** | [Current Orca project](releases/05-larger-gap-and-waves/gingerbread_45mm_r05_vyper.3mf) · [Replacement embosser](releases/05-larger-gap-and-waves/README.md) | 1.25 mm eye-to-smile gap and deeper cuff and ankle waves |

The revision 02 folder also contains a [standalone bow pusher Orca project](releases/02-gingerbread-v05/gingerbread_ribbonpusher_v05_v2_toolset.3mf). Its newer adhesion settings are specific to the standalone project. Prior slices are in [revision 02 print jobs](releases/02-gingerbread-v05/print-jobs/).

Gingerbread Man V05 is the first build of the parametric SVG-to-CAD generator. Open `releases/01-gingerbread-v05/complete_toolset.3mf` in a slicer for the three separate, bed-oriented objects. The same folder contains individual STL and STEP files, a combined STEP assembly in plate layout, three rendered views, `validation.json` and the independent `export-audit.json`.

## Rebuild

Run the following from the cookie-tooling directory in PowerShell. The original build used 64-bit CPython 3.13.13 and the existing sibling parametric-cad environment. For a separate installation use a project-local environment.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B build.py
.\.venv\Scripts\python.exe -B test_build.py
```

The offline export audit uses Blender 5.3.0 and CuraEngine from UltiMaker Cura 5.12.0. Substitute their installed paths if necessary. G-code is generated in a temporary directory and discarded.

```powershell
.\.venv\Scripts\python.exe -B audit.py --cura "C:/Program Files/UltiMaker Cura 5.12.0" --blender "F:/Program Files/SteamLibrary/steamapps/common/Blender/blender.exe"
```

For the existing shared environment, substitute `..\parametric-cad\.venv\Scripts\python.exe` for the project-local executable. Repeat the export audit after each rebuild to refresh the slicer and collision results.

## Rebuild revision 03

From the 3D Printables root, run the CAD builder and then the Orca project builder. Slice both plates in Orca and pass the saved sliced 3MF path to the Orca builder to run the audit.

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B cookie-tooling/build_gingerbread_r03.py
& '.\parametric-cad\.venv\Scripts\python.exe' -B cookie-tooling/build_gingerbread_r03_orca.py
```

## Design contract

The CLI accepts a design JSON. Use a separate output directory for each design.

```powershell
.\.venv\Scripts\python.exe build.py config/gingerbread-v05.json --root . --out releases/01-gingerbread-v05
```

The SVG uses a 1:1 mm viewBox, unique top-level tool groups, explicit uppercase M/L/Z polygon paths, even-odd fill, and group-level layout translations. Give each cutter one compound path with an outer loop and one opening. Configure one main cutter, one embosser and zero or more inlay cutters by group ID. Embosser layers must form a nested, supported stack. Every inlay references its boss layer. Curves, path-local transforms, CSS-dependent geometry, clipping and arbitrary SVG drawing formats are outside this input contract.

The cutter opening, drawn outer wall, backing and relief footprints come directly from the SVG. The generator removes the layout offsets and maps SVG Y-down to CAD Y-up so the face-up print matches the contact-face artwork. Turn the tools over together to use them. An asymmetric cookie impression is mirrored relative to its tool face. Verify lettering orientation in the master artwork.

Wall, blade, taper, rim and flange parameters are in millimetres. The native outer wall is used at its design thickness (`source_wall`, default 1.2 mm). Changing `wall` offsets that outer contour. The bevel uses a constrained triangulation between the shoulder and edge outlines. The fixed inner contour remains vertical. Horizontal surfaces and prismatic sides are direct OpenCascade B-rep faces. This preserves the master’s polygonal character in STEP. The rim and flange use the proposed offsets in the handoff. The rear flange serves as the grip.

Exact SVG Z metadata defines the baseline relief stack. Change the mapped relief endpoints in the config to move their shared boundaries across adjoining layers. The backing thickness also remaps the start of the body relief. Each clearance has a source nominal value and a target. Changing the target offsets the derived backing or bow cutter contours by the difference. The default settings preserve the original vertices. The generator rejects collapsed outlines and unsupported relief. XY printer compensation is a signed radial offset applied to cutter profiles. It defaults to zero. The backing and boss retain the artwork dimensions. Keep guide length plus backing thickness equal to the backing-face-to-stop distance.

## Validation and use

The build checks source containment, absolute relief intervals, CAD validity, individual STEP re-import, STL connectivity, edge incidence, winding, positive volume and cross-sections. The V05 regression tests compare measurements against the archived source targets. The assembly check samples all axial intervals at four positions along the stroke. Between sampled positions the fixed vertical cutter opening encloses the guide and relief. The flange contacts the rim at full travel. These checks assume axial motion and a cutter seated flat.

The export audit reopens the combined STEP and 3MF, checks bed placement and separation, checks nonadjacent STL triangle pairs with Blender’s BVH, and examines actual extrusion paths from a generic CuraEngine slice. The top-layer coverage estimate sweeps a 0.44 mm diameter along the extruding moves. Actual deposited width depends on the printer profile and material.

Use the main cutter and the depth-controlled embosser with 5 mm base dough. The 1.5 mm contrasting bow is cut separately, removed from its cutter and pre-stamped before insertion. The nominal seated depths are 0.7 mm for body markings, 1.5 mm for the bow pocket and 2.2 mm for its deepest details. The toolset has undergone digital checks. Dough adhesion and release, usable clearance after printing, physical stop repeatability, bake fit and food-contact suitability still require evaluation.

## Source and project records

- `inputs/gingerbread-v05/` contains the original SVG and reference images.
- `docs/engineering-spec.md` defines the design and `docs/source-validation.json` holds the original planar regression targets.
- `docs/handoff-review.md` records the pre-implementation review.
- `handoff/` contains the original ZIP and project brief.

