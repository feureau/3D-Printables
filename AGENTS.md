# Cookie tooling workspace guide

Use this guide for new cookie tooling and revisions under F:\3D. Read the design brief and the current release for that design first. Apply its approved dimensions, dough construction and artwork. Reindeer Revision 04 is the reference for the current embosser root, print settings and release layout.

## Design the cookie and tools

- Work in millimetres at 1:1. Preserve the original artwork and reference files. Use clean vector regions for functional outlines and retain the design's shared coordinates across cutters, embossers and inserts.
- Start with the desired finished-cookie face. A projection on the stamp presses a recess into the dough. A hollow on the stamp can leave a raised feature if the dough fills it. Apply the transfer mirror once. Verify asymmetry and lettering in the finished-cookie preview.
- Keep each cutter's inside profile vertical through the taper. Put the bevel and the grip rim on the outside. A 1.2 mm wall and a 0.6 mm edge are a starting point for the existing small cutters. Adjust to the design and verify in the slicer.
- For new tools similar to Reindeer R04, start with a flat-backed, lipless embosser that passes through the cutter and accepts a separate glue-on handle. Set and measure sliding clearance per side for each size. Use a mechanical stop when the design calls for repeatable impression depth. With a lipless stamp, the impression depth depends on how far it is pressed. Record relief height and intended dough impression as separate dimensions.
- Add a flat-faced pusher for a small insert or overlay when release is difficult. Measure the pusher profile and stroke against its matching cutter. Keep a working clearance throughout travel.
- Follow the design's dough assembly. Gingerbread uses recessed inlays. Snowman uses separate overlays on a continuous base. The tree uses an assembled colour layer that is trimmed with the final cutter. Preserve the intended seam and confirm the sequence in a preview.

## Chamfer the relief roots

- Use the Reindeer R04 starting dimensions of **0.35 mm horizontal run and 0.70 mm vertical rise** where raised detail meets the flat backing. Preserve the intended contact-face outline and height. Check both sides of thin strokes and around closed details. The chamfer widens the geometry near the backing, so include it in all clearance measurements.
- Keep at least **2.0 mm edge-to-edge between the Reindeer smile and lower muzzle at the widest part of the chamfer**. Carry 2.0 mm forward as a starting target for similarly close independent grooves. Use the design brief to resolve tighter artwork. Adjust the local artwork or taper the chamfer locally if the expanded roots crowd the surrounding features. Verify separation from overlays, adjacent ridges and the backing edge.
- Measure finished STL sections near the chamfer base and through the relief tip. Provide a section or before-and-after preview when changing the root profile. Physical dough release and cleaning require a trial.

## Set up and verify printing

- For the Anycubic Vyper ABS cookie-tool profile, start from the saved **By object** setup with a **10 mm outer brim**, **0 mm brim-object gap**, **20 mm/s first-layer walls and infill**, and the saved **65 mm extruder clearance**. The current successful digital slice uses **0 mm elephant-foot compensation**. Confirm the actual material and printer profile for each job.
- Apply **100% infill to the embosser only**, as an Orca per-object override. Confirm internal solid infill and zero sparse infill on that object in the sliced toolpaths. Set cutter and accessory strength for their own geometry. Preview cutter walls as perimeters and inspect thin relief and cutting edges for continuous extrusion.
- Arrange with the selected printer profile and slice after changing geometry, brims or spacing. Split the job across plates if sequential clearance requires it. Check the Orca result and separate a successful slice from physical print and dough results.
- Check each export for a valid connected STEP solid and a watertight STL. Check cutter profiles, part travel, stop contact where applicable, working clearances, and the chamfer-root gaps. Inspect the actual slicer output and say what remains untested.

## Keep revisions chronological

- Give each new design a folder under F:\3D. Keep original material in inputs and docs when practical. When moving releases, update build paths and project links together.
- Use zero-padded release directories such as releases/04-larger-chamfer. Put size variants inside the revision. Include the same revision number in the combined 3MF and any revision-specific G-code filename.
- Maintain the design README's chronological revision table and point readers to the latest verified release. Link the exact file to open in Orca. Identify replacement-only STLs and which existing tools they fit. Keep prior projects and G-code traceable to their own release.
- Save individual STL and STEP files, an Orca project when available, a visual preview, measured validation results and a rebuild command. Re-slice after replacing geometry. If current G-code is included, generate it from that exact project and verify the intended parts and settings.

## Reference builds

- [Reindeer revision 04](reindeer_v01/releases/04-larger-chamfer/README.md) has the larger chamfer, the 2 mm smile gap and the 45 mm solid-embosser Orca project.
- [Cookie tooling generator](cookie-tooling/README.md) has the shared SVG-to-CAD conventions and the original Gingerbread fixture.
- [Snowman](snowman_v02/README.md) documents the continuous base and separate overlay pairs.
- [Christmas tree](christmas-tree-ct-01/README.md) documents the layered colour construction and sculpted impression.

