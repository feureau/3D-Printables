# Nutcracker Full V01 — Fleur-de-lis Soldier

Status: visual direction selected; engineering brief only. 2026-12-10.

![Selected full-body Nutcracker](approved_reference.png)

## 1. Approved reference and design intent
Use the last full-body Nutcracker (the fleur-de-lis revision), not the head-only version. Preserve upright frontal posture, broad tall rounded shako, prominent classical fleur-de-lis, round eyes, curled moustache, four rectangular teeth, three-lobed short beard, side hair, epaulettes, crossed uniform straps, belt with square buckle, straight trousers and broad joined boots. The image uses only golden cookie dough and red, with red hat and jacket and golden trim/emblem. Keep a continuous golden cookie backing underneath the whole figure, even where red extends to the perimeter in the reference. Do not add any third colour, black boots, separate face colour, icing, paint or separate golden detail pieces. Keep arms close and boots attached, not separated by deep gaps.

## 2. Colour and assembly plan (reference-faithful)
One uninterrupted golden base sheet, 5 mm thick, supporting the entire silhouette. Red dough overlays 1.5 mm thick. Nominal maximum raw assembled thickness 6.5 mm. Natural-coloured features must be exposed portions of that base, with stamp grooves defining their details. This differs from a flat two-colour assembled puzzle: no structural seams through the base.

| Feature | Reference colour | Manufacturing direction |
|---|---|---|
| Hat crown | Red | One broad overlay with internal fleur-de-lis opening |
| Fleur-de-lis | Golden | Exposed golden backing through hat opening; not a separately cut golden emblem |
| Hat band, face and side hair | Golden | Base stamp contours |
| Eyes, nose, moustache, 4 teeth, beard | Golden | Base stamp details, no individual pieces |
| Epaulettes, crossed straps, belt, buckle, cuffs and hands | Golden | Exposed golden base; stamp details where practical |
| Upper and lower jacket, sleeves | Red | Regions derived by subtracting golden trim from the jacket master area |
| Trousers and joined boots | Golden | Base stamp seams |

Important: the source depicts golden emblem and gold X/belt above or against red, but an exposed base through cutouts sits lower than the red overlay. Exact height appearance cannot be achieved by a standard flat positive overlay without additional stepped forming or extra pieces. This brief prioritises colour fidelity and a single structural backing over matching the apparent raised heights in the concept. No separately assembled golden detail pieces are permitted in the proposed default. Preserve the classical fleur-de-lis silhouette (pointed central petal, outward curling side petals, transverse collar and lower finial), rounded for dough release. Do not substitute the earlier simple three-lobed motif.

## 3. Engineering decision: reference fidelity versus production simplicity
The golden X, belt and beard split the red jacket into disconnected regions if copied literally. Exactly two colours does NOT imply two physical dough pieces or one cutter per colour. The reference-faithful solution may require multiple red jacket pieces. Start with boolean-derived positive red regions (hat with aperture; upper jacket left/right/upper/lower pockets as actually connected; lower coat; sleeves if separated by natural trim). Do not split sleeves merely because a same-colour seam is stamped. Count connected components after the vector boolean operation and report them, including small triangle regions. Simplify narrow red wedges or move strap endpoints only if approved; avoid unmanufacturable slivers. A hat aperture may require a compound cutter or an outer cutter plus a fleur-de-lis punch; preserve the aperture as a true hole. For gang cutters, separate the physical cutter walls in XY or use an elevated bridge; do not allow walls to overlap or cut into neighbouring retained dough. Validate release and transfer, not just geometric fit. A transfer sheet or registration jig may help, but is not yet specified as a required tool.

**Simpler alternative (recommended if throughput is the overriding priority; requires artwork approval):** use a continuous red hat overlay and a continuous red jacket overlay. Stamp fleur-de-lis into red hat, and X straps, belt, buckle and jacket trim into red jacket instead of contrasting them. Keep face, hair, beard, hands, legs and boots golden, and the hat/jacket artwork recognisable. This uses three dough components (base, hat, jacket) and typically six tools, with no golden emblem piece and no jacket islands. If the golden fleur-de-lis is mandatory but golden straps are not, retain the hat aperture and stamp jacket details red; that intermediate option keeps the prominent emblem natural-coloured while simplifying the jacket. Neither change is pre-approved. Present the reference-faithful and simplified finished-cookie previews side by side before committing the tooling.

