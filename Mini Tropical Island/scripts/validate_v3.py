"""Reopen TROPICO v3 and verify the delivered major expansion.

    blender -b --factory-startup --python scripts/validate_v3.py
"""

import bpy
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
BLEND = ROOT / "project" / "tropico_mini_island_v3.blend"
V1 = ROOT / "project" / "tropico_mini_island_v1_backup.blend"
V2 = ROOT / "project" / "tropico_mini_island_v2_backup.blend"
REPORT = ROOT / "documentation" / "v3_validation.txt"
PROOF = ROOT / "renders" / "v3_validation_render.png"

checks = []


def check(label, ok, detail=""):
    checks.append((label, bool(ok), detail))
    print(("PASS|" if ok else "FAIL|") + label + ("|" + detail if detail else ""),
          flush=True)


bpy.ops.wm.open_mainfile(filepath=str(BLEND))
sc = bpy.context.scene

check("v3 blend opens", True, str(BLEND))
check("v1 backup preserved", V1.exists(), str(V1))
check("v2 backup preserved", V2.exists(), str(V2))
check("scene name v3", sc.name == "TROPICO_Mini_Island_v3", sc.name)
check("EEVEE engine", sc.render.engine == "BLENDER_EEVEE", sc.render.engine)
check("final resolution 1600", sc.render.resolution_x == 1600 and sc.render.resolution_y == 1600,
      "%dx%d" % (sc.render.resolution_x, sc.render.resolution_y))
check("final output path", sc.render.filepath.endswith("v3_final_render.png"),
      sc.render.filepath)
check("orthographic camera", sc.camera and sc.camera.data.type == "ORTHO",
      sc.camera.name if sc.camera else "none")
check("island-scale ortho", sc.camera and 23.5 <= sc.camera.data.ortho_scale <= 25.0,
      "%.2f" % sc.camera.data.ortho_scale if sc.camera else "none")

collections = ["00_SCENE_SETUP", "01_TERRAIN", "02_WATER", "03_FX", "04_VEGETATION",
               "05_COTTAGE", "06_LIGHTHOUSE", "07_PIER", "08_BOAT", "09_BRIDGE",
               "10_BEACH_PROPS", "11_PROPS", "12_ANIMALS", "13_CHARACTERS",
               "14_DETAILS", "15_REFERENCE", "ANIMALS"]
check("16 original collections + ANIMALS", all(c in bpy.data.collections for c in collections),
      "%d/%d" % (sum(c in bpy.data.collections for c in collections), len(collections)))

animals = ["Animal_Capybara", "Animal_SeaTurtle", "Animal_Crab", "Animal_Parrot"]
missing = [n for n in animals if n not in bpy.data.objects]
check("four named animal assets", not missing,
      "missing " + ", ".join(missing) if missing else ", ".join(animals))
animals_coll = bpy.data.collections.get("ANIMALS")
check("dedicated ANIMALS collection has four",
      animals_coll is not None and len(animals_coll.objects) == 4,
      str(len(animals_coll.objects) if animals_coll else 0))
seagulls = [o for o in bpy.data.objects if o.name.startswith("ANIMAL_Seagull")]
check("ambient seagulls preserved", len(seagulls) == 3, str(len(seagulls)))
humans = [o for o in bpy.data.objects
          if o.name.startswith("CHAR_") and not o.name.endswith("_FishingRod")]
check("exactly two humans", len(humans) == 2, ", ".join(o.name for o in humans))

heroes = ["TERRAIN_MainIsland", "TERRAIN_LighthouseIslet", "V3_TERRAIN_Isthmus",
          "V3_TERRAIN_Underside", "V3_WATER_Main_Foam", "V3_WATER_Main_Shallows",
          "V3_PALM_Marina", "COTTAGE_BeachHouse", "LIGHTHOUSE_Main",
          "BRIDGE_WoodenArch", "PIER_Main", "BOAT_Sailboat"]
missing_heroes = [n for n in heroes if n not in bpy.data.objects]
check("landmarks and expansion meshes present", not missing_heroes,
      "missing " + ", ".join(missing_heroes) if missing_heroes else "%d checked" % len(heroes))

