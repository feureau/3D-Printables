# Christmas Tree — Traditional Christmas, Potted Edition
## Cookie tooling design specification | CT-01 | Revision 1.0

**Status:** Visual concept selected by user; engineering proposal for SVG development. No final SVG, CAD or physical prototype approved yet.

**Reference:** `matcha_christmas_tree_pot_cookie.png` (approved potted concept, inspected directly). Use the existing Gingerbread Man V05 SVG contract and the Scratch/cookie-tooling CAD generator. This brief supplements, rather than replaces, the master tooling specification.

![Selected cookie concept](../inputs/matcha_christmas_tree_pot_cookie.png)

## 1. Product intent

Create a compact, nostalgic Christmas tree using three dough colours and four physical tools. Colour defines large regions; relief defines details. Maintain the rounded, matte, Japanese-style stamped butter-cookie aesthetic. No ribbon, separately coloured ornaments, coloured light bulbs, icing or painting. Do not introduce jigsaw geometry yet.

| Region | Dough | Construction |
|---|---|---|
| Entire continuous base, including support beneath star and pot | Matcha green | One main silhouette cutter |
| Five-point star topper | Golden yellow | One continuous contrasting inlay |
| Flowerpot | Warm terracotta/caramel | One continuous contrasting inlay |

Palette is an aesthetic target, not a tested food-colouring formula. Suggested preview colours: green `#8DA34F`, yellow `#F4C45C`, terracotta `#C98747`.

## 2. Artwork and sizing

Use the supplied concept as visual authority, not as dimensionally calibrated imagery. Reconstruct clean vector curves; do not trace photographic shadows, perspective, sidewalls or crumb texture.

| Feature | Proposed raw-dough target |
|---|---|
| Main silhouette | 35 mm wide × 45 mm high, approximately; 45 mm maximum overall extent |
| Star outer silhouette region | ~14 × 12 mm, rounded five-point form |
| Foliage | ~35 mm maximum width; three progressively broader, rounded tiers |
| Pot outer silhouette region | ~18 × 8 mm; rounded trapezoid with broad rim |
| Base thickness | 5.0 mm |
| Each contrasting insert thickness | 1.5 mm |

These are provisional design targets estimated from the reference's apparent proportions, not measured vector bounds or baked dimensions. Preserve aspect ratio; minor width/height adjustments within the small-cookie envelope are allowed only when recorded. Final raw profile may require baking compensation after dough tests.

### Main silhouette

Use one uninterrupted closed silhouette encompassing star, tree and pot. Star should overlap foliage broadly, and pot must connect to the lowest branch tier with a broad join. Do not add separate cookie pieces, sharp twig tips, open holes, fragile tabs or disconnected islands. Prefer 7–8 mm minimum structural neck at the star/foliage and foliage/pot joins; rounded star tips and branch tips may taper naturally. Check the actual geometry for handling strength rather than treating this neck target as a minimum width at every rounded extremity.

### Artwork by region

- **Star:** Five rounded points. Plain golden surface; no extra tiny star or decoration.
- **Foliage:** Three scalloped tiers, three broad flowing garlands, three round baubles (upper right, middle left, lower right), two small four-point sparkles (upper left and lower centre). Use same-colour recessed mould impressions. Simplify each garland to a single groove if a paired outline would be too dense; avoid duplicating branch boundaries. Bauble hangers are optional if too small. Preserve the alternating movement of the garlands and their distribution rather than adding more ornaments.
- **Pot:** Rounded top rim, tapered sides, flat rounded bottom. One stamped horizontal rim line and one central four-point sparkle/diamond. If available detail spacing is inadequate, retain rim and simplify/omit the diamond rather than adding extra dough pieces or reducing manufacturable line widths.

Target 0.8–1.2 mm detail ridge widths, 1.2 mm preferred spacing between adjacent ridges, ~2 mm preferred setback from external cookie edge for ordinary decorative details. Deliberately simplify fine art at 45 mm. Do not shrink a large-cookie design mechanically.

## 3. Edge-adjacent inlay engineering (important change from reference)

In the visual reference the yellow star and terracotta pot appear to reach the external silhouette. Unlike the gingerbread bow, these are perimeter-adjacent regions. A boss that reaches the raw cookie edge would extend outside the standard inset embosser backing and could interfere with the cutter or deform the dough boundary.

**Proposed V01 solution:** retain a full green base beneath the star and pot and a narrow visible green perimeter around their exposed edges. Keep both pocket boss footprints inside the backing and at least 0.9 mm from the external cutting contour (nominal proposed minimum; leaves ~0.45 mm beyond the backing edge for the boss). Inset each matching dough insert another 0.15 mm. The resulting visible green edge is nominally at least 1.05 mm around perimeter-adjacent inlays, before dough deformation. This is an intentional visual deviation from the concept photograph and requires approval through the next vector preview. Do not silently make edge-to-edge inserts or enlarge the stamp to remove this border.

