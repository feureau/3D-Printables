# Doughnut cookie tooling V01 — filled and blind-ring variants

**Status:** CAD-ready design brief and checked 2D profiles. No 3D solid or physical validation yet. All dimensions are millimetres and refer to unbaked dough or nominal tool geometry. Revision V01 applies to both variants.

## 1. Design intent and references
Use the included `filled_donut_vs_ring_donut_cookie_designs.png` and `ring_donut_cookie_tooling_guide.png` as visual references only. The cookie is the upper-half style of a round doughnut with a flat underside, not a semicircle in plan. Both variants have the same circular footprint and a straight sloping outer shoulder, wider at the bottom than the top. No full-depth centre hole: the ring version has a blind depression formed by a positive boss on the pusher. The filled version has no boss. The two tools used per cookie are a hollow circular cutter and a dough pusher/forming mould. Both pushers share the same cutter. The generated illustrations are not CAD geometry and do not establish exact dimensions or material.

## 2. Nominal raw cookie geometry
| Parameter | Filled | Ring |
|---|---:|---:|
| Outside diameter | 45 | 45 |
| Maximum thickness | 7 | 7 |
| Vertical lower sidewall height | 3 | 3 |
| Straight chamfer rise / radial run | 4 / 4 | 4 / 4 |
| Chamfer angle to horizontal | 45° | 45° |
| Top diameter before centre depression | 37 | 37 |
| Depression opening diameter | — | 14 |
| Flat depression floor diameter | — | 10 |
| Depression depth from top | — | 2.5 |
| Dough thickness below depression | — | 4.5 |
| Nominal ideal volume (cm³) | 10.069 | 9.785 |
| Equivalent uniform starting disk thickness | 6.331 | 6.152 |

Retain a short 3 mm vertical lower side as depicted in the accepted concept. The chamfer slopes outward toward the base and meets this side at z=3. If a bevel extending to the actual bottom plane is wanted, sidewall height is a configurable alternative, not the V01 default; re-evaluate edge strength and volume. No rounding of the outer shoulder in the baseline. Do not confuse food shaping chamfer with the cutter's external cutting-edge taper. The prior discussion included an inconsistent 3.5 mm floor; the exact value is 7−2.5=4.5 mm. A 3.5 mm floor would require 3.5 mm depression depth instead.

## 3. Geometry and coordinate convention
Use axial solid CAD revolution (CadQuery or equivalent), not grayscale displacement or flat XY extrusion. The authoritative inputs are `donut_v01_parameters.json` and `donut_v01_revolve_profiles.svg`. Each closed filled half-section represents one physical tool and is revolved 360° about its local r=0 axis. Coordinates (r,z) are radius and height above the flat board with pusher fully seated. SVG local x=r and local y=18−z; remove each layout translation first. SVG has mm dimensions, no visible text, borders or background; all sections black. The cutter section is intentionally away from the axis and yields an open ring on revolution. Do not treat this SVG as the plan-view format of the Christmas-cookie generator. Exact parameters and curve definitions supersede artwork pixels. For a new size regenerate profiles from parameters rather than scale the entire tool and its tolerances.

Ideal filled cookie surface h(r) is 7 for 0≤r≤18.5 and 7−(r−18.5) for 18.5≤r≤22.5. For the ring version replace the centre with a 4.5 mm flat floor from r=0 to 5, then h=4.5+2.5(3t²−2t³) for 5≤r≤7, where t=(r−5)/2; outside r=7 retain filled profile. The transition is a cubic Bézier with controls (5+2/3,4.5) and (5+4/3,7); horizontal tangents at floor and top. No undercuts. The mould face is the *negative* of this cookie surface: raised outer forming annulus and, on ring variant only, a downward central boss. No centre blade.

## 4. Three physical tools
### 01 — Universal circular cutter
- 45.0 bore diameter, constant vertical inside wall, 15 overall height.
- Structural radial wall 1.2 (outer body diameter 47.4). External-only cutting taper over bottom 3 mm to 0.6 edge thickness; bottom outside diameter 46.2.
- Grip rim top 3 mm thick, extends 3 mm beyond structural wall, total diameter 53.4. Keep top stop surface flat and perpendicular to axis.
- Open through both ends. No central hole-cutting member. Cutter inner radius stays 22.5 through its entire height.

### 02 — Filled doughnut pusher
- Guide outer diameter 44.1; radial clearance 0.45 to cutter. Single continuous solid body and flange.
- Contact face flat across central radius 18.5, then straight 45° forming chamfer to guide radius 22.05. At stop, central mould face z=7, outermost contact edge z=3.45.
- Flange diameter 53.4, thickness 3. Underside stops on cutter top at z=15; upper face z=18. Flange acts as palm grip, not a separate handle. Overall part height 14.55.
- Distance from flange underside to flat forming surface is 8; to outer contact edge is 11.55. No centre boss.

