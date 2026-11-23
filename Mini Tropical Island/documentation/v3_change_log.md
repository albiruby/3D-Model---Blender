# TROPICO v3 — Change log

## Version

- **v3.0 Major Island Expansion**, built from the v2 scene.
- Blender **5.2.3 LTS**, EEVEE. Blender MCP was not reachable; all work was done
  through verified headless Blender Python (`blender -b --factory-startup
  --python <script>`).
- v1 and v2 were backed up before work:
  - `project/tropico_mini_island_v1_backup.blend`
  - `project/tropico_mini_island_v2_backup.blend`
  - v3 is saved separately as `project/tropico_mini_island_v3.blend`.

## v1 → v2 → v3 in numbers

| Metric | v1 | v2 | v3 |
| --- | ---: | ---: | ---: |
| Measured land area | 122.31 m² | 167.90 m²¹ | **193.34 m²** |
| Above-water width | 17.20 m | 18.06 m | **21.50 m** |
| Above-water depth | 12.58 m | 14.16 m | **15.09 m** |
| Area vs v1 | — | +37.3% | **+58.1%** |
| Width vs v1 | — | 1.05× | **1.25×** |
| Depth vs v1 | — | 1.13× | **1.20×** |

¹ v2's figure includes its rejected pale shore apron. v3 removes that apron. The
v3 **core** (main island + connected lighthouse headland) is **183.47 m²**, exactly
**1.500× v1 / +50.0%**, at the top of the requested 1.40–1.50 range. The remaining
9.87 m² is the new real grass/rock isthmus that physically connects the
lighthouse to the island. Total v3 is +58.1% vs v1; the extra is land, not water,
not a cyan ring and not a camera effect.

## What was removed from v2

- `V2_TERRAIN_ShoreApron`, `V2_TERRAIN_IsletTerrace`
- `V2_WATER_Shallows`, `V2_WATER_ShoreFoam`, `V2_WATER_Ripple_*`,
  `V2_WATER_LagoonFoam_*`, `V2_WATER_TurtleSplash_*`
- `V2_ROCK_Shore_*`, `V2_DETAIL_PathStone_*`, `V2_DETAIL_LilyPad_*`,
  `V2_FX_FallFoam_*`, `V2_FX_FallSplash_*`
- `DETAIL_CapybaraFlower`
- The v2 shallow/foam treatment and its wide cyan ring were the rejected part of
  the previous version. They do not contribute to v3's expansion.

## Major expansion

- Stretched the **actual terrain meshes** (main island and lighthouse islet) about
  the island centre by **X 1.25 / Y 1.20**. Heights are unchanged; the real usable
  land area grows by **1.50×** for the core.
- Moved all existing props/vegetation/animals with the terrain mapping instead of
  scaling asset sizes, which increases spacing and breathing room while preserving
  the established low-poly identity.
- Added a new **connected isthmus** at the rear between the main island and the
  lighthouse headland (3.40 × 3.02 × 1.40 m, grass top/rock sides) with two
  bushes, two rocks and two stepping stones.
- Added a large **tapered underside** (16.45 × 14.83 × 6.10 m) below the waterline.
- Rebuilt the coastline foam and a **thin** shallow strip (0.38 m) that uses the
  actual ocean material on its outer band, eliminating the v2 ring effect.

## Five-zone layout

1. **Cottage & Garden** — cottage at left-rear, larger lawn/front yard, west
   garden bushes/flowers, longer path to the beach.
2. **Waterfall & Lagoon** — central hill/waterfall enlarged with the terrain;
   larger lagoon; rebuilt foam/splashes; still the main landmark.
3. **Lighthouse & Cliff** — enlarged connected headland, more grass/tower
   clearance, preserved tower/bridge/stairs; rear isthmus replaces the separate
   floating islet.
4. **Large Beach & Recreation** — much wider beach; umbrella/loungers regrouped
   with open sand; vacationer, capybara, crab and turtle placed without blocking;
   shells/path stones.
5. **Pier & Marina** — pier moved to the new shoreline, sailboat at the pier head,
   fisherman on deck, clear docking water.

## Animals and humans

- New dedicated **ANIMALS** collection with exactly four assets:
  - `Animal_Capybara` — beach at `(1.20, -6.20)`, scale 1.05, flower accessory.
  - `Animal_SeaTurtle` — shallow water at the front-right shoreline, scale 0.95.
  - `Animal_Crab` — open sand at `(-2.40, -6.90)`, scale 1.22.
  - `Animal_Parrot` — cottage roof ridge, scale 1.18, red/yellow/blue.
- The three seagulls remain ambient in `12_ANIMALS`.
- Two humans preserved, scaled 1.10: `CHAR_BeachVisitor` on the beach and
  `CHAR_Fisherman` on the pier.
- Added a fifth palm (`V3_PALM_Marina`) to frame the marina/bridge side; total 5.

## Camera, light and render

- Orthographic camera retained, `ortho_scale` from 21.0 (v2) to **24.3**, target
  `(2.40, -1.20, 2.00)`; original 3/4 angle/direction preserved.
- Sun 3.5 W/m² at 8° softness, warm white; fill 340 W, rim 130 W; sky tint
  `#A9DDF0`, world strength 0.74; Standard view transform.
- EEVEE, final 1600 × 1600, 128 TAA samples. Final render **8.8 s**; terrain
  preview 4.0 s; blockout ~4.0 s; saved-file validation render 4.9 s.

## Mandatory blockout

`renders/v3_blockout.png` was rendered before detail work, with vegetation,
props, animals and characters hidden and the land/structures in clay. It showed a
visibly larger coherent landmass, the five zones and the connected headland.
Only after that gate passed were animals, details and the final presentation
added.

## Verification

`scripts/validate_v3.py` reopened the saved project and passed **27/27 checks**:

- Scene `TROPICO_Mini_Island_v3`, EEVEE, 1600 × 1600, ortho 24.3, final path.
- 16 original collections + `ANIMALS`; four required animal names; two humans;
  3 ambient seagulls.
- Real land 21.50 × 15.09 m, 193.34 m²; core 1.50× v1; width 1.25×; depth 1.20×.
- All 237 mesh objects have real materials, no faces on empty slots, all faces
  flat shaded; 33,776 triangles.
- Blockout, terrain preview and final render all exist.
- A new 800 × 800 proof was rendered from the reopened file:
  `renders/v3_validation_render.png`.

Report: `documentation/v3_validation.txt`.

## Deliverables

```
project/
  tropico_mini_island_v1_backup.blend
  tropico_mini_island_v2_backup.blend
  tropico_mini_island_v3.blend
  tropico_mini_island_v3_working.blend   (intermediate pre-refinement scene)
scripts/
  build_scene.py
  expansion_v3.py
  refinement_v3.py
  validate_v3.py
renders/
  v3_blockout.png
  v3_terrain_preview.png
  v3_final_render.png
  v3_validation_render.png
documentation/
  v3_measurement_report.md
  v3_scene_notes.md
  v3_asset_inventory.md
  v3_change_log.md
  v3_validation.txt
```

## Notes / limitations

- The v3 total area (+58.1%) intentionally exceeds the 1.40–1.50 core target because
  the new isthmus is real walkable terrain required to connect the lighthouse.
  The core is exactly 1.500× v1.
- The tapered underside is below the opaque ocean and is not visible in the main
  camera; the established island-in-the-sea presentation is preserved.
- The three seagulls are ambient scenery, not part of the four ANIMALS characters.
- No Blender MCP endpoint was available; all execution was headless Blender Python,
  verified by reopening the saved file.
