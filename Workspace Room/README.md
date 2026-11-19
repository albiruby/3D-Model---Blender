# Workspace Room

A quiet home-office corner: a large window with venetian blinds, a floating oak
shelf, and a black steel desk with a drawer pedestal, monitor, keyboard, mouse, task
lamp, speaker, pen cup and two plants. Built as pure geometry in Blender — no image
textures — and rendered in two passes: a grey clay pass to judge form and proportion,
then a flat-colour pass for the final look.

![Main view](renders/color/01_main_view_color.png)

## Contents

```
blend/workspace_room.blend          clay scene, neutral grey material
blend/workspace_room_color.blend    final colour scene (saved before rendering)
renders/clay/*.png                  6 clay renders, 1600 x 1200
renders/color/*.png                 6 colour renders, 1600 x 1200
scripts/build_room.py               one-shot procedural build + render script
reference/reference_room.webp       photo reference the layout was matched against
```

## Cameras

| # | Shot | What it shows |
|:-:|------|---------------|
| 01 | `main_view` | three-quarter hero view across the room |
| 02 | `front` | straight-on elevation of the desk wall |
| 03 | `from_door` | entry view, chair in the foreground |
| 04 | `from_window` | looking back across the desk toward the door |
| 05 | `desk_closeup` | monitor, lamp, speaker and desk accessories |
| 06 | `top_down` | plan view of the whole corner |

## Build

```bash
blender -b --python scripts/build_room.py
```

The script starts from an empty file, builds the whole room, assigns the flat colour
palette and the lighting rig, saves `workspace_room_color.blend`, then renders the six
cameras. The clay pass in `renders/clay/` comes from the same geometry rendered with
the neutral clay material before the palette was applied; `workspace_room.blend` is
that clay state.

## Render settings

- Cycles, GPU (OptiX), 96 samples + OpenImageDenoise
- 1600 x 1200, AgX view transform
- Area light outside the window, soft ceiling bounce, warm task lamp, low sun through
  the blinds

## Notes

- Everything is modelled to real-world scale: 2.70 m ceiling, 0.75 m desk height.
- There are no image textures anywhere. Colour comes from solid Principled BSDF
  materials, and all detail — blinds, keycaps, chair mesh, leaves — is geometry.
- The chair back is a real perforated lattice (a grid converted with a Wireframe
  modifier) rather than a texture with an alpha map.
