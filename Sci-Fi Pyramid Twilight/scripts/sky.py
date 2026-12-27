"""06_Cosmic_Sky_And_Lighting + render settings"""
from lib import *
C6='06_Cosmic_Sky_And_Lighting'
SUN=Vector((-.87,.38,.0)).normalized()*math.cos(math.radians(25))+Vector((0,0,math.sin(math.radians(25))))
def world():
    w=bpy.data.worlds.new('World_Twilight_Cosmic'); S().world=w
    try: w.use_nodes=True
    except Exception: pass
    w.node_tree.nodes.clear(); n=N(w.node_tree)
    d=n('ShaderNodeTexCoord').outputs['Generated']; z=n('ShaderNodeSeparateXYZ',d).outputs
    wv=n.m('MULTIPLY',n.m('SUBTRACT',n.noise(d,3.2,3.),.5),.05); e=n.m('ADD',z[2],wv)
    r=n('ShaderNodeValToRGB',e); cr=r.color_ramp; cr.interpolation='EASE'
    st=[(.0,'#ffd27a'),(.045,'#fbb566'),(.095,'#ee9468'),(.15,'#c97784'),(.205,'#8d5f93'),(.27,'#5f4a8c'),(.40,'#3b2f6e'),(.8,'#1c1846')]
    cr.elements[0].position,cr.elements[0].color=st[0][0],lin(st[0][1]); cr.elements[1].position,cr.elements[1].color=st[-1][0],lin(st[-1][1])
    for p,c in st[1:-1]: cr.elements.new(p).color=lin(c)
    c=r.outputs[0]; up=n.ss(z[2],.09,.24)
    # nebula wisps: stretched, warped noise in two tints
    mp=n('ShaderNodeMapping',d,(0,0,0),(.35,.5,.2),(1.,1.,2.6)).outputs[0]
    a=n.noise(mp,3.4,7.,.62,1.6); b=n.noise(mp,1.7,2.); m=n.m('MULTIPLY',n.m('MULTIPLY',n.ss(a,.52,.72),n.ss(b,.46,.62)),up)
    c=n.mix(n.m('MULTIPLY',m,.55),c,lin('#c583dd')); a2=n.noise(mp,6.,6.,.6,2.2); c=n.mix(n.m('MULTIPLY',n.m('MULTIPLY',n.ss(a2,.56,.74),m),.6),c,lin('#f0c4ff'))
    # stars: three voronoi layers
    for sc,rd,br,seed in((95.,.050,.75,0.),(48.,.040,1.1,3.),(20.,.026,1.6,7.)):
        v=n('ShaderNodeTexVoronoi',n('ShaderNodeVectorMath',d,(seed,seed*.7,0),operation='ADD').outputs[0],ins={'Scale':sc}); q=n('ShaderNodeSeparateColor',v.outputs['Color']).outputs
        s=n.m('MULTIPLY',n.m('SUBTRACT',1.,n.ss(v.outputs['Distance'],rd*.45,rd)),n.ss(q[0],.30,.40)); s=n.m('MULTIPLY',s,n.m('MULTIPLY',n.ss(z[2],.055,.2),br)); c=n.mix(n.m('MINIMUM',s,1.),c,(1.25,1.18,1.05,1))
    amb=n('ShaderNodeBackground',lin('#8f86c4'),.30).outputs[0]; bg=n('ShaderNodeBackground',c,1.).outputs[0]
    lp=n('ShaderNodeLightPath').outputs[0]; n('ShaderNodeOutputWorld',n('ShaderNodeMixShader',lp,amb,bg).outputs[0])
def body_mat(name,cols,light,bands=False,rimc='#ffd9b0'):
    m,n=mat(name); ob=n('ShaderNodeTexCoord').outputs['Object']; no=n('ShaderNodeNewGeometry').outputs['Normal']
    l=n('ShaderNodeVectorMath',no,tuple(light),operation='DOT_PRODUCT').outputs['Value']
    if bands:
        z=n('ShaderNodeSeparateXYZ',ob).outputs[2]; w=n.noise(n('ShaderNodeMapping',ob,(0,0,0),(0,0,0),(1.2,1.2,5.)).outputs[0],1.3,5.,.6,.8)
        t=n.m('FRACT',n.m('ADD',n.m('MULTIPLY',z,2.4),n.m('MULTIPLY',w,1.1))); r=n('ShaderNodeValToRGB',t); r.color_ramp.interpolation='CONSTANT'
        el=r.color_ramp.elements; el[0].color=lin(cols[0]); el[1].position=.34; el[1].color=lin(cols[1])
        for p,h in((.52,cols[2]),(.74,cols[0]),(.86,cols[3])): el.new(p).color=lin(h)
        c=r.outputs[0]
    else:
        v=n('ShaderNodeTexVoronoi',ob,ins={'Scale':3.2}).outputs['Distance']; c=n.mix(n.ss(v,.24,.27),lin(cols[1]),lin(cols[0]))
    k=n.m('ADD',n.m('MULTIPLY',n.ss(l,-.18,-.12),.5),n.m('MULTIPLY',n.ss(l,.28,.34),.5)); c=n.mix(k,n.mix(.62,c,lin(cols[-1])),c)
    n('ShaderNodeOutputMaterial',n('ShaderNodeEmission',c,1.).outputs[0]); m.diffuse_color=lin(cols[0])
