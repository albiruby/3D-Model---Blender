"""blender -b --python scripts/check.py -- file.blend : grounding, naming, UV and collection report"""
import bpy,sys,os
if '--' in sys.argv: sys.argv=sys.argv[sys.argv.index('--'):]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1])); from terrain import H
def V(o): v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); A=np.array(o.matrix_world); return v@A[:3,:3].T+A[:3,3]
for c in bpy.context.scene.collection.children: print(c.name,len(c.objects))
print('no UV:',[o.name for o in bpy.data.objects if o.type=='MESH' and not o.data.uv_layers],'| no material:',[o.name for o in bpy.data.objects if o.type=='MESH' and not o.data.materials])
for o in bpy.data.objects:
    if o.type!='MESH' or not any(k in o.name for k in('Rock','Carved','Scaffold','Leg_','Course_01','Ground_Pipes','Gate_Ring_Block','Second_Classic')): continue
    v=V(o); g=v[:,2]-H(v[:,0],v[:,1]); print(f'{o.name:34s} min above sand {g.min():+.3f}  max {g.max():.2f}', '' if g.min()<.03 else '<-- not touching')
