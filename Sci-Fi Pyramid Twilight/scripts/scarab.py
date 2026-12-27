"""04_Scarab_Desert_Walker : bronze scarab-shaped walker, six mechanical legs.  local x=forward, y=left, z=up"""
from lib import *
from terrain import h1
C4='04_Scarab_Desert_Walker'; POS=(4.48,16.3); HEAD=math.radians(-149); SC=.92
BR,BD,GM,JT,GL,EN='Bronze_Shell','Bronze_Frame','Gunmetal_Underbody','Bronze_Leg','Glass_Tinted','Energy_Vent'
def materials():
    def rust(n,b):
        p=n('ShaderNodeTexCoord').outputs['Object']; a=n.noise(p,1.15,5.,.6,.5); g=n.noise(n('ShaderNodeVectorMath',p,(4,2,7),operation='ADD').outputs[0],1.5,5.,.62,.4)
        c=n.mix(n.ss(a,.53,.57),b,lin('#a4561f')); c=n.mix(n.m('MULTIPLY',n.ss(a,.62,.65),.8),c,lin('#7d3f1b')); return n.mix(n.m('MULTIPLY',n.ss(g,.63,.67),.75),c,lin('#6f9a80'))
    toon(BR,'#d39343',shadow=(.50,.33,.38,1),scale=1.6,amount=.14,metal=.75,color=rust); toon(BD,'#ad6f30',shadow=(.50,.34,.40,1),scale=2.,amount=.12,metal=.7)
    toon(JT,'#c4833a',shadow=(.50,.34,.40,1),scale=2.,amount=.12,metal=.7); toon(GM,'#4d4a50',shadow=(.45,.40,.55,1),scale=2.,metal=.5); toon('Rivet_Dark','#6b4220',metal=.6)
    # stylised dark glass with two painted reflections
    m,n=mat(GL); q=n('ShaderNodeSeparateXYZ',n('ShaderNodeTexCoord').outputs['Object']).outputs; d=n.m('ADD',n.m('ADD',q[1],n.m('MULTIPLY',q[2],.75)),n.m('MULTIPLY',q[0],-.35)); f=n.m('FRACT',n.m('MULTIPLY',d,.95))
    c=n.mix(n.ss(q[2],.8,2.1),lin('#131a26'),lin('#34495c')); k=n.m('ADD',n.m('MULTIPLY',n.ss(f,.30,.32),n.m('SUBTRACT',1.,n.ss(f,.47,.49))),n.m('MULTIPLY',n.ss(f,.53,.545),n.m('SUBTRACT',1.,n.ss(f,.58,.595)))); c=n.mix(n.m('MULTIPLY',k,.38),c,lin('#9fbccb'))
    n('ShaderNodeOutputMaterial',n('ShaderNodeEmission',c,1.).outputs[0]); m.diffuse_color=lin('#1c2733')
    energy(EN,core='#c8fff6',edge='#19dccb',strength=1.2)
def ell(c,r):
    c=np.array(c);r=np.array(r)
    def fn(u,v): # u: angle around x axis (0=right side(-y),pi=left) , v: angle along x (-pi/2 tail .. pi/2 front)
        d=np.array([math.sin(v),-math.cos(v)*math.cos(u),math.cos(v)*math.sin(u)]); n=d/r; return c+d*r,n/np.linalg.norm(n)
    return fn
def rivets(M,fn,pts,th,r=.028):
    for u,v in pts: p,n=fn(u,v); M.lathe([(r,0),(r*.8,r*.45),(r*.3,r*.65)],7,'Rivet_Dark',frame(p+n*th,n))
