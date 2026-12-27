"""blender -b --python scripts/build.py -- out.blend : builds the whole scene, five cameras and their ink"""
import sys,os
if '--' in sys.argv: sys.argv=sys.argv[sys.argv.index('--'):]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *; import terrain,pyramid,sky
st=sys.argv[2] if len(sys.argv)>2 else 'gsdi'
for c in('01_Terrain','02_Hero_Pyramids','03_Carved_Stone_Gate','04_Scarab_Desert_Walker','05_Hovering_Drones','06_Cosmic_Sky_And_Lighting','07_Ink_Outlines'): coll(c)
import gate; gate.materials(); terrain.build('Glyph_Panel'); pyramid.build()
if 'g' in st: gate.build()
if 's' in st: import scarab; scarab.build()
if 'd' in st: import drones; drones.build()
sky.build()
import glow; glow.build(st)
if 'i' in st: import ink; ink.build()
for i in bpy.data.images:
    if i.source=='FILE' and not i.packed_file: i.pack()
tr=sum(len(o.data.loops)-2*len(o.data.polygons) for o in S().objects if o.type=='MESH'); print('OBJECTS',len(S().objects),'TRIS',tr)
if 'i' in st: import views; views.add()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]),compress=True)
bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
