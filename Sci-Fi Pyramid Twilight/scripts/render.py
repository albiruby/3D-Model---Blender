"""blender -b --python scripts/render.py -- file.blend Camera_name out.png width samples : shows the ink made for that camera"""
import bpy,sys,os,time
if '--' in sys.argv: sys.argv=sys.argv[sys.argv.index('--'):]
f,c,o,w,n=sys.argv[1:6]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f)); s=bpy.context.scene; s.camera=bpy.data.objects[c]; k='Ink_Outlines'+('' if '35mm' in c else c.replace('Camera',''))
for q in bpy.data.objects:
    if q.name.startswith('Ink_Outlines'): q.hide_render=q.hide_viewport=(q.name!=k)
s.render.resolution_x=int(w); s.render.resolution_y=int(int(w)*9/16); s.eevee.taa_render_samples=int(n); s.render.filepath=os.path.abspath(o); s.render.image_settings.file_format='PNG'; t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',round(time.time()-t,1))
