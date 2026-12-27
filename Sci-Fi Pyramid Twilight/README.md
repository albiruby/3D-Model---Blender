# Sci-Fi Pyramid Twilight

A cel-shaded desert at twilight: a stepped sandstone pyramid with a hovering gold capstone on a
turquoise energy core, crane drones carrying stone blocks, a carved stone ring gate filled with an
amber and blue spiral starfield, and a bronze scarab-shaped walker with six mechanical legs.
Built from an empty file by Python and rendered with EEVEE.

![Main camera](renders/1_kamera_utama.png)

## Deliverables

| Item | Path |
|---|---|
| Scene with five cameras | `sci_fi_pyramid_twilight.blend` |
| Five 2560 × 1440 renders | `renders/` |
| Build, render and check scripts | `scripts/` |
| Generated glyph texture (also packed in the `.blend`) | `textures/` |

| # | View | Camera |
|---|---|---|
| 1 | Main view, 35 mm | `Camera_35mm_16x9` |
| 2 | Stone gate | `Camera_View_2_Gate` |
| 3 | Scarab walker, low angle | `Camera_View_3_Scarab_Low` |
| 4 | Pyramid and drones | `Camera_View_4_Pyramid_Drones` |
| 5 | Aerial | `Camera_View_5_Aerial` |

Real-world metric scale, about 420 k triangles, objects grouped in seven named collections.

## Rebuild and render

Run from this folder:

```bash
blender -b --python scripts/build.py -- sci_fi_pyramid_twilight.blend
blender -b --python scripts/render.py -- sci_fi_pyramid_twilight.blend Camera_35mm_16x9 out.png 2560 48
blender -b --python scripts/check.py -- sci_fi_pyramid_twilight.blend
```

`glyphs.py` runs only when `textures/glyph_strip.png` is missing, and is the only script that needs
Pillow. `check.py` lists how each grounded object meets the sand.

## Notes and limits

- Built and rendered with Blender 5.2.3 LTS through its Python module. Opening the file in the
  desktop app has not been tested.
- Materials are toon shaded with Shader to RGB, so they only work in EEVEE.
- Ink outlines are Grease Pencil Line Art, computed per camera. Each camera has its own
  `Ink_Outlines` object in `07_Ink_Outlines`, and only the main one is visible by default.
  `render.py` switches to the right one. A new camera needs its own ink: add it to `views.py`.
- The starfield in the gate rotates with the timeline.
- There are no characters in the scene.
