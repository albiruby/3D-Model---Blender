# TROPICO v3 — Scene notes

Major island expansion of the existing low-poly diorama. The cottage, lighthouse,
waterfall, bridge, pier, boat, palms, props and animal designs are reused; the
terrain footprint and spatial layout are substantially enlarged.

## Version and tools

- Blender **5.2.3 LTS**, EEVEE (`BLENDER_EEVEE`).
- Blender MCP was not reachable in this environment; every operation was executed
  through verified headless Blender Python (`blender -b --factory-startup
  --python ...`).
- The v1 and v2 projects were backed up before v3 work. No original file was
  overwritten.

## Five ecological zones

### A — Cottage & Garden (left / rear)

The blue-roof cottage remains at the left-rear, now on a much larger lawn shelf.
The terrain stretch gives it a wide front yard, clearer separation from the hill
and a longer path to the beach. Two soft bush groups and two flower clusters were
added to the west garden. The roof silhouette is unobstructed.

### B — Waterfall & Lagoon (centre / rear)

The rocky hill and waterfall remain the central landmark, enlarged with the real
terrain. The waterfall mesh, foam and splash were rebuilt at the new scale; the
lagoon water and rim were enlarged with the terrain. The lagoon sits directly at
the cascade base.

### C — Lighthouse & Cliff (right / rear)

The red-and-white lighthouse now sits on a large connected headland rather than a
separate islet. The former islet terrain was stretched with the main island
(1.25× / 1.20×) and joined by a grass-and-rock **isthmus** at the rear, while the
arched wooden bridge still crosses the front inlet. The platform has more grass
and room around the tower; the original tower, lantern, fence and bridge are
preserved.

### D — Large Beach & Recreation (front / left)

The beach is the largest beneficiary of the expansion: a wide cream crescent with
open negative space. The umbrella and both loungers were regrouped into one
recreation pocket, leaving broad clear sand around them. The vacationer, capybara
and crab occupy separate clear spots; the turtle swims in the shallow water at the
front-right shoreline. Shells, path stones and the existing signpost/surfboard/
sandcastle remain.

### E — Pier & Marina (front / right)

The pier group was shifted inward to the new shoreline and the sailboat placed at
the pier head, fully visible. The fisherman stands on the deck. Crates and the pier
lantern remain; the surrounding water is clear of land.

## Terrain and underside

- The real terrain (main island + lighthouse islet) was stretched **X 1.25, Y
  1.20** about the island centre, producing a **1.50× core land area** without
  simply scaling props. Heights are unchanged, so the beach, lawn and hill keep
  their established profiles but gain usable surface.
- A new **isthmus** connects the lighthouse headland at the rear. It is built from
  grass and rock sides, with two bushes, two rocks and two stepping stones.
- A new **tapered underside** (16.45 × 14.83 × 6.10 m) was built below the ocean
  surface to keep the landmass structurally coherent. The established opaque
  ocean presentation hides it in the main render.
- Existing shore boulders, hill rocks and vegetation were repositioned with the
  terrain so they stay on their slopes.

## Shoreline and water

- The v2 apron and cyan shallow ring were removed entirely, including its shallow
  water, foam, terrace, rocks, ripples, waterfall foam, path stones and lily-pad
  duplicates.
- New coastline foam follows the new waterline. A **thin** shallow strip (0.38 m)
  uses `MAT_SHALLOW`; the outer strip uses the actual ocean material, so it blends
  into the ocean without a hard ring.
- Ocean depth gradient was recentred and stretched (`LENGTH / 20.5`) to match the
  larger footprint. The subtle noise mottling and soft reflection from v2 remain.
- Lagoon foam, lily pads and six ripple lozenges were rebuilt at the new scale.
- Waterfall foam and splash were rebuilt at the scaled sheet position.

## Animals

Exactly four named animal assets live in the new **ANIMALS** collection:

| Name | Position | Detail |
| --- | --- | --- |
| `Animal_Capybara` | open beach `(1.20, -6.20)` | scale 1.05, pink flower at the ear |
| `Animal_SeaTurtle` | shallow water at the front-right shoreline | scale 0.95, foam splashes |
| `Animal_Crab` | open sand `(-2.40, -6.90)` | scale 1.22 |
| `Animal_Parrot` | cottage roof ridge | scale 1.18, red/yellow/blue |

The three seagulls remain as ambient scenery in `12_ANIMALS`; they are not part of
the four-character cast.

## Human characters

- `CHAR_BeachVisitor` stands on the open beach at `(2.65, -5.35)`, scale 1.10.
- `CHAR_Fisherman` stands on the pier at `(7.08, -5.74, 0.565)`, scale 1.10, with
  the fishing rod as a child prop.
- No additional humans.

## Lighting and camera

- Sun: 3.5 W/m², 8° angular size, warm white, rotation 31° / −40°.
- Fill area 340 W at `(12, -13, 12)`, rim 130 W at `(-11, 9, 10)`.
- World sky tint `#A9DDF0` at strength 0.74.
- Standard view transform, exposure 0.
- Orthographic `CAM_Diorama`, `ortho_scale 24.3`, target `(2.40, -1.20, 2.00)`,
  camera at target + `(3.5, -16.2, 14.9)` — the original 3/4 angle, refitted to the
  larger island. The frame contains the full beach, pier, boat, headland and both
  characters.

## Render and performance

- Final: 1600 × 1600, 128 TAA samples, EEVEE, ~8.8 s on the build machine.
- Terrain preview: 1100 × 1100, 64 samples.
- Blockout: 960 × 960, 32 samples, clay (non-destructive slot replacement).
- Scene: 242 objects, 237 mesh objects, 198 mesh datablocks, 20,841 vertices,
  33,776 triangles, 59 materials.
- No external textures, volumetrics, fluid simulation or heavy modifiers.

## Verification

- Mandatory blockout rendered and inspected before details; it visibly shows the
  larger landmass and five-zone spacing.
- Final scene reopened from `tropico_mini_island_v3.blend` and checked: camera,
  EEVEE, 1600 preset, 16 original collections + `ANIMALS`, four animal names, two
  humans, real land expansion, flat shading, no empty material faces and triangle
  budget. **27/27 checks passed.**
- Proof render from the reopened file: `renders/v3_validation_render.png`.
- Full log: `documentation/v3_validation.txt`.