Use rounded pocket corners, smooth contours and generous star lobes. Provisional boss dimensions may be about 12 × 10 mm for the star and 16 × 6 mm for the pot; actual dimensions must be derived from the master shapes and verified, not forced to these independent box sizes. If the inset erases a narrow star tip, weakens a connection, or makes the pot too small for details, revise the artwork and document the change. Do not reduce press clearance to achieve an apparent fit.

At the green/yellow and green/terracotta internal seams, follow the intended colour boundaries, subject to containment and spacing. Maintain adequate separation between green decorative relief and the bosses. Keep decorative details on the pot boss within the actual pre-stamped insert footprint (not merely within the larger boss); the star boss has no top detail.

## 4. Four physical tools

1. **Main cutter:** hollow black annulus following the full tree/star/pot silhouette.
2. **Integrated embosser:** one solid backing with green foliage details, solid star pocket boss, solid pot pocket boss, and pot decorative detail relief on the boss. No separate star or pot stamp.
3. **Star insert cutter:** hollow black cutting wall derived from the star boss.
4. **Pot insert cutter:** hollow black cutting wall derived from the pot boss.

All four must appear side by side in **one** combined manufacturing SVG, ordered as above. No separate backing, relief, cutting edge or mini stamp SVGs. A preview PNG is separate; a standalone 16-bit displacement map is optional.

## 5. XY geometry and tolerances

Let C be the closed inner cutting region of the main cutter. Let B = inward_offset(C, 0.45 mm) be the embosser backing. Let S and P be the solid star and pot boss footprints.

- Main cutter wall = outward_offset(C, 1.2 mm) minus C.
- S and P must lie wholly inside B and satisfy the perimeter setback in section 3; no overlap between bosses.
- Star dough cutting region = inward_offset(S, 0.15 mm).
- Pot dough cutting region = inward_offset(P, 0.15 mm).
- Each inlay cutter wall = outward_offset(its dough cutting region, 1.2 mm) minus its dough cutting region.
- Ordinary detail polygons lie wholly inside B, clear of both pocket bosses. Pot relief lies within P and preferably fully inside its smaller matching insert contour, with sufficient distance from the edge to avoid distorting the thin insert.
- Use actual geometric offsets and boolean differences, not percentage-based scaling. Check that offsets remain valid and preserve a single connected inlay and usable hollow cutter.

All dimensions are nominal prototype values. Document any feature that cannot satisfy the preferred width/spacing/setback targets. Geometric feasibility is not evidence of dough fit.

## 6. Grayscale height-map contract

Keep the absolute 0–6.5 mm scale of Gingerbread Man V05. Use flat, solid grayscale fills and exact SVG metadata. Higher regions are drawn above lower regions. Do not renormalize the map based on the highest level present.

| Region | Start Z (mm) | End Z (mm) | 8-bit gray / hex | 16-bit sample |
|---|---:|---:|---|---:|
| Empty space (raster only) | 0 | 0 | 0 / #000000 | 0 |
| Backing | 0 | 4.0 | 157 / #9D9D9D | 40329 |
| Green foliage relief | 4.0 | 5.0 | 196 / #C4C4C4 | 50412 |
| Star and pot solid pocket bosses | 4.0 | 5.8 | 228 / #E4E4E4 | 58477 |
| Pot decoration relief | 5.8 | 6.5 | 255 / #FFFFFF | 65535 |

Encode G = round(Z / 6.5 × (2^n − 1)) for n-bit samples. Use exact Z metadata for CAD, not recovered quantized grayscale. Star is intentionally plain at Z=5.8. If the pot loses all decorative relief after simplification, do not add arbitrary white geometry merely to use every height.

At the existing 0.3 mm backing-to-dough gap, intended body impression is 0.7 mm and inlay recess is 1.5 mm, leaving nominally 3.5 mm base thickness under plain boss faces. At full press, the pot detail tip reaches 2.2 mm below the original raw surface. These calculations assume a flat 5 mm sheet and fixed stop; real dough displacement is untested.

## 7. Combined SVG file contract

Filename: `christmas_tree_potted_v01.svg`.

