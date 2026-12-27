"""Mesh builder + PBR / snow / haze material library for the Delfshaven scene."""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector
TEX=os.environ.get('DELF_TEX',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','textures'))
MATS={}
def rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a): c,s=math.cos(a),math.sin(a); return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
def roty(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
class MB:
    def __init__(s): s.V=[];s.n=0;s.F=[];s.M=[];s.S=[];s.U=[]   # U: per face uv list or None
    def add(s,V,F,mat,smooth=False,uv=None):
        V=np.asarray(V,float).reshape(-1,3); b=s.n; s.V.append(V); s.n+=len(V)
        for i,f in enumerate(F):
            s.F.append([b+k for k in f]); s.M.append(mat); s.S.append(smooth); s.U.append(None if uv is None else uv[i])
    def quad(s,a,b,c,d,mat,uv=None): s.add([a,b,c,d],[(0,1,2,3)],mat,False,None if uv is None else [uv])
    def poly(s,P,mat,uv=None): s.add(P,[tuple(range(len(P)))],mat,False,None if uv is None else [uv])
    def box(s,lo,hi,mat,R=None,c=None,skip=''):
        """axis box lo..hi (optionally rotated by R about origin then moved to c). skip: any of 'xXyYzZ' faces"""
        x0,y0,z0=lo;x1,y1,z1=hi
        P=np.array([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],float)
        fs={'z':(0,3,2,1),'Z':(4,5,6,7),'y':(0,1,5,4),'X':(1,2,6,5),'Y':(2,3,7,6),'x':(3,0,4,7)}
        F=[f for k,f in fs.items() if k not in skip]; uv=None
        if mat.startswith('wood'):
            ax=int(np.argmax(np.abs(P[6]-P[0]))); o=[i for i in range(3) if i!=ax]; j=abs(hash((round(x0,2),round(y0,2),round(z0,2))))%97*.137
            uv=[[(P[k][ax]+j,P[k][o[0]]+P[k][o[1]]+j) for k in f] for f in F]
        if R is not None: P=P@np.asarray(R).T
        if c is not None: P=P+np.asarray(c)
        s.add(P,F,mat,False,uv)
    def beam(s,a,b,w,h,mat,up=(0,0,1)):
        """rectangular beam from a to b"""
        a=np.asarray(a,float);b=np.asarray(b,float);d=nrm(b-a)
        if abs(np.dot(d,nrm(up)))>.98: up=(0,1,0)
        x=nrm(np.cross(d,up)); z=np.cross(x,d); L=np.linalg.norm(b-a)
        s.box((-w/2,0,-h/2),(w/2,L,h/2),mat,R=np.stack([x,d,z],1),c=a)
    def tube(s,P,r,n,mat,cap=True,smooth=True):
        P=np.asarray(P,float); m=len(P); r=np.broadcast_to(np.asarray(r,float),(m,))
        T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12
        ref=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([0,1.,0]); a=np.arange(n)*2*np.pi/n; ca,sa=np.cos(a),np.sin(a)
        V=[];x=nrm(np.cross(ref,T[0]))
        for i in range(m):
            x=nrm(x-T[i]*np.dot(x,T[i])); y=np.cross(T[i],x); V.append(P[i]+r[i]*(ca[:,None]*x+sa[:,None]*y))
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); rr=max(r.max(),.01)
        F=[];U=[]
        for i in range(m-1):
            for k in range(n):
                k2=(k+1)%n; F.append((i*n+k,i*n+k2,(i+1)*n+k2,(i+1)*n+k)); v0=k*2*np.pi*rr/n; v1=(k+1)*2*np.pi*rr/n
                U.append([(L[i],v0),(L[i],v1),(L[i+1],v1),(L[i+1],v0)])
        s.add(np.concatenate(V),F,mat,smooth,U)
        if cap: s.add(V[0],[tuple(range(n))[::-1]],mat); s.add(V[-1],[tuple(range(n))],mat)
    def lathe(s,prof,n,mat,c=(0,0,0),smooth=True,R=None,uvr=None,sx=1,sy=1):
        prof=np.asarray(prof,float);m=len(prof);a=np.arange(n)*2*np.pi/n
        V=np.stack([np.outer(prof[:,0],np.cos(a))*sx,np.outer(prof[:,0],np.sin(a))*sy,np.repeat(prof[:,1:2],n,1)],-1).reshape(-1,3)
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]); rr=uvr or max(prof[:,0].max(),.01)
        if R is not None: V=V@np.asarray(R).T
        F=[];U=[]
        for i in range(m-1):
            for k in range(n):
                k2=(k+1)%n; F.append((i*n+k,i*n+k2,(i+1)*n+k2,(i+1)*n+k)); u0=k*2*np.pi*rr/n;u1=(k+1)*2*np.pi*rr/n
                U.append([(u0,L[i]),(u1,L[i]),(u1,L[i+1]),(u0,L[i+1])])
        if mat.startswith('wood'): U=[[(b,a) for a,b in f] for f in U]
        s.add(V+np.asarray(c),F,mat,smooth,U)
    def snowpad(s,x0,x1,y0,y1,z,h,R=None,c=(0,0,0),seed=0):
        """soft snow layer with rounded edges and uneven top"""
        q=np.random.default_rng(seed+int(abs(x0*71+y0*37)*10)); nx=max(6,min(16,int((x1-x0)/.09)+3)); ny=max(5,min(14,int((y1-y0)/.09)+3)); e=lambda n:np.concatenate([[0,.0],np.linspace(.0,1,n-2)[1:-1],[1.,1.]]); u=np.linspace(0,1,nx);v=np.linspace(0,1,ny)
        P=np.empty((ny,nx,3)); ex=min(.045/(x1-x0),.3); ey=min(.045/(y1-y0),.3)
        for j in range(ny):
            for i in range(nx):
                a=min(min(u[i],1-u[i])/ex/2,1);b=min(min(v[j],1-v[j])/ey/2,1); k=(a*(2-a)*b*(2-b))**.6; P[j,i]=(x0+(x1-x0)*u[i],y0+(y1-y0)*v[j],z+h*k*(.82+.30*q.random()))
        P=P.reshape(-1,3); P=P@np.asarray(R).T if R is not None else P; s.grid((P+np.asarray(c)).reshape(ny,nx,3),'snowcap')
    def ball(s,c,r,mat,n=10,m=6,sz=1.):
        t=np.linspace(-np.pi/2,np.pi/2,m+1); s.lathe(np.stack([np.cos(t)*r,np.sin(t)*r*sz],1),n,mat,c)
    def grid(s,P,mat,smooth=True,uv=None):
        P=np.asarray(P,float);a,b=P.shape[:2]; F=[(i*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j) for i in range(a-1) for j in range(b-1)]
        U=None
        if uv is not None: q=np.asarray(uv).reshape(-1,2); U=[[tuple(q[k]) for k in f] for f in F]
        s.add(P.reshape(-1,3),F,mat,smooth,U)
    def merge(s,o,R=None,c=(0,0,0),k=1.):
        V=np.concatenate(o.V)*k
        if R is not None: V=V@np.asarray(R).T
        b=s.n; s.V.append(V+np.asarray(c)); s.n+=len(V); s.F+= [[b+i for i in f] for f in o.F]; s.M+=o.M; s.S+=o.S; s.U+=o.U
    def mesh(s,name,attr=None):
        V=np.concatenate(s.V); me=bpy.data.meshes.new(name); cnt=np.array([len(f) for f in s.F]); li=np.concatenate([np.asarray(f) for f in s.F])
        me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',li.astype(np.int32))
        st=np.concatenate([[0],np.cumsum(cnt)[:-1]]); me.polygons.add(len(cnt)); me.polygons.foreach_set('loop_start',st.astype(np.int32))
        names=sorted(set(s.M)); ix={n:i for i,n in enumerate(names)}
        for n in names: me.materials.append(mat(n))
        me.polygons.foreach_set('material_index',np.array([ix[m] for m in s.M],np.int32)); me.update(calc_edges=True)
        me.polygons.foreach_set('use_smooth',np.array(s.S,bool))
        # box-projected UVs in metres, explicit UVs where given
        N=np.zeros(len(cnt)*3,np.float32); me.polygons.foreach_get('normal',N); N=N.reshape(-1,3); Nl=np.repeat(N,cnt,0)
        T=np.cross(np.array([0,0,1.]),Nl); l=np.linalg.norm(T,axis=1,keepdims=True); T=np.where(l>.05,T/np.maximum(l,1e-9),np.array([1.,0,0])); B=np.cross(Nl,T)
        p=V[li]; uv=np.stack([(p*T).sum(1),(p*B).sum(1)],1)
        for i,u in enumerate(s.U):
            if u is not None: uv[st[i]:st[i]+cnt[i]]=u
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel())
        if attr is not None: a=me.attributes.new('snow','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(attr,np.float32))
        me.update(); return me
def col(name,parent=None):
    c=bpy.data.collections.get(name)
    if not c: c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
def obj(name,me,c,loc=(0,0,0),rz=0,scale=1,rx=0,ry=0):
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=(rx,ry,rz); o.scale=(scale,)*3 if np.isscalar(scale) else scale; col(c).objects.link(o); return o
# ------------------------------------------------------------------ materials
HAZE=(.072,.078,.108); HAZE_L=430.
def img(n,cs=False):
    k=n+'.png'; i=bpy.data.images.get(k)
    if not i: i=bpy.data.images.load(os.path.abspath(f'{TEX}/{n}.png')); i.name=k; i.colorspace_settings.name='sRGB' if cs else 'Non-Color'
    return i
def haze_group():
    g=bpy.data.node_groups.get('WinterHaze')
    if g: return g
    g=bpy.data.node_groups.new('WinterHaze','ShaderNodeTree'); g.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    n=g.nodes;L=g.links; i=n.new('NodeGroupInput');o=n.new('NodeGroupOutput');c=n.new('ShaderNodeCameraData')
    def M(op,a,b): m=n.new('ShaderNodeMath');m.operation=op; [L.new(v,m.inputs[k]) if not isinstance(v,(int,float)) else setattr(m.inputs[k],'default_value',v) for k,v in enumerate((a,b))]; return m.outputs[0]
    d=M('MAXIMUM',M('SUBTRACT',c.outputs['View Distance'],14.),0.); f=M('SUBTRACT',1.,M('POWER',2.71828,M('DIVIDE',d,-HAZE_L)))
    e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*HAZE,1); m=n.new('ShaderNodeMixShader'); L.new(f,m.inputs[0]);L.new(i.outputs[0],m.inputs[1]);L.new(e.outputs[0],m.inputs[2]);L.new(m.outputs[0],o.inputs[0]); return g
