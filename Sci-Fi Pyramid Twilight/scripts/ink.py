"""07_Ink_Outlines : Grease Pencil Line Art -> ink with a screen-constant, hand-varied width"""
from lib import *
import time
C7='07_Ink_Outlines'
#  layer/collection, px width at 2000 px image width, crease angle, depth offset
SET=[('01_Terrain',1.9,155,.30),('02_Hero_Pyramids',1.05,130,.9),('03_Carved_Stone_Gate',2.2,138,.09),('04_Scarab_Desert_Walker',2.4,128,.06),('05_Hovering_Drones',1.5,130,.6)]
COL={'01_Terrain':'#4a2a18','02_Hero_Pyramids':'#3a2117','03_Carved_Stone_Gate':'#26150f','04_Scarab_Desert_Walker':'#170f10','05_Hovering_Drones':'#191722'}
def ink_mats():
    o=[]
    for c,_,_,_ in SET:
        if bpy.data.materials.get('Ink_'+c[3:]): o.append(bpy.data.materials['Ink_'+c[3:]]); continue
        m=bpy.data.materials.new('Ink_'+c[3:]); bpy.data.materials.create_gpencil_data(m); m.grease_pencil.color=lin(COL[c]); m.grease_pencil.show_fill=False; o.append(m)
    return o
def build(suffix='',scale=None,hide=False):
    scale=scale or {}; LV=bpy.data.objects.get('Ink_LineArt_Live')
    t=time.time()
    if LV:
        o=LV; o.hide_viewport=False; o.hide_render=False; m=bpy.data.materials['Ink_Black']
        for q in o.modifiers: q.show_viewport=True; q.show_render=True
    else:
        m=bpy.data.materials.new('Ink_Black'); bpy.data.materials.create_gpencil_data(m); m.grease_pencil.color=lin('#1c1013'); m.grease_pencil.show_fill=False
        g=bpy.data.grease_pencils.new('Ink_LineArt_Live'); o=bpy.data.objects.new('Ink_LineArt_Live',g); coll(C7).objects.link(o); g.materials.append(m)
        for i,(c,px,cr,off) in enumerate(SET):
            if not bpy.data.collections[c].objects: continue
            l=g.layers.new(c); l.frames.new(1); q=o.modifiers.new('LineArt_'+c,'LINEART'); q.source_type='COLLECTION'; q.source_collection=bpy.data.collections[c]; q.target_layer=c; q.target_material=m
            q.crease_threshold=math.radians(cr); q.stroke_depth_offset=off; q.radius=.01; q.use_cache=len(o.modifiers)>1; q.use_crease_on_smooth=False; q.split_angle=0; q.smooth_tolerance=.0; q.chaining_image_threshold=.002
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=o.evaluated_get(dg).data
    G=bpy.data.grease_pencils.new('Ink_Outlines'+suffix); O=bpy.data.objects.new('Ink_Outlines'+suffix,G); coll(C7).objects.link(O); [G.materials.append(x) for x in ink_mats()]; O.hide_render=O.hide_viewport=hide
    G.stroke_depth_order='3D'
    co=S().camera; cam=np.array(co.matrix_world.translation); Ri=np.array(co.matrix_world.to_3x3()).T; F_=co.data.lens/36*2000; R=np.random.default_rng(4)
    for l in ev.layers:
        px=dict((a,b) for a,b,_,_ in SET)[l.name]; d=l.frames[0].drawing; n=d.attributes.domain_size('POINT'); 
        if not n: print('EMPTY',l.name); continue
        P=np.zeros(n*3,np.float32); d.attributes['position'].data.foreach_get('vector',P); P=P.reshape(-1,3); of=np.array([x.value for x in d.curve_offsets]) if hasattr(d.curve_offsets[0],'value') else np.array(d.curve_offsets)
        C_=(P-cam)@Ri.T; dep=np.maximum(-C_[:,2],.05); sx,sy=C_[:,0]/dep,C_[:,1]/dep; px*=scale.get(l.name[:2],1.); keep=[]
        for a,b in zip(of[:-1],of[1:]):
            L=np.hypot(np.diff(sx[a:b]),np.diff(sy[a:b])).sum()*F_
            if b-a>1 and L>(7 if l.name!='01_Terrain' else 60): keep.append((a,b,L))
        idx=np.concatenate([np.arange(a,b) for a,b,_ in keep]); N_=G.layers.new(l.name).frames.new(1).drawing; N_.add_strokes([int(b-a) for a,b,_ in keep]); N_.attributes['position'].data.foreach_set('vector',P[idx].ravel())
        rad=[]
        for a,b,L in keep:
            s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(sx[a:b]),np.diff(sy[a:b])))])*F_; e=np.minimum(s,s[-1]-s); w=(.55+.45*np.clip(e/14,0,1))*(1+.16*np.sin(s/37+R.uniform(0,6))); far=np.clip(1.15-dep[a:b]/420,.45,1.) if l.name!='02_Hero_Pyramids' else 1.
            rad.append(px*.5/F_*dep[a:b]*w*far)
        rad=np.concatenate(rad).astype(np.float32); at=N_.attributes.get('radius') or N_.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',rad)
        mi=N_.attributes.get('material_index') or N_.attributes.new('material_index','INT','CURVE'); mi.data.foreach_set('value',[[a for a,*_ in SET].index(l.name)]*len(keep))
        op=N_.attributes.get('opacity') or N_.attributes.new('opacity','FLOAT','POINT'); op.data.foreach_set('value',np.ones(len(rad),np.float32)); N_.tag_positions_changed(); print('INK',l.name,'strokes',len(keep),'of',len(of)-1,'pts',len(idx))
    # brush strokes along the two main dune crests
    from terrain import CRP,H
    D=G.layers.new('Dune_Crest_Brush').frames.new(1).drawing; cr=[]
    for c in (CRP[0][0][14:-6],CRP[1][0][6:-10],CRP[2][0][4:-8]):   # keep only what the camera sees
        run=[]
        for x,y in c:
            p=Vector((x,y,float(H(np.array([x]),np.array([y]))[0])+.03)); o_=Vector(cam); dv=p-o_; hit,loc,*_=S().ray_cast(dg,o_,dv.normalized(),distance=dv.length-.25)
            if hit: 
                if len(run)>5: cr.append(np.array(run))
                run=[]
            else: run.append((x,y))
        if len(run)>5: cr.append(np.array(run))
    D.add_strokes([len(c) for c in cr]); Q=np.concatenate([np.column_stack([c,H(c[:,0],c[:,1])+.012]) for c in cr]); Q=cam+(Q-cam)*.982; D.attributes['position'].data.foreach_set('vector',Q.astype(np.float32).ravel())
    rr=np.concatenate([2.3*.5/F_*np.maximum(-((np.column_stack([c,c[:,0]*0+.3])-cam)@Ri.T)[:,2],.05)*np.sin(np.pi*np.linspace(.03,.97,len(c)))**.7*(1+.2*np.sin(np.arange(len(c))*.35)) for c in cr]).astype(np.float32); at=D.attributes.get('radius') or D.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',rr)
    op=D.attributes.get('opacity') or D.attributes.new('opacity','FLOAT','POINT'); op.data.foreach_set('value',np.ones(len(rr),np.float32)); D.tag_positions_changed()
    for q in o.modifiers: q.show_viewport=False; q.show_render=False
    o.hide_render=True; o.hide_viewport=True; print('INK TIME',round(time.time()-t,1))
