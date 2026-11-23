"""Reopen TROPICO v2 and verify the delivered refinement.

    blender -b --factory-startup --python scripts/validate_v2.py
"""

import bpy
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
BLEND = ROOT / "project" / "tropico_mini_island_v2.blend"
BACKUP = ROOT / "project" / "tropico_mini_island_v1_backup.blend"
REPORT = ROOT / "documentation" / "v2_validation.txt"
PROOF = ROOT / "renders" / "v2_validation_render.png"

checks = []


def check(label, ok, detail=""):
    checks.append((label, bool(ok), detail))
    print(("PASS|" if ok else "FAIL|") + label + ("|" + detail if detail else ""),
          flush=True)
    return ok


bpy.ops.wm.open_mainfile(filepath=str(BLEND))
sc = bpy.context.scene

check("v2 blend opens", True, str(BLEND))
check("v1 backup preserved", BACKUP.exists(), str(BACKUP))
check("scene name v2", sc.name == "TROPICO_Mini_Island_v2", sc.name)
check("EEVEE engine", sc.render.engine == "BLENDER_EEVEE", sc.render.engine)
check("final resolution 1600", sc.render.resolution_x == 1600 and sc.render.resolution_y == 1600,
      "%dx%d" % (sc.render.resolution_x, sc.render.resolution_y))
check("final output path", sc.render.filepath.endswith("v2_final_render.png"),
      sc.render.filepath)
check("orthographic camera", sc.camera and sc.camera.data.type == "ORTHO",
      sc.camera.name if sc.camera else "none")
check("ortho scale", sc.camera and 20.5 <= sc.camera.data.ortho_scale <= 21.5,
      "%.2f" % sc.camera.data.ortho_scale if sc.camera else "none")

collections = ["00_SCENE_SETUP", "01_TERRAIN", "02_WATER", "03_FX", "04_VEGETATION",
               "05_COTTAGE", "06_LIGHTHOUSE", "07_PIER", "08_BOAT", "09_BRIDGE",
               "10_BEACH_PROPS", "11_PROPS", "12_ANIMALS", "13_CHARACTERS",
               "14_DETAILS", "15_REFERENCE"]
check("16 collections preserved", all(c in bpy.data.collections for c in collections),
      "%d/16" % sum(c in bpy.data.collections for c in collections))

heroes = ["V2_TERRAIN_ShoreApron", "V2_WATER_ShoreFoam", "V2_WATER_Shallows",
          "V2_TERRAIN_IsletTerrace", "V2_FX_FallFoam_Center",
          "ANIMAL_Parrot", "DETAIL_CapybaraFlower"]
missing = [n for n in heroes if n not in bpy.data.objects]
check("v2 expansions and details present", not missing,
      "missing " + ", ".join(missing) if missing else "%d checked" % len(heroes))

animals = ["ANIMAL_Capybara", "ANIMAL_Turtle", "ANIMAL_Crab", "ANIMAL_Parrot"]
missing_animals = [n for n in animals if n not in bpy.data.objects]
check("four animal characters", not missing_animals,
      "missing " + ", ".join(missing_animals) if missing_animals else ", ".join(animals))
check("old generic bird removed", "ANIMAL_Bird" not in bpy.data.objects)
seagulls = [o for o in bpy.data.objects if o.name.startswith("ANIMAL_Seagull")]
check("ambient seagulls preserved", len(seagulls) == 3, str(len(seagulls)))

humans = [o for o in bpy.data.objects
          if o.name.startswith("CHAR_") and not o.name.endswith("_FishingRod")]
check("exactly two humans", len(humans) == 2,
      ", ".join(o.name for o in humans))

# Island footprint (waterline and full terrain+apron)
foam = bpy.data.objects["V2_WATER_ShoreFoam"]
pts = [foam.matrix_world @ v.co for v in foam.data.vertices]
ww = max(p.x for p in pts) - min(p.x for p in pts)
wd = max(p.y for p in pts) - min(p.y for p in pts)
all_pts = list(pts)
for name in ("TERRAIN_MainIsland", "V2_TERRAIN_ShoreApron"):
    obj = bpy.data.objects[name]
    all_pts.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
tw = max(p.x for p in all_pts) - min(p.x for p in all_pts)
td = max(p.y for p in all_pts) - min(p.y for p in all_pts)
old_w = 12.29
old_d = 12.71
area = (ww / old_w) * (wd / old_d) - 1.0
check("island waterline expanded", ww > 13.2 and wd > 13.9,
      "%.2f x %.2f m" % (ww, wd))
check("surface area increase 20-30%", 0.20 <= area <= 0.30,
      "+%.1f%%" % (area * 100))
print("V2_METRIC|waterline=%.2fx%.2f|terrain_apron=%.2fx%.2f|area=+%.1f%%|props=%s"
      % (ww, wd, tw, td, area * 100, sc.get("v2_area_increase_pct")), flush=True)

mesh_objects = [o for o in sc.objects if o.type == "MESH"]
smooth = [o.name for o in mesh_objects if any(p.use_smooth for p in o.data.polygons)]
check("flat shading everywhere", not smooth,
      ", ".join(smooth[:6]) if smooth else "%d meshes" % len(mesh_objects))
no_mat = [o.name for o in mesh_objects if not o.data.materials]
check("all meshes have materials", not no_mat,
      ", ".join(no_mat[:6]) if no_mat else "%d meshes" % len(mesh_objects))

dg = bpy.context.evaluated_depsgraph_get()
tris = 0
for o in mesh_objects:
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    ev.to_mesh_clear()
check("lightweight triangle budget", tris < 45000, "%d triangles" % tris)
check("final render exists", (ROOT / "renders" / "v2_final_render.png").exists(),
      str(ROOT / "renders" / "v2_final_render.png"))

# proof render from the reopened file
sc.render.resolution_x = 800
sc.render.resolution_y = 800
sc.render.resolution_percentage = 100
sc.render.filepath = str(PROOF)
if hasattr(sc.eevee, "taa_render_samples"):
    sc.eevee.taa_render_samples = 24
bpy.ops.render.render(write_still=True)
check("v2 proof render from saved file", PROOF.exists(), str(PROOF))

lines = ["TROPICO — Mini Tropical Island v2 / saved-file validation",
         "Blend: %s" % BLEND,
         "Proof render: %s" % PROOF,
         "Waterline: %.2f x %.2f m (v1 12.29 x 12.71) | +%.1f%% area"
         % (ww, wd, area * 100),
         "Terrain + apron extents: %.2f x %.2f m" % (tw, td),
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
print("V2_VALIDATION_%s|%d checks|%d failed|report=%s"
      % ("PASS" if not failed else "FAIL", len(checks), len(failed), REPORT),
      flush=True)
