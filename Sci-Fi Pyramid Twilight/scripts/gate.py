"""03_Carved_Stone_Gate : plain carved sandstone ring with an amber/blue spiral starfield"""
from lib import *
from terrain import h1
import os
C3='03_Carved_Stone_Gate'; GA=math.radians(60); GP=(-4.62,15.3); GZ=2.42; R0,R1,R2=1.82,2.06,2.85
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def X(): return Matrix.Translation((GP[0],GP[1],GZ))@rotz(GA)
def materials():
    p=os.path.join(ROOT,'textures','glyph_strip.png')
    if not os.path.exists(p): import glyphs; glyphs.main(p)
    img=bpy.data.images.load(os.path.abspath(p)); img.colorspace_settings.name='Non-Color'
    def g(n): t=n('ShaderNodeTexImage',n('ShaderNodeTexCoord').outputs['UV'],image=img); return n('ShaderNodeSeparateColor',t.outputs[0]).outputs[0]
    toon('Glyph_Panel','#e6b574',scale=1.6,amount=.12,color=lambda n,b:n.mix(n.m('MULTIPLY',n.ss(g(n),.15,.6),.86),b,lin('#6b3f1f')),normal=lambda n:n('ShaderNodeBump',.8,.03,ins={'Height':n.m('SUBTRACT',1.,g(n))}).outputs[0])
    toon('Gate_Sandstone_A','#e3b06c',scale=1.4,amount=.17); toon('Gate_Sandstone_B','#d8a05c',scale=1.4,amount=.17); toon('Gate_Sandstone_C','#ecbf80',scale=1.4,amount=.17); toon('Gate_Sandstone_Inner','#cda06e',scale=1.8,amount=.14)
    portal_mats()
def anim(sock,expr):
    dr=sock.driver_add('default_value').driver; dr.type='SCRIPTED'; dr.expression=expr
