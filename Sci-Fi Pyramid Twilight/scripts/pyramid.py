"""02_Hero_Pyramids"""
from lib import *
from terrain import PYC,h1
C2='02_Hero_Pyramids'
YAW=math.radians(33); BASE=50.; NC=17; CH=1.15; TOP=10.0; INS=(BASE-TOP)/2/NC
def half(z): return BASE/2-INS*(z/CH)
def materials():
    toon('Sandstone_Block_A','#dda55c',scale=.35,amount=.12); toon('Sandstone_Block_B','#d0944c',scale=.35,amount=.12); toon('Sandstone_Block_C','#e8b871',scale=.35,amount=.12); toon('Sandstone_Core_Dark','#8a5a34',scale=.5)
    toon('Gold_Capstone','#fbbd35',shadow=(.62,.38,.30,1),scale=.3,amount=.08,metal=.75,selfglow=.42); toon('Gold_Capstone_Dark','#a86d1c',metal=.3)
    toon('Metal_Generator','#6c7f86',shadow=(.40,.36,.52,1),scale=.6,amount=.12,metal=.5); toon('Metal_Generator_Dark','#39464e',shadow=(.45,.40,.55,1),scale=.6,metal=.3); toon('Metal_Pipe','#7d8f93',shadow=(.40,.36,.52,1),scale=.6,metal=.6)
    toon('Wood_Scaffold','#7a5433',scale=1.5,amount=.18); toon('Wood_Plank','#a5774a',scale=1.5,amount=.18)
    energy('Energy_Turquoise_Core',core='#b4fff3',edge='#16d3c4',strength=1.15); energy('Energy_Conduit_Plasma',core='#9ffff2',edge='#12cbbd',strength=1.12); energy('Energy_Beam_Halo',core='#7ffff0',edge='#19dccb',strength=1.1,alpha=.38)
    def far(n,b):
        pos=n('ShaderNodeNewGeometry').outputs['Position']; o=n('ShaderNodeSeparateXYZ',pos).outputs
        k=n('ShaderNodeTexBrick',n('ShaderNodeCombineXYZ',n.m('ADD',n.m('MULTIPLY',o[0],.8),n.m('MULTIPLY',o[1],.6)),o[2],0.).outputs[0],b,tuple(x*.93 for x in b[:3])+(1,),tuple(x*.62 for x in b[:3])+(1,),ins={'Scale':1.,'Mortar Size':.075,'Mortar Smooth':.1,'Brick Width':4.6,'Row Height':1.9}).outputs[0]
        return n.mix(n.ss(n.noise(pos,.07,3.),.47,.57),b,k)
    toon('Sandstone_Far_Pyramid','#d39a5c',scale=.12,amount=.08,color=far); toon('Sandstone_Casing_Smooth','#e6bd80',scale=.12,amount=.05)
