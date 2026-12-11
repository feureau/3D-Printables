# Reindeer V01 — Seated Rudolph (Lipless Embosser + Glue-On Handle)

Custom 5-part CAD build from [inputs/reindeer_v01_overlay_handoff/reindeer_v01_combined.svg](inputs/reindeer_v01_overlay_handoff/reindeer_v01_combined.svg) using the shared [cookie-tooling](../cookie-tooling) geometry kernel.

The [workspace cookie tooling guide](../AGENTS.md) records the shared rules for future designs.

## Revision history

| Revision | Files | What changed |
|---|---|---|
| 01 | [45 mm](releases/01-original/45mm/), [78.75 mm](releases/01-original/78p75mm/), [135 mm](releases/01-original/135mm/) | Original five-part toolsets |
| 02 | [45 mm](releases/02-mouth-gap/45mm/), [78.75 mm](releases/02-mouth-gap/78p75mm/) | Wider smile-to-chin gap. The 45 mm Orca project uses 100% embosser infill. |
| 03 | [Chamfered embossers](releases/03-chamfered-relief/) | Sloped transitions at the relief roots. Use these replacement embossers with your existing cutters, handles and pushers. |
| 04 | [Embossers with larger chamfers](releases/04-larger-chamfer/) | 0.35 mm wide by 0.70 mm high root chamfers. |
| 05 | [45 mm recessed nose](releases/05-nose-pocket/) | The embosser forms a pocket for the red nose. |
| 06 | [45 mm open smile and larger chamfers](releases/06-open-smile/) | A single smile curve with more nose clearance and larger sloped relief roots. |
| 07 | [45 mm thicker relief](releases/07-thicker-relief/) | Wider strokes and a smile centred between the nose and muzzle. |

## Parts (`releases/01-original/45mm/reindeer_v01_toolset.3mf`)

1. **`01_caramel_cutter`** — Main reindeer silhouette cutter (`33.384 × 45.000 mm` opening, `15.0 mm` tall, `1.2 mm` wall tapering outward to `0.6 mm` cutting edge over `3.0 mm`, `3.0 × 3.0 mm` rear grip rim).
2. **`02_caramel_embosser`** — **Lipless thin embosser** (`~31.98 × 43.60 mm` backing, `0.70 mm` per-side sliding clearance / `1.40 mm` total slack inside `01_caramel_cutter` so it passes freely through):
   - `3.0 mm` backing (`Z = 0.0` → `3.0 mm`) + `3.0 mm` relief (`Z = 3.0` → `6.0 mm`, `6.0 mm` total height).
   - Simplified open-stroke relief artwork (eyes, smile, round cheek/muzzle outline, single-stroke antlers, open front-leg and hind-paw lines; no inner ear folds or closed hoof loops).
   - Plain flat back (`Z = 0.0`) for gluing `04_embosser_handle` near the center.
3. **`03_red_cutter`** — Plain oval nose overlay cutter (`7.301 × 4.900 mm` opening, `10.0 mm` tall, `1.2 mm` wall tapering outward to `0.6 mm` edge over `2.0 mm`, `3.0 × 2.0 mm` rear grip rim).
4. **`04_embosser_handle`** — Separate 2-level glue-on cylinder (`45.0 mm` total height):
   - Bottom base: `Ø16.0 × 2.0 mm` (`Z = 0.0` → `2.0 mm`)
   - 45° flared transition: `Ø16.0` → `Ø10.0 mm` over `3.0 mm` (`Z = 2.0` → `5.0 mm`)
   - Top grip: `Ø10.0 × 40.0 mm` (`Z = 5.0` → `45.0 mm`)