def portal_mats():
    def polar(n):
        s=n('ShaderNodeSeparateXYZ',n('ShaderNodeTexCoord').outputs['Object']).outputs; r=n.m('DIVIDE',n('ShaderNodeVectorMath',n('ShaderNodeTexCoord').outputs['Object'],operation='LENGTH').outputs['Value'],R0); return s,r,n.m('ARCTAN2',s[2],s[0])
    def arms(n,r,th,k,tw,spd,wob,seed):
        t=n('ShaderNodeValue'); t.label='Swirl_Phase'; anim(t.outputs[0],f'frame*{spd}'); co=n('ShaderNodeTexCoord').outputs['Object']
        nz=n.m('MULTIPLY',n.m('SUBTRACT',n.noise(n('ShaderNodeVectorMath',co,(seed,0,seed),operation='ADD').outputs[0],1.9,4.,.6),.5),wob)
        ph=n.m('ADD',n.m('ADD',n.m('MULTIPLY',th,k),n.m('MULTIPLY',n.m('LOGARITHM',n.m('ADD',r,.07),math.e),tw)),n.m('ADD',nz,n.m('MULTIPLY',t.outputs[0],-1.))); return n.m('ADD',n.m('MULTIPLY',n.m('COSINE',ph),.5),.5)
    m,n=mat('Portal_Starfield_Spiral'); s,r,th=polar(n); co=n('ShaderNodeTexCoord').outputs['Object']
    A=arms(n,r,th,4.,6.2,.03,3.2,0.); B=arms(n,r,th,4.,6.2,.03,4.6,5.); F2=arms(n,r,th,9.,11.,.03,6.5,2.)
    c=n.mix(n.ss(B,.35,.75),lin('#10133f'),lin('#1f2f86')); c=n.mix(n.m('MULTIPLY',n.ss(B,.72,.92),.8),c,lin('#3f7fe0'))
    f=n.m('SUBTRACT',1.,n.ss(r,.40,.86)); c=n.mix(n.m('MULTIPLY',n.ss(A,.42,.62),n.m('MULTIPLY',f,.75)),c,lin('#a8682f')); c=n.mix(n.m('MULTIPLY',n.ss(A,.66,.82),f),c,lin('#f0a43c')); c=n.mix(n.m('MULTIPLY',n.ss(A,.86,.97),n.m('MULTIPLY',f,.9)),c,lin('#ffe0a0'))
    c=n.mix(n.m('MULTIPLY',n.m('SUBTRACT',1.,n.ss(r,.05,.42)),.8),c,lin('#f7b552')); c=n.mix(n.m('SUBTRACT',1.,n.ss(r,.02,.17)),c,(1.25,1.12,.85,1))
    for sc,rd,cut in((6.,.075,.45),(12.,.085,.62),(22.,.10,.74)):
        v=n('ShaderNodeTexVoronoi',n('ShaderNodeCombineXYZ',s[0],s[2],0.).outputs[0],ins={'Scale':sc},voronoi_dimensions='2D'); q=n('ShaderNodeSeparateColor',v.outputs['Color']).outputs
        k=n.m('MULTIPLY',n.m('SUBTRACT',1.,n.ss(v.outputs['Distance'],rd*.35,rd)),n.ss(q[0],cut,cut+.05)); c=n.mix(k,c,n.mix(n.ss(q[1],.4,.6),(1.2,1.0,.66,1),(.95,1.15,1.3,1)))
    c=n.mix(n.m('MULTIPLY',n.m('MULTIPLY',n.ss(F2,.78,.95),n.ss(r,.14,.3)),.5),c,n.mix(n.ss(r,.45,.75),lin('#ffd48a'),lin('#58a6f2'))); c=n.mix(n.ss(r,.90,.985),c,lin('#2fb0ee')); n('ShaderNodeOutputMaterial',n('ShaderNodeEmission',c,1.05).outputs[0])
    m,n=mat('Portal_Swirl_Veil'); s,r,th=polar(n); A=arms(n,r,th,5.,7.,.045,2.6,9.); k=n.m('MULTIPLY',n.m('MULTIPLY',n.ss(A,.80,.96),n.m('MULTIPLY',n.ss(r,.38,.7),.34)),1.)
    n('ShaderNodeOutputMaterial',n('ShaderNodeMixShader',k,n('ShaderNodeBsdfTransparent').outputs[0],n('ShaderNodeEmission',n.mix(n.ss(r,.45,.9),lin('#ffd58a'),lin('#52b9ff')),1.1).outputs[0]).outputs[0]); m.surface_render_method='BLENDED'
    m,n=mat('Portal_Rim_Glow'); s,r,th=polar(n); A=arms(n,r,th,7.,16.,.07,5.,3.); k=n.ss(n.m('ADD',r,n.m('MULTIPLY',A,.11)),.93,1.02); c=n.mix(n.ss(n.m('ADD',r,n.m('MULTIPLY',A,.05)),.96,1.0),lin('#2aa6f0'),(.55,1.02,1.1,1))
    n('ShaderNodeOutputMaterial',n('ShaderNodeMixShader',k,n('ShaderNodeBsdfTransparent').outputs[0],n('ShaderNodeEmission',c,1.05).outputs[0]).outputs[0]); m.surface_render_method='BLENDED'
    energy('Portal_Light_Beads',core='#ffffff',edge='#5fd8ff',strength=1.35)
