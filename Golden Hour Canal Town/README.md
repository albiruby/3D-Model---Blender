# Golden Hour Canal Town

A low-rise, one-to-two-storey Mediterranean canal district in late-afternoon light, opening
onto rolling green hills. A cobbled square with a tiered stone fountain, a stone-edged canal
with arched footbridges and rowboats, café terraces, a bakery, flower and fruit stalls, brass
lanterns, and about a hundred residents. Built from an empty file by Python and
rendered with Cycles in **Blender 5.2.3 LTS**.

![Hero view](renders/01_hero.png)

## Deliverables

| Item | Path |
|---|---|
| Scene | `golden_hour_canal_town.blend` (textures packed) |
| Ten 1920 × 1080 renders | `renders/` |
| Build and render scripts | `scripts/` |
| Generated texture atlases | `textures/` |

| # | View | # | View |
|---|---|---|---|
| 01 | Hero overview of the square and canal | 06 | Fruit stalls |
| 02 | Fountain, children and pigeons at eye level | 07 | Canal steps with caustics |
| 03 | Bakery shopfront | 08 | Rooftops and chimney smoke |
| 04 | Waterline under the bridge, algae and fireflies | 09 | Quayside cafés and cyclist |
| 05 | Café terrace under string lights | 10 | High view toward the sun |

## Rebuild and render

```bash
blender -b --python scripts/build_town.py                                   # about a minute
blender -b golden_hour_canal_town.blend --python scripts/render_views.py    # all ten views
blender -b golden_hour_canal_town.blend --python scripts/render_views.py -- --only 01,04 --samples 128
```

`gt_textures.py` regenerates `textures/` and is the only script that needs Pillow. It is not
required for a rebuild.

## Where each technique lives

| Technique | Implementation |
|---|---|
| Displacement mapping | Adaptive subdivision with true displacement on the ground, canal walls and fountain (`gt_ground.py`) |
| Fractal trees | Recursive branching generator for town and garden trees (`gt_nature.py`) |
| Alpha masking | Leaf, petal and ivy cards cut from `foliage` atlas alpha: balcony boxes, vines, bouquets |
| Procedural textures | Plaster, timber, crates, bridge stone and masonry are node-based noise and Voronoi |
| Tile colour variation | A random tint per roof tile instance, plus per-stone variation on cobbles and masonry |
| Texture splatting | Moss, damp earth, grass and dirt blended into the cobbles along curbs and banks |
| Edge wear | Bevel-node edge masks on stone and painted timber |
| Decal projection | Ground stencils projected from empties; faded shop signs, chalk menus and sill grime as fitted decals |
| Interior mapping | Shop and house windows are single quads that ray-trace a virtual room in the shader |
| PBR | Principled materials throughout, with metallic, roughness and coat values per surface |
| Subsurface scattering | Awnings, petals, leaves, fruit and skin; thin leaves add translucency |
| Emissive | Lantern flames, string bulbs, lit rooms, fireflies |
| Ambient occlusion | AO nodes for grime in stone recesses, plus an AO pass multiplied in the compositor |
| Planar reflection | Flat canal and fountain surfaces, ray-traced rather than captured by a probe |
| Flow map distortion | Canal ripples advected along a flow direction with two blended phases |
| Caustics | Procedural caustic web on the shallow bed by the canal steps |
| Bioluminescence | Very faint blue-cyan algae at the waterline under the main bridge |
| Particle system | Dust motes, fountain droplets and mist, and chimney smoke, placed by script as point instances and volumes |
| Soft shadows | A 1.6° sun disc, so penumbrae widen with distance as PCSS imitates |
| Volumetric lighting | Thin scattering air over the town and denser pockets by the arches |
| Atmospheric scattering | Gold-to-lavender sky and distance haze that picks up the sky colour |
| Bloom | Compositor glare on lanterns, windows and highlights |

## Notes and limits

- The scene is a still. Water, smoke and particles are posed for one frame, not simulated.
- Caustics are a shader pattern, not photon-traced light.
- People are stylised figures made for street and overview distance, not close-up portraits.
- Shop signs are invented Italian trade words; no real business is shown.
- The scene is set up for Cycles. EEVEE has not been tested successfully with it, and the true
  displacement and bevel-based edge wear rely on Cycles features.
- The haze is an emission visible to camera rays only. Its materials have emission sampling
  switched off; turning it on makes render start-up many times slower.
