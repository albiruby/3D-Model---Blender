"""05_Hovering_Drones : two crane drones + two distant saucer platforms"""
from lib import *
from sky import sky_dir
C5='05_Hovering_Drones'; LIGHTS=[]
A,D='Drone_Hull_Gray','Drone_Hull_Dark'
def cone_mat():
    m,n=mat('Thruster_Exhaust_Glow'); z=n('ShaderNodeSeparateXYZ',n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; f=n('ShaderNodeLayerWeight',ins={'Blend':.3}).outputs['Facing']
    k=n.m('MULTIPLY',n.m('MULTIPLY',n.m('POWER',n.m('ADD',z,1.),1.6),n.m('SUBTRACT',1.,n.ss(f,.25,.95))),.75)
    n('ShaderNodeOutputMaterial',n('ShaderNodeMixShader',k,n('ShaderNodeBsdfTransparent').outputs[0],n('ShaderNodeEmission',lin('#4feedd'),1.05).outputs[0]).outputs[0]); m.surface_render_method='BLENDED'
def exhaust(nm,X,r0,r1,L):
    M=MB(); M.lathe([(r0+(r1-r0)*t**.8,-t) for t in np.linspace(1,0,9)],20,'Thruster_Exhaust_Glow',caps=False); o=M.obj(nm,C5,origin=(0,0,0),angle=180); o.matrix_world=X@Matrix.Scale(L,4,(0,0,1)); o.lineart.usage='EXCLUDE'; o.visible_shadow=False
def crane(nm,p,yaw,L,drop,blk,ry):
    X=Matrix.Translation(p)@rotz(yaw); M=MB()   # local x = arm direction
    M.lathe([(1.1,-.75),(1.9,-.55),(2.35,-.15),(2.35,.12),(1.9,.35)],22,A,X); M.lathe([(1.2,-1.05),(1.25,-.7)],18,D,X)
    M.bbox((-.25,0,.75),(2.9,2.2,.95),.14,A,X); M.bbox((-1.75,0,.65),(1.0,1.7,.75),.12,D,X); M.bbox((1.15,0,.70),(.75,1.3,.62),.10,D,X)
    for s in(-1,1):
        M.bbox((-.35,s*1.18,.72),(1.7,.30,.58),.07,D,X)
        for k in range(3): M.box((-.9+k*.5,s*1.36,.74),(.30,.06,.34),'Drone_Window',X)
        M.cyl(X@Vector((-1.9,s*.5,.7)),X@Vector((-2.7,s*.5,.7)),.30,D,12,.24)
        for k in range(2): M.add([(-.9-k*.6,s*.55,1.2),(-.35-k*.6,s*.55,1.2),(-1.0-k*.75,s*.8,2.25-.3*k),(-1.2-k*.75,s*.8,2.25-.3*k),(-.9-k*.6,s*.67,1.2),(-.35-k*.6,s*.67,1.2),(-1.0-k*.75,s*.9,2.25-.3*k),(-1.2-k*.75,s*.9,2.25-.3*k)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],A,None,X)
    M.obj(nm+'_Hull',C5)
    M=MB(); M.sph((.15,0,1.2),(.72,.72,.62),'Energy_Turquoise_Core' if 0 else 'Drone_Sensor_Dome',18,X,True); M.sph((0,0,-1.0),(1.0,1.0,.28),'Energy_Turquoise_Core',18,X); M.obj(nm+'_Thruster_Core',C5,angle=180); exhaust(nm+'_Thruster_Exhaust',X@Matrix.Translation((0,0,-1.15)),.95,.25,3.2)
    M=MB(); h=.34; q=int(L/.75); x0,x1=1.3,1.3+L
    for y in(-h,h):
        for z in(.55,.55+2*h): M.cyl(X@Vector((x0,y,z)),X@Vector((x1,y,z)),.06,A,6)
    xs=np.linspace(x0,x1,q+1)
    for k in range(q):
        a,b=(0,1) if k%2 else(1,0)
        for y in(-h,h): M.cyl(X@Vector((xs[k],y,.55+2*h*a)),X@Vector((xs[k+1],y,.55+2*h*b)),.042,A,5)
        for z in(.55,.55+2*h): M.cyl(X@Vector((xs[k],-h,z)),X@Vector((xs[k],h,z)),.042,A,5)
    M.bbox((x1+.1,0,.85),(.75,1.0,1.0),.08,D,X); M.cyl(X@Vector((x1+.1,-.62,.75)),X@Vector((x1+.1,.62,.75)),.30,A,14)
    M.cyl(X@Vector((-.2,0,1.9)),X@Vector((x1,0,1.32)),.03,D,5); M.cyl(X@Vector((-.3,0,1.2)),X@Vector((-.2,0,1.95)),.09,D,6); M.obj(nm+'_Crane_Arm',C5)
    c=X@Vector((x1+.1,0,.6)); hk=c-Vector((0,0,drop)); M=MB(); 
    for s in(-.09,.09): M.cyl(c+Vector((s,0,0)),hk+Vector((s,0,.35)),.03,D,5)
    M.lathe([(.12,-.35),(.26,-.2),(.26,.2),(.12,.35)],12,D,Matrix.Translation(hk+Vector((0,0,.1))))
    bw,bd,bh=blk; T=Matrix.Translation(hk-Vector((0,0,1.6+bh/2)))@rotz(ry); top=bh/2
    for sx in(-1,1):
        for sy in(-1,1): e=T@Vector((sx*bw*.36,sy*bd*.36,top)); M.cyl(hk-Vector((0,0,.2)),e,.03,D,5); M.lathe([(.14,0),(.14,.12),(.07,.18)],8,D,Matrix.Translation(e))
    M.obj(nm+'_Cables',C5); M=MB(); M.bbox((0,0,0),(bw,bd,bh),.06,'Sandstone_Loose',T,.05); M.obj(nm+'_Suspended_Block',C5); LIGHTS.append((f'Light_{nm}_Thruster',X@Vector((0,0,-2.0)),160))
def saucer(nm,p,r,yaw,L):
    X=Matrix.Translation(p)@rotz(yaw); M=MB(); M.lathe([(r*.35,-r*.28),(r*.7,-r*.2),(r,-r*.02),(r,r*.07),(r*.8,r*.13)],24,A,X)
    M.lathe([(r*.44,r*.12),(r*.42,r*.36),(r*.36,r*.38),(r*.33,r*.55),(r*.22,r*.58)],8,'Drone_Tower_Tan',X)
    for k in range(4):
        B=X@rotz(math.pi/4+k*math.pi/2); M.cyl(B@Vector((r*.72,0,r*.1)),B@Vector((r*.82,0,r*.42)),r*.035,D,6); M.bbox((r*.78,0,r*.18),(r*.2,r*.2,r*.16),r*.02,D,B); M.cyl(B@Vector((r*.82,-r*.12,r*.42)),B@Vector((r*.82,r*.12,r*.42)),r*.03,D,6)
    M.obj(nm+'_Hull',C5); M=MB(); M.sph((0,0,-r*.27),(r*.33,r*.33,r*.09),'Energy_Turquoise_Core',16,X); M.obj(nm+'_Thruster_Core',C5,angle=180); exhaust(nm+'_Thruster_Exhaust',X@Matrix.Translation((0,0,-r*.32)),r*.34,r*.5,L); LIGHTS.append((f'Light_{nm}',X@Vector((0,0,-r*.9)),200))
def build():
    toon(A,'#7f8896',shadow=(.45,.40,.58,1),scale=.6,amount=.12,metal=.5); toon(D,'#4b5361',shadow=(.45,.40,.58,1),scale=.6,metal=.35); toon('Drone_Tower_Tan','#a98158',scale=.4); energy('Drone_Window',core='#ffe9a8',edge='#ffcf6a',strength=1.); energy('Drone_Sensor_Dome',core='#9ff7ea',edge='#1fae9f',strength=.95); cone_mat()
    crane('Crane_Drone_Left',sky_dir(848,250,92),math.radians(8),4.6,3.2,(4.1,3.0,2.5),.35)
    crane('Crane_Drone_Right',sky_dir(1622,176,92),math.radians(180-6),4.8,3.4,(4.2,3.0,2.6),-.5)
    saucer('Saucer_Platform_Left',sky_dir(784,418,175),4.1,.3,8.); saucer('Saucer_Platform_Far_Right',sky_dir(1862,438,215),3.7,.8,4.)
