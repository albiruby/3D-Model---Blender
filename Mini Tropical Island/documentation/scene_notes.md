# TROPICO — Mini Tropical Island

Production notes for the low-poly tropical island diorama. Built entirely with
Blender Python; no external models, textures, HDRIs or simulations.

- **Blend:** `project/tropico_mini_island.blend`
- **Final render:** `renders/final_render.png` (1600 × 1600, EEVEE)
- **Preview:** `renders/preview_render.png` (960 × 960)
- **Blockout:** `renders/blockout_preview.png` (960 × 960, clay pass)
- **Validation:** `documentation/validation.txt` + `renders/validation_render.png`
- **Reference:** `documentation/reference.png`

## Art direction

A compact collectible diorama rather than a naturalistic island. Faceted
terrain, flat shading everywhere, bright tropical daylight, turquoise water,
warm cream sand and saturated architectural accents. The palette is deliberately
limited (58 `MAT_` materials) and every material is a flat Principled colour.
Silhouettes are kept clean and readable at thumbnail size; detail is concentrated
in the cottage, lighthouse, bridge, pier and beach props.

## Composition

| Element | Position / notes |
| --- | --- |
| Cottage | `(-3.8, 0.9)`, flattened lawn shelf at ~1.0 m, rotated 23° |
| Lighthouse islet | centre `(8.05, 2.45)`, plateau at 2.0 m |
| Lighthouse | 5.68 m tower on the plateau; top ≈ 7.7 m |
| Waterfall hill | ridge around `(0.6, 2.4)`, peak ≈ 4.1 m |
| Waterfall | lip `(1.55, 1.42, 4.10)` → plunge pool `(2.05, -0.78, 0.05)` |
| Lagoon | centre `(1.7, -1.6)`, radius 2.3 m |
| Bridge | `(4.98, 1.38, 1.0)`, rotation 21.5°, crossing a carved sea inlet |
| Islet stairs | curved timber flight from the bridge landing around the south face |
| Pier | root `(3.9, -4.3)`, heading −20°; sailboat at `(10.05, -4.85)` |
| Umbrella + loungers | `(-0.45, -4.35)`, loungers at `(-1.85, -4.55)` and `(0.72, -4.30)` |
| Beach props | signpost, surfboard, sandcastle, crate, shells, starfish, coconut |
| Palms | west tall, hilltop, beach front, islet (4 total) |
| Humans | beach visitor `(1.05, -3.55)`; fisherman on the pier |

The beach crescent occupies the foreground, the rocky hill and lagoon sit at
the centre, and the lighthouse islet balances the right side. Seagulls are
placed in the upper-left negative space.

## Camera and framing

- Orthographic camera `CAM_Diorama`, target `(1.60, -1.00, 1.95)`.
- Camera location = target + `(3.5, -16.2, 14.9)` → about 42° downward, 12°
  azimuth, 3/4 isometric view.
- `ortho_scale = 19.6`; clip 0.1–200 m.
- Empty `CAM_Target` marks the framing point for future adjustments.

## Lighting and render

- Sun `LIGHT_Sun`: 3.2 W/m², 10° angular size (soft shadows), warm white.
- Area fill `(10, -11, 10)`, 320 W, 12 m, cool sky tint.
- Area rim `(-9, 7, 8)`, 120 W, 9 m.
- `WORLD_TropicalSky` background strength 0.80, tinted from the ocean palette.
- EEVEE (`BLENDER_EEVEE`), 128 TAA samples for the final, 64 for preview,
  20 for blockout; ray tracing, fast GI and shadows enabled.
- Standard view transform, exposure 0, gamma 1, PNG RGB 8-bit.
- Final render: 1600 × 1600, ~14 s on the build machine.

## Terrain and water construction

- Main island: radial heightfield, 44 angular segments × 10 rings, with lobed
  coastline, ridge/waterfall gaussian, carved lagoon bowl, cottage shelf,
  bridge landing and a carved north–south inlet under the bridge.
- Islet: 30-segment radial mesh with a 1.28 m plateau, steep rock face, lower
  bridge ledge and a curved stair flight.
- Face materials are selected from height, radial `u`, normal steepness and a
  seeded random pick: wet sand → sand → grass → rock, with moss on high ledges.
- Ocean: flat 64-segment disc, radial depth gradient driven by object
  coordinates (`LENGTH / 15.5`) through a colour ramp:
  `#6FE8DC → #5EDFD8 → #1BB2C5 → #086180`.
- Lagoon: irregular disc at z = 0.055, plus a carved bridge inlet water strip.
- Foam: a ribbon following the procedurally solved waterline, foam fans at the
  waterfall base, lagoon-edge patches, and small hand-placed ripple lozenges.
- Waterfall: tapered ribbon mesh with foam edge strips, a rock lip above and a
  splash fan below. No transparency or refraction; all water is opaque.

## Reproducing the scene

Blender 5.2.3 LTS (Steam install used here):

```powershell
$blender = "D:\Steam\steamapps\common\Blender\blender.exe"
$root = "D:\Tes Animasi-Motion-Blender\Mini Tropical Island"

& $blender -b --factory-startup --python "$root\scripts\build_scene.py" -- --mode blockout
& $blender -b --factory-startup --python "$root\scripts\build_scene.py" -- --mode preview
& $blender -b --factory-startup --python "$root\scripts\build_scene.py" -- --mode final
& $blender -b --factory-startup --python "$root\scripts\validate_scene.py"
```

`blockout` uses a clay override on all non-water geometry and does not save the
`.blend`. `preview` and `final` rebuild the scene, render and save the `.blend`.
`validate_scene.py` reopens the saved file, checks the delivered scene and
renders an 800 × 800 proof image without re-saving.

## Verification summary

The saved `.blend` was reopened headlessly and passed **22/22 checks**:

- EEVEE engine, 1600 × 1600 render preset, Standard view transform.
- Orthographic camera assigned, ortho scale 19.6, target empty present.
- World, sun and reference plate present.
- All 16 required collections present; 27 hero objects found.
- Exactly 2 humans (`CHAR_BeachVisitor`, `CHAR_Fisherman`; the fishing rod is a
  child prop), 4 palms, 3 seagulls.
- 216 mesh objects, every mesh has materials, every face flat shaded.
- 58 `MAT_` materials (including the hidden reference plate material), 30,082 triangles — comfortably low-poly.
- Verification render produced from the reopened file.

Full log: `documentation/validation.txt`.

## Known simplifications

- The reference is 3:2; the deliverable is a square 1:1 diorama, so the
  surrounding ocean margin is larger at the top and bottom.
- Water is opaque and stylised; there are no caustics, refraction or volumetrics.
- Characters and animals are miniature low-poly props with simplified faces.
- The bridge inlet and lagoon are carved to serve the composition, not a
  hydrologically consistent coastline.
- The reference artwork stays in `15_REFERENCE` as a hidden, non-rendering plate.
