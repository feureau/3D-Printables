# Santa Head V01 — Traditional Christmas

Status: visual direction selected; engineering brief only. 2026-12-10.

![Selected Santa head](approved_reference.png)

## 1. Approved reference and design intent
Use the latest Santa head in the conversation (the revision after “The white pieces should just be the same color of the cookie backing”). This is a head-only portrait, not the earlier full-body Santa or red-backed version. Reference shows a broad rounded cap, curved brim, pom-pom on the viewer's right, two round eyes, small oval red nose, sweeping moustache, curved smile and a broad scalloped beard. A natural cookie-coloured perimeter surrounds the portrait, including the cap and pom-pom. Preserve this perimeter and cheerful expression. No third colour, white/cream pieces, icing, paint, separate golden facial components or raised decorative perimeter strip. Golden facial features are part of the continuous base and are defined by stamp relief.

## 2. Construction and colour allocation
Exactly two dough colours: natural golden butter-cookie dough and Christmas red. One continuous 5 mm golden base supports the entire silhouette, including underneath both red areas. Two red overlays, each 1.5 mm thick. Total three raw dough components; bake together as one cookie. Use the overlay method, not edge-to-edge assembly or deep inlay. Nominal maximum raw assembled thickness 6.5 mm.

| Feature | Colour | Implementation |
|---|---|---|
| Complete silhouette and visible perimeter | Natural golden | Continuous base cutter |
| Cap crown | Red | One broad overlay, curved outline |
| Cap fold | Red | One shallow curved stamp groove on cap |
| Brim and pom-pom | Natural golden | Base stamp outlines; not separate dough |
| Face, eyes and smile | Natural golden | Base stamp; two round recessed eyes, curved smile |
| Moustache and beard | Natural golden | Base stamp; soft curved moustache and scalloped beard contours |
| Nose | Red | Plain oval overlay, no separate stamp |

The cap and nose are separate regions even though they share the same colour. No red backing. Do not introduce vanilla/white beard or pom-pom. Do not recreate photographic lighting or texture as relief; only intentional contours and facial features.

## 3. Proposed artwork dimensions
Preserve reference aspect ratio; estimate from its visible silhouette. Provisional hero size 60 mm high × about 51 mm wide (raw cut); also support a 45 mm high × about 38 mm wide small variant if tin packing requires it. Do not independently stretch X/Y. The cap crown is roughly 34×15 mm and nose 7.4×6 mm at 60 mm scale; confirm by vector reconstruction. Aim for visible golden perimeter 1.5–3 mm at hero size, maintain a broad rounded connection to pom-pom, and use gentle beard scallops rather than thin spikes. Target dimensions and exact artwork tolerances are not yet measured or approved. Nose placement should be keyed to moustache ends in assembly coordinates without a visible guide mark. Simplify overly tight curves and stop base detail ridges before overlay boundaries. Keep cap and nose fully supported by golden base.

## 4. Physical tools and SVG groups
| Order / group ID | Tool | Purpose |
|---|---|---|
| 01 `base_cutter` | Hollow cutter | Full Santa head |
| 02 `base_embosser` | Solid backing with relief | Brim, pom-pom, face, moustache, beard, eyes, smile |
| 03 `red_cap_cutter` | Hollow cutter | One red cap crown |
| 04 `red_cap_embosser` | Solid backing with relief | Cap fold only |
| 05 `red_nose_cutter` | Hollow oval cutter | Plain red nose |

Five physical tools in one `santa_head_v01_combined.svg`. No nose embosser. Optional omission of cap fold and its embosser only if approved as an artwork change; do not silently remove the fold. Do not add a cutter for natural-coloured brim or beard.

## 5. Production sequence
Roll golden dough to 5 mm; cut and stamp the base. Roll red dough to 1.5 mm; cut cap and stamp shallow fold, cut oval nose without stamping. Align both overlays on base, gently adhere without erasing impressions, bake assembled. Inspect cap edges, nose adhesion, colour bleed and retention of facial details. No further pressing after assembly by default.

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
