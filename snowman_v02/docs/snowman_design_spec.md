# Snowman — Traditional Christmas V02

## Status and intent
Supersedes V01 edge-to-edge assembly. Use the approved borderless snowman aesthetic and preserve the V01 vector artwork. One continuous vanilla base under the entire silhouette, including the hat and scarf footprints. Cocoa hat and red scarf are separate surface overlays, not inlays. No compound bridges, no recessed pockets, no visible perimeter outline, no extra coloured buttons, eyes, nose or hat band. Three dough pieces, six individual tools. This is a digitally validated prototype, not a physically qualified product.

## Geometry and construction
- Vanilla base: 27.5234 × 45.0000 mm; 5 mm dough. Face and two buttons impressed. Hat and scarf areas unmarked; continuous supporting dough underneath.
- Cocoa hat: 20.2295 × 16.0663 mm; 1.5 mm dough; two band/brim crease lines.
- Red scarf: 22.5591 × 17.5318 mm; 1.5 mm dough; one continuous neck wrap and tail, stamped ribbing, folds and fringe.
- Overall raw thickness 5 mm, 6.5 mm in overlay regions before stamping/compression. Preserve equal XY edges at exposed hat and scarf perimeter; no deliberate visible vanilla border in top view. Vanilla will remain visible from the side. Registration error, dough expansion and compression may expose a rim; test before changing the shapes.
- Preserve V01 proportions; do not stretch to a square. Union of previous four regions forms the base. Sub-micron seam closure was applied to the serialized source geometry.
- All artwork is supplied in contact-face view, mirrored from the finished-cookie view. Local coordinates across all groups share the same assembly origin; remove layout translations for registration, and apply the same handedness convention to cutters and embossers. No scale changes.

## Manufacturing SVG contract
One combined SVG: `snowman_v02_combined.svg`, mm units, 1:1; six top-level tool groups arranged horizontally, at least 5 mm between tool boundaries. No visible labels, frames, backgrounds or embedded raster art. Cutters are closed black filled annular wall paths (not strokes). Each colour has its own backing and relief groups. The SVG is authoritative for XY geometry and exact Z metadata; use vector solid construction, not bitmap displacement.

| Tool group | Function |
|---|---|
| vanilla_cutter | full continuous silhouette |
| vanilla_embosser | face and buttons |
| cocoa_cutter | hat overlay |
| cocoa_embosser | hat details |
| red_cutter | scarf overlay |
| red_embosser | scarf details |

All embossers: 4 mm backing, 1 mm positive detail projection, no inlay bosses. Maintain 0–6.5 mm reference scale: backing #9D9D9D (Z=4), detail #C4C4C4 (Z=5); exact group data-z-start-mm and data-z-end-mm override grayscale quantization. Zero height outside tool geometry (transparent SVG). All cutters #000000. Black cutter geometry is not a height map.

## CAD defaults
| Parameter | Vanilla | Cocoa / red |
|---|---:|---:|
| Cutter height | 15 mm | 10 mm |
| Structural wall | 1.2 mm | 1.2 mm |
| Cutting edge | 0.6 mm | 0.6 mm |
| External taper height | 3 mm | 2 mm |
| Grip rim thickness | 3 mm | 3 mm |
| Outward grip extension (starting point) | 3 mm | 2–3 mm |
| Backing thickness | 4 mm | 4 mm |
| Positive relief projection | 1 mm | 1 mm |
| XY nominal clearance per side | 0.45 mm | 0.45 mm |
| Dough thickness | 5 mm | 1.5 mm |
| Target impression depth | 0.7 mm | 0.4 mm |
| Backing face gap above nominal dough | 0.3 mm | 0.6 mm |
| Stop underside to backing dough-facing plane | 9.7 mm | 7.9 mm |

Retain the external-only taper to preserve opening dimensions. Plunger flange stops against the cutter top. Stop shoulder distances are cutter height minus (dough thickness + backing face gap). The shallower overlay impression is a new prototype proposal; it leaves 1.1 mm nominal dough beneath the impressions, compared with 4.3 mm for the base. Use the exact relief heights in SVG and adjust travel rather than arbitrarily rescaling Z. All parameters configurable. Ensure grip/stop surfaces and guide bodies support the embossers without interfering with cutter walls, and avoid unnecessary deep inaccessible crevices. Validate full 3D interference, print orientation and mesh quality. No physical bridges required; each tool is a single connected component.

## Production sequence
1. Roll vanilla dough to 5 mm; cut and emboss inside the corresponding cutter with calibrated depth.
2. Roll cocoa and red dough separately to 1.5 mm; cut and emboss each with its matching tool before assembly. Release carefully (thin overlay may stick or stretch).
3. Place hat and scarf on top of base using matching outer boundaries; apply gentle, even contact to promote adhesion without flattening relief. Assemble raw, then bake as one cookie. Establish any moisture/adhesion adjustment through testing, not assumption.
4. Check seam adhesion, differential spread, shape and detail retention, finished thickness, handling and packaging. No final pressing with the full base embosser after the overlays are installed.

## Validation and Codex handoff
See `validation.json` for measured dimensions, clearances and containment from serialized SVG geometry. All three openings and backing regions are single connected valid shapes; both overlay contours are contained in the base, no mutual overlap. All reliefs contained within respective backings. Hat and scarf have some fine detail close to the backing edge (approximately 0.35 and 0.20 mm minimum respectively); verify slicer and release before accepting for production. No guaranteed adhesion or print fit. Food-contact material/process and cleaning require qualification.

Generate six independent STL and STEP parts, optional 3MF, preview, and CAD validation report using the cookie-tooling generator. Handle flange, depth stop and slicer/toolpath tests are pending. Do not add duplicate embossers or additional cutter profiles. The supplied preview images are for review only, not manufacturing.
