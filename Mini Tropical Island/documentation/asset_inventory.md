# Asset inventory — TROPICO Mini Tropical Island

Procedural low-poly library, all authored in `scripts/assets.py` and placed by
`scripts/build_scene.py`. Every asset is a joined mesh based at Z = 0 with its
front facing −Y unless noted.

## Scene totals (saved `.blend`)

| Metric | Value |
| --- | --- |
| Objects | 221 |
| Mesh datablocks | 177 (shared by linked duplicates) |
| Vertices | 18,554 |
| Triangles | 30,082 |
| `MAT_` materials | 58 (all materials in the file, including the hidden reference plate) |
| Collections | 16 |
| Render | EEVEE, 1600 × 1600, 128 TAA samples |

## Collections

| Collection | Objects | Contents |
| --- | ---: | --- |
| `00_SCENE_SETUP` | 5 | Sun, area fill, area rim, orthographic camera, camera target empty |
| `01_TERRAIN` | 30 | Main island, lighthouse islet, 23 shoreline/offshore boulders, 5 waterfall rocks |
| `02_WATER` | 16 | Ocean, lagoon, bridge inlet, shoreline foam ribbon, 8 ripple lozenges, 4 lagoon foam patches |
| `03_FX` | 24 | Waterfall sheet, 18 foam ribbon cylinders, 4 splash blobs, foam fan |
| `04_VEGETATION` | 64 | 4 palms, 26 bushes (3 templates + 23 linked), 10 flower clusters, 12 grass clumps, 7 monstera, 5 shore plants |
| `05_COTTAGE` | 1 | Joined beach cottage with porch, awning, windows, chimney |
| `06_LIGHTHOUSE` | 28 | Lighthouse, stone landing slab, 9 timber steps, 9 stair posts, 8 handrail segments |
| `07_PIER` | 4 | Pier deck/railings, 2 landing steps, fishing net |
| `08_BOAT` | 2 | Sailboat, mooring rope to the pier |
| `09_BRIDGE` | 6 | Arched bridge, 4 approach steps, stone abutment |
| `10_BEACH_PROPS` | 4 | Umbrella, 2 loungers, surfboard |
| `11_PROPS` | 4 | Signpost, lantern, crate, sandcastle |
| `12_ANIMALS` | 7 | Capybara, crab, turtle, standing bird, 3 seagulls |
| `13_CHARACTERS` | 3 | Beach visitor, fisherman, fishing rod (child prop) |
| `14_DETAILS` | 22 | 6 path stones, 2 starfish, 3 shells, 3 coconuts, 7 lily pads, 1 lily flower |
| `15_REFERENCE` | 1 | Hidden reference image plate (non-rendering, at z = −28) |

## Hero assets

| Asset | Object name | Approx. size | Notes |
| --- | --- | --- | --- |
| Beach cottage | `COTTAGE_BeachHouse` | 3.3 × 2.7 × 3.5 m | Blue gable roof, red/white striped awning, porch, chimney, shutters, window boxes, plaque; scaled 1.06 |
| Lighthouse | `LIGHTHOUSE_Main` | 5.68 m tall, 0.88 m base radius | Five tapered bands, gallery railing, lantern room, red roof, weather vane, timber plateau fence; on 2.0 m islet |
| Lighthouse islet | `TERRAIN_LighthouseIslet` | 2.95 m base radius | Rock cone with 1.28 m grassy plateau and lower bridge ledge |
| Arched bridge | `BRIDGE_WoodenArch` | 2.6 × 1.2 m, deck at 1.0 m | Curved timber deck, posts, handrails; stone abutment on the main-island side |
| Pier | `PIER_Main` | 6.4 m long | Deck planks, rails, posts, root lantern; two beach steps |
| Sailboat | `BOAT_Sailboat` | 2.6 × 1.1 × 3.2 m | White/blue hull, mast, boom, two-tone sails, flag, fenders; scaled 1.25 |
| Waterfall | `FX_Waterfall` | 4.05 m drop | Tapered sheet, 18 foam edge strips, rock lip, splash fan and 4 splash blobs |
| Umbrella | `BEACH_Umbrella` | 2.3 m tall | Red/white 12-panel canopy, pole, base; scaled 1.12 |
| Loungers | `BEACH_Lounger_A/B` | 1.6 m long | Timber frame, blue/white striped cushion; B is a linked duplicate |
| Surfboard | `BEACH_Surfboard` | 1.7 m | White deck, red centre stripe, blue fin |
| Signpost | `PROP_Signpost` | 1.9 m | Two arrow boards, white painted marks, post cap; scaled 1.28 |
| Sandcastle | `PROP_Sandcastle` | 0.9 m | Four towers, battlements, spire, coral flag |
| Humans | `CHAR_BeachVisitor`, `CHAR_Fisherman` | 1.8 m | Low-poly beach visitor waving; fisherman holding a rod with line |

