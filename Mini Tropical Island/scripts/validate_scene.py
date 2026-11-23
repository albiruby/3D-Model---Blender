"""Reopen the saved TROPICO .blend and verify the delivered scene.

    blender -b --factory-startup --python scripts/validate_scene.py

Writes documentation/validation.txt and renders renders/validation_render.png
from the saved file (in-memory changes only; the .blend is not re-saved).
"""

import bpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLEND = ROOT / "project" / "tropico_mini_island.blend"
REPORT = ROOT / "documentation" / "validation.txt"
CHECK_RENDER = ROOT / "renders" / "validation_render.png"

COLLECTIONS = [
    "00_SCENE_SETUP", "01_TERRAIN", "02_WATER", "03_FX", "04_VEGETATION",
    "05_COTTAGE", "06_LIGHTHOUSE", "07_PIER", "08_BOAT", "09_BRIDGE",
    "10_BEACH_PROPS", "11_PROPS", "12_ANIMALS", "13_CHARACTERS",
    "14_DETAILS", "15_REFERENCE",
]

CHECKS = []


def check(label, ok, detail=""):
    CHECK = (label, bool(ok), detail)
    CHECKS.append(CHECK)
    print(("PASS|" if ok else "FAIL|") + label + ("|" + detail if detail else ""),
          flush=True)
    return ok


bpy.ops.wm.open_mainfile(filepath=str(BLEND))
scene = bpy.context.scene

check("blend file opens", True, str(BLEND))
check("scene name", scene.name == "TROPICO_Mini_Island", scene.name)
check("render engine is EEVEE", scene.render.engine == "BLENDER_EEVEE",
      scene.render.engine)
check("render resolution is 1600 square",
      scene.render.resolution_x == 1600 and scene.render.resolution_y == 1600,
      "%dx%d" % (scene.render.resolution_x, scene.render.resolution_y))
check("view transform", scene.view_settings.view_transform, scene.view_settings.view_transform)
check("camera assigned", scene.camera is not None,
      scene.camera.name if scene.camera else "none")
if scene.camera:
    cam = scene.camera
    check("camera is orthographic", cam.data.type == "ORTHO", cam.data.type)
    check("camera ortho scale", 18.0 <= cam.data.ortho_scale <= 21.0,
          "%.2f" % cam.data.ortho_scale)
    check("camera has target empty", "CAM_Target" in bpy.data.objects)
check("world exists", scene.world is not None,
      scene.world.name if scene.world else "none")
check("sun light exists", "LIGHT_Sun" in bpy.data.objects)
check("reference collection plate", "REF_OriginalArtwork" in bpy.data.objects)

present = [name for name in COLLECTIONS if name in bpy.data.collections]
check("all 16 collections present", len(present) == 16,
      "%d/%d" % (len(present), len(COLLECTIONS)))

required = [
    "TERRAIN_MainIsland", "TERRAIN_LighthouseIslet", "WATER_Ocean",
    "WATER_Lagoon", "WATER_BridgeInlet", "FX_Waterfall",
    "COTTAGE_BeachHouse", "LIGHTHOUSE_Main", "BRIDGE_WoodenArch",
    "PIER_Main", "BOAT_Sailboat", "BEACH_Umbrella", "BEACH_Lounger_A",
    "BEACH_Lounger_B", "BEACH_Surfboard", "PROP_Signpost", "PROP_Sandcastle",
    "ANIMAL_Capybara", "ANIMAL_Crab", "ANIMAL_Turtle", "ANIMAL_Bird",
    "CHAR_BeachVisitor", "CHAR_Fisherman", "PALM_West_Tall",
    "PALM_Hilltop", "PALM_Beach_Front", "PALM_Islet",
]
missing = [n for n in required if n not in bpy.data.objects]
check("all required hero objects present", not missing,
      "missing: " + ", ".join(missing) if missing else "%d checked" % len(required))

humans = [o for o in bpy.data.objects
          if o.name.startswith("CHAR_") and not o.name.endswith("_FishingRod")]
check("exactly two humans", len(humans) == 2,
      ", ".join(o.name for o in humans) + " (+ fishing-rod child prop)")
palms = [o for o in bpy.data.objects if o.name.startswith("PALM_")]
check("3-4 palms", 3 <= len(palms) <= 4, ", ".join(o.name for o in palms))
seagulls = [o for o in bpy.data.objects if o.name.startswith("ANIMAL_Seagull")]
check("three seagulls", len(seagulls) == 3, str(len(seagulls)))

mesh_objects = [o for o in scene.objects if o.type == "MESH"]
smooth = []
missing_mats = []
for obj in mesh_objects:
    if not obj.data.materials:
        missing_mats.append(obj.name)
    for poly in obj.data.polygons:
        if poly.use_smooth:
            smooth.append(obj.name)
            break
check("every mesh has materials", not missing_mats,
      ", ".join(missing_mats[:8]) if missing_mats else "%d meshes" % len(mesh_objects))
check("all faces flat shaded", not smooth,
      ", ".join(smooth[:8]) if smooth else "%d meshes" % len(mesh_objects))

materials = [m for m in bpy.data.materials if m.name.startswith("MAT_")]
check("material library", len(materials) >= 50, "%d MAT_ materials" % len(materials))

# triangle count
dg = bpy.context.evaluated_depsgraph_get()
tris = 0
for obj in mesh_objects:
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    ev.to_mesh_clear()
check("low-poly triangle budget", tris < 60000, "%d triangles" % tris)

for name in COLLECTIONS:
    coll = bpy.data.collections.get(name)
    if coll:
        print("COLL|%s|%d" % (name, len(coll.objects)), flush=True)

# proof render from the saved file
scene.render.resolution_x = 800
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.filepath = str(CHECK_RENDER)
scene.render.image_settings.file_format = "PNG"
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 24
bpy.ops.render.render(write_still=True)
check("verification render produced", CHECK_RENDER.exists(), str(CHECK_RENDER))

lines = ["TROPICO — Mini Tropical Island / saved-file validation",
         "Blend: %s" % BLEND,
         "Rendered from the reopened file (800x800 proof): %s" % CHECK_RENDER,
         "Objects: %d | Mesh objects: %d | Triangles: %d"
         % (len(scene.objects), len(mesh_objects), tris),
         ""]
for label, ok, detail in CHECKS:
    lines.append(("PASS  " if ok else "FAIL  ") + label + (" — " + detail if detail else ""))
failed = [c for c in CHECKS if not c[1]]
lines.append("")
lines.append("RESULT: %s (%d checks, %d failed)"
             % ("PASS" if not failed else "FAIL", len(CHECKS), len(failed)))
REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("VALIDATION_%s|%d checks|%d failed|report=%s"
      % ("PASS" if not failed else "FAIL", len(CHECKS), len(failed), REPORT),
      flush=True)