def sky_dir(px,py,D,cam=(0,0,2.8)):
    """reference pixel (2000x1125, horizon y=600) -> world position at depth D"""
    return Vector((cam[0]+(px-1000)/1944.4*D,cam[1]+D,cam[2]+(600-py)/1944.4*D))
def planets():
    L=Vector((-.75,-.45,.35)).normalized(); body_mat('Planet_Gas_Giant',['#e2a077','#c97f72','#f0bd8c','#b8687a','#7a4f86'],L,True); body_mat('Moon_Surface',['#cdbfc4','#a597ac','#6f5f93'],L)
    m,n=mat('Planet_Rings'); r=n.m('MULTIPLY',n('ShaderNodeVectorMath',n('ShaderNodeTexCoord').outputs['Object'],operation='LENGTH').outputs['Value'],1.)
    t=n('ShaderNodeTexNoise',ins={'W':n.m('MULTIPLY',r,9.),'Scale':1.6,'Detail':3.},noise_dimensions='1D').outputs[0]
    a=n.m('MULTIPLY',n.m('MULTIPLY',n.ss(r,1.36,1.38),n.m('SUBTRACT',1.,n.ss(r,2.02,2.05))),n.m('ADD',.42,n.m('MULTIPLY',n.ss(t,.42,.52),.45))); a=n.m('MULTIPLY',a,n.m('SUBTRACT',1.,n.m('MULTIPLY',n.m('MULTIPLY',n.ss(r,1.70,1.71),n.m('SUBTRACT',1.,n.ss(r,1.75,1.76))),.85)))
    n('ShaderNodeOutputMaterial',n('ShaderNodeMixShader',a,n('ShaderNodeBsdfTransparent').outputs[0],n('ShaderNodeEmission',n.mix(n.ss(t,.4,.6),lin('#d9a58a'),lin('#f6d9b4')),1.).outputs[0]).outputs[0]); m.surface_render_method='BLENDED'
    D=2400.; c=sky_dir(462,112,D); R=186/1944.4*D
    tilt=Matrix.Rotation(math.radians(-21),4,'Y')@Matrix.Rotation(math.radians(13),4,'X')
    def put(M,nm,sc,loc,rot):
        o=M.obj(nm,C6,origin=(0,0,0),angle=180); o.scale=(sc,)*3; o.location=loc; o.rotation_euler=rot.to_euler(); o.visible_shadow=False; o.lineart.usage='EXCLUDE'; return o
    M=MB(); M.sph((0,0,0),1.,'Planet_Gas_Giant',72); put(M,'Gas_Giant',R,c,tilt)
    M=MB(); M.lathe([(1.34,0),(2.08,0)],160,'Planet_Rings',caps=False); put(M,'Gas_Giant_Rings',R,c,tilt)
    for nm,x,y,r in(('Moon_01',931,115,37),('Moon_02',723,204,30)): M=MB(); M.sph((0,0,0),1.,'Moon_Surface',40); put(M,nm,r/1944.4*2000,sky_dir(x,y,2000.),Matrix.Rotation(.6,4,'X'))
def lamp(nm,ty,loc,col,en,**k):
    d=bpy.data.lights.new(nm,ty); d.color=col; d.energy=en
    for a,b in k.items(): setattr(d,a,b)
    o=bpy.data.objects.new(nm,d); o.location=loc; coll(C6).objects.link(o); return o
def lights():
    o=lamp('Sun_Twilight_Key','SUN',(-60,80,60),(1.,.80,.58),3.3,angle=0.); o.rotation_euler=SUN.to_track_quat('Z','Y').to_euler()
    o=lamp('Fill_Violet_Sky','SUN',(40,-40,60),(.62,.50,1.),.62,angle=.5,use_shadow=False); o.rotation_euler=Vector((.55,-.7,.45)).to_track_quat('Z','Y').to_euler()
def camera():
    d=bpy.data.cameras.new('Camera_35mm_16x9'); d.lens=35.; d.sensor_width=36.; d.clip_end=8000.; d.clip_start=.1; d.shift_y=.019
    o=bpy.data.objects.new('Camera_35mm_16x9',d); o.location=(0,0,2.8); o.rotation_euler=(math.pi/2,0,0); coll(C6).objects.link(o); S().camera=o
def settings():
    s=S(); s.unit_settings.system='METRIC'; s.unit_settings.length_unit='METERS'; s.render.engine='BLENDER_EEVEE'; e=s.eevee; e.taa_render_samples=48; e.use_raytracing=False; e.shadow_pool_size='1024'; e.shadow_resolution_scale=.5; e.use_shadows=True; e.light_threshold=.004
    s.render.resolution_x,s.render.resolution_y=2560,1440; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.view_layers[0].use_pass_z=True
    ng=bpy.data.node_groups.new('Compositor_Bloom_Glare','CompositorNodeTree'); s.compositing_node_group=ng; ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=ng.nodes.new('CompositorNodeRLayers'); gl=ng.nodes.new('CompositorNodeGlare'); go=ng.nodes.new('NodeGroupOutput'); ng.links.new(rl.outputs['Image'],gl.inputs['Image']); ng.links.new(gl.outputs['Image'],go.inputs[0])
    for k,v in(('Type','Bloom'),('Threshold',1.02),('Strength',.32),('Size',.45),('Smoothness',.25),('Maximum',4.)): gl.inputs[k].default_value=v
def build(): world(); planets(); lights(); camera(); settings()