### 03 — Ring doughnut pusher
- Same guide, flange, chamfer and outer face as filled pusher.
- Central boss lower face z=4.5, radius 5; smoothly blends into annular top contact face z=7 at radius 7, using the cubic profile above. Boss projection 2.5 below the flat annular face.
- Stop underside to lowest point of centre boss 10.5; underside to outer edge 11.55. It cannot touch the board at the fully seated nominal stop. Floor is continuous, not perforated.
- Both pushers have maximum outer diameter 53.4 and nominal total height 14.55. The outer chamfer lip sits closer to the board than the central boss.

## 5. Fit, depth and displacement
At the mechanical stop, cutter lower edge rests on board z=0 and flange underside seats on cutter upper rim z=15. No pressure-dependent depth judgement is required in ideal rigid geometry. Both pushers translate axially without interference apart from intended stop contact. The guide-to-bore diametral clearance is 0.90. The 0.45 mm gap at the outer edge is not covered by the mould. Ideal cookie shape extrapolates the chamfer from the last contact point (r=22.05,z=3.45) to (r=22.5,z=3). Real dough may extrude into the annular clearance and form flash, or fail to fill the nominal lower sidewall. Inspect first trial and tune clearance, venting, dough mass and release rather than silently claiming exact final form. Keep any vents or ejection mechanism outside the food face unless physically required and approved. Do not introduce a central cutting edge.

Ideal volume V=2π∫r h(r)dr from r=0 to 22.5. Divide volume by πR² to estimate initial uniform sheet thickness. Start near 6.3 mm (filled) or 6.15 mm (ring), assuming negligible compression, no flash and complete filling; the 7 mm maximum is reached through redistribution. Alternatively portion mass using measured raw dough density × target volume; no density assumed. Underfill, air trapping and overfill may prevent the predicted shape or stop seating. Calibrate each variant independently.

## 6. Prototype workflow
1. Roll low-spread dough to initial trial thickness or weigh a calibrated portion. Cut the round disk on a flat suitable work surface; remove surrounding scrap and leave cutter seated.
2. Insert desired pusher coaxially; press slowly until the flange reaches the rim without forcing an overfilled cavity. Withdraw gently and release the cutter. Inspect for sticking, lifted dough, flashing and incomplete chamfer formation.
3. Bake the solid formed cookie and measure diameter, height, depression depth, residual floor and surface definition after cooling. Adjust for actual dough compression and baked spread. Check breakage and stacking. Test release strategy before mass production.

## 7. CAD and printing requirements
Use the existing Scratch `cookie-tooling` project; add an axisymmetric revolve generator path without breaking existing extruded SVG fixtures. Treat V01 parameters as editable; calculate dependent dimensions and profiles. Preserve the supplied profile geometry; optional fillets or ergonomics changes must be separately documented, with no change to food shape or clearances without justification. Build each tool as one valid solid. For STL placement translate each part to z=0 in its print orientation. Cutter grip rim against build plate, cutting edge upward; pushers upper flange face against build plate, forming face upward. No supports preferred; confirm actual overhang and toolpath behavior. Initial FDM assumptions: 0.4 nozzle, 0.12–0.16 layer, calibrated 3-perimeter 1.2 wall if slicer permits, 0.6 edge, solid top/bottom shells and adequate infill. Verify food-contact suitability of full print process and cleanability; material name alone does not certify it. Use printed tools only with a suitably assessed food-contact process.

## 8. Required Codex outputs and acceptance
- Individual `01_shared_cutter.stl`, `02_filled_pusher.stl`, `03_ring_pusher.stl`; STEP solids/assembly; optional combined 3MF print layout. Save editable source and parameters.
- Render separated and fully seated assemblies with axial sections and dimensional labels; report exact geometry, stroke, tolerances and print orientation.
- Validate each BREP solid, mesh watertightness, connectedness, volume and dimensions. Verify bore remains 45 mm, guide is 44.1, flange stops at 15, external taper and grip do not interfere. Check swept interference over full axial insertion, excluding intentional flange contact at full stop. Verify ring boss at z=4.5, continuous floor, no central cutter; outer forming chamfer must have correct slope direction. Compare section against SVG/JSON at tolerance ≤0.02 mm (except deliberate, documented changes).
- Reject invalid parameter sets (nonpositive diameters, negative clearance, centre radius encroaching into shoulder, floor≤0, wall/edge nonpositive, edge thicker than body, stop lower than food face). Verify that changed dough height recalculates stop geometry and initial volume. Run regression checks for existing tooling types.
- Inspect actual slicer toolpaths, edge taper, flange adhesion, fine layers and overhangs; document settings. Physical trials are separate and required to validate fit, forming, release, retained shape, shipping strength and food-contact process.

## 9. Current validation status
The supplied 2D radial regions are valid closed regions, with no area interference in sampled axial positions (101 per variant, from stop to 20 mm lifted). Analytical bore/guide fit, depth and volume are calculated. See `validation.json`. No actual CAD solids, STL, printer or dough tests are included. Source images are conceptual, not a guarantee of baked appearance.
