# TROPICO v3 — Landmass measurement report

Measurement method: projected XY area of all terrain polygons whose face centre is
at or above the waterline (z ≥ 0). Ocean and water surfaces are excluded, as is
the submerged underside. The same method was applied to v1, v2 and v3.

## Results

| Version | Land area | Waterline width | Waterline depth | Area vs v1 | Width vs v1 | Depth vs v1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v1 original | 122.31 m² | 17.20 m | 12.58 m | — | — | — |
| v2 apron refinement | 167.90 m² | 18.06 m | 14.16 m | +37.3% | 1.05× | 1.13× |
| v3 major expansion | 193.34 m² | 21.50 m | 15.09 m | +58.1% | 1.25× | 1.20× |

## v3 composition

- **Core main island + lighthouse headland:** 183.47 m², exactly **1.500× v1**
  (+50.0%).
- **New connected isthmus:** +9.87 m² of real, walkable above-water terrain.
- **Total measured land:** 193.34 m², **+58.1% vs v1**.

The 1.40–1.50× core target is met at the top of the range. The total exceeds the
range because the lighthouse is now physically attached by a land neck rather
than left as a separate islet; that connector is real terrain, not water or a
cyan shoreline ring.

## What changed versus v2

v2 added 45.58 m² through a pale shore apron that read as a ring and did not
solve the crowded layout. v3 **removes that apron**, expands the actual connected
terrain by 25% in X and 20% in Y, and repositions the assets. The v2 total
included the rejected apron; comparing the **core land only**, v3 is 183.47 m²
versus 122.31 m² in both v1 and the v2 core, a **+50.0%** increase.

## Geometry notes

- Expansion is a non-uniform stretch of the real terrain mesh about the island
  centre: `SX = 1.25`, `SY = 1.20`, heights unchanged. This preserves the
  established faceted topography while producing a 1.5× land area.
- The lighthouse headland is now connected to the main island by a grass/rock
  isthmus at the rear; the wooden bridge still crosses the front inlet.
- A new tapered underside mesh (16.45 × 14.83 × 6.10 m) exists below the
  waterline; the opaque ocean keeps the established island-in-the-sea
  presentation.
- The v2 cyan shallow ring, apron, islet terrace and their detail meshes were
  removed. The replacement shoreline treatment is a thin foam line plus a
  0.38 m light shallow strip that blends into the ocean material.

## Verified files

- `project/tropico_mini_island_v1_backup.blend`
- `project/tropico_mini_island_v2_backup.blend`
- `project/tropico_mini_island_v3.blend`
- `renders/v3_blockout.png` (mandatory pre-detail landmass blockout)
- `renders/v3_terrain_preview.png`
- `renders/v3_final_render.png`
- `documentation/v3_validation.txt`

Headless measurement source: `scripts/expansion_v3.py` (`measure_land`),
independently re-measured in `scripts/validate_v3.py`. Blender 5.2.3 LTS.
