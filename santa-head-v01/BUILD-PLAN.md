# Santa Head V01 — Build Plan

Status: **planning locked 2026-12-11 (rev 2 — 3 mm relief, pushers added).** Not yet built. Inputs:
[santa_head_design_spec.md](../santa_head_design_spec.md),
[cookie-tooling engineering spec](../../cookie-tooling/docs/engineering-spec.md),
Snowman V02 lipless precedent ([build_snowman_v2.py](../../snowman_v02/build_snowman_v2.py)),
Reindeer pusher precedent ([build_reindeer.py](../../reindeer_v01/build_reindeer.py),
[build_reindeer_3x.py](../../reindeer_v01/build_reindeer_3x.py)),
Gingerbread v2 lipless precedent ([build_gingerbread_v2.py](../../cookie-tooling/build_gingerbread_v2.py)).

## Locked decisions (user, 2026-12-11)

1. **Cap fold removed** → no `red_cap_embosser`. This is the approved artwork change the design spec
   requires before dropping the fold (§4), so the removal is not silent. Update the folder README to match.
2. **Lipless stamps + separate glue-on handles** — the workshop's current convention (Gingerbread v2,
   Snowman v2, Reindeer), not the spec's fixed-stop plunger table. Stop numbers (9.7 / 7.9 mm) become
   reference only; impression depth is hand-controlled.
3. **Artwork approved** — `previews/finished-cookie-artwork.svg` is the cookie-view master. Derive the
   manufacturing SVG from its vectors, never from `approved_reference.png`.
4. **Size** — 60 mm hero (51.21 × 60.00 mm) first. The 45 mm variant is deferred to a later scaled
   release (Reindeer 1.75× / 3× precedent).
5. **Relief projection 3 mm** — adopt the full AGENTS lipless standard: **3 mm backing + 3 mm relief**,
   which also sets the sliding clearance to the lipless default **0.70 mm/side**. Reindeer, Snowman v2
   and Gingerbread v2 all use 3 + 3, so this resolves the earlier disclosed deviation (the spec's 4 mm
   backing + 1 mm relief) in favour of the workshop standard, and keeps the embosser top at 6 mm inside
   the fixed 0–6.5 mm grayscale range (backing Z 0–3, relief Z 3–6). Depth stays hand-controlled.
