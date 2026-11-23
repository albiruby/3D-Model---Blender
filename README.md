# 3D Model — Blender

Eight complete procedural Blender productions, built end-to-end in **Blender 5.2.3 LTS**
with the Blender Python API / Blender MCP bridge. No external asset packs, no image
planes, no pre-rendered backgrounds — the geometry, materials, lighting, cameras and
animation are all built in Blender.

The newest entry is [TROPICO - Mini Tropical Island](Mini%20Tropical%20Island), a
low-poly tropical diorama rebuilt as a major v3 expansion. Alongside it are two
interior studies modelled from photo references: the
[Kamar Kerjaku](Kamar%20Kerjaku) bedroom-corner office and the
[Workspace Room](Workspace%20Room) home office, both built as pure geometry with no
image textures at all.

## Latest

[![TROPICO - Mini Tropical Island](covers/tropico-mini-island.png)](Mini%20Tropical%20Island)

**TROPICO - Mini Tropical Island** is the newest production: a low-poly island
diorama rebuilt as a major v3 expansion with **193.34 m² of measured land**,
21.50 x 15.09 m footprint, five environmental zones, four named animals and a
connected lighthouse headland. EEVEE, 1600 x 1600.

The previous latest entry is the [Kamar Kerjaku](Kamar%20Kerjaku) interior study.

[![Kamar Kerjaku](covers/kamar-kerjaku.png)](Kamar%20Kerjaku)

**Kamar Kerjaku** is a bedroom-corner study rebuilt from a single reference photo as
pure geometry: 546 objects and not one image texture. The twenty blind slats, the 103
keys on the keyboard, the perforated chair back and the trailing pothos are all
modelled, and a low sun rakes through the blinds onto the floor and the bed. Eight
Cycles cameras at 1920 × 1080.

New alongside it is the [Workspace Room](Workspace%20Room) home office, rendered in a
grey clay pass and a flat-colour pass at 1600 × 1200.

## Selected captures

| | |
|:--:|:--:|
| [![Abyssal Living City](covers/abyssal-living-city.png)](Abyssal%20Living%20City) | [![Giant Energy Reactor](covers/giant-energy-reactor.png)](Giant%20Energy%20Reactor) |
| [![Neon Ritual](covers/neon-ritual.png)](Neon%20Ritual) | [![Tropical Island Civilization](covers/tropical-island-civilization.png)](Tropical%20Island%20Civilization) |
| [![Workspace Room](covers/workspace-room.png)](Workspace%20Room) | [![Kamar Kerjaku](covers/kamar-kerjaku.png)](Kamar%20Kerjaku) |

The covers are curated 1200 × 800 gallery cards in [`covers/`](covers). Full
render sets stay inside each project folder.

## Projects

### [TROPICO - Mini Tropical Island](Mini%20Tropical%20Island)

A low-poly tropical island diorama rebuilt as a major v3 expansion. The real
terrain grows to a **193.34 m²** total landmass (183.47 m² core, exactly 1.50x v1)
across five zones: Cottage & Garden, Waterfall & Lagoon, Lighthouse & Cliff,
Large Beach & Recreation, and Pier & Marina. The lighthouse headland is connected
by a real grass/rock isthmus; four named animals live in a dedicated `ANIMALS`
collection. EEVEE, 1600 x 1600.

- 242 objects, 237 mesh objects, 33,776 triangles, 59 materials
- Deliverables: v1/v2/v3 `.blend`, full render set, expansion/refinement/validation
  scripts, measurement report, scene notes, asset inventory, change log
- v3 verification: 27/27 checks after reopening the saved project

### [Kamar Kerjaku](Kamar%20Kerjaku)

A bedroom-corner study rebuilt from a single reference photo, in pure geometry. No
image textures: the 20 tilted blind slats, the 103 keys, the perforated chair back
and the trailing pothos are all modelled. A low sun rakes through the blinds and
prints stripes on the floor and the bed. Cycles, AgX, 1920 × 1080.

- 546 objects, 8 cameras, 7 build modules
- Deliverables: `.blend`, 8 final PNGs, 8 preview PNGs, build scripts
- Chair back is a real 38 × 46 wire lattice, not an alpha texture

### [Workspace Room](Workspace%20Room)

A home-office corner modelled to a photo reference and rendered in two passes: a grey
clay pass to judge form, then a flat-colour pass. Window with venetian blinds, a
floating oak shelf, a black steel desk with drawer pedestal, monitor, task lamp,
speaker, plants and a waste bin. Cycles, 1600 x 1200.