class NT:
    def __init__(s,name):
        m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True; s.m=m; s.t=m.node_tree; s.t.nodes.clear(); s.L=s.t.links
    def n(s,k,**kw):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,b in kw.items(): setattr(x,a,b)
        return x
    def set(s,sock,v):
        if hasattr(v,'is_output'): s.L.new(v,sock)
        elif v is not None:
            try: sock.default_value=v
            except Exception: sock.default_value=(*v,1)
    def math(s,op,a,b=None,c=None):
        x=s.n('Math',operation=op)
        for i,v in enumerate((a,b,c)): s.set(x.inputs[i],v)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode); s.set(x.inputs[0],f); s.set(x.inputs[6],a if hasattr(a,'is_output') else (*a,1)); s.set(x.inputs[7],b if hasattr(b,'is_output') else (*b,1)); return x.outputs[2]
    def mixf(s,f,a,b): x=s.n('Mix',data_type='FLOAT'); s.set(x.inputs[0],f);s.set(x.inputs[2],a);s.set(x.inputs[3],b); return x.outputs[0]
    def mixv(s,f,a,b): x=s.n('Mix',data_type='VECTOR'); s.set(x.inputs[0],f);s.set(x.inputs[4],a);s.set(x.inputs[5],b); return x.outputs[1]
    def step(s,a,b,x): r=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.set(r.inputs[0],x);s.set(r.inputs[1],a);s.set(r.inputs[2],b); return r.outputs[0]
    def tex(s,name,vec,scale=(1,1),cs=False,rot=0):
        mp=s.n('Mapping'); s.L.new(vec,mp.inputs[0]); mp.inputs[3].default_value=(scale[0],scale[1],1); mp.inputs[2].default_value=(0,0,rot)
        t=s.n('TexImage'); t.image=img(name,cs); s.L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    def sep(s,c): x=s.n('SeparateColor'); s.L.new(c,x.inputs[0]); return x.outputs
    def out(s,sh):
        h=s.t.nodes.new('ShaderNodeGroup'); h.node_tree=haze_group(); s.L.new(sh,h.inputs[0]); o=s.n('OutputMaterial'); s.L.new(h.outputs[0],o.inputs[0]); return s.m
    def bsdf(s,base,rough,normal=None,metal=0.,ior=1.45,em=None,es=0.):
        b=s.n('BsdfPrincipled'); s.set(b.inputs['Base Color'],base if hasattr(base,'is_output') else (*base,1)); s.set(b.inputs['Roughness'],rough); b.inputs['Metallic'].default_value=metal; b.inputs['IOR'].default_value=ior
        if normal is not None: s.L.new(normal,b.inputs['Normal'])
        if em is not None: s.set(b.inputs['Emission Color'],em if hasattr(em,'is_output') else (*em,1)); s.set(b.inputs['Emission Strength'],es)
        return b.outputs[0]
