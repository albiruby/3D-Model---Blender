"""blender -b --python render.py -- file.blend camera out.png width samples [exposure]"""
import bpy,sys,time,os
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]   # works with `blender -b --python x.py -- args` and with the bpy module
f,c,o,w,n=ARGS[:5]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f)); s=bpy.context.scene; 
if ':' in c:
    from mathutils import Vector
    a,b,l=c.split(':'); a=Vector(map(float,a.split(',')));b=Vector(map(float,b.split(','))); cd=bpy.data.cameras.new('t');cd.lens=float(l);co=bpy.data.objects.new('t',cd);co.location=a;co.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(co);s.camera=co
else: s.camera=bpy.data.objects[c]
s.render.resolution_x=int(w); s.render.resolution_y=int(int(w)*2/3); s.render.resolution_percentage=100; s.eevee.taa_render_samples=int(n)
if len(ARGS)>5: s.view_settings.exposure=float(ARGS[5])
s.render.filepath=os.path.abspath(o); s.render.image_settings.file_format='PNG'; t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',c,round(time.time()-t,1))