- 6 cameras × 2 passes: clay and colour
- Deliverables: two `.blend` files, 12 PNGs, one build script
- No image textures; all detail is geometry

### [Abyssal Living City](Abyssal%20Living%20City)

Static underwater civilization: a domed abyssal city on a procedural seabed, with a
high street, districts, coral, kelp, fauna, figures, submarines, signal towers and a
foreground shelf. EEVEE, AgX, 1920 × 1920 hero render.

- 789 objects · 3.05 M triangles · 13 cameras · 18 lights
- Deliverables: `.blend`, final PNG, build script, project notes
- Renders and checkpoints are included.

### [Giant Energy Reactor](Giant%20Energy%20Reactor)

A giant hard-surface energy reactor: luminous core, energy shell, containment rings,
structural frame, stacks and chamber. EEVEE, AgX, 1920 × 1920 hero render.

- 695 objects · 57.7 k triangles
- Deliverables: `.blend`, final PNG, `build_reactor.py`, project notes

### [Neon Ritual](Neon%20Ritual)

A 15-second vertical 3D event advertisement for an underground electronic experience.
A chrome ribbon sculpture, a three-ring orbital structure, a gothic-industrial
cathedral, custom blackletter typography, a rain-wet stage, volumetric light, original
synthesized audio and eight camera shots. The on-screen title is **NEON RITUAL**.

- 717 objects · 304.6 k triangles · 8 cameras · 80 lights
- 1080 × 1920 · 30 fps · 450 frames · 15.0 s
- H.264 High / AAC 192 kb/s MP4
- Deliverables: `.blend`, final MP4, build/animation/render scripts, audio WAVs,
  HD preview stills, production notes
- The 450 PNG intermediate frames (`Neon Ritual/frames/`) are intentionally not
  versioned; the final MP4 is included.

### [Tropical Island Civilization](Tropical%20Island%20Civilization)

A static miniature tropical island town: procedural terrain and ocean, palms and
vegetation, ten building archetypes, people, animals, vehicles, boats, harbour and
farm. Includes a final render plus fast and HQ orbit review videos.

- Deliverables: `.blend`, final PNG, orbit MP4s, modular build scripts, project notes

### [Paradise After Dark](Paradise%20After%20Dark)

A 15-second tropical futurism festival courtyard: a white organic lotus pavilion with
pearl ribs and iridescent glass, a central stage/LED wall, a turquoise lagoon with
caustics and stepping stones, a rock waterfall, and layered palms, monstera, banana,
bird of paradise, heliconia and croton. One continuous 15 s camera orbit from the
pool to the stage. EEVEE, AgX, 1920 × 1080, 30 fps.

- 691 objects · 33 materials · 19 mm camera · 15 s / 450 frames
- 1920 × 1080 · 30 fps · H.264 High MP4, silent
- EEVEE animation recipe: 16 samples, screen-space raytracing, sun-only shadows;
  450 frames rendered in 13m 12s
- Deliverables: `.blend` (still + 15 s), final MP4, poster, two hero stills, build/
  animation/render scripts, project notes
- The planar reflection probe is for stills only; it is disabled for the animation
  because re-baking it per frame costs about 10×.

## Repository notes

- Each project folder is self-contained: `.blend`, source scripts, notes and renders.
- `*.blend1` Blender backups and `__pycache__`/`*.pyc` files are excluded.
- `Neon Ritual/frames/` is excluded because it is a regenerable 817 MB PNG sequence;
  `NEON_RITUAL_FINAL.mp4` is the delivered video.
- `Paradise After Dark/visual reference/` and the local benchmark/diagnostic renders
  are excluded; the final MP4, poster, stills, `.blend` files and pipeline scripts
  are included.
- `Paradise After Dark/PARADISE_AFTER_DARK_15s.mp4` is a silent 15 s H.264 cut.
- Event details in Neon Ritual are intentionally placeholders, not a real event.
- Selected covers are in `covers/`; full render sets are in each project folder.

## Requirements

- Blender 5.2.3 LTS (EEVEE + Cycles)
- Python 3.13 (bundled with Blender)
- ffmpeg only if re-encoding the Neon Ritual video; the Paradise After Dark MP4 is
  encoded directly by Blender.

The project notes in each folder document the exact scene structure, materials,
lighting, camera setup, render settings and known limitations.
