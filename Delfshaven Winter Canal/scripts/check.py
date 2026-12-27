"""geometry sanity: things that float above / sink into the ground, and solid objects that intersect"""
import bpy,sys,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]   # works with `blender -b --python x.py -- args` and with the bpy module
bpy.ops.wm.open_mainfile(filepath=ARGS[0]); O=bpy.data.objects
def ev(o): me=o.data; n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); M=np.array(o.matrix_world); return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
C={}
def bvh(o):
    if o.name not in C: C[o.name]=(BVHTree.FromPolygons([tuple(map(float,p)) for p in ev(o)],[tuple(p.vertices) for p in o.data.polygons]),)
    return C[o.name][0]
bpy.context.view_layer.update(); g=[bvh(O[n]) for n in('Ground_quays_streets','Bridge_main_deck','Bridge_near_deck')]
def ground(x,y):
    h=[b.ray_cast(Vector((x,y,6)),Vector((0,0,-1)))[0] for b in g]; h=[a.z for a in h if a]; return max(h) if h else None
bad=0
for o in O:
    if o.type!='MESH' or not any(c.name in('Bicycles','Street_furniture','Street_lamps','Trees','Cafe_terrace','Windmill') for c in o.users_collection) or 'Post' in o.name: continue
    v=ev(o); i=v[:,2].argmin(); gz=ground(*map(float,v[i,:2])); d=v[i,2]-(gz if gz is not None else 9)
    if d>.03 or d<-(.3 if 'Tree' in o.name else .06): print('GROUND',o.name,round(float(d),3)); bad+=1
S=[o for o in O if o.type=='MESH' and any(c.name in('Boats','Bicycles','Street_furniture','Street_lamps','Cafe_terrace','Trees','Houses','Houses_sidestreet','Windmill','Bridges') for c in o.users_collection) and o.name!='Mooring_ropes' and (o.location.y<115)]
B={o.name:(lambda v:(v.min(0),v.max(0)))(ev(o)) for o in S}
kind=lambda o:o.users_collection[0].name
for i,a in enumerate(S):
    for b in S[i+1:]:
        if kind(a)==kind(b) and kind(a) in('Houses','Houses_sidestreet','Bridges'): continue
        if a.name.startswith('Bridge') and b.name.startswith('Bridge'): continue
        (l,h),(m,n)=B[a.name],B[b.name]
        if (l>n).any() or (m>h).any(): continue
        k=len(bvh(a).overlap(bvh(b)))
        if k: print('HIT',a.name,b.name,k); bad+=1
q=bvh(O['Ground_quays_streets'])
for o in O:
    if kind(o)=='Boats' and o.type=='MESH' and o.name!='Mooring_ropes':
        k=len(bvh(o).overlap(q)); 
        if k: print('BOAT/QUAY',o.name,k); bad+=1
print('issues',bad)