def build():
    materials(); R=np.random.default_rng(11); P=Matrix.Translation((PYC[0],PYC[1],0))@rotz(YAW)
    # hub placement: left-front face (-x local) and right-front face (-y local)
    HZ=10.2; HR=2.35; hubs=[]
    for nm,a in(('L',-math.pi/2),('R',0.)):
        F=rotz(a); c=F@Vector((0,-(half(HZ)-.2),HZ)); ax=(F@Vector((0,-math.cos(.42),math.sin(.42)))).normalized(); hubs.append((nm,F,c,ax))
    for i in range(NC):
        z0=i*CH-(.35 if i==0 else 0); hz=CH+(.35 if i==0 else 0); w=half(i*CH); M=MB(); dp=min(2.0,w*.5)
        M.box((0,0,z0+hz/2-.02),(2*w-.7,2*w-.7,hz),'Sandstone_Core_Dark',P)
        for s in range(4):
            F=rotz(s*math.pi/2); L=2*w-dp; x=-w; e=w-dp; n=max(2,int(round((e-x)/2.25))); cuts=np.linspace(x,e,n+1); cuts[1:-1]+=R.uniform(-.42,.42,n-1)+(.0 if i%2 else .35)*(1 if n>3 else 0)
            for a,b in zip(cuts[:-1],cuts[1:]):
                c=F@Vector(((a+b)/2,-w+dp/2,z0+hz/2)); sk=False
                for nm,_,hc,ax in hubs:
                    q=F@Vector(((a+b)/2,-w,z0+hz/2))-hc
                    if (q-ax*q.dot(ax)).length<HR+.75 and q.length<6: sk=True
                if sk: continue
                out=R.uniform(-.05,.07); M.bbox(((a+b)/2,-w+dp/2-out/2,z0+hz/2),(b-a-.03,dp+out,hz-.03),.04,'Sandstone_Block_'+R.choice(list('AAABBC')),P@F,.028)
        M.obj(f'Pyramid_Main_Course_{i+1:02d}',C2)
    # --- generator hubs
    for nm,F,c,ax in hubs:
        X=P@frame(c,ax); M=MB(); r=HR; D='Metal_Generator_Dark'; G='Metal_Generator'
        M.lathe([(r+.75,-3.),(r+.75,-.5),(r+.45,-.3)],20,D,X)             # recess liner
        M.lathe([(r*.86,-2.),(r*.86,.2),(r,.3),(r,.95),(r*.88,1.05),(r*.88,1.5),(r*1.02,1.6),(r*1.02,2.05),(r*.9,2.2),(r*.62,2.35)],24,G,X)
        M.lathe([(r*.62,2.2),(r*.62,2.62),(r*.52,2.62),(r*.52,2.4)],24,D,X)
        for k in range(10):
            a=k*math.tau/10; B=X@rotz(a); M.box((r*.98,0,1.28),(.34,.30,1.5),D,B); M.cyl(B@Vector((r*.76,0,2.2)),B@Vector((r*.76,0,2.42)),.13,D,6)
        for k in range(4): # clamp brackets into the stone
            B=X@rotz(math.pi/4+k*math.pi/2); M.box((r+.55,0,.1),(1.5,.7,.55),G,B); M.cyl(B@Vector((r+.85,0,.3)),B@Vector((r+.85,0,.55)),.17,D,6)
        M.obj(f'Generator_Hub_{nm}',C2)
        M=MB(); M.sph((0,0,2.30),(r*.53,r*.53,.42),'Energy_Turquoise_Core',18,X,True); M.obj(f'Generator_Hub_{nm}_Core',C2,angle=180)
        # pipes: follow the slope to the ground
        M=MB(); inv=F.inverted()
        for j,(dx,x1,rr) in enumerate(((-1.35,-3.2,.42),(1.2,2.0,.34))):
            yy=dx*(1 if (X.to_3x3()@Vector((0,1,0))).dot((P@F).to_3x3()@Vector((1,0,0)))>0 else -1)*.8; pts=[]
            def sl(x,z,o=1.02): return P@F@Vector((x,-(half(z)+INS*.5)-o*.76,z+o*.66))
            pts=[X@Vector((-1.65,yy,1.28)),X@Vector((-2.5,yy,1.72)),X@Vector((-3.5,yy*1.05,2.35)),sl(dx*1.05,HZ-4.6,1.1),sl(dx*1.15,HZ-5.6),sl(x1,HZ-7.2),sl(x1,1.6),P@F@Vector((x1,-(BASE/2+2.1),.55)),P@F@Vector((x1,-(BASE/2+3.2),.42))]
            from terrain import catmull
            path=catmull([tuple(p) for p in pts],9); M.tube(path,rr,'Metal_Pipe',12)
            for k in range(6,len(path)-3,9):
                t=Vector(path[k+1]-path[k-1]).normalized(); M.cyl(Vector(path[k])-t*.13,Vector(path[k])+t*.13,rr*1.38,G,12)
            e=P@F@Vector((x1,-(BASE/2+3.4),.5)); M.bbox((0,0,.1),(1.5,1.1,1.5),.08,G,Matrix.Translation(e)@rotz(YAW+(0 if nm=='R' else -math.pi/2)))
        M.obj(f'Generator_Hub_{nm}_Ground_Pipes',C2)
    # --- capstone
    zt=NC*CH; zb=zt+5.6; cb=5.3; ch=8.6; X=P@Matrix.Translation((0,0,zb)); M=MB(); n=7
    for i in range(n):
        a,b=i/n,(i+1)/n; g=.012; w0,w1=cb*(1-a)-(.0 if i==0 else .03),cb*(1-b+g) if i<n-1 else .02
        v=[(-w0,-w0,a*ch),(w0,-w0,a*ch),(w0,w0,a*ch),(-w0,w0,a*ch),(-w1,-w1,(b-g)*ch),(w1,-w1,(b-g)*ch),(w1,w1,(b-g)*ch),(-w1,w1,(b-g)*ch)]
        M.add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Gold_Capstone',None,X)
    M.obj('Capstone_Gold',C2)
    M=MB(); M.box((0,0,-.18),(cb*2*.93,cb*2*.93,.36),'Gold_Capstone_Dark',X); M.lathe([(1.9,-.75),(2.2,-.62),(2.2,-.3)],24,'Metal_Generator',X)
    so=[(sx*3.6,sy*3.6) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for x,y in so: M.lathe([(.42,-.85),(.58,-.75),(.58,-.3)],12,'Metal_Generator',X@Matrix.Translation((x,y,0)))
    M.obj('Capstone_Underside_Emitter',C2)
    T=P@Matrix.Translation((0,0,zt)); M=MB(); M.lathe([(2.6,-.2),(2.6,.35),(2.0,.55),(2.0,.95),(1.55,1.1)],24,'Metal_Generator',T); M.lathe([(1.75,.5),(1.5,1.3),(1.1,1.3)],24,'Metal_Generator_Dark',T)
    ends=[]
    for k,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
        z=zt-(0 if k in(0,2) else 0); p=Vector((sx*3.9,sy*3.9,0)); ends.append(p); M.lathe([(.8,-.1),(.8,.3),(.55,.45),(.55,.85),(.36,.95)],12,'Metal_Generator',T@Matrix.Translation(p))
    M.obj('Reactor_Socket_Pyramid_Top',C2)
    M=MB(); g=5.6
    M.lathe([(.85,1.2),(.62,2.2),(.62,g-1.6),(.95,g-.62)],20,'Energy_Turquoise_Core',T); M.obj('Energy_Core_Beam',C2).lineart.usage='EXCLUDE'
    M=MB(); M.lathe([(1.5,1.3),(1.15,2.6),(1.15,g-2.),(1.85,g-.7)],20,'Energy_Beam_Halo',T,caps=False); M.obj('Energy_Core_Beam_Halo',C2).lineart.usage='EXCLUDE'
    from terrain import catmull
    for k,((x,y),p) in enumerate(zip(so,ends)):
        M=MB(); o=1.42; path=catmull([(x,y,g-.8),(x*1.12,y*1.12,g-1.7),(x*o,y*o,g*.55),(p.x*1.22,p.y*1.22,1.9),(p.x,p.y,.85)],10); M.tube(path,.19,'Energy_Conduit_Plasma',10,True,T); M.obj(f'Plasma_Conduit_{k+1:02d}',C2).lineart.usage='EXCLUDE'
    # --- scaffolds
    for i,(face,xo) in enumerate((('L',-8.5),('R',-13.5),('R',12.5))):
        F=rotz(-math.pi/2 if face=='L' else 0); scaffold(P@F@Matrix.Translation((xo,-(BASE/2+1.75),0)),i+1,(xo,))
    # --- second pyramid
    Q=Matrix.Translation((73,262,0))@rotz(math.radians(24)); b=33.; h=41.; M=MB()
    M.add([(-b,-b,-1),(b,-b,-1),(b,b,-1),(-b,b,-1),(0,0,h)],[(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Sandstone_Far_Pyramid',None,Q); M.obj('Pyramid_Second_Classic',C2)
    M=MB(); nn=9; v=[];f=[] # remaining smooth casing near the apex with a broken lower edge
    for s in range(4):
        A=Vector((-1,-1,0)); B_=Vector((1,-1,0)); Fm=rotz(s*math.pi/2)
        for k in range(nn): 
            t=k/nn; zz=h*(.70+(.045*math.sin(k*2.4+s)+.03*math.sin(k*5.1+s*2) if k else .01)); w=b*(1-zz/h)+.35; p=Fm@(A.lerp(B_,t)*w); v.append((p.x,p.y,zz))
    m=len(v); v=v+[(p[0]*.93,p[1]*.93,p[2]-.02) for p in v]+[(0,0,h+.5)]
    for k in range(m): f+=[(k,(k+1)%m,2*m),((k+1)%m,k,k+m,(k+1)%m+m)]
    M.add(v,f,'Sandstone_Casing_Smooth',None,Q); M.obj('Pyramid_Second_Casing_Cap',C2,angle=30)
def scaffold(X,i,_):
    M=MB(); w,d,lv,hh=5.0,2.3,3,2.5; r=.085; W='Wood_Scaffold'; V=lambda x,y,z:X@Vector((x,y,z)); g=-.35
    xs=(-w/2,0,w/2) 
    for x in(-w/2,w/2):
        for y in(-d/2,d/2): M.cyl(V(x,y,g),V(x,y,lv*hh+.95),r,W,6)
    for l in range(lv+1):
        z=l*hh+(.35 if l==0 else 0)
        for y in(-d/2,d/2): M.cyl(V(-w/2-.3,y,z),V(w/2+.3,y,z),r*.85,W,6)
        for x in(-w/2,w/2): M.cyl(V(x,-d/2-.25,z),V(x,d/2+.25,z),r*.85,W,6)
        if l:
            for k in range(5): M.box((0,-d/2+.25+k*.45,z+.11),(w+.5,.40,.07),'Wood_Plank',X)
        if l<lv:
            z1=(l+1)*hh; 
            for y in(-d/2-.1,d/2+.1): M.cyl(V(-w/2,y,z),V(w/2,y,z1),r*.65,W,6); M.cyl(V(w/2,y,z),V(-w/2,y,z1),r*.65,W,6)
            for x in(-w/2,w/2): M.cyl(V(x,-d/2,z),V(x,d/2,z1),r*.65,W,6)
    for y in(-d/2,d/2): M.cyl(V(-w/2,y,lv*hh+.8),V(w/2,y,lv*hh+.8),r*.7,W,6)
    M.obj(f'Scaffold_Tower_{i:02d}',C2)
    # ladder leaning on the front
    M=MB(); x=w/2-1.1; y0,y1=-d/2-1.5,-d/2-.22; zt=lv*hh+.7
    for sx in(-.33,.33): M.cyl(V(x+sx,y0,-.2),V(x+sx,y1,zt),.065,W,6)
    nr=int(zt/.42)
    for k in range(1,nr): t=k/nr; q=y0+(y1-y0)*(t*zt+.2)/(zt+.2); M.cyl(V(x-.33,q,t*zt),V(x+.33,q,t*zt),.045,'Wood_Plank',6)
    M.obj(f'Scaffold_Ladder_{i:02d}',C2)