## Vegetation

- **Palms (4):** `PALM_West_Tall` (−6.55, −2.05), `PALM_Hilltop` (−1.05, 3.30),
  `PALM_Beach_Front` (−5.35, −3.55), `PALM_Islet` (8.95, 3.15). Heights
  3.1–4.9 m with varied lean, faceted trunks and 9-frond canopies.
- **Bushes (26):** three template meshes (seed 220–222) linked across 23
  instances; faceted icosphere clusters in three greens.
- **Flowers (10 clusters):** pink, red and yellow five-petal blooms with leaves,
  placed around the cottage, lagoon bank, waterfall base, islet and beach.
- **Grass (12):** one 7-blade clump template plus 11 linked copies.
- **Monstera (7):** broad fan leaves; cottage garden, lagoon banks and hill.
- **Shore plants (5):** spiky fan palms at the waterline.

## Animals

| Asset | Object | Notes |
| --- | --- | --- |
| Capybara | `ANIMAL_Capybara` | Rounded body, head, ears, legs; seated on the cottage porch lawn |
| Crab | `ANIMAL_Crab` | Red body, claws, eyes, eight legs |
| Turtle | `ANIMAL_Turtle` | Domed faceted shell, head, four flippers |
| Standing bird | `ANIMAL_Bird` | White body, beak, legs, tail |
| Seagulls | `ANIMAL_Seagull_1/2/3` | Flying gulls; 1 template + 2 linked copies |

## Small props and details

- Fishing net leaning at the pier root, wooden crate near the pier, coconut
  shells under the palms, scallop shells on the sand, two orange starfish,
  six stepping stones from the cottage to the beach.
- Seven lily pads and one pink lily flower in the lagoon.
- Shoreline foam ribbon, four lagoon foam patches, eight subtle ripple strokes.

## Materials

All materials are flat Principled BSDFs with sRGB hex colours converted to linear.
No textures, normal maps or HDRIs.

| Family | Key colours |
| --- | --- |
| Water | deep `#086180`, ocean `#1BB2C5`, light `#5EDFD8`, shallow `#6FE8DC`, lagoon `#3FCAC8`, foam `#F7FBF6` |
| Land | sand `#F0D79E`, sand light `#F8E6B6`, sand wet `#D6B87E`, grass `#4D9B50`, grass light `#68B85A`, grass dark `#367B3D` |
| Rock | rock `#6F6C78`, light `#8D8894`, dark `#4E4C58`, warm `#7C6A5F` |
| Timber | wood `#95613E`, light `#B57A4F`, dark `#6C432A`, pale `#C99A64` |
| Architecture | roof `#4A97D0`, lighthouse red `#D94E45`, ivory `#F4E8CF`, glass `#1D4653`, lantern `#FFD98A` |
| Vegetation | palm `#77B84E`, leaf `#4D9B50`, dark leaf `#2F7439`, flowers pink `#F26D92`, red `#E8494B`, yellow `#F6C94B` |
| Life | skin `#E9B58E`, coral `#F07A5F`, navy `#27405C`, capybara `#8A5A3B`, crab `#E4573F`, turtle `#4F6B4A` |
| Boat | sail `#F6F2E6`, sail blue `#317FC4`, hull white `#F2EEE2` |

## Linked duplicates

Mesh data is shared for repeated low-cost assets to keep the file small:
bush templates (3 meshes, 26 objects), grass template (1 mesh, 12 objects),
lounger B, seagull 2/3, shells B/C, and the palm builder uses separate meshes
for silhouette variety. Total mesh datablocks: 177 for 221 objects.