def build():
    materials(); z0=h1(*POS); root=bpy.data.objects.new('Scarab_Walker_Root',None); root.empty_display_size=.6; coll(C4).objects.link(root); root.matrix_world=Matrix.Translation((*POS,z0))@rotz(HEAD)@Matrix.Scale(SC,4); bpy.context.view_layer.update(); RT=root.matrix_world.copy()
    def put(M,nm,ang=30): o=M.obj(nm,C4,origin=(0,0,0),angle=ang); o.matrix_world=RT; o.parent=root; o.matrix_parent_inverse=RT.inverted(); return o
    pi=math.pi; ab=ell((-1.05,0,1.22),(1.95,1.42,1.22))
    # -- under body
    M=MB(); M.sph((-1.0,0,1.18),(1.86,1.33,.62),GM,28); 
    for k in range(6): x=-2.35+k*.5; w=math.sqrt(max(0,1-((x+1.)/1.9)**2)); M.tube([(x,-1.37*w*math.cos(a),1.165-.65*w*math.sin(a)) for a in np.linspace(.12,pi-.12,14)],.07,GM,8)
    M.sph((.85,0,1.18),(.95,1.0,.52),GM,24); M.sph((-1.05,0,1.24),(1.88,1.35,1.14),GM,30); M.sph((.80,0,1.20),(.98,1.06,.86),GM,28); put(M,'Scarab_Underbody',50).lineart.usage='NO_INTERSECTION'
    # -- elytra: riveted plates
    M=MB(); th=.055; g=.013
    vs=[-1.50,-.98,-.42,.12,.60]; us=[(.06,.62),(.62,1.08),(1.08,pi/2-.012)]
    for sd in(0,1):
        for i,(v0,v1) in enumerate(zip(vs[:-1],vs[1:])):
            for j,(u0,u1) in enumerate(us):
                sh=(.09 if (i+j)%2 else -.07)*(0<i); sh1=(.09 if (i+1+j)%2 else -.07)*(i<3); a,b=u0+g,u1-g; c_,d_=v0+sh*.7+g*.8,v1+sh1*.7-g*.8
                fn=(lambda u,v:ab(u,v)) if sd==0 else (lambda u,v:ab(pi-u,v))
                if sd==0: M.patch(fn,a,b,c_,d_,7,7,th,BR)
                else: M.patch(fn,b,a,c_,d_,7,7,th,BR)
                mu,mv=.05/max(.35,math.cos((c_+d_)/2)),.055
                if v0>-1.4: rivets(M,fn,[(a+mu,c_+mv),(b-mu,c_+mv),(a+mu,d_-mv),(b-mu,d_-mv)],th)
    put(M,'Scarab_Elytra_Plates')
    M=MB() # rims: lower edge, seam, front collar
    rim=ell((-1.05,0,1.22),(2.01,1.48,1.28)); 
    for u in(.035,pi-.035): M.tube([rim(u,v)[0] for v in np.linspace(-1.5,.66,28)],.055,BD,8)
    M.tube([rim(pi/2,v)[0]+np.array((0,0,-.02)) for v in np.linspace(-1.5,.62,26)],.035,BD,8)
    M.tube([rim(u,.66)[0] for u in np.linspace(0.0,pi,30)],.075,BD,10)
    put(M,'Scarab_Shell_Rims')
    # -- thorax with cockpit glass
    tx=ell((.80,0,1.20),(1.04,1.12,.93)); M=MB(); G=MB()
    for a,b in((.03,.42),(pi-.42,pi-.03)):
        for v0,v1 in((-.22,.42),(.44,1.05)): M.patch(tx,a,b,v0,v1,6,8,.06,BR); rivets(M,tx,[(a+.07,v0+.07),(b-.07,v0+.07),(a+.07,v1-.08),(b-.07,v1-.08)],.06)
    M.patch(tx,.44,pi-.44,-.24,.10,20,5,.06,BR); rivets(M,tx,[(u,-.02) for u in np.linspace(.6,pi-.6,9)],.06)
    for a,b in((.46,1.10),(1.13,pi-1.13),(pi-1.10,pi-.46)): G.patch(tx,a,b,.14,1.02,10,10,.03,GL)
    for u in(.45,1.115,pi-1.115,pi-.45): M.tube([tx(u,v)[0]+tx(u,v)[1]*.035 for v in np.linspace(.10,1.05,14)],.042,BD,8)
    for v,r in((.115,.05),(1.04,.055)): M.tube([tx(u,v)[0]+tx(u,v)[1]*.03 for u in np.linspace(.03,pi-.03,30)],r,BD,8)
    put(M,'Scarab_Thorax_Plates'); put(G,'Scarab_Cockpit_Glass')
    # -- side vents
    M=MB(); V=MB()
    for sd in(0,1):
        fn=(lambda u,v:tx(u,v)) if sd==0 else (lambda u,v:tx(pi-u,v))
        for k in range(4): 
            u0,v0=.10,-.12+k*.115; 
            (V.patch(fn,u0,.30,v0,v0+.06,2,2,.075,EN) if sd==0 else V.patch(fn,.30,u0,v0,v0+.06,2,2,.075,EN))
        fa=(lambda u,v:ab(u,v)) if sd==0 else (lambda u,v:ab(pi-u,v))
        for k in range(3): (V.patch(fa,.72,.96,.42+k*.055,.45+k*.055,2,1,.072,EN) if sd==0 else V.patch(fa,.96,.72,.42+k*.055,.45+k*.055,2,1,.072,EN))
    put(V,'Scarab_Energy_Vents')
    # -- head
    hd=ell((1.88,0,.98),(.66,.70,.50)); M=MB(); M.sph((1.88,0,.98),(.64,.68,.48),BD,26); M.sph((1.55,0,1.05),(.40,.70,.50),GM,20)
    M.patch(hd,.12,pi-.12,-.55,.35,18,7,.05,BR); M.patch(hd,.55,pi-.55,.38,1.15,12,7,.05,BR); rivets(M,hd,[(u,.22) for u in np.linspace(.75,pi-.75,6)]+[(.85,.55),(pi-.85,.55)],.05,.024)
    for k,y in enumerate((-.36,-.18,0,.18,.36)): M.cyl((2.34-.5*abs(y)*.5,y,.92),(2.66-.55*abs(y),y*1.06,.70),.085,BR,6,.035)  # digging teeth
    for s in(-1,1): # mandibles
        P=[(2.22,s*.34,.74),(2.48,s*.50,.60),(2.76,s*.46,.47),(2.92,s*.26,.42)]; M.tube(catm(P),np.linspace(.095,.03,len(catm(P))),JT,8); M.sph((2.2,s*.33,.75),.13,BD,12)
    put(M,'Scarab_Head',32)
    M=MB(); E=MB()
    for s in(-1,1):
        c=Vector((2.00,s*.60,1.06)); d=Vector((.55,s*.80,.18)).normalized(); X=frame(c,d); M.lathe([(.27,-.12),(.29,.02),(.27,.09),(.225,.10)],20,BD,X); E.sph((0,0,.02),(.225,.225,.20),GL,20,X)
        A=catm([(2.12,s*.26,1.36),(2.24,s*.36,1.66),(2.46,s*.52,1.80),(2.74,s*.66,1.76)]); M.tube(A,np.linspace(.042,.026,len(A)),JT,8); M.lathe([(.095,-.04),(.095,.05),(.06,.09)],10,BD,frame((2.12,s*.26,1.36),(.2,s*.1,1)))
        for k in range(5,len(A)-3,6): M.sph(A[k],.052,BD,8)
        M.sph(A[-1],(.085,.085,.075),BR,12)
    put(M,'Scarab_Eye_Rims_Antennae',32); put(E,'Scarab_Eyes_Glass',180)
    # -- six legs, feet placed on the sampled sand height
    inv=RT.inverted()
    for i,(hx,hy,fx,fy,kx,ky,kz) in enumerate(((1.10,.84,2.05,2.05,1.72,1.62,1.52),(.15,1.08,.42,2.62,.32,2.02,1.60),(-1.35,1.10,-2.25,2.45,-1.92,1.95,1.55))):
        for s,nm in((-1,'Right'),(1,'Left')):
            M=MB(); H_=Vector((hx,s*hy,1.02)); w=RT@Vector((fx,s*fy,0)); fz=(h1(w.x,w.y)-z0)/SC; F=Vector((fx,s*fy,fz)); K=Vector((kx,s*ky,kz)); A=F+Vector((0,0,.20)); out=(K-H_); 
            M.sph(H_,.23,GM,14); M.cyl(H_-Vector((0,s*.25,0)),H_+Vector((0,s*.10,0)),.26,BD,14)
            d=(K-H_).normalized(); M.cyl(H_+d*.16,K-d*.10,.115,GM,10); M.cyl(H_+d*.24,H_+d*((K-H_).length*.80),.175,JT,8,.135); M.cyl(H_+d*.22,H_+d*.32,.205,BD,10)
            sd=d.cross(Vector((0,0,1))).normalized(); M.cyl(K-sd*.19,K+sd*.19,.185,BD,16); M.cyl(K-sd*.22,K+sd*.22,.085,'Rivet_Dark',8)
            e=(A-K).normalized(); L=(A-K).length; M.cyl(K+e*.12,K+e*L*.58,.165,JT,8,.125); M.cyl(K+e*L*.5,A,.07,GM,10); M.cyl(K+e*L*.55,K+e*L*.62,.15,BD,10)
            up=Vector((d.x,d.y,0)).normalized(); M.cyl(K+e*.22+up*.17,K+e*L*.72+up*.15,.035,GM,8); M.cyl(K+e*.20+up*.17,K+e*L*.42+up*.165,.055,BD,8)   # piston
            M.cyl(A-sd*.13,A+sd*.13,.12,BD,12); M.lathe([(.20,-.08),(.20,.0),(.11,.12)],10,GM,Matrix.Translation(F))
            for a in(0,2.2,-2.2): # three splayed toes
                q=Matrix.Rotation(a,3,'Z')@up; t=F+q*.36; wt=RT@t; t.z=(h1(wt.x,wt.y)-z0)/SC+.015; M.tube([F+Vector((0,0,.12))+q*.05,F+q*.2+Vector((0,0,.11)),t],[.085,.075,.03],JT,6)
            put(M,f'Scarab_Leg_{nm}_{("Front","Middle","Rear")[i]}',32)
def catm(P):
    from terrain import catmull
    return catmull(P,8)