## 4. Proposed artwork dimensions
Provisional hero size 85 mm high × approximately 39–40 mm wide, preserving the reference's narrow proportions (not a stretched 60×85 mm rectangle). A 60 mm height variant is possible but may make teeth/emblem openings difficult to release; do not scale tooling tolerances with artwork. At 85 mm height the cap is roughly 31×20 mm, fleur-de-lis roughly 16×16 mm, upper/lower jacket combined roughly 39×29 mm; all visual estimates subject to actual vector measurement. The reference is nearly symmetric: use a shared centreline, soften tight corners and preserve the broad connected boots. Minimum preferred structural neck/bridge 7–8 mm (prototype target). Keep a subtle natural backing border around red overlays wherever they meet the exterior, proposed 0.75–1.25 mm at hero size where visually acceptable; final value needs user approval as the reference red reaches the edge. No added decorative perimeter ridge. Inspect aperture clearances and internal waste ejection carefully. Leave the four teeth as a single outlined rectangle with three dividing grooves, not four inserts.

## 5. Physical tooling and SVG groups
Reference-faithful route: minimum two base tools and a hat cutting system, plus as many jacket cutters as necessary for the connected red regions. Define IDs as `base_cutter`, `base_embosser`, `red_hat_cutter` (and `red_fleur_punch` only if needed), `red_jacket_<region>_cutter`, and `red_<region>_embosser` only for stamped red details. Exact tool count cannot be determined until the 2D construction is resolved; do not pretend all disconnected regions form one physical cutter or one dough piece. All tools belong in one `nutcracker_full_v01_combined.svg`. The base embosser includes visible golden detail only; do not stamp covered areas unnecessarily. Red hat with punched emblem requires no additional hat stamp unless other red details are retained. Red sleeve/coat seams, if needed, use matched embossers, possibly grouped by manufacturable gang tooling.

Simplified alternative group sequence if approved: `base_cutter`, `base_embosser`, `red_hat_cutter`, `red_hat_embosser`, `red_jacket_cutter`, `red_jacket_embosser`. Each red region is broad and connected. Fleur-de-lis must be part of the red hat stamp; no separate ornament cutter. Verify the jacket is truly continuous; beard and cuffs remain outside its red region. In both routes each physical part must be printable and its matching dough component identifiable.

## 6. Production sequence
Roll golden dough to 5 mm, cut and emboss entire base. Roll red dough to 1.5 mm, cut the hat, remove any internal fleur-de-lis waste and cut jacket component(s); stamp any red details required by the selected route. Position on base with assembly registration, lightly adhere and bake together. Check that small red cutouts release, gold emblem remains readable after spread, exposed golden trim is not hidden by red creep and the tall cookie survives packing. If the reference-faithful route proves too labour-intensive, seek approval for the simplified route before changing artwork.

## Manufacturing SVG contract
Create one combined, transparent, editable SVG at 1:1 scale in millimetres. Set width/height in mm and matching viewBox; use filled closed vector paths (including actual holes), not live strokes or embedded bitmaps. Arrange all tool groups horizontally with at least 5 mm clear separation. No visible labels, borders, backgrounds or decorative elements. Use translation only for layout, and retain assembly origin and transform metadata so cookie-view geometry can be registered precisely. Record each group's role, component identifier and dough colour. Reflect asymmetric artwork exactly once for the actual stamp contact face, and verify the transferred view. The reference PNG is visual guidance, not a height map or dimensioned drawing.

