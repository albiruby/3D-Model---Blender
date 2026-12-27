"""Mesh builder + cel-shaded (NPR) material helpers."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
S=lambda:bpy.context.scene
rng=np.random.default_rng(7)
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1.,)
def coll(name,parent=None):
    c=bpy.data.collections.get(name)
    if not c: c=bpy.data.collections.new(name); (parent or S().collection).children.link(c)
    return c
def rotz(a): return Matrix.Rotation(a,4,'Z')
def frame(o,z,xhint=(0,0,1)):
    """4x4 with local Z along z at origin o"""
    z=Vector(z).normalized(); x=Vector(xhint); 
    if abs(x.normalized().dot(z))>.98: x=Vector((1,0,0))
    y=z.cross(x).normalized(); x=y.cross(z).normalized()
    m=Matrix((x,y,z)).transposed().to_4x4(); m.translation=Vector(o); return m
class MB:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.n=0;s.mats=[]
    def mi(s,mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def add(s,v,f,mat,uv=None,X=None):
        v=np.asarray(v,float)
        if X is not None: A=np.array(X); v=v@A[:3,:3].T+A[:3,3]
        i=s.mi(mat); s.v.append(v)
        for k,q in enumerate(f):
            s.f.append([a+s.n for a in q]); s.m.append(i); s.uv.append(None if uv is None else uv[k])
        s.n+=len(v)
    def box(s,c,d,mat,X=None,jit=0,taper=1.):
        x,y,z=[a/2 for a in d]; t=taper
        v=np.array([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x*t,-y*t,z),(x*t,-y*t,z),(x*t,y*t,z),(-x*t,y*t,z)])+np.array(c)
        if jit: v=v+rng.uniform(-jit,jit,v.shape)
        s.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,None,X)
    def bbox(s,c,d,b,mat,X=None,jit=0):
        """box with chamfered edges b"""
        x,y,z=[a/2 for a in d]; v=[]
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    v+=[(sx*x,sy*(y-b),sz*(z-b)),(sx*(x-b),sy*y,sz*(z-b)),(sx*(x-b),sy*(y-b),sz*z)]
        v=np.array(v)+np.array(c)
        if jit:
            j=np.repeat(rng.uniform(-jit,jit,(8,3)),3,0); v=v+j
        P=lambda a,b_,c_,k:((a>0)*4+(b_>0)*2+(c_>0))*3+k
        F=[]
        for k in range(3):
            for g in(-1,1):
                o=[(-1,-1),(1,-1),(1,1),(-1,1)]; q=[]
                for a,b_ in o:
                    t=[0,0,0]; t[k]=g; t[(k+1)%3]=a; t[(k+2)%3]=b_; q.append(P(*t,k))
                F.append(q if g>0 else q[::-1])
        for k in range(3):
            i,j=(k+1)%3,(k+2)%3
            for a in(-1,1):
                for b_ in(-1,1):
                    t0=[0]*3;t1=[0]*3; t0[k]=-1;t1[k]=1
                    for t in(t0,t1): t[i]=a;t[j]=b_
                    q=[P(*t0,i),P(*t0,j),P(*t1,j),P(*t1,i)]
                    F.append(q if a*b_<0 else q[::-1])
        for a in(-1,1):
            for b_ in(-1,1):
                for c_ in(-1,1):
                    q=[P(a,b_,c_,0),P(a,b_,c_,1),P(a,b_,c_,2)]; F.append(q if a*b_*c_>0 else q[::-1])
        s.add(v,F,mat,None,X)
    def lathe(s,prof,n,mat,X=None,a0=0,a1=2*math.pi,caps=True):
        """prof: [(r,z)] around local Z"""
        full=abs(a1-a0-2*math.pi)<1e-6; k=n if full else n+1
        A=np.linspace(a0,a1,k,endpoint=not full); v=[];uv=[]
        for r,z in prof: v+=[(r*math.cos(a),r*math.sin(a),z) for a in A]
        f=[]
        for i in range(len(prof)-1):
            for j in range(n if full else k-1):
                q=(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j); f.append(q)
        if caps and full:
            f.append(tuple(range(k))[::-1]); f.append(tuple((len(prof)-1)*k+j for j in range(k)))
        s.add(v,f,mat,None,X)
    def cyl(s,p0,p1,r,mat,n=10,r1=None):
        p0,p1=Vector(p0),Vector(p1); L=(p1-p0).length
        s.lathe([(r,0),(r if r1 is None else r1,L)],n,mat,frame(p0,p1-p0))
    def sph(s,c,r,mat,n=14,X=None,half=False):
        r=(r,)*3 if np.isscalar(r) else r; m=max(4,n//2)
        T=np.linspace(-math.pi/2 if not half else 0,math.pi/2,m+1)[(0 if half else 1):-1]; v=[];f=[]; k=len(T)
        for t in T: v+=[(c[0]+r[0]*math.cos(t)*math.cos(a),c[1]+r[1]*math.cos(t)*math.sin(a),c[2]+r[2]*math.sin(t)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
        for i in range(k-1):
            for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        v.append((c[0],c[1],c[2]+r[2])); f+=[((k-1)*n+j,(k-1)*n+(j+1)%n,k*n) for j in range(n)]
        if half: f.append(tuple(range(n))[::-1])
        else: v.append((c[0],c[1],c[2]-r[2])); f+=[((j+1)%n,j,k*n+1) for j in range(n)]
        s.add(v,f,mat,None,X)
    def tube(s,P,r,mat,n=10,caps=True,X=None):
        P=np.asarray(P,float); r=np.broadcast_to(r,(len(P),)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12
        u=np.cross(T[0],(0,0,1) if abs(T[0][2])<.9 else (1,0,0)); u/=np.linalg.norm(u); v=[]
        for p,t,q in zip(P,T,r):
            u=u-t*u.dot(t); u/=np.linalg.norm(u); w=np.cross(t,u)
            v+=[p+q*(math.cos(a)*u+math.sin(a)*w) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
        f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(P)-1) for j in range(n)]
        if caps: f+= [tuple(range(n))[::-1],tuple((len(P)-1)*n+j for j in range(n))]
        s.add(v,f,mat,None,X)
    def patch(s,fn,u0,u1,v0,v1,nu,nv,th,mat,X=None):
        """thick curved panel: fn(u,v)->(point,normal)"""
        top=[];bot=[]
        for i in range(nu+1):
            for j in range(nv+1):
                p,n=fn(u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv); top.append(p+n*th); bot.append(p)
        k=len(top); I=lambda i,j:i*(nv+1)+j; f=[]
        for i in range(nu):
            for j in range(nv): f.append((I(i,j),I(i+1,j),I(i+1,j+1),I(i,j+1)))
        for i in range(nu): f+=[(I(i+1,0),I(i,0),I(i,0)+k,I(i+1,0)+k),(I(i,nv),I(i+1,nv),I(i+1,nv)+k,I(i,nv)+k)]
        for j in range(nv): f+=[(I(0,j),I(0,j+1),I(0,j+1)+k,I(0,j)+k),(I(nu,j+1),I(nu,j),I(nu,j)+k,I(nu,j+1)+k)]
        s.add(top+bot,f,mat,None,X)
    def obj(s,name,col,angle=35,parent=None,origin=None,flat=False,uvscale=1.):
        v=np.concatenate(s.v); o0=np.array(origin) if origin is not None else np.array([*((v.min(0)+v.max(0))/2)[:2],v[:,2].min()])
        me=bpy.data.meshes.new(name); me.from_pydata((v-o0).tolist(),[],s.f)
        for m in s.mats: me.materials.append(bpy.data.materials[m])
        me.polygons.foreach_set('material_index',s.m)
        # UV: supplied, else box projection in metres
        uv=me.uv_layers.new(name='UVMap').data; w=v-o0
        for p,u in zip(me.polygons,s.uv):
            if u is None:
                n=p.normal; a=max(range(3),key=lambda i:abs(n[i])); i,j=((1,2),(0,2),(0,1))[a]
                for l in p.loop_indices: q=w[me.loops[l].vertex_index]; uv[l].uv=(q[i]*uvscale,q[j]*uvscale)
            else:
                for l,c in zip(p.loop_indices,u): uv[l].uv=c
        me.validate(); 
        me.shade_smooth() if not flat else me.shade_flat()
        if not flat: me.set_sharp_from_angle(angle=math.radians(angle))
        o=bpy.data.objects.new(name,me); o.location=o0; coll(col).objects.link(o)
        if parent: o.parent=parent; o.matrix_parent_inverse=parent.matrix_world.inverted()
        return o
# ------------------------------------------------------------------ materials
class N:
    """tiny node helper"""
    def __init__(s,t): s.t=t
    def __call__(s,ty,*inp,**kw):
        n=s.t.nodes.new(ty)
        ins=kw.pop('ins',{})
        for k,v in kw.items(): setattr(n,k,v)
        for i,v in list(enumerate(inp))+list(ins.items()):
            if v is None: continue
            if hasattr(v,'links') or isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n
    def m(s,op,a,b=None,c=None,clamp=False): return s('ShaderNodeMath',a,b,c,operation=op,use_clamp=clamp).outputs[0]
    def ss(s,x,a,b): # smoothstep a->b
        n=s('ShaderNodeMapRange',x,a,b,0.,1.,interpolation_type='SMOOTHSTEP'); return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for k,v in((0,f),(6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,n.inputs[k])
            else: n.inputs[k].default_value=v
        return n.outputs[2]
    def noise(s,vec,scale,detail=3.,rough=.5,dist=0.): return s('ShaderNodeTexNoise',vec,ins={'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}).outputs[0]
def toon_group():
    g=bpy.data.node_groups.get('NPR_Toon')
    if g: return g
    g=bpy.data.node_groups.new('NPR_Toon','ShaderNodeTree'); I=g.interface
    for nm,ty,d in(('Base Color','NodeSocketColor',(1,1,1,1)),('Shadow Tint','NodeSocketColor',(.50,.33,.44,1)),('Paint Scale','NodeSocketFloat',1.),('Paint Amount','NodeSocketFloat',.12),('Metal','NodeSocketFloat',0.),('Glow Gain','NodeSocketFloat',1.),('Self Glow','NodeSocketFloat',0.),('Normal','NodeSocketVector',(0,0,0))):
        k=I.new_socket(nm,in_out='INPUT',socket_type=ty); 
        if nm=='Normal': k.hide_value=True
        else: k.default_value=d
    I.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    n=N(g); gi=n('NodeGroupInput').outputs; go=n('NodeGroupOutput')
    geo=n('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
    d=n('ShaderNodeBsdfDiffuse',(1,1,1,1),0.,gi['Normal']); rgb=n('ShaderNodeSeparateColor',n('ShaderNodeShaderToRGB',d.outputs[0]).outputs[0]).outputs
    # Red channel = warm sun + violet fill.  Green above red = turquoise energy light.
    big=n.noise(pos,gi['Paint Scale'],3.,.55); fine=n.noise(pos,n.m('MULTIPLY',gi['Paint Scale'],9.),4.,.65)
    pn=n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',big,.5),.16),n.m('MULTIPLY',n.m('SUBTRACT',fine,.5),.12))
    v=n.m('ADD',rgb[0],pn)
    b0=n.ss(v,.125,.150); b1=n.ss(v,.255,.285); b2=n.ss(v,.485,.515)
    base=gi['Base Color']
    deep=n.mix(1.,base,gi['Shadow Tint'],'MULTIPLY'); shad=n.mix(.42,deep,n.mix(1.,base,(.80,.64,.66,1),'MULTIPLY'))
    mid=n.mix(1.,base,(.97,.90,.84,1),'MULTIPLY'); lit=n.mix(1.,base,(1.22,1.12,.98,1),'MULTIPLY')
    c=n.mix(b0,deep,shad); c=n.mix(b1,c,mid); c=n.mix(b2,c,lit)
    # painted brush variation
    br=n.m('ADD',n.m('MULTIPLY',n.m('ADD',n.m('SUBTRACT',big,.5),n.m('MULTIPLY',n.m('SUBTRACT',fine,.5),1.1)),n.m('MULTIPLY',gi['Paint Amount'],2.2)),1.)
    cb=n('ShaderNodeCombineColor',br,br,br).outputs[0]; c=n.mix(1.,c,cb,'MULTIPLY')
    # stepped metal highlight
    gl=n('ShaderNodeBsdfAnisotropic',ins={'Color':(1,1,1,1),'Roughness':.32}); g.links.new(gi['Normal'],gl.inputs['Normal'])
    sp=n('ShaderNodeSeparateColor',n('ShaderNodeShaderToRGB',gl.outputs[0]).outputs[0]).outputs[0]
    sh=n.m('MULTIPLY',n.m('ADD',n.m('MULTIPLY',n.ss(sp,.35,.42),.45),n.m('MULTIPLY',n.ss(sp,1.1,1.25),.6)),gi['Metal'])
    c=n.mix(sh,c,n.mix(.55,n.mix(1.,base,(2.1,1.9,1.6,1),'MULTIPLY'),(1.,.93,.78,1)))
    # stepped turquoise glow
    gx=n.m('ADD',n.m('SUBTRACT',rgb[1],rgb[0]),n.m('MULTIPLY',pn,.35))
    gs=n.m('ADD',n.m('ADD',n.m('MULTIPLY',n.ss(gx,.075,.095),.42),n.m('MULTIPLY',n.ss(gx,.20,.23),.22)),n.m('MULTIPLY',n.ss(gx,.45,.5),.20))
    c=n.mix(n.m('MULTIPLY',gs,gi['Glow Gain'],None,True),c,n.mix(.66,n.mix(1.,base,(.25,1.25,1.25,1),'MULTIPLY'),n.mix(n.ss(n('ShaderNodeSeparateXYZ',pos).outputs[1],36.,48.),(.10,.62,.95,1),(.08,.92,.84,1))))
    c=n.mix(gi['Self Glow'],c,n.mix(1.,base,(1.35,1.25,1.1,1),'MULTIPLY'))
    g.links.new(n('ShaderNodeEmission',c,1.).outputs[0],go.inputs[0]); return g
def mat(name):
    m=bpy.data.materials.new(name)
    try: m.use_nodes=True
    except Exception: pass
    m.node_tree.nodes.clear(); return m,N(m.node_tree)
def toon(name,hexc,shadow=None,scale=1.,amount=.12,metal=0.,color=None,normal=None,glow=1.,selfglow=0.):
    m,n=mat(name); g=n('ShaderNodeGroup',node_tree=toon_group())
    g.inputs['Base Color'].default_value=lin(hexc)
    if color: m.node_tree.links.new(color(n,lin(hexc)),g.inputs['Base Color'])
    if normal: m.node_tree.links.new(normal(n),g.inputs['Normal'])
    if shadow: g.inputs['Shadow Tint'].default_value=shadow
    for k,v in(('Paint Scale',scale),('Paint Amount',amount),('Metal',metal),('Glow Gain',glow),('Self Glow',selfglow)): g.inputs[k].default_value=v
    o=n('ShaderNodeOutputMaterial'); m.node_tree.links.new(g.outputs[0],o.inputs[0]); m.diffuse_color=lin(hexc); return m
def energy(name,core='#eafffb',edge='#25e6d2',strength=1.6,alpha=1.,pulse=False):
    """emissive: white-hot centre, coloured silhouette"""
    m,n=mat(name); f=n('ShaderNodeLayerWeight',ins={'Blend':.35}).outputs['Facing']
    c=n.mix(n.ss(f,.15,.75),lin(core),lin(edge)); e=n('ShaderNodeEmission',c,strength).outputs[0]
    if alpha<1:
        a=n.m('MULTIPLY',n.m('SUBTRACT',1.,n.ss(f,.0,.9)),alpha); e=n('ShaderNodeMixShader',a,n('ShaderNodeBsdfTransparent').outputs[0],e).outputs[0]; m.surface_render_method='BLENDED'
    n('ShaderNodeOutputMaterial',e); m.diffuse_color=lin(edge); return m
