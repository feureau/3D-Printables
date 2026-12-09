# Codex instructions

## Goal
Build and validate a reusable vector-SVG-to-printable-solid workflow, starting with the supplied Gingerbread Man V05. Work only within this subproject. Preserve source assets unchanged. Inspect the existing environment before selecting dependencies or installing anything; use a local reproducible environment and document commands and versions.

## Implementation priorities
1. Inspect the fixture and independently reproduce the 2D validation, using actual polygons and exact transforms. Treat the supplied expected dimensions as regression targets, not as substitutes for measured geometry.
2. Implement a configurable solid-CAD builder (Python CadQuery/OpenCascade or an equivalent robust CAD kernel). Prefer planar region extrusion, outward offsets and lofts. Never use raster displacement to replace the exact vector regions. Export STEP and STL; make 3MF optional if unsupported and say so.
3. Generate three finished tools, with outward-only tapered cutters, grips and an integrated depth-controlled embosser. All dimensions in mm. Follow `docs/engineering-spec.md` and the JSON parameters. Keep the silhouette unchanged; do not silently simplify, rescale or repair paths if it materially changes geometry. Any alternate workflow belongs in a separately identified variant.
4. Validate CAD solids, STL topology and assembly fit at several positions along travel. Check the full cutter/guide/flange assembly, not only 2D silhouettes. Check orientation for dough transfer and printing. Avoid support-dependent food-contact surfaces.
5. Render clear top, side, underside and exploded/assembled views, including a section showing depth stop and relief levels. Produce a validation report with measured results, assumptions and failures. Provide reproducible build and test commands.
6. Generalize to other cookie SVGs with unique named tool groups, arbitrary supported inlay counts and per-design dimensions. Keep the first fixture a regression test. Do not hard-code the gingerbread shape into the generator.

## Acceptance
- Exactly three physical connected solids for this fixture, each separately exportable. No extra mini stamp, independent backing or cutting-edge part.
- Main and inlay cutter openings retain the original inner profiles, including along tapered sections. Embosser slides through the main cutter and stops at the intended shoulder height without interference.
- Embosser includes all four height regions and an integrated rear flange; no unintended relative offset or inversion.
- Watertight manifold meshes, valid solid CAD, positive volume, no self-intersections, no disconnected islands. Report any failed or unperformed checks honestly.
- Source, implementation, tests, dependency manifest, configuration and output report committed or saved within the subproject. Include a CLI or equivalent documented reproducible command.
- Do not claim food-contact compliance, physical printability, actual dough fit, shelf life or successful baking without evidence. No automatic printing or hardware actions.

## Engineering caveat
The present design is an inlay prototype. The deep boss forms a recess and cannot emboss dough inserted afterwards in the same operation. Pre-stamp the contrasting piece using the same embosser before insertion; assess the practical limitations. A flush inlay, simultaneous one-press process is not established. Do not redesign to an overlay or change relief heights without identifying a variant. Depth stop assumes dough is 5 mm and cutter seats flat. Printer compensation is initially zero and configurable.
