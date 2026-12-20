# Royal Hussar — Nutcracker V02

**Design:** full-body miniature Nutcracker, embossed riding boots  
**Status:** user-selected concept; engineering vector adaptation, 2D checked; CAD and physical prototyping pending.  
**Supersedes:** previous full-body Nutcracker V01 (not Santa Head).  
**Project:** Scratch / cookie-tooling / Once Upon a Christmas.

## 1. Visual requirements

Use `approved_reference.svg` / `.png`, reconstructed from the final approved vector drawing in the conversation, as the creative reference. Use `assembled_artwork.svg` / `.png` as the dimensionally adjusted manufacturing preview. Do not use the old full-body image or introduce new colours. The darker tones in previews represent recessed stamps or seams, not additional dough colours.

- One continuous natural golden butter-dough backing, full silhouette including hat, jacket, face, hands/limbs and boots.
- Two red recessed inlays: hat and one connected ceremonial jacket region including sleeves. No coloured inserts for buttons, epaulettes, fleur-de-lis, straps or boots. No icing or paint.
- Tall shako with same-red stamped fleur-de-lis and curved hat band.
- Rounded side hair, eyes, eyebrows, nose, curled moustache, rectangular mechanical jaw with four teeth. Natural-dough recessed stamping.
- Royal Hussar jacket: two curved chest braids with terminal buttons, paired rounded epaulettes, sleeve seams, cuffs, wide belt impression and central outlined buckle. All stamped into red dough.
- Actual outward-toed riding boot silhouette; single closed natural-dough embossed boot outline, curved cuffs, defined ankles, rounded toes and flat sole. A single centre division extends above the cuff and joins the sole. Both feet remain connected. No chocolate, red or separate boot piece.
- Preserve compact proportions and joined silhouette for handling and shipping. No fragile accessories. No extra colour or unnecessary decorative pieces.

## 2. Dimensions (unbaked prototype)

| Parameter | Value |
|---|---:|
| Overall height | 45.000 mm |
| Actual silhouette width | 30.400 mm |
| Natural base sheet (nominal) | 5.0 mm |
| Red inlay sheet | 1.5 mm |
| Recess depth from nominal face | 1.5 mm |
| Continuous thickness below pockets | 3.5 mm |
| Natural-dough detail depth | 0.7 mm |
| Red-dough detail depth | 0.4 mm |
| Main cutter height | 15 mm |
| Inlay cutter height | 10 mm |
| Nominal cutter wall | 1.2 mm |
| Cutting-edge wall | 0.6 mm |
| External edge taper height | 3 mm (prototype default) |
| Embosser-to-cutter radial fit | 0.45 mm per side |
| Insert-to-pocket fit | 0.15 mm per side |
| Nominal separate line gap | 1.0–1.2 mm preferred, 0.8 mm absolute minimum |
| Nominal relief width | 0.8–1.0 mm preferred, 0.6 mm minimum for line features |
| Edge setback | 2 mm preferred, geometry-specific exceptions below |

No post-bake shrink/spread compensation has been applied. The actual width comes from the approved silhouette, not its 32 mm drawing coordinate envelope. 45 mm is the nominal raw height; measure baked cookies before adjusting for tin layout.

## 3. Five physical tools

| Tool ID (SVG group) | Function |
|---|---|
| `main_cutter` | Hollow cutter for full natural backing; inner contour is the raw cookie footprint. |
| `main_pocket_embosser` | Natural-dough details + two smooth solid pocket bosses (hat and jacket). No red-detail texture on bosses. |
| `hat_inlay_cutter` | One red hat insert, inset 0.15 mm from hat boss outline. |
| `uniform_inlay_cutter` | One connected red uniform insert, inset 0.15 mm from jacket boss outline. |
| `registered_finishing_embosser` | Single registered plunger with relief for both red pieces; no relief over natural details, non-contact backing surface above nominal dough. |

Keep the main cutter as registration guide for both presses. Add a flange/depth stop and usable grip to each plunger in CAD. Include a common orientation mark on non-food-contact upper surfaces to prevent 180-degree rotation or wrong-side placement. Do not add redundant mini-stamps or a boot cutter. No central boss texture in the initial stamp. The final stamp is intentionally different from Gingerbread V05's integrated boss detail strategy.