SNOW=(.74,.77,.83)
def pbr(name,tex=None,size=(1,1),tint=(1,1,1),rough=None,metal=0.,snow=1.,thr=(.55,.80),bump=1.,var=0.,hgt=0.,wet=1.):
    t=NT(name); geo=t.n('NewGeometry'); uv=t.n('TexCoord').outputs['UV']; pos=geo.outputs['Position']
    if tex:
        sc=(1/size[0],1/size[1]); c=t.mix(1.,t.tex(tex+'_albedo',uv,sc,True),tint,'MULTIPLY'); rh=t.sep(t.tex(tex+'_rh',uv,sc)); r=t.math('MULTIPLY',rh[0],wet) if rough is None else rough; H=rh[1]
        nm=t.n('NormalMap'); nm.inputs[0].default_value=bump; t.L.new(t.tex(tex+'_normal',uv,sc),nm.inputs[1]); N=nm.outputs[0]
    else: c=t.mix(0.,tint,tint); r=rough or .5; H=None; N=None
    if var:
        ri=t.n('ObjectInfo').outputs['Random']; hs=t.n('HueSaturation'); t.L.new(c,hs.inputs['Color'])
        t.set(hs.inputs['Hue'],t.math('MULTIPLY_ADD',ri,.030*var,.5-.013*var)); w=t.math('FRACT',t.math('MULTIPLY',ri,7.31)); t.set(hs.inputs['Value'],t.math('MULTIPLY_ADD',w,.62*var,1-.33*var)); t.set(hs.inputs['Saturation'],t.math('MULTIPLY_ADD',t.math('FRACT',t.math('MULTIPLY',ri,3.77)),.35*var,1-.2*var)); c=hs.outputs[0]
    if snow>0:
        nz=t.n('SeparateXYZ'); t.L.new(geo.outputs['Normal'],nz.inputs[0]); ns=t.sep(t.tex('noise',pos,(.31,.31))); nf=t.sep(t.tex('noise',pos,(1.7,1.7)))
        x=t.math('ADD',nz.outputs[2],t.math('MULTIPLY_ADD',ns[0],.34,-.17)); x=t.math('ADD',x,t.math('MULTIPLY_ADD',nf[1],.22,-.11))
        if H is not None and hgt: x=t.math('ADD',x,t.math('MULTIPLY_ADD',H,-hgt,hgt*.5))
        f=t.math('MULTIPLY',t.step(thr[0],thr[1],x),snow); c=t.mix(f,c,SNOW); r=t.mixf(f,r,.62)
        bp=t.n('Bump'); bp.inputs['Strength'].default_value=.38; bp.inputs['Distance'].default_value=.05; t.set(bp.inputs['Height'],t.math('ADD',t.math('MULTIPLY',nf[1],.7),t.math('MULTIPLY',ns[1],.6)))
        N=t.mixv(t.math('MULTIPLY',f,.8),N if N is not None else geo.outputs['Normal'],bp.outputs[0])
    return t.out(t.bsdf(c,r,N,metal))
