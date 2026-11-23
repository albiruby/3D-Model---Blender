# TROPICO — Mini Tropical Island

Low-poly tropical island diorama built entirely with Blender Python. The current
version is **v3: Major Island Expansion**.

![Final v3 render](renders/v3_final_render.png)

## v3 at a glance

- **Core land area: 183.47 m² — 1.50× v1 (+50.0%).**
- **Total measured land: 193.34 m² (+58.1% vs v1)**, including the new connected
  lighthouse isthmus.
- **21.50 × 15.09 m** above-water footprint (width **1.25×**, depth **1.20×** v1).
- Real terrain grew; no cyan-ring/camera-only illusion.
- Five zones: Cottage & Garden, Waterfall & Lagoon, Lighthouse & Cliff, Large
  Beach & Recreation, Pier & Marina.
- Four named animals in a dedicated `ANIMALS` collection: capybara, sea turtle,
  crab, parrot. Two humans preserved.
- 242 objects, 237 mesh objects, 33,776 triangles, 59 materials.
- EEVEE, 1600 × 1600 final, 128 samples.

## v3 deliverables

| Path | Description |
| --- | --- |
| `project/tropico_mini_island_v3.blend` | Final saved v3 scene |
| `project/tropico_mini_island_v1_backup.blend` | Original v1 checkpoint |
| `project/tropico_mini_island_v2_backup.blend` | v2 checkpoint |
| `renders/v3_blockout.png` | Mandatory landmass blockout, pre-detail |
| `renders/v3_terrain_preview.png` | 1100 terrain/scene preview |
| `renders/v3_final_render.png` | Final 1600 × 1600 render |
| `renders/v3_validation_render.png` | 800 proof rendered from the reopened file |
| `documentation/v3_measurement_report.md` | v1/v2/v3 land measurements |
| `documentation/v3_scene_notes.md` | Zones, terrain, water, lighting, camera |
| `documentation/v3_asset_inventory.md` | Collections, assets, animals, materials |
| `documentation/v3_change_log.md` | v2→v3 changes and verification |
| `documentation/v3_validation.txt` | 27-point saved-file validation |
| `scripts/expansion_v3.py` | Terrain expansion, layout, coast, isthmus, underside, blockout |
| `scripts/refinement_v3.py` | Animals, humans, details, preview and final render |
| `scripts/validate_v3.py` | Reopens and verifies the v3 project |
| `scripts/build_scene.py` | Original v1 scene generator, preserved for history |

## Reproduce / verify

```powershell
$blender = "D:\Steam\steamapps\common\Blender\blender.exe"
$root = "D:\Tes Animasi-Motion-Blender\Mini Tropical Island"

& $blender -b --factory-startup --python "$root\scripts\expansion_v3.py"
& $blender -b --factory-startup --python "$root\scripts\refinement_v3.py"
& $blender -b --factory-startup --python "$root\scripts\validate_v3.py"
```

`expansion_v3.py` starts from the v2 project, removes the rejected v2 apron,
expands the real terrain, connects the lighthouse headland, renders the blockout
and saves the working scene. `refinement_v3.py` adds the animal cast, humans,
details and final presentation, then saves `tropico_mini_island_v3.blend`.

Blender **5.2.3 LTS** / EEVEE. Blender MCP was unavailable in this environment;
everything was executed through verified headless Blender Python and then checked
by reopening the saved project.

## Earlier versions

v1 and v2 remain untouched in the backups above. The v1 asset library
(`scripts/assets.py`, `scripts/materials.py`) is reused throughout v3, preserving
the cottage, lighthouse, waterfall, bridge, pier, boat and low-poly art direction.