## 4. Authoritative SVG and CAD

`royal_hussar_v02_combined.svg` is the 1:1 mm tooling geometry. Five separate groups in left-to-right order, closed filled polygon paths, even-odd hole rule, transparent background, no labels or decorative geometry. Curves from the concept have been sampled into polygons at nominal <=0.075 mm control-polygon step; export coordinate precision 0.00001 mm. Avoid arbitrary scaling, raster displacement or trace-based reconstruction. Group translations are layout only: remove these before common-axis alignment; see `parameters.json` for offsets. The geometry is already mirrored horizontally from finished cookie artwork (x -> 32 - x); keep all tool shapes in the same contact-face orientation, do not mirror a second time. Convert SVG y-down to CAD coordinates consistently. Confirm final physical face orientation with rendered impressions. Retain source XY locations for registration even for small cutters.

Cutter wall black #000000 is actual ring area, not a zero-height relief or a stroke. Inner boundary defines dough shape. At the cutting edge taper the outside only from 1.2 to 0.6 mm, leaving inner contour constant. Add grip reinforcement outside dough-contact regions. Verify minimum shell thickness and avoid sharp handling edges.

| Embosser fill | Absolute CAD Z from back plane | Meaning |
|---|---:|---|
| #9D9D9D | 4.0 mm | Backing plate |
| #C4C4C4 | 5.0 mm | Stamping relief |
| #E4E4E4 | 5.8 mm | Solid pocket boss, main plunger only |

These are absolute heights, not additive extrusion heights. The grayscale reference range is the established 0–6.5 mm. Use explicit `data-z-mm` attributes / parameters rather than converting rounded 8-bit values. Extrude relief as a union with plate so no detached regions; do not subtract backing. The SVG contains only contact-side geometry; handles, flanges, external taper and stop geometry are CAD features.

## 5. Mechanical stop calculations

Assume flat work surface z=0, main cutter top rim at z=15. The plunger's outward relief direction points toward the worktop in use. Tool-local relief increases Z from the rear surface; assembled-world height therefore decreases with increasing relief Z.

Main plunger: backing contact plane at 5.3 mm above worktop; ordinary tips 5.3 - (5.0 - 4.0) = 4.3 mm; pocket boss tips 5.3 - (5.8 - 4.0) = 3.5 mm. Stop underside must be 15 - 5.3 = 9.7 mm above the backing face. On nominal 5 mm dough this creates 0.7 mm details and 1.5 mm pockets.

Finishing plunger: backing plane at 5.6 mm above worktop; relief tips 5.6 - (5.0 - 4.0) = 4.6 mm. Stop underside 15 - 5.6 = 9.4 mm above backing face. This leaves 0.6 mm clearance above nominal flush dough and stamps the inlays 0.4 mm. It must not press the face or boot features. Check actual dough bulging and tolerance stack; if required, increase noncontact clearance while keeping detail tips at 4.6 mm via a CAD revision. Do not apply the main stop dimensions to the finishing stamp.

## 6. Production workflow

1. Roll natural dough to a controlled thickness. Start with the volume trials below, not an assumption that all dough displacement is negligible. Cut the full silhouette with the main cutter; remove external scraps, retain guide in place on a flat surface.
2. Insert registered main embosser and press to stop to form facial/boot grooves and both smooth pockets. Lift carefully without stretching dough.
3. Roll red dough to 1.5 mm; cut hat and uniform using their own cutters. Remove scraps without distorting thin pieces.
4. Seat both inserts flat in their pockets, nominally flush. Use gentle even pressure; avoid spreading red dough beyond its pocket.
5. Keep main cutter registration, insert finishing embosser, stamp both red inlays to stop. Lift finishing plunger; then lift cutter. Avoid re-stamping natural details.
6. Chill as appropriate for dough formulation, bake, cool completely and inspect. Test inlay adhesion, outline definition, minimum backing thickness, baked spread, separation and stacked-package damage. No food-contact safety or bake-performance claim has been validated.

## 7. Engineering adjustment and verification record

