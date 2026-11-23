# TROPICO v3 — Asset inventory

Procedural low-poly scene assembled from the existing asset library and expanded
terrain. Totals read from the saved `tropico_mini_island_v3.blend`.

## Scene totals

| Metric | Value |
| --- | ---: |
| Objects | 242 |
| Mesh objects | 237 |
| Mesh datablocks | 198 (linked duplicates remain) |
| Vertices | 20,841 |
| Triangles | 33,776 |
| Materials | 59 |
| Collections | 17 (16 original + `ANIMALS`) |

## Collections

| Collection | Objects | Purpose |
| --- | ---: | --- |
| `00_SCENE_SETUP` | 5 | Sun, area fill, area rim, ortho camera, target empty |
| `01_TERRAIN` | 34 | Main island, lighthouse headland, isthmus, underside, shoreline/hill boulders, waterfall rocks |
| `02_WATER` | 16 | Ocean, lagoon, bridge inlet, shoreline foam, thin shallow shelf, lagoon foam, turtle splash, ripples |
| `03_FX` | 12 | Waterfall sheet, foam fan, three rebuilt foam ribbons, three splashes |
| `04_VEGETATION` | 71 | 5 palms, bushes, flowers, grass, monstera, shore plants |
| `05_COTTAGE` | 1 | Joined blue-roof beach cottage |
| `06_LIGHTHOUSE` | 28 | Lighthouse, landing/platform pieces, stair steps, posts and handrails |
| `07_PIER` | 4 | Pier, two landing steps, fishing net |
| `08_BOAT` | 2 | Sailboat and rebuilt mooring rope |
| `09_BRIDGE` | 6 | Arched bridge, four steps, stone abutment |
| `10_BEACH_PROPS` | 4 | Umbrella, two loungers, surfboard |
| `11_PROPS` | 4 | Signpost, lantern, crate, sandcastle |
| `12_ANIMALS` | 3 | Ambient seagulls only |
| `13_CHARACTERS` | 3 | Beach visitor, fisherman, fishing rod child |
| `14_DETAILS` | 44 | Path stones, shells, coconuts, starfish, lily pads, capybara flower, isthmus stones |
| `15_REFERENCE` | 1 | Hidden reference plate (non-rendering) |
| `ANIMALS` | 4 | The four required character animals |

## Landmarks

| Asset | Object | Approx. size | Notes |
| --- | --- | --- | --- |
| Main island | `TERRAIN_MainIsland` | 16.9 × 15.8 m above-water footprint | Stretched real terrain; beach, lawn, hill |
| Lighthouse headland | `TERRAIN_LighthouseIslet` | 7.7 × 7.3 m base | Enlarged and connected to the mainland |
| Isthmus | `V3_TERRAIN_Isthmus` | 3.40 × 3.02 × 1.40 m | Rear land connection, grass/rock |
| Underside | `V3_TERRAIN_Underside` | 16.45 × 14.83 × 6.10 m | Tapered submerged rock body |
| Cottage | `COTTAGE_BeachHouse` | 3.8 × 4.8 × 3.8 m | Blue roof, striped awning, porch, chimney |
| Lighthouse | `LIGHTHOUSE_Main` | 5.68 m tall, 0.88 m base | Red/white bands, gallery, lantern, red roof, fence |
| Bridge | `BRIDGE_WoodenArch` | 3.24 × 1.20 × 2.19 m | Arched deck, rails, approach steps |
| Pier | `PIER_Main` | 6.1 × 2.6 m | Deck, rails, lantern, crate access |
| Sailboat | `BOAT_Sailboat` | 3.3 × 1.6 × 3.9 m | White/blue hull, mast, sails, flag |
| Waterfall | `FX_Waterfall` | 4.05 m drop | Enlarged sheet with rebuilt foam |

## Animals

| Name | Position | Scale | Geometry / accessory |
| --- | --- | ---: | --- |
| `Animal_Capybara` | `(1.20, -6.20)` | 1.05 | Rounded brown body, short legs, muzzle, ears, pink ear flower |
| `Animal_SeaTurtle` | front-right shallow water | 0.95 | Green shell, head, four flippers, three foam splashes |
| `Animal_Crab` | `(-2.40, -6.90)` | 1.22 | Orange-red body, claws, eye stalks, six legs |
| `Animal_Parrot` | cottage roof ridge `(-4.13, 0.12, 4.21)` | 1.18 | Red body, yellow chest, blue wings, curved beak, tail |

The three `ANIMAL_Seagull_*` remain ambient birds in `12_ANIMALS` and are not part
of the four-character cast.

## Humans

| Name | Position | Scale |
| --- | --- | ---: |
| `CHAR_BeachVisitor` | `(2.65, -5.35)` on the beach | 1.10 |
| `CHAR_Fisherman` | `(7.08, -5.74, 0.565)` on the pier | 1.10 |

## v3-specific additions

- `V3_TERRAIN_Isthmus` — connected grass/rock saddle, with two bushes, two rocks
  and two stepping stones.
- `V3_TERRAIN_Underside` — large faceted tapered rock body below the ocean.
- `V3_WATER_Main_Foam`, `V3_WATER_Main_Shallows` — thin new shoreline treatment.
- `V3_WATER_Islet_Foam/Shallows` were intentionally omitted; the headland is a
  rocky cliff, not a beach ring.
- `V3_PALM_Marina` — fifth palm, framing the marina/bridge side.
- `V3_DETAIL_PathStone_*` — 15 path stones connecting cottage → beach → bridge.
- `V3_FLOWERS_WestGarden_*`, `V3_BUSH_WestGarden_*` — west garden framing.
- Rebuilt `V3_FX_FallFoam_*`, `V3_FX_FallSplash_*`, `V3_WATER_LagoonFoam_*`,
  `V3_WATER_Ripple_*` at the expanded scale.

## Materials

All flat Principled materials, no textures or HDRIs. 59 materials including:

- Water: `MAT_OCEAN` gradient, `MAT_LAGOON`, `MAT_SHALLOW`, `MAT_FOAM`.
- Land: `MAT_SAND`, `MAT_SAND_LIGHT`, `MAT_SAND_WET`, three grass tones, four rock tones.
- Architecture: `MAT_ROOF_BLUE`, `MAT_LIGHTHOUSE_RED`, `MAT_IVORY`, `MAT_TEAL`, `MAT_GLASS`.
- Timber: `MAT_WOOD`, `MAT_WOOD_LIGHT`, `MAT_WOOD_DARK`, `MAT_WOOD_PALE`.
- Vegetation: palm greens, leaf greens, pink/red/yellow flowers.
- Animals/people: capybara, crab, turtle shell/skin, skin, coral, navy, khaki.
- v3 additions: `MAT_V3_EARTH` for the underside.

## Shared geometry

Mesh datablocks are shared for repeated low-cost assets (bush templates, grass
clumps, linked seagulls, lounger B, shells). 237 mesh objects use 198 mesh
datablocks. No high-density sculpting or expensive modifiers.