6. **Pushers added** — one per red overlay piece: a **cap pusher** and a **nose pusher** (AGENTS: "add a
   flat-faced pusher when a small piece is hard to release"). The base cutter gets no pusher, matching the
   Gingerbread / Reindeer precedent where the main cutter has none. 0.55 mm/side clearance, shaft through
   the 10 mm cutters (Reindeer recipe); verify the whole stroke and grip transition at build.

## Printed parts (4 tools + 1 handle + 2 pushers = 7 solids)

| # | Part | Type | Geometry source | Notes |
|---|---|---|---|---|
| 01 | `base_cutter` | hollow cutter | SVG `base_cutter` | full silhouette, 15 mm |
| 02 | `base_embosser` | lipless stamp | SVG `base_embosser` | flat back, 3 mm backing + 3 mm relief; relief = brim, pom-pom, eyes, smile, moustache, beard |
| 03 | `base_handle` | glue-on handle | procedural | Snowman-v2 style; base circle must fit inside the embosser backing |
| 04 | `red_cap_cutter` | hollow cutter | SVG `red_cap_cutter` | cap crown overlay, 10 mm |
| 05 | `red_nose_cutter` | hollow cutter | SVG `red_nose_cutter` | plain oval nose, 10 mm |
| 06 | `cap_pusher` | flat-faced pusher | SVG `red_cap_cutter` | large-face recipe (Reindeer 3×): face = cap opening inset 0.55/side, printed face-down at Z=0 |
| 07 | `nose_pusher` | flat-faced pusher | SVG `red_nose_cutter` | small-face recipe (Reindeer 1×): face = nose opening inset 0.55/side, Ø10 grip contains the face |

No cap embosser (fold removed). No nose embosser (plain overlay). The spec's overlay-embosser parameters
are unused: the cap and nose are plain overlays, released with their pushers instead.

## Step 1 — Manufacturing master SVG

`inputs/santa_head_v01/santa_head_v01_combined.svg`

- 1:1 mm; `width`/`height` in mm with matching viewBox; transparent; filled closed paths with real
  holes (uppercase M/L/Z, even-odd); no strokes, bitmaps, labels, borders or decoration.
- Four named groups laid out horizontally, ≥5 mm clear separation, translation-only layout; retain
  assembly origin + transform metadata so the cookie view registers precisely.
- `base_cutter`: fill `#000000`; wall generated outward 1.2 mm from the dough boundary; for any
  internal hole the wall goes toward the discarded hole, not into retained dough.
- `base_embosser`: backing sub-group + relief sub-group (Snowman node order). Backing = cutter
  opening inset **0.70 mm/side** by true geometric offset (lipless default). Relief ridges 0.8–1.2 mm
  wide, ~1.2 mm spacing between fine features, ~2 mm setback from cookie edges where feasible; report
  exceptions instead of forcing invalid offsets. **Flag:** the spec's 0.8–1.2 mm ridges are narrower
  than the AGENTS 1.6 mm default; at 3 mm relief they are tall and slender, so verify continuous
  toolpaths in the slicer and report any unfilled slivers rather than silently widening them.
- Z metadata: **backing 0–3 mm, relief 3–6 mm**; grayscale = round(255 × Z/6.5) — the 6 mm relief top
  fits the fixed 0–6.5 mm range. The 5.8 / 6.5 mm levels are unused (no inlays in this design).
- Reflect the asymmetric artwork exactly once for the stamp contact face; verify the transferred view.

## Step 2 — Planar validation (regression targets)

Reproduce `previews/preview-measurements.json` and the spec's acceptance list:

- true bounds 51.214 × 60.00 mm; continuous base; 3 dough components; 2 red components
- cap 33.41 × 14.37 mm, edge setback 3.196 mm; nose 6.7 × 5.5 mm, edge setback 18.158 mm
- cap containment inside the base silhouette; nose keyed to moustache ends without a guide mark
- no unintended overlaps; minimum widths/spacing; cutter/press minimum dimensions
- pusher faces fit inside their cutter openings with 0.55 mm/side clearance (cap ≈ 32.31 × 13.27 inside
  33.41 × 14.37; nose ≈ 5.60 × 4.40 inside 6.7 × 5.5); nose Ø10 grip contains the nose face; cap Ø10
  grip fits inside the cap face at its centroid (the crown is curved — confirm containment, fall back to
  a grip shaped to the face outline if a round Ø10 does not fit); whole stroke passes through the 10 mm cutters.

## Step 3 — Config-driven CAD

New `config/santa-head-v01.json` (schema follows gingerbread-v05) + `build_santa.py` (multi-config
builder, Snowman-v2 pattern). Parameters:

| Parameter | Value |
|---|---|
| Base cutter | 15 mm, 1.2 mm wall, 0.6 mm edge, 3 mm taper, 3 mm grip |
| Overlay cutters | 10 mm, 1.2 mm wall, 0.6 mm edge, 2 mm taper, 3 mm grip |
| Base embosser backing | **3 mm** |
| Relief projection | **3 mm** |
| Embosser sliding clearance | **0.70 mm/side** (lipless default) |
| Cap pusher | face = cap opening − 0.55/side; shaft 15 mm, taper 4 mm, grip Ø10 × 21 mm; printed face-down (Reindeer 3× recipe) |
| Nose pusher | face = nose opening − 0.55/side; shaft 13 mm, taper 3 mm, grip Ø10 × 24 mm; printed grip-down (Reindeer 1× recipe) |

Relief roots chamfered 0.35 run / 0.70 rise (up to 0.60 / 1.30 where spacing allows). Embosser gets the
100% infill object override.

The earlier plan disclosed keeping the spec's 4 mm backing + 1 mm relief against the 3 + 3 lipless
default. Rev 2 resolves that in favour of the standard: **3 mm backing + 3 mm relief, 0.70 mm/side
clearance**, matching Reindeer, Snowman v2 and Gingerbread v2. The spec's fixed-stop plunger table
(0.45 mm guide, 9.7 / 7.9 mm stops) stays reference-only; depth is hand-controlled.

## Step 4 — Exports

7 separate STL + STEP (cutter rim-down, embosser flat-back-down, pushers in their print orientation),
plus a combined STEP. Each solid checked: one connected manifold, positive volume, no self-intersections.

## Step 5 — Validation + audit

- `test_build.py`-style regression: planar geometry to 0.002 mm against the SVG and the measurement JSON
- `audit.py` (CuraEngine 5.12.0 + Blender): watertightness, winding, components, export audit
- Bed-oriented Orca 3MF for the Vyper (220 × 220 mm); object spacing for By object printing

## Step 6 — Release

`releases/01-original/` with the 7 STL/STEP, combined STEP, Orca 3MF, validation JSON, export audit,
previews (cookie view, toolset plate, cross-section), and a chronological README noting the fold removal
and the top-level `3D Printables/README.md` table.
- Slice on the Vyper baseline (ABS+, 0.4 mm nozzle, 0.20 mm layers, By object, 10 mm brim) and save
  the Orca project.

## Step 7 — Physical (separate, later)

Print → trial press (base stamp depth, cap/nose release via the pushers) → bake assembled → inspect cap
edges, nose adhesion, colour bleed, detail retention → tin fit (170 × 140 × 90 mm nominal). Calibrate
baked dimensions; then decide on the 45 mm variant.

## Open items / assumptions

- 3 + 3 lipless standard adopted (3 mm backing, 3 mm relief, 0.70 mm/side) per the relief directive;
  the spec's 4 + 1 / 0.45 values are superseded, not silently dropped.
- Pusher clearance 0.55 mm/side (AGENTS / Reindeer standard). Cap pusher uses the Reindeer 3× large-face
  recipe, nose pusher the Reindeer 1× small-face recipe; grip containment for the curved cap crown is
  confirmed at build, with a face-shaped grip as fallback.
- Relief ridges 0.8–1.2 mm wide (spec) are narrower than the AGENTS 1.6 mm default; toolpaths to be
  checked in the slicer at the 3 mm relief height and reported.
- 45 mm variant deferred to a scaled release.
- Food-contact suitability, material and cleaning qualified separately (spec §67).