- Genuine editable vector paths, closed filled regions, correct fill rules; convert strokes to filled geometry. Prefer smooth Bézier contours where supported; if generator supports only polygon paths, use controlled tessellation, disclose tolerance (proposed max chord deviation 0.02 mm), and measure the final exported geometry. No raster tracing artefacts or embedded images.
- Physical width/height in mm; viewBox maps 1 unit to 1 mm. Transparent background. At least 5 mm horizontal separation between actual profiles. Translate groups only; no resizing or stretching during arrangement. No visible text, labels, guide rectangles, extra geometry, lighting, shadows or gradients.
- Use common local coordinates for all mating geometry, including both inlay cutters. Layout translations must be reversible. SVG is the tool food-contact face viewed directly, consistent with V05. Since garlands and ornaments are asymmetric, derive from the desired finished-cookie face and mirror the tool artwork exactly once as necessary for transfer. Validate a simulated impression in finished-cookie orientation. Ensure inlay orientation is consistent as well.
- Each black cutter denotes a solid cutting wall; black is zero height only in the standalone embosser raster. Exclude cutters from displacement map.

Proposed group schema (compatible with existing V05 metadata convention; confirm parser support for arbitrary inlay names):

```text
main_cutter
integrated_embosser
  backing_z0_to4
  body_relief_z4_to5
  star_boss_z4_to5_8
  pot_boss_z4_to5_8
  pot_detail_z5_8_to6_5
star_cutter
pot_cutter
```

Every relief group must contain `data-z-start-mm`, `data-z-end-mm`, `data-height-mm` (absolute top height) and `data-gray8`. Do not assume every design has the V05 bow-specific group names. Configure both inlay groups explicitly. Use unique IDs. Keep exact XY geometry and grayscale regions in the file, without an additional display-only drawing.

## 8. Downstream CAD defaults (after vector approval)

| Parameter | Main cutter | Integrated embosser | Each inlay cutter |
|---|---:|---:|---:|
| Total height | 15 mm | 15.2 mm with pot relief | 10 mm |
| Structural wall | 1.2 mm | Solid guide | 1.2 mm |
| Cutting edge | 0.6 mm | — | 0.6 mm |
| External taper height | 3 mm | — | 2 mm |
| Grip axial thickness | 3 mm | 3 mm flange | 3 mm |
| Grip outward offset from opening (total) | 3 mm | 3 mm flange | 2.5 mm |

Cutter inner wall stays vertical. Grip and taper are added in CAD, never as a separate SVG tool. Embosser has 4 mm backing, 5.7 mm guide behind backing, and flange underside 9.7 mm from backing food-contact face; flange underside stops on main cutter rim. Keep configurable per existing generator. Verify flange contact, guide travel and tapered wall profile. Use exact vector-based solids/lofts, not raster displacement, as the primary CAD method. Printability assumptions: 0.4 mm nozzle, 0.12–0.16 mm layers, XY compensation initially zero; slicer and physical tests required. If all top-level detail is omitted, report revised overall embosser height without renormalizing the original height map.

## 9. Proposed production sequence and unresolved process

Roll green base to 5 mm; cut main silhouette; press with integrated embosser to create two pockets and foliage details. Roll yellow and terracotta to 1.5 mm and use the corresponding small cutters. Remove both inserts from their cutters. Pre-stamp pot rim and diamond using the pot boss on the same integrated embosser before fitting both pieces. Plain star needs no pre-stamp. Sequence pre-stamping before main pressing if more convenient. Assemble and bake; no icing or detailed painting.

The pre-stamp may distort the small insert and lacks an independent depth stop; the larger boss cannot enter its smaller insert cutter. Test on a supported surface and do not assume the operation will work reliably. Do not press the fully assembled cookie again to stamp the pot: the deep bosses would push the inserts below the intended surface. Two broad bosses displace more dough than the gingerbread bow; measure recess shape, raised rims, base thickness, adhesion and seam appearance. A flush inlay and low-labour process are not physically established. If necessary, explore a separately identified tooling/workflow variant instead of silently changing the approved inlay system.

## 10. Acceptance and handoff

Before SVG delivery, calculate actual bounding dimensions, cutter wall geometry and minimum clearances, check valid connected profiles and nonoverlap of translated parts, verify boss and detail containment, check star and pot dough profiles separately, check ridge widths and spacing, verify gray/Z metadata, and render/inspect both the four-tool layout and a finished-cookie colour preview. Record actual values and any deviations. A small green border around the inlays is an approval item. Label no unperformed validation as passed.

After vector approval, supply the combined SVG to Scratch/cookie-tooling with a matching config for two inlays. Codex should generate four individual STEP/STL solids, optional combined 3MF, rendered assembly and section, and validation report. Retain source geometry; do not hard-code the tree into the generic generator. Check CAD solid validity, mesh watertightness, physical dimensions, insertion travel, stop contact, fit and print orientation. The three-colour tree is the next regression fixture after Gingerbread V05.

**Open items:** actual vector dimensions, user approval of edge treatment and final linework, printer compensation, physical cutting and pressing, pre-stamp ergonomics, food-contact suitability, bake spread and packing. No model has yet been generated or physically validated from this brief.
