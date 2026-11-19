# Kamar Kerjaku

A bedroom-corner study, rebuilt from a single reference photo as pure geometry in
Blender 5.2. No image textures anywhere: every colour is a solid Principled BSDF, and
every detail — the venetian blinds, the 103 keys on the keyboard, the perforated chair
back, the trailing pothos — is modelled.

![Hero view](render/hero.png)

## What is in the room

| Area | Contents |
|------|----------|
| Shell | 3.70 x 4.40 m room, 2.75 m ceiling, 6 x 7 tiled floor with grout gaps, baseboard |
| Window wall | 1.75 x 1.74 m window, black frame, 20 tilted blind slats, ladder tapes, wand, sill |
| Back wall | Floating oak shelf with hidden bracket, trailing pothos in a white pot, five books, a mecha figure, a black storage box |
| Desk | 2.30 m oak top on a black steel trestle, 4-drawer pedestal, cable tray |
| On the desk | 32" monitor on a tilted stand, six-row keyboard with 102 keycaps plus a spacebar, mouse on a desk mat, articulated task lamp, bookshelf speaker, pen cup with six pens, potted plant |
| Chair | Mesh-back task chair: real wire lattice panel, cushion, armrests, gas lift, 5-star base, ten caster wheels |
| Room | Door with casing, lever handle and lock, waste bin, bed corner with duvet and pillows |
| Outside | Emissive sky plane and foliage mass behind the blinds, excluded from shadow rays so daylight still reaches the room |

## Shots

| File | Camera |
|------|--------|
| `render/hero.png` | three-quarter from the door, the frame that matches the reference |
| `render/front.png` | straight-on elevation of the desk wall |
| `render/window.png` | from the corner looking at the window and the bed |
| `render/door.png` | from the desk looking at the door |
| `render/desk.png` | desk close-up: monitor, keyboard, lamp |
| `render/chair.png` | chair close-up: lattice back and base |
| `render/shelf.png` | shelf close-up: plant, books, figure, box |
| `render/birdseye.png` | high three-quarter overview |

## Contents

```
kamar-kerja.blend        the scene, all collections, cameras and lights
build.py                 build orchestrator: modules, mirror, lighting, cameras, render
b_lib.py                 mesh/material/shading/render helpers
m_room.py                walls, floor, ceiling, window + blinds, door, bed
m_desk.py                desk, pedestal, monitor, keyboard, mouse, lamp, speaker, plants
m_chair.py               task chair
m_shelf.py               shelf, books, trailing plant, mecha, storage box
m_props.py               waste bin, cable tray
render/*.png             8 final renders, 1920 x 1080
preview/*.png            8 fast check renders, 720 x 405
```

## Build and render

```bash
cd kamar-kerja

# geometry only, saves kamar-kerja.blend
blender -b --factory-startup --python build.py

# quick checks at 720 x 405 / 40 samples
blender -b --factory-startup --python build.py -- --preview

# final 1920 x 1080 / 180 samples
blender -b --factory-startup --python build.py -- --final

# a subset
blender -b --factory-startup --python build.py -- --final --shots hero,desk
```

## How it is built

- **Modules, then one mirror.** Everything is modelled with the window on the -X wall,
  then `mirror_x()` reflects the whole build about the room centre line so the window
  lands on the left of frame, matching the photo.
- **Real geometry for detail.** Blind slats are 20 separate tilted boards. The chair
  back is a 38 x 46 grid run through a Wireframe modifier, so it is an actual lattice.
  Leaves are pointed, cupped mesh blades rather than ellipsoids.
- **Lighting.** An area light outside the window, a soft fill from the room opening, a
  ceiling bounce, a warm point light in the lamp shade, and a low sun that rakes
  through the blinds and prints stripes on the floor and the bed.

## Render settings

- Cycles, GPU (OptiX on RTX 3050), 180 samples + OpenImageDenoise
- 1920 x 1080, AgX, Medium High Contrast, exposure -0.10
- Adaptive sampling, persistent data, 8 bounces / 6 transmission

## Notes

- Colours are deliberately flat per material; there are no UV maps and no image
  textures in the file.
- The screen is a solid dark violet rather than a wallpaper image.
- The sky and foliage planes behind the window have shadow visibility disabled, which
  is what lets the sun pass through the blinds instead of being blocked by the backdrop.