def arcblock(M,r0,r1,a0,a1,y0,y1,mt,seg=5,b=.03,jit=0.,R=rng):
    P=[(r0,y0+b),(r0+b,y0),(r1-b,y0),(r1,y0+b),(r1,y1-b),(r1-b,y1),(r0+b,y1),(r0,y1-b)]; cr,cy=(r0+r1)/2,(y0+y1)/2; v=[]
    A=[a0]+list(np.linspace(a0+b/cr,a1-b/cr,seg))+[a1]; j=R.uniform(-jit,jit,(len(A),8,2)); wob=R.uniform(-jit,jit,8)
    for i,a in enumerate(A):
        e=i in(0,len(A)-1)
        for k,(r,y) in enumerate(P):
            if e: r=cr+(r-cr)*(1-2*b/(r1-r0)); y=cy+(y-cy)*(1-2*b/(y1-y0))
            if r>cr: r+=j[i,k,0]*1.6+wob[k//4]
            y+=j[i,k,1]*.35; v.append((r*math.cos(a),y,r*math.sin(a)))
    n=len(A); f=[(i*8+k,(i+1)*8+k,(i+1)*8+(k+1)%8,i*8+(k+1)%8) for i in range(n-1) for k in range(8)]+[tuple(range(8)),tuple((n-1)*8+k for k in range(8))[::-1]]
    M.add(v,f,mt,None,X())
def build():
    R=np.random.default_rng(21); n=16; T=.44
    for i in range(n):
        a0=math.tau*i/n+math.pi/2+math.pi/n+.006; a1=a0+math.tau/n-.012; M=MB(); mt='Gate_Sandstone_'+R.choice(list('AABC')); arcblock(M,R1+.012,R2+R.uniform(-.045,.05),a0,a1,-T+R.uniform(-.02,.02),T,mt,6,.04,.022,R)
        for y,sg in((-T-.028,1),(T+.028,-1)): # inscription panels, front and back
            ri,ro=R1+.10,R2-.13; ns=8; pad=.045; v=[];uv=[];f=[]
            for k in range(ns+1):
                a=a0+pad+(a1-a0-2*pad)*k/ns; u=(2*i+2*(1-k/ns if sg>0 else k/ns))/32
                for r_,vv in((ri,0.04),(ro,.96)): v.append((r_*math.cos(a),y,r_*math.sin(a))); uv.append((u,vv))
            m0=len(v); v+=[(p[0],p[1]+sg*.05,p[2]) for p in v]
            for k in range(ns): q=(2*k,2*k+1,2*k+3,2*k+2); f.append(q if sg>0 else q[::-1])
            U=[[uv[c] for c in q] for q in f]
            per=[2*k for k in range(ns+1)]+[2*k+1 for k in range(ns,-1,-1)]
            for p,q in zip(per,per[1:]+per[:1]): f.append((p,q,q+m0,p+m0) if sg<0 else (q,p,p+m0,q+m0)); U.append([(0,0)]*4)
            M.add(v,f,'Glyph_Panel',U,X())
        M.obj(f'Gate_Ring_Block_{i+1:02d}',C3,angle=28)
    M=MB(); k=28
    for i in range(k): a0=math.tau*i/k+.03+.008; arcblock(M,R0,R1-.008,a0,a0+math.tau/k-.016,-.33+R.uniform(-.015,.015),.33,'Gate_Sandstone_Inner',4,.022,.008,R)
    M.obj('Gate_Ring_Inner_Lining',C3,angle=28)
    def disc(nm,mt,y,r0,seg=96):
        M=MB(); A=np.linspace(0,math.tau,seg,endpoint=False); rs=[r0,R0*.5,R0*.8,R0+.02] if r0<.1 else [r0,R0+.02]; v=[(r*math.cos(a),0,r*math.sin(a)) for r in rs for a in A]
        f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(rs)-1) for j in range(seg)]
        if r0<.1: f.append(tuple(range(seg))[::-1])
        M.add(v,f,mt); o=M.obj(nm,C3,origin=(0,0,0),flat=True); o.matrix_world=X()@Matrix.Translation((0,y,0)); o.visible_shadow=False; return o
    disc('Portal_Layer_1_Starfield','Portal_Starfield_Spiral',.10,.05).lineart.usage='OCCLUSION_ONLY'
    disc('Portal_Layer_2_Swirl_Veil','Portal_Swirl_Veil',.02,.05).lineart.usage='EXCLUDE'; disc('Portal_Layer_3_Rim_Glow','Portal_Rim_Glow',-.06,R0*.72).lineart.usage='EXCLUDE'
    M=MB()
    for i in range(54): a=R.uniform(0,math.tau); r=R0*R.uniform(.90,.985); M.sph((r*math.cos(a),R.uniform(-.20,-.08),r*math.sin(a)),R.uniform(.009,.026),'Portal_Light_Beads',8)
    o=M.obj('Portal_Edge_Light_Beads',C3,origin=(0,0,0)); o.matrix_world=X(); o.lineart.usage='EXCLUDE'; o.visible_shadow=False
