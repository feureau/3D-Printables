# Reindeer V01 — Seated Rudolph

## Approved direction
Use the middle seated, front-facing baby reindeer from the selected three-cookie concept image (cropped reference included). The artwork has been manually reconstructed and symmetrized, rather than automatically tracing a rendered photograph. Keep the broad seated base, four supported hooves, rounded ears, shallow top notch and antlers represented by impressions within broad continuous lobes. No unsupported antler branches, thin legs, external toe divisions, separate muzzle colour, accessories, icing, or decorative perimeter line. Exactly two dough colours: caramel and red. Red oval nose is mandatory. All remaining details are mould impressions in the caramel base. This is a digital prototype, not a physically validated toolset.

## Dough construction
- One full caramel base, nominal raw cutting size 33.384089 × 45.000000 mm, 5 mm thick.
- One plain red oval nose overlay, 7.300714 × 4.900479 mm, 1.5 mm thick, no decorative stamp. Fully supported on the base. No receiving recess; no third colour.
- Final nominal raw maximum thickness 6.5 mm before compression or baking. Preserve the approved proportions rather than forcing a square. Antlers, ears and feet are structurally joined to the same base.
- Base detail features: two antler outlines, two inner ears and folds, two eye impressions, open muzzle outline, smile, shoulders, front legs, front hooves, and seated hind feet with hoof divisions. Minor artwork adjustments for small-scale manufacturability include symmetrization, simpler grooves, compact hoof impressions, and no nose placement outline. Tiny enclosed slivers at intentional detail junctions removed. Fine detail ridge widths nominally 0.78–0.96 mm before unions; some details are closer than the general 1.2 mm spacing and 2 mm cookie-edge targets. Inspect slicer and dough release. Minimum relief setback from backing edge is approximately 0.737 mm (about 1.19 mm from cutting edge). Do not treat geometric fit as a guarantee of structural strength or printing success.

## Manufacturing SVG contract
Primary input: `reindeer_v01_combined.svg`. One transparent, editable vector SVG, 1:1 millimetres, containing exactly three top-level groups arranged horizontally. No visible labels, borders, images, frames or shadows. Local coordinates share one assembly origin; remove layout translations for registration. Contact-face view is mirrored relative to finished-cookie view (artwork is symmetric). All walls and reliefs are closed filled path regions using evenodd fill. Curves are finely sampled polylines; do not fit new curves without a dimensional tolerance check.

| Group | Physical tool | Dough |
|---|---|---|
| caramel_cutter | hollow full silhouette cutter | 5 mm caramel |
| caramel_embosser | one solid backing with all facial and body relief | 5 mm caramel |
| red_cutter | hollow oval nose cutter | 1.5 mm red |

All cutters black #000000; their inner contours are the exact dough profiles. Structural wall offset outward by 1.2 mm. Embosser backing inset 0.45 mm from main opening. No nose embosser, solid pocket boss or extra physical tool. Exact Z metadata on embosser subgroups supersedes grayscale quantization: backing 0–4 mm (#9D9D9D), details 4–5 mm (#C4C4C4). Common reference scale 0–6.5 mm; max used relief Z 5 mm. Transparent outside SVG geometry means zero height for embosser map; black cutters are not displacement maps. Optional 16-bit PNG heightmap: 2048 square, 50 × 50 mm, viewBox -25 -2.5 50 50, linear mapping Z = sample / 65535 × 6.5 mm; antialiased boundary pixels only. Use vector CAD as authoritative, not PNG displacement.

## CAD defaults (configurable)
| Parameter | Main cutter / embosser | Nose cutter |
|---|---:|---:|
| Cutter height | 15 mm | 10 mm |
| Structural wall thickness | 1.2 mm | 1.2 mm |
| Cutting edge thickness | 0.6 mm | 0.6 mm |
| External taper height | 3 mm | 2 mm |
| Grip rim thickness | 3 mm | 3 mm |
| Proposed outward grip extension | 3 mm | 2 mm |
| Embosser backing thickness | 4 mm | N/A |
| Relief projection | 1 mm | N/A |
| Nominal XY clearance per side | 0.45 mm | N/A |
| Dough thickness | 5 mm | 1.5 mm |
| Target impression depth | 0.7 mm | N/A |
| Backing face gap above dough | 0.3 mm | N/A |
| Stop shoulder underside to backing face | 9.7 mm | N/A |

Use external-only taper so inner cutting contours stay unchanged. Embosser flange stops at the main cutter top, retaining 15 − (5 + 0.3) = 9.7 mm distance to backing contact plane. Join the backing, ridges, guide body and flange into a single solid. Keep nose cutter open backed for release; small nose opening may require careful dough handling. Validate CAD fit, wall taper, depth stop, print orientation, mesh watertightness and toolpaths. No additional embosser needed for plain nose.

## Production sequence
1. Roll caramel dough to 5 mm. Cut and emboss the continuous base with the calibrated main tool pair.
2. Roll red dough to 1.5 mm; cut the oval nose with the dedicated small cutter. Release without stretching.
3. Place the nose between the muzzle groove ends, gently adhere without flattening details, bake assembled. No additional press after overlay installation.
4. Test overlay adhesion, differential spread, nose release, retained detail, breakage, final tin fit, packing and shipping durability. Calibrate raw dimensions for actual baked spread; these nominal dimensions are not baked-size guarantees. Food-contact suitability and cleaning must be evaluated for actual manufacturing process.

## Codex handoff and acceptance
Use the existing Scratch cookie-tooling generator; this is a two-colour overlay fixture with one undecorated overlay, so a cutter-only colour group is valid. Produce three individual solid models and STL files, STEP and optionally arranged 3MF; add 3D preview and CAD validation report. Do not assume that each colour always requires an embosser. Read `validation.json` for measured SVG geometry. Preserve all dimensions, common origin and height metadata. The supplied SVG has passed digital 2D containment and validity checks; 3D models, slicer tests and physical qualification are not included in this package.