def ground(name,tex,size,tint,bump=1.,wet=.62):
    """trodden snow over wet setts; vertex attribute 'snow' drives cover, setts poke through by height"""
    t=NT(name); geo=t.n('NewGeometry'); uv=t.n('TexCoord').outputs['UV']; pos=geo.outputs['Position']; sc=(1/size[0],1/size[1])
    at=t.n('Attribute',attribute_name='snow').outputs['Fac']; ns=t.sep(t.tex('noise',pos,(.155,.155))); nf=t.sep(t.tex('noise',pos,(.83,.83),rot=.6)); ft=t.sep(t.tex('footprints',pos,(1/6.,1/6.)))[0]
    c=t.mix(1.,t.tex(tex+'_albedo',uv,sc,True),tint,'MULTIPLY'); rh=t.sep(t.tex(tex+'_rh',uv,sc)); nm=t.n('NormalMap'); nm.inputs[0].default_value=bump; t.L.new(t.tex(tex+'_normal',uv,sc),nm.inputs[1])
    x=t.math('ADD',at,t.math('MULTIPLY_ADD',ns[0],.50,-.25)); x=t.math('ADD',x,t.math('MULTIPLY_ADD',nf[1],.46,-.23)); x=t.math('ADD',x,t.math('MULTIPLY_ADD',rh[1],-.40,.20)); x=t.math('ADD',x,t.math('MULTIPLY',ft,-.42))
    f=t.step(.40,.60,x); slush=t.step(.18,.55,x); wetc=t.mix(slush,t.mix(1.,c,(.62,.62,.66),'MULTIPLY'),t.mix(.28,c,(.38,.41,.47)))
    sn=t.mix(t.math('MULTIPLY',ft,.55),SNOW,(.36,.40,.48)); cc=t.mix(f,wetc,sn); r=t.mixf(f,t.math('MULTIPLY_ADD',nf[0],.18,t.math('MULTIPLY_ADD',rh[0],wet,-.10)),.6)
    bp=t.n('Bump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.05; t.set(bp.inputs['Height'],t.math('SUBTRACT',t.math('MULTIPLY',nf[1],.55),ft))
    return t.out(t.bsdf(cc,r,t.mixv(t.math('MULTIPLY',f,.86),nm.outputs[0],bp.outputs[0])))
def water(name):
    t=NT(name); pos=t.n('NewGeometry').outputs['Position']; a=t.tex('water_normal',pos,(1/8.,1/8.)); b=t.tex('water_normal',pos,(1/19.,1/15.),rot=.35)
    nm=t.n('NormalMap',space='WORLD') if False else t.n('NormalMap'); nm.inputs[0].default_value=.52; t.L.new(t.mix(.45,a,b),nm.inputs[1])
    return t.out(t.bsdf((.0035,.0060,.0085),.07,nm.outputs[0],ior=1.34))
def glass(name,strength,tint=(1,.80,.55),dark=False):
    t=NT(name); uv=t.n('TexCoord').outputs['UV']; ga=t.n('Gamma'); t.L.new(t.tex('interior',uv,(1,1),True),ga.inputs[0]); ga.inputs[1].default_value=1.22; e=t.mix(1.,ga.outputs[0],tint,'MULTIPLY')
    ri=t.n('ObjectInfo').outputs['Random']; s=t.math('MULTIPLY',strength,t.math('MULTIPLY_ADD',ri,.5,.75))
    return t.out(t.bsdf((.012,.015,.02),.08,None,em=e,es=s,ior=1.5))
def emit(name,c,s): t=NT(name); return t.out(t.bsdf(c,.4,None,em=c,es=s))
def chalk(name): t=NT(name); return t.out(t.bsdf(t.tex('chalk',t.n('TexCoord').outputs['UV'],(1,1),True),.7))
def sky_boxes(name):
    t=NT(name); return t.out(t.bsdf((.02,.022,.03),.8,None,em=t.tex('skyline',t.n('TexCoord').outputs['UV'],(1/70.,1/70.),True),es=.9))
DEF={
 'brick':lambda n:pbr(n,'brick',(2.2,1.92),(.62,.62,.60),var=1.,snow=.95),
 'brick_mill':lambda n:pbr(n,'brick',(2.2,1.92),(.90,.93,.78),snow=.9),
 'brick_quay':lambda n:pbr(n,'brick',(2.2,1.92),(.40,.44,.40),snow=.9,wet=.6),
 'brick_bridge':lambda n:pbr(n,'brick',(2.2,1.92),(.58,.56,.54),snow=.95),
 'brick_arch':lambda n:pbr(n,'brick',(2.2,1.92),(.66,.60,.56),snow=.6,var=.6),
 'coping':lambda n:pbr(n,'brick',(2.2,1.92),(.62,.60,.58),snow=1.,thr=(.30,.52)),
 'stone':lambda n:pbr(n,None,tint=(.23,.22,.205),rough=.7,thr=(.5,.72)),
 'cream':lambda n:pbr(n,None,tint=(.55,.49,.38),rough=.45,snow=1.,thr=(.55,.75)),
 'white':lambda n:pbr(n,None,tint=(.66,.64,.58),rough=.45,snow=1.,thr=(.55,.75)),
 'sash':lambda n:pbr(n,None,tint=(.012,.022,.020),rough=.3,snow=1.,thr=(.6,.8)),
 'door':lambda n:pbr(n,None,tint=(.012,.028,.024),rough=.28,snow=0),
 'door_red':lambda n:pbr(n,'wood',(1.6,1.6),(.30,.09,.035),rough=.35,snow=0),
 'lead':lambda n:pbr(n,None,tint=(.12,.15,.18),rough=.5,snow=1.,thr=(.5,.72)),
 'roof_slate':lambda n:pbr(n,'pantile',(2.0,2.4),(.105,.125,.165),snow=.94,thr=(.42,.74),hgt=.80,var=.4),
 'roof_red':lambda n:pbr(n,'pantile',(2.0,2.4),(.46,.13,.065),snow=.94,thr=(.44,.76),hgt=.85,var=.4),
 'iron':lambda n:pbr(n,None,tint=(.010,.013,.014),rough=.32,snow=1.,thr=(.60,.82)),
 'iron_green':lambda n:pbr(n,None,tint=(.012,.030,.026),rough=.32,snow=1.,thr=(.42,.66)),
 'chrome':lambda n:pbr(n,None,tint=(.5,.5,.5),rough=.25,metal=1.,snow=.9,thr=(.7,.9)),
 'rubber':lambda n:pbr(n,None,tint=(.012,.012,.012),rough=.6,snow=.95,thr=(.72,.92)),
 'red_lens':lambda n:pbr(n,None,tint=(.35,.01,.01),rough=.2,snow=0),
 'wood_varnish':lambda n:pbr(n,'wood',(1.6,1.6),(.50,.19,.050),rough=.26,snow=1.,thr=(.58,.8)),
 'wood_mast':lambda n:pbr(n,'wood',(1.6,1.6),(.52,.20,.06),rough=.32,snow=.5,thr=(.8,.95)),
 'wood_timber':lambda n:pbr(n,'wood',(1.6,1.6),(.52,.33,.17),snow=1.,thr=(.62,.85)),
 'wood_grey':lambda n:pbr(n,'wood',(1.6,1.6),(.26,.22,.18),snow=1.,thr=(.55,.78)),
 'wood_dark':lambda n:pbr(n,'wood',(1.6,1.6),(.075,.060,.048),snow=1.,thr=(.6,.8)),
 'hull_black':lambda n:pbr(n,None,tint=(.010,.011,.014),rough=.25,snow=0),
 'hull_red':lambda n:pbr(n,None,tint=(.16,.014,.012),rough=.3,snow=0),
 'hull_white':lambda n:pbr(n,None,tint=(.60,.60,.56),rough=.35,snow=1.,thr=(.6,.8)),
 'canvas':lambda n:pbr(n,None,tint=(.58,.52,.42),rough=.85,snow=.85,thr=(.62,.95)),
 'canvas_dark':lambda n:pbr(n,None,tint=(.10,.03,.03),rough=.85,snow=.9,thr=(.55,.85)),
 'rope':lambda n:pbr(n,None,tint=(.34,.29,.21),rough=.9,snow=.7,thr=(.7,.95)),
 'rig':lambda n:pbr(n,None,tint=(.045,.040,.034),rough=.8,snow=0),
 'bark':lambda n:pbr(n,'wood',(.5,.5),(.085,.070,.058),rough=.9,snow=.95,thr=(.50,.74),bump=1.5),
 'terracotta':lambda n:pbr(n,None,tint=(.34,.12,.060),rough=.8,snow=1.),
 'leaf':lambda n:pbr(n,None,tint=(.016,.040,.018),rough=.7,snow=.95,thr=(.35,.85)),
 'snowcap':lambda n:pbr(n,None,tint=SNOW,rough=.6,snow=1.,thr=(-3.,-2.)),
 'field':lambda n:pbr(n,None,tint=(.05,.05,.055),rough=.8,snow=.9,thr=(.80,1.1)),
 'cobble':lambda n:ground(n,'cobble',(2.4,2.4),(1.,.92,.84)),
 'paver':lambda n:ground(n,'paver',(2.,2.),(.66,.70,.70)),
 'water':water,
 'glass_lit':lambda n:glass(n,1.75,(.98,1.,.50)),
 'glass_shop':lambda n:glass(n,1.75,(.98,1.,.56)),
 'glass_cafe':lambda n:glass(n,1.15,(.98,.98,.48)),
 'glass_dim':lambda n:glass(n,.36,(1,.95,.50)),
 'glass_dark':lambda n:glass(n,.012,(.5,.6,.9)),
 'lampglass':lambda n:emit(n,(1.,.56,.20),14.),
 'bulb':lambda n:emit(n,(1.,.58,.22),32.),
 'menu':lambda n:emit(n,(1.,.80,.50),1.3),
 'flake':lambda n:emit(n,(.62,.68,.80),.16),
 'chalk':chalk,'skyline':sky_boxes,
 'flag':lambda n:pbr(n,None,tint=(.30,.02,.02),rough=.8,snow=0),
}
def mat(n):
    if n not in MATS: MATS[n]=DEF[n](n)
    return MATS[n]
