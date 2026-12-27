# Delfshaven Winter Canal

A historic Dutch canal harbour on a snowy winter night, inspired by Historisch Delfshaven in
Rotterdam. Brick canal houses with stepped, bell, spout and neck gables, an arched brick bridge
with bicycles, moored wooden sailboats, a café pergola under string lights and a tower mill.
Built from an empty file by Python and rendered with EEVEE.

![Quay and café](renders/1_dermaga_kafe.png)

## Deliverables

| Item | Path |
|---|---|
| Scene with five cameras | `delfshaven_winter_canal.blend` |
| Five 1920 × 1280 renders | `renders/` |
| Build, render and check scripts | `scripts/` |
| Generated tileable textures | `textures/` |

The `.blend` reads its images from `textures/`, so keep both in the same folder.

| # | View | Camera |
|---|---|---|
| 1 | Quay and café | `Cam_1_quay_cafe` |
| 2 | Bicycles on the bridge | `Cam_2_bridge_bicycles` |
| 3 | Café side street | `Cam_3_cafe_street` |
| 4 | Windmill and sailboat | `Cam_4_windmill` |
| 5 | Aerial | `Cam_5_aerial` |

829 objects, about 2.8 M triangles in the scene from 628 k unique ones (houses, trees, boats and
furniture are instanced).

## Rebuild and render

Run from this folder:

```bash
blender -b --python scripts/scene.py -- delfshaven_winter_canal.blend
blender -b --python scripts/render.py -- delfshaven_winter_canal.blend Cam_1_quay_cafe out.png 1920 40
blender -b --python scripts/check.py -- delfshaven_winter_canal.blend
```

`textures.py` regenerates `textures/` and is the only script that needs Pillow. `check.py` reports
objects that float, sink into the ground or intersect.

## Notes and limits

- The `.blend` was built and test-rendered with Blender 5.2.3 LTS. The five renders were made from
  the same scene in Blender 5.3.1.
- Snow cover and haze are shader nodes. They need baking before export to a game engine, and an
  export has not been tested.
- Water reflections are screen-space, so they are thin in the aerial view.
- Light snowfall sits in its own `Snowfall` collection. Hide it to switch it off.
- There are no people in the scene.