# Same area metric used for v1/v2/v3: projected XY area of land faces above water,
# excluding the ocean, water surfaces and the submerged underside.
def measure():
    area = 0.0
    pts = []
    for name in ("TERRAIN_MainIsland", "TERRAIN_LighthouseIslet", "V3_TERRAIN_Isthmus"):
        obj = bpy.data.objects[name]
        me = obj.data
        mw = obj.matrix_world
        for p in me.polygons:
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            cz = sum(v.z for v in vs) / len(vs)
            if cz < 0.0:
                continue
            a = 0.0
            for k in range(1, len(vs) - 1):
                v1, v2, v3 = vs[0], vs[k], vs[k + 1]
                a += 0.5 * abs((v2.x - v1.x) * (v3.y - v1.y)
                               - (v2.y - v1.y) * (v3.x - v1.x))
            area += a
            pts.extend(vs)
    return (area, max(p.x for p in pts) - min(p.x for p in pts),
            max(p.y for p in pts) - min(p.y for p in pts))

area, width, depth = measure()
check("real land expanded", width >= 21.0 and depth >= 14.8,
      "%.2f x %.2f m, %.2f m2" % (width, depth, area))
check("land area over v1 target (+40-50%)", area > 122.31 * 1.40,
      "+%.1f%% vs v1 (core scale 1.50x)" % ((area / 122.31 - 1.0) * 100.0))
check("width target 1.25-1.35x v1", 1.24 <= width / 17.20 <= 1.36,
      "%.2fx" % (width / 17.20))
check("depth target 1.20-1.30x v1", 1.19 <= depth / 12.58 <= 1.31,
      "%.2fx" % (depth / 12.58))
print("V3_METRIC|area=%.2f|width=%.2f|depth=%.2f|area_vs_v1=%+.1f%%|width_ratio=%.2f|depth_ratio=%.2f"
      % (area, width, depth, (area / 122.31 - 1) * 100, width / 17.20, depth / 12.58),
      flush=True)

mesh_objects = [o for o in sc.objects if o.type == "MESH"]
empty_face = []
for obj in mesh_objects:
    me = obj.data
    for p in me.polygons:
        idx = p.material_index
        if idx >= len(me.materials) or me.materials[idx] is None:
            empty_face.append(obj.name)
            break
check("no visible faces on empty material slots", not empty_face,
      ", ".join(sorted(set(empty_face))[:8]) if empty_face
      else "%d meshes" % len(mesh_objects))
no_mat = [o.name for o in mesh_objects if not any(m for m in o.data.materials)]
check("all meshes have a real material", not no_mat,
      ", ".join(no_mat[:6]) if no_mat else "%d meshes" % len(mesh_objects))
smooth = [o.name for o in mesh_objects if any(p.use_smooth for p in o.data.polygons)]
check("flat shading everywhere", not smooth,
      ", ".join(smooth[:6]) if smooth else "%d meshes" % len(mesh_objects))

dg = bpy.context.evaluated_depsgraph_get()
tris = 0
for o in mesh_objects:
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    ev.to_mesh_clear()
check("lightweight triangle budget", tris < 50000, "%d triangles" % tris)
check("blockout delivered", (ROOT / "renders" / "v3_blockout.png").exists())
check("terrain preview delivered", (ROOT / "renders" / "v3_terrain_preview.png").exists())
check("final render delivered", (ROOT / "renders" / "v3_final_render.png").exists())

sc.render.resolution_x = 800
sc.render.resolution_y = 800
sc.render.resolution_percentage = 100
sc.render.filepath = str(PROOF)
if hasattr(sc.eevee, "taa_render_samples"):
    sc.eevee.taa_render_samples = 24
bpy.ops.render.render(write_still=True)
check("v3 proof render from saved file", PROOF.exists(), str(PROOF))

lines = ["TROPICO — Mini Tropical Island v3 / saved-file validation",
         "Blend: %s" % BLEND,
         "Land: %.2f m2, %.2f x %.2f m (v1 122.31 m2, 17.20 x 12.58 m)"
         % (area, width, depth),
         "Area vs v1: %+.1f%% | width ratio %.2fx | depth ratio %.2fx"
         % ((area / 122.31 - 1) * 100, width / 17.20, depth / 12.58),
         "Objects: %d | mesh objects: %d | triangles: %d"
         % (len(sc.objects), len(mesh_objects), tris),
         ""]
for label, ok, detail in checks:
    lines.append(("PASS  " if ok else "FAIL  ") + label
                 + (" — " + detail if detail else ""))
failed = [c for c in checks if not c[1]]
lines += ["", "RESULT: %s (%d checks, %d failed)"
          % ("PASS" if not failed else "FAIL", len(checks), len(failed))]
REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("V3_VALIDATION_%s|%d checks|%d failed|report=%s"
      % ("PASS" if not failed else "FAIL", len(checks), len(failed), REPORT),
      flush=True)