- Cutter fill #000000; hollow wall generated outward by 1.2 mm from the intended dough boundary. For any internal hole, generate the wall toward the discarded hole, not into the retained dough. Validate any internal cutter support and waste ejection in CAD.
- Embosser backing = cutter opening inset by 0.45 mm per side, computed by true geometric offset. No arbitrary scaling. Positive relief creates recessed impressions. Use filled closed ridges, nominal 0.8–1.2 mm wide; target 1.2 mm spacing between independent fine features and about 2 mm setback from cookie edges when feasible. Report exceptions and narrow regions instead of forcing invalid offsets.
- Linear grayscale standard: outside 0 mm (#000000 in raster, transparent in SVG), backing Z 0–4 mm (#9D9D9D), normal relief Z 4–5 mm (#C4C4C4). Higher V05 levels 5.8 mm (#E4E4E4) and 6.5 mm (#FFFFFF) are reserved for inlay pockets/detail and not used for these overlay designs. Preserve exact numeric Z-start/end metadata. Grayscale = round(255 × Z/6.5), optional 16-bit map = round(65535 × Z/6.5); use linear/non-colour data and black outside. Black cutter geometry is not a zero-height displacement part. Derive CAD from vectors, not raster.
- One embosser per decorated dough component (or valid gang of components); plain components need no embosser. No separate detail stamps for eyes, teeth, trims, etc. No receiving recess boss for a raised overlay.

## CAD parameters (prototype defaults, configurable)
| Parameter | Base cutter / embosser | Overlay cutter / embosser |
|---|---:|---:|
| Dough thickness | 5.0 mm | 1.5 mm |
| Cutter total height | 15 mm | 10 mm |
| Wall thickness | 1.2 mm | 1.2 mm |
| Cutting edge thickness | 0.6 mm | 0.6 mm |
| External taper height | 3 mm | 2 mm |
| Grip thickness | 3 mm | 3 mm |
| Outward grip extension | 3 mm | 2 mm |
| Embosser backing | 4 mm | 4 mm |
| Relief projection | 1 mm | 1 mm |
| Nominal XY clearance per side | 0.45 mm | 0.45 mm |
| Target impression depth | 0.7 mm | 0.4 mm |
| Backing face gap above dough | 0.3 mm | 0.6 mm |
| Stop shoulder underside to backing face | 9.7 mm | 7.9 mm |

Stops calculated as cutter height − (dough thickness + backing face gap). Use external-only taper to preserve the opening, plunger flange/guide body where appropriate, and open-backed cutters for release. For punched internal holes, avoid inaccessible waste traps; use an elevated bridge or separate punch if necessary. Do not add unnecessary tools to solve purely cosmetic problems. Design for support-free FDM printing where practical; 0.4 mm nozzle is the provisional baseline, not a validated requirement. Larger stamps may require stiffness checks. Food-contact suitability, material, nozzle and cleaning must be qualified separately.

## Codex implementation and acceptance criteria
Work within Scratch/cookie-tooling. This document and its accompanying reference are the inputs; no manufacturing SVG or CAD has yet been generated for this design. First create a finished-cookie vector preview and separate dough-component preview; obtain artwork approval before committing to printable geometry if simplifications materially change the reference. Then deliver:

1. Combined manufacturing SVG, rendered tool layout preview, assembly view, component map and dimensions; optional standalone 16-bit height maps (2048×2048 or greater, state canvas size, fixed 0–6.5 mm scale).
2. Geometry validation JSON: true physical bounds, closed path validity, continuous base, overlay containment, intended/no unintended overlap, cutter/press minimum distance, relief containment, minimum widths/spacing, aperture/wall checks and tool separation. Verify mirrored contact face and assembly registration. Report measured values, not nominal assumptions.
3. Configurable CAD input, separate watertight STL and STEP solids per physical tool, optional combined 3MF, rendered 3D previews/cross-sections and validation report. Check grip/stop geometry, mating fit, accessible waste removal, no collisions and printable slicer toolpaths. Do not claim physical validation from 2D or CAD checks.
4. Prototype: test cutting and release, stamp depths, overlay adhesion, differential spread, baked detail, breakage and shipping; calibrate actual baked dimensions and tin fit. Tin nominal dimensions are 170×140×90 mm; actual internal usable dimensions, arrangement and bake spread remain unverified.