5. **`05_red_pusher`** — One-piece flat-faced oval nose ejector (`40.0 mm` total height, no embossing):
   - Finger grip: `Ø10.0 × 24.0 mm` (`Z = 0.0` → `24.0 mm`)
   - Tapered shoulder: `3.0 mm` (`Z = 24.0` → `27.0 mm`)
   - Oval pusher shaft: `~6.20 × 3.80 mm × 13.0 mm` (`Z = 27.0` → `40.0 mm`, `0.55 mm` per-side clearance inside `03_red_cutter`, `3.0 mm` longer than the `10.0 mm` cutter for clean ejection).

## Assembly & Use

1. Print all five parts in their default bed orientation (`Z = 0`).
2. Glue the `Ø16.0 mm` base of `04_embosser_handle` onto the plain flat back of `02_caramel_embosser` near the center.
3. Cut `5 mm` caramel dough with `01_caramel_cutter` and press the glued embosser/handle assembly through the cutter to emboss by hand (no mechanical stop lip).
4. Cut `1.5 mm` red dough with `03_red_cutter`, eject the oval nose cleanly using `05_red_pusher`, and place it between the muzzle groove ends.

## Rebuild & Audit

From `f:\3D`:

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_reindeer.py
& '.\parametric-cad\.venv\Scripts\python.exe' -B cookie-tooling/audit.py --out reindeer_v01/releases/01-original/45mm --cura "C:/Program Files/UltiMaker Cura 5.12.0" --blender "F:/Program Files/SteamLibrary/steamapps/common/Blender/blender.exe"
```

## 3× Large Set (`releases/01-original/135mm/reindeer_v01_3x_toolset.3mf`)

A separate `3.0×` XY scale (`100.15 × 135.00 mm` cookie) 5-part set using the **full original detailed Rudolph artwork** (`11` relief islands) arranged in a 2-row Vyper plate (`≤ 245 × 245 mm`):

- `01_caramel_cutter` (`18.0 mm` tall, `1.6 mm` wall → `0.6 mm` edge)
- `02_caramel_embosser` (`3.5 mm` flat-back backing + `3.0 mm` original relief, `0.80 mm` per-side clearance)
- `03_red_cutter` (`21.90 × 14.70 mm` opening, `12.0 mm` tall, `1.4 mm` wall → `0.6 mm` edge)
- `04_embosser_handle` (`Ø28.0 × 3.0 mm` base → `5.0 mm` 45° flare → `Ø18.0 × 40.0 mm` grip, `48.0 mm` total)
- `05_red_pusher` (printed flat oval face down: `~20.50 × 13.30 × 15.0 mm` oval shaft with `0.70 mm` clearance → `4.0 mm` taper → `Ø10.0 × 21.0 mm` grip, `40.0 mm` total)

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_reindeer_3x.py
```

## 1.75× Medium Set (`releases/01-original/78p75mm/reindeer_v01_1_75x_toolset.3mf`)

A separate `1.75×` XY scale (`58.42 × 78.75 mm` cookie) 5-part set using the **full original detailed Rudolph artwork** (`11` relief islands) in a single-row Vyper plate (`≤ 245 × 245 mm`):

- `01_caramel_cutter` (`16.0 mm` tall, `1.4 mm` wall → `0.6 mm` edge)
- `02_caramel_embosser` (`3.0 mm` flat-back backing + `3.0 mm` original relief, `0.75 mm` per-side clearance)
- `03_red_cutter` (`12.78 × 8.58 mm` opening, `10.0 mm` tall, `1.2 mm` wall → `0.6 mm` edge)
- `04_embosser_handle` (`Ø22.0 × 2.5 mm` base → `4.0 mm` 45° flare → `Ø14.0 × 40.0 mm` grip, `46.5 mm` total)
- `05_red_pusher` (`Ø14.0 × 24.0 mm` grip → `3.0 mm` taper → `~11.58 × 7.38 × 13.0 mm` flat oval shaft with `0.60 mm` clearance, `40.0 mm` total)

```powershell
& '.\parametric-cad\.venv\Scripts\python.exe' -B reindeer_v01/build_reindeer_1_75x.py
```