The approved concept remains in `approved_reference.svg`. Engineering changes are limited to reducing/offsetting pocket borders, shortening the lower jacket slightly, repositioning eyebrow/nose/jaw and hat band, compressing fleur-de-lis slightly, adjusting braid curvature and belt/buckle positions, and moving the boot outline inward. Outer silhouette unchanged. The moustache has small rounded tip cleanup. The boots are still the natural-dough continuous outline plus centre seam. The new preview shows actual modelled regions, not a photorealistic prediction.

`validation.json` records the 2D checks. Every emitted path was parsed back into closed polygon regions and compared against the source geometry within 0.00002 mm. All exported regions valid; actual minimum layout spacing 5.2316 mm. Nominal plate clearance measured 0.44926 mm; pocket rim minimum 1.3483 mm; insert clearances 0.1500 and 0.1497 mm. Base relief avoids pockets; the finishing motifs are entirely within corresponding insert regions.

| Distinct motifs | Minimum edge-to-edge gap |
|---|---:|
| Natural face/boots | 0.9716 mm |
| Hat | 1.0556 mm |
| Uniform | 0.9750 mm |

The two eye/moustache gaps and lower braid/buckle gap are below preferred 1.0 mm but above absolute 0.8 mm. Intentional junctions (jaw outline and tooth separators, braid endpoints, boot outline and central division) are treated as connected motifs, not disallowed overlaps. Acute ends of the filled fleur-de-lis and moustache and local internal spacing within complex joined motifs have not been exhaustively measured; validate minimum printable width during CAD/slicer QA. The narrowest actual relief-to-dough-edge setbacks are 1.2496 mm (boots), 0.9812 mm (hat band), 0.825 mm (buckle), below preferred 2 mm. Base relief to pocket minimum 0.8905 mm. These are accepted for prototype iteration, not established production limits. No 3D solids or printable STLs generated here.

## 8. Critical dough displacement risk

Combined nominal pocket area ~482.90 mm². At 1.5 mm recess depth, geometric displacement ~724 mm³ (0.724 cm³), ~12.8% of the original 5 mm x 1135.41 mm² base volume. A full 5 mm slab constrained inside the cutter cannot simply lose this volume. It may bulge around the plate/cutter clearance, raise exposed dough, or resist reaching the stop. Relief grooves add some displacement. The approximate volume-equivalent uniform starting sheet for the final natural base, excluding other relief, is 5 - 724.35/1135.41 = 4.36 mm; it is not a proven roll thickness and may underfill the edges. Trial controlled portions at equivalent 4.36–5.0 mm thickness and measure actual surface height, pocket fill and remaining floor. If necessary, develop a portioned preform or relief/vent strategy; do not silently accept bulging or modify the visible design. Do not force the stamp if resistance is excessive. Validate the 0.6 mm finishing plate clearance with real dough.

## 9. Codex implementation acceptance criteria

- Read existing project AGENTS.md and engineering standard. Add this as a separate V02 design, preserve existing designs.
- Build native vector-based CAD solids with parametric cutter/taper, relief heights, flange/stop/handles. Use a consistent contact-face convention and matching alignments. Do not rasterize the SVG.
- Check 2D path parity/holes and exact units, 3D valid single solid per physical tool, minimum wall and feature widths, interference throughout insertion and at stops, stop/tip heights, cutter inner contour consistency and red inlay geometry.
- Verify finishing stamp never intentionally touches the golden facial/boot relief region, and both insert details align. Check flange overlaps receiving rim, handles/grips, print orientation, slicer detail reproduction and mesh watertightness.
- Export 5 individual STLs, editable STEP files, optional combined 3MF print arrangement, assembled cross-section, rendered tool and finished-dough previews, numeric validation and known issues. Keep raw SVG and JSON config under version control.
- Include notes for food-contact suitability, cleaning, print layer quality and physical test conditions; material suitability depends on process, not just filament label. Do not claim validated bake dimensions or safe food contact from CAD alone.
- Document every deviation. Preserve two colours, joined boots, recessed red inlays and decorative detail. Stop and flag any conflict with absolute feature/gap or pocket geometry limits instead of silently changing the character.
