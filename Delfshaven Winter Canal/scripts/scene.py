"""Assembles the Delfshaven winter canal: layout, instancing, lights, sky, cameras. Run: blender -b --python scene.py -- out.blend"""
import sys,os,time
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]   # works with `blender -b --python x.py -- args` and with the bpy module
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *; from houses import *; from props import *
S=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
R0,SB=130.,118.; WZ=-1.15
def F(s,off,z=0.):
    if s<=SB: return np.array([off,s,z])
    a=(s-SB)/R0; return np.array([-R0*(1-math.cos(a))+off*math.cos(a),SB+R0*math.sin(a)+off*math.sin(a),z])
def hd(s): return max(0,(s-SB)/R0)
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
rc=lambda s: 19.+11.6*sm(56,86,s); FR=lambda s: 23. if s<50 else 35.6     # right road centre / right house front
rng=random.Random(5)
# ------------------------------------------------------------ ground strips
G=MB(); GA=[]
def strip(fn,ss,o0,o1,n,z,mt,at,swap=True):
    P=[];A=[];UV=[]
    for s in ss:
        a,b=o0(s),o1(s); r=[];q=[];u=[]
        for t in np.linspace(0,1,n+1): o=a+(b-a)*t; r.append(fn(s,o,z(s) if callable(z) else z)); q.append(at(s,o,t)); u.append((s,o) if not swap else (o,s))
        P.append(r);A.append(q);UV.append(u)
    G.grid(np.array(P),mt,True,np.array(UV)); GA.extend(np.array(A).ravel())
K=lambda v:(lambda s:v)
def road(o,t):   # wheel tracks
    u=abs(t*2-1); return .41+.26*math.exp(-(u/.18)**2)+.66*max(0,(u-.62)/.38)**1.2+.16*math.exp(-((u-.66)/.08)**2)
sz=np.concatenate([np.arange(-70,120,1.),np.arange(120,264,2.)])
side=lambda s:.10*(1-sm(29,33,s)*(1-sm(51,54,s)))+.004
quayR=lambda s,o,t: .97 if o<9.0 else .50+.20*math.exp(-((o-9.6)/.8)**2)-.17*math.exp(-((o-12.6)/1.6)**2)+.30*sm(14.6,16.2,o)*(s<56)+.12*(s>75)
strip(F,sz,K(8.42),lambda s:rc(s)-2.45,22,.07,'cobble',quayR); strip(F,sz,lambda s:rc(s)-2.3,lambda s:rc(s)+2.3,18,0,'paver',lambda s,o,t:road(o,t)); strip(F,sz,lambda s:rc(s)+2.45,lambda s:FR(s)+.2,8,side,'cobble',lambda s,o,t:.55+.25*t)
strip(F,sz,K(-11.3),K(-8.42),8,.07,'cobble',lambda s,o,t:.62+.35*t); strip(F,sz,K(-15.9),K(-11.45),18,0,'paver',lambda s,o,t:road(o,t)); strip(F,sz,K(-18.2),K(-16.05),6,side,'cobble',lambda s,o,t:.80-.22*t)
def kerb(fn,ss,o,z0,z1,w=.16):
    A=[fn(s,o(s)-w/2,z0(s)) for s in ss];B=[fn(s,o(s)-w/2,z1(s)) for s in ss];C=[fn(s,o(s)+w/2,z1(s)) for s in ss];D=[fn(s,o(s)+w/2,z0(s)) for s in ss]; G.grid(np.stack([A,B,C,D],1),'stone',False); GA.extend([0]*(4*len(ss)))
Zm=K(-.05)
kerb(F,sz,lambda s:rc(s)-2.37,Zm,K(.085)); kerb(F,sz,lambda s:rc(s)+2.37,Zm,lambda s:side(s)+.012); kerb(F,sz,K(-11.38),Zm,K(.085)); kerb(F,sz,K(-15.97),Zm,lambda s:side(s)+.012)
# quay walls + capstones
for sg in(-1,1):
    ss=sz; W=np.array([[F(s,sg*8.,z) for z in(-3.2,-.12)] for s in ss]); G.grid(W,'brick_quay',True,np.array([[(s,z) for z in(-3.2,-.12)] for s in ss])); GA.extend([0]*(2*len(ss)))
    st=np.arange(-70,262,1.25)
    for a in st:
        b=a+1.235; x0,x1=sorted((sg*7.90,sg*8.46)); V=[F(a,x0,-.14),F(a,x1,-.14),F(b,x1,-.14),F(b,x0,-.14),F(a,x0,.105),F(a,x1,.105),F(b,x1,.105),F(b,x0,.105)]; n0=G.n; G.add(V,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1)],'stone'); GA.extend([0]*8)
# side street to the bridge (reference 3)
LP=np.array([-17.,45.]); LD=np.array([-.629,-.777]); LN=np.array([.777,-.629]); la=math.atan2(-LD[0],-LD[1])  # heading of travel towards bridge
def LF(s,o,z=0.): p=LP+s*LD+o*LN; return np.array([p[0],p[1],z])
ls=np.arange(1.2,92,1.)
wob=lambda s:.55*math.sin(s*.11+.4)
strip(LF,ls,K(-5.3),lambda s:-2.75+wob(s),8,.11,'cobble',lambda s,o,t:.50+.34*abs(t-.45)*2+.12*(t>.9)); strip(LF,ls,lambda s:-2.6+wob(s),lambda s:2.5+wob(s),18,.012,'paver',lambda s,o,t:road(o,t)+.02); strip(LF,ls,lambda s:2.65+wob(s),K(5.3),8,.11,'cobble',lambda s,o,t:.86-.18*t)
kerb(LF,ls,lambda s:-2.67+wob(s),Zm,K(.125)); kerb(LF,ls,lambda s:2.57+wob(s),Zm,K(.125))
# cross streets at the main bridge, right side; backyards
strip(F,np.arange(38,60,1.),K(21.4),K(75.),40,.115,'cobble',lambda s,o,t:.6)
strip(F,sz,lambda s:FR(s),K(190.),12,.03,'field',lambda s,o,t:0); strip(F,sz,K(-118.),K(-18.1),10,-.02,'field',lambda s,o,t:0)
obj('Ground_quays_streets',G.mesh('Ground_quays_streets',GA),'Environment')
far=MB(); far.quad((-900,-500,-3.6),(900,-500,-3.6),(900,1100,-3.6),(-900,1100,-3.6),'field'); obj('Ground_far',far.mesh('Ground_far'),'Environment')
w=MB(); w.grid(np.array([[F(s,o,WZ) for o in np.linspace(-8.02,8.02,5)] for s in sz]),'water',False); obj('Canal_water',w.mesh('Canal_water'),'Environment')
# ------------------------------------------------------------ bridges
def put_bridge(name,s,**k):
    b,(d,at),dz=bridge(wz=WZ,**k); p=F(s,0); obj(name,b.mesh(name),'Bridges',p,hd(s)); obj(name+'_deck',d.mesh(name+'_deck',at),'Bridges',p,hd(s)); return dz
dzM=put_bridge('Bridge_main',45.); dzN=put_bridge('Bridge_near',-34.,W=9.,balls=True,hump=1.35); put_bridge('Bridge_far',172.,lod=1)
# ------------------------------------------------------------ house library
SPEC=[('bell',6.2,2,(3.5,3.0,2.8),4.4,1,1),('cornice',6.6,2,(3.5,3.1,2.9),3.6,1,1),('spout',7.2,3,(3.6,3.1,2.9),4.9,1,1),('step',6.4,2,(3.5,3.0,2.8),4.7,1,1),('neck',5.4,2,(3.5,3.0,2.8),4.8,1,0),('cornice',8.6,4,(3.6,3.2,2.9),3.6,1,1),
('spout',6.0,2,(3.4,2.9),4.4,0,0),('bell',5.8,2,(3.4,3.0),4.3,1,1),('cornice',7.4,3,(3.5,3.0,2.7),3.4,0,0),('step',5.6,2,(3.5,2.9,2.7),4.3,0,0),('neck',6.0,2,(3.6,3.1,2.9),4.8,1,1),('cornice',6.0,2,(3.4,3.0),3.4,1,0),('spout',5.4,2,(3.4,2.9,2.6),4.0,1,1),('bell',6.8,3,(3.6,3.1,2.8),4.6,1,0)]
LIB={}
def H(i,lod=0,**k):
    key=(i,lod,tuple(sorted(k.items())))
    if key not in LIB:
        kd,w_,b,fl,ri,sh,sl=SPEC[i]; a=dict(seed=100+i,kind=kd,w=w_,bays=b,floors=fl,rise=ri,shop=bool(sh),shoplit=bool(sl),roof='roof_red' if i in(3,7,8,12) else 'roof_slate',lod=lod,dorm=2 if w_>8 else 1,sash='sash' if i%3 else 'cream',p=.44); a.update(k); LIB[key]=house(**a).mesh(f'House_{i:02d}_{kd}_L{lod}'+('' if not k else '_v%d'%(len(LIB)))) 
    return LIB[key]
AREA=[]
def place(i,s,off,right,lod,cname='Houses',**k):
    a=hd(s)+(-1 if right else 1)*np.pi/2; p=F(s,off); o=obj(f'House_{i:02d}',H(i,lod,**k),cname,(p[0],p[1],.0),a)
    if SPEC[i][5] and SPEC[i][6] and -40<s<100: AREA.append((s,off,right,SPEC[i][1]))
    return o
def row(s0,s1,right,order,off,start=None,end=None,hi=()):
    s=s0; n=0; last=None
    while s<s1-4.5:
        i=order[n%len(order)]; w_=SPEC[i][1]
        if s+w_>s1+.3: 
            c=[j for j in range(len(SPEC)) if SPEC[j][1]<=s1-s+.3 and j!=last]
            if not c: break
            i=max(c,key=lambda j:SPEC[j][1]); w_=SPEC[i][1]
        k={}
        if (n==0 and start) : k=start
        if s+w_>s1-4.5 and end: k=end
        if n in hi: k=dict(k,hi=True)
        c=s+w_/2; o=off(c); place(i,c,o,right,0 if c<104 else 1,**k); s+=w_+(.0 if c<SB-6 else w_*abs(o)/R0*(.0 if not right else 0)); last=i; n+=1
        if c>SB-6 and not right: s+=w_*(1/(1-abs(o)/R0)-1)     # inner bend is tighter
    return s
eL=row(-62,23.4,False,[1,3,5,13,0,3,2,1,10,5,0,2,1,4],lambda s:-18.,end=dict(sidewin=True),hi=(5,6,7,8)) if False else None
def seq(s0,items,right,off,lod=0):
    s=s0
    for it in items:
        i,k=(it,{}) if isinstance(it,int) else it; w_=SPEC[i][1]; place(i,s+w_/2,off,right,lod,**k); s+=w_
    return s
hi=dict(hi=True)
# left near row must finish at s=23.4 : built backwards from that end
near=[5,1,13,0,8,(0,hi),(1,hi),(3,hi),2,5,10,0,(2,dict(sidewin=True))]; L=sum(SPEC[i if isinstance(i,int) else i[0]][1] for i in near); print('near left start',23.4-L); seq(22.3-L,near,False,-18.)
e=seq(51.2,[(5,dict(sidewin=True,hip=True)),4,2,3,1,10,7,13],False,-18.); row(e,250,False,[8,0,2,11,5,3,12,1,4,6,10],lambda s:-18.)
nr=[8,2,13,5,3,0,9,1,2,4,8,6,(12,dict(sidewin=True))]; L=sum(SPEC[i if isinstance(i,int) else i[0]][1] for i in nr); print('near right start',37.6-L); seq(37.6-L,nr,True,23.)
e=seq(60.,[(8,dict(sidewin=True)),1,0,5,9,2],True,35.6); row(e,262,True,[4,11,3,8,0,12,5,13,1,2,7,10],lambda s:35.6)
# side street houses
def lplace(me,s,o,right,name): p=LF(s,o); obj(name,me,'Houses_sidestreet',(p[0],p[1],.02),-la+(-np.pi/2 if right else np.pi/2))
low=[house(300+i,'spout',w_,(3.7,),rs,'roof_red' if i==1 else 'roof_slate',False,False,.75,2,8.,ridgewin=True).mesh(f'Cottage_{i}') for i,(w_,rs) in enumerate(((5.4,4.6),(5.0,4.3),(5.8,5.0)))]
cm=cafe_house().mesh('Cafe_house'); lplace(cm,42.0,-5.2,False,'Cafe_house')
s=37.2
for i in(1,11,8,13): w_=SPEC[i][1]; s-=w_; (lplace(H(i),s+w_/2,-5.2,False,f'Lane_house_{i}') if s>12 else None)
s=35.0
for k in range(8): i=k%3; w_=(5.4,5.0,5.8)[i]; lplace(low[i],s+w_/2,5.2,True,f'Cottage_{k}'); s+=w_
s=46.8
for k,i in enumerate((6,0,9,7,11)): w_=SPEC[i][1]; lplace(H(i),s+w_/2,-5.2,False,f'Lane_house_b{k}'); s+=w_
gw=MB(); a0,a1=17.5,34.9
gw.box((0,-.14,0),(a1-a0,.14,2.1),'brick_bridge'); gw.box((-.04,-.2,2.1),(a1-a0+.04,.2,2.22),'coping'); p=LF(a1,5.25); obj('Garden_wall',gw.mesh('Garden_wall'),'Houses_sidestreet',(p[0],p[1],0),math.atan2(-LD[1],-LD[0]))
# background roofscape (low detail instances)
def near_lane(p):
    d=np.array(p[:2])-LP; s_=d@LD; o=d@LN; return -6<s_<100 and abs(o)<20
n=0
for off,rt in((-46,False),(-57,True),(-78,False),(-89,True),(-108,False),(51,True),(64,False),(85,True),(98,False),(119,True),(132,False),(153,True)):
    s=-30+rng.random()*6
    while s<235:
        i=rng.randrange(len(SPEC)); w_=SPEC[i][1]; k=(1+off/R0) if s>SB else 1.; p=F(s+w_/2,off)
        bad=near_lane(p) or (abs(s-49)<12 and off>0) or rng.random()<.05
        if not bad: a=hd(s)+(-1 if rt else 1)*np.pi/2; obj(f'Back_{i:02d}',H(i,1),'Background_houses',(p[0],p[1],-.3),a); n+=1
        s+=w_/k+(.0 if rng.random()<.8 else 4)
print('background houses',n)
sk=MB(); r=np.random.default_rng(12)
for i in range(64):
    a=math.radians(-76+i*2.2+r.normal()*1.2); D=470+r.random()*230; h=(12+r.random()*14) if r.random()<.74 else 26+r.random()*38; w2,d2=(8+r.random()*16,8+r.random()*8) if h<26 else (7+r.random()*7,8); c=np.array([D*math.sin(a),40+D*math.cos(a),0]); sk.box((-w2,-d2,-4),(w2,d2,h),'skyline',R=rotz(-a),c=c)
obj('Skyline_distant',sk.mesh('Skyline_distant'),'Background_houses')
# ------------------------------------------------------------ windmill
wm,wi=windmill(); MP=np.array([18.4,100.,.05]); mr=.64; obj('Windmill',wm.mesh('Windmill'),'Windmill',MP,mr)
# ------------------------------------------------------------ boats + mooring
ropes=MB(); bollards=[]
def moor(p,boat_pts,quay_pts):
    for a,b in zip(boat_pts,quay_pts): ropes.tube(catenary(a,b,.28,12),.022,6,'rope')
def put_boat(name,me,x,s,flip=False,L=9.6,post_=True,z=WZ):
    p=F(s,x); a=hd(s)+(np.pi if flip else 0); obj(name,me,'Boats',(p[0],p[1],z),a); h=L/2; sg=1 if x>0 else -1; f=-1 if flip else 1
    for e in(-1,1):
        bp=F(s+e*h*.86,x+sg*.62 if True else x,z+1.12+(.12 if e*f>0 else 0)); q=F(s+e*(h+1.3),sg*8.95,.30); ropes.tube(catenary(bp,q,.22,12),.022,6,'rope'); bollards.append((s+e*(h+1.3),sg*8.95))
B1=sailboat(1).mesh('Sailboat_tjalk_A'); B2=sailboat(2,L=9.0,B=3.1,mast=11.4,top='wood_varnish',cloth='canvas').mesh('Sailboat_tjalk_B'); B3=sailboat(3,L=9.4,B=3.2,mast=11.8,top='hull_white',low='hull_black',cloth='canvas_dark',cabin='hull_white',lit=True).mesh('Sailboat_tjalk_C'); BL=sailboat(5,L=15.,B=3.9,mast=14.,top='hull_red',cloth='canvas_dark',cabin='hull_white',long=True).mesh('Barge_red'); BW=sailboat(6,L=14.,B=3.7,mast=14.5,cloth='canvas',cabin='wood_varnish',long=True,lit=True).mesh('Barge_wood')
M1=motorboat(1).mesh('Motorboat_white'); M2=motorboat(2,L=6.4,B=2.3,top='wood_varnish').mesh('Motorboat_small')
put_boat('Sailboat_1_right',B1,5.95,18.2,L=9.6); put_boat('Sailboat_2_left',B2,-6.05,19.4,L=9.); put_boat('Sailboat_3_left',B3,-6.0,32.2,L=9.4)
put_boat('Sailboat_windmill',B1,5.95,65.2,L=9.6)
put_boat('Barge_red_right',BL,5.6,-9.6,L=15.); put_boat('Barge_wood_left',BW,-5.75,-9.5,L=14.); put_boat('Motorboat_left',M1,-6.4,7.2,L=7.5)
for i,(s,x,me,L) in enumerate(((60,-6.4,M1,7.5),(73,-6.5,M2,6.4),(86,-6.0,B3,9.4),(101,-6.4,M1,7.5),(118,-6.0,B2,9.),(134,6.0,B3,9.4),(148,6.4,M1,7.5),(150,-6.4,M2,6.4),(84,6.5,M2,6.4))): put_boat(f'Boat_far_{i}',me,x,s,L=L)
bo=bollard().mesh('Bollard'); pw=post(1.55,2.2).mesh('Mooring_post')
for i,(s,o) in enumerate(bollards):
    p=F(s,o); obj(f'Bollard_{i}',bo,'Street_furniture',(p[0],p[1],.07))
for i,s in enumerate((-24,-2,11.6,25.4,38.,56,68.1,94.1,108)):
    for sg in(-1,1):
        if sg>0 and s in(11.6,56,-2,71): continue
        p=F(s+sg*.6,sg*7.68); obj(f'Post_{i}_{sg}',pw,'Street_furniture',(p[0],p[1],0))
obj('Mooring_ropes',ropes.mesh('Mooring_ropes'),'Boats')
# ------------------------------------------------------------ cafe terrace (right quay)
CX,CY=14.1,20.6; pg=pergola(4.1,6.6,2.45,3.45).mesh('Cafe_pergola'); obj('Cafe_pergola',pg,'Cafe_terrace',(CX,CY,.07)); tb=table().mesh('Cafe_table'); ts=table(snow=True).mesh('Cafe_table_snow'); ch=chair().mesh('Cafe_chair'); k=0
for ix,x in enumerate((-.98,.98)):
    for iy,y in enumerate((-2.25,-.05,2.15)):
        obj(f'Table_{k}',tb,'Cafe_terrace',(CX+x,CY+y,.07)); k+=1
        for dx in(-.38,.38): 
            obj(f'Chair_{k}a',ch,'Cafe_terrace',(CX+x+dx,CY+y-.66,.07),np.pi+rng.uniform(-.15,.15)); obj(f'Chair_{k}b',ch,'Cafe_terrace',(CX+x+dx,CY+y+.66,.07),rng.uniform(-.15,.15)); k+=1
for i,(x,y) in enumerate(((-1.2,-4.75),(.75,-4.85))):
    obj(f'Table_out_{i}',ts,'Cafe_terrace',(CX+x,CY+y,.07))
    for dx in(-.38,.38): obj(f'Chair_o{i}{dx}a',ch,'Cafe_terrace',(CX+x+dx,CY+y-.68,.07),np.pi+rng.uniform(-.2,.2)); obj(f'Chair_o{i}{dx}b',ch,'Cafe_terrace',(CX+x+dx,CY+y+.68,.07),rng.uniform(-.2,.2))
af=aframe().mesh('Chalkboard_Aframe'); obj('Chalkboard_Aframe',af,'Cafe_terrace',(16.15,16.1,.07),-.10)
pt=[pot_tree(i,1.05+.15*i).mesh(f'Potted_conifer_{i}') for i in range(2)]; pb=[pot_bush(i).mesh(f'Potted_shrub_{i}') for i in range(3)]
for i,(x,y,me) in enumerate(((11.2,16.6,pb[1]),(11.35,17.7,pt[0]),(11.3,23.6,pt[1]))): obj(f'Terrace_pot_{i}',me,'Cafe_terrace',(x,y,.07),i)
# ------------------------------------------------------------ bicycles
bk=[bike(False).mesh('Bicycle_A'),bike(True).mesh('Bicycle_B')]; nb=0
def put_bike(p,yaw,lean=.10,pitch=0.,v=None):
    global nb; o=obj(f'Bicycle_{nb}',bk[(nb*7%5==1) if v is None else v],'Bicycles',p); o.rotation_euler=(lean,pitch,yaw); nb+=1
def bridge_bikes(sb,W,dz,xs,sg,vs=None):
    for j,x in enumerate(xs):
        y=sb+sg*(W/2-.10-.46); sl=(dz(x+.4)-dz(x-.4))/.8; fl=rng.random()<.3 if vs is None else False; put_bike((x,y,dz(x)+.094),np.pi if fl else 0,(-.12*sg)*(-1 if fl else 1),(-1 if not fl else 1)*math.atan(sl),None if vs is None else vs[j])
bridge_bikes(45.,7.2,dzM,[-9.6,-7.5,-5.3,-3.2,-.9,1.2,3.3,5.5,7.6,9.7],-1); bridge_bikes(45.,7.2,dzM,[-8.3,-5.1,-2.3,1.8,4.2,6.6],1)
bridge_bikes(-34.,9.,dzN,[-7.1,-4.95,-2.9,.55,2.75],1,[0,0,0,1,0])
for s,o,y in((-23.6,-9.7,.2),(-22.8,-9.8,.15),(4.0,-10.1,.1),(4.9,-10.0,.25),(5.7,-10.1,.12),(26.7,-10.1,.2),(27.5,-10.1,.15),(33.8,-9.9,.1),(34.6,-9.9,.2),(57.6,-10.,.1),(58.5,-9.9,.2),(74,-9.8,.2),(29.5,15.4,.1),(30.3,15.3,.2)): p=F(s,o); put_bike((p[0],p[1],.073),y,0.)
# ------------------------------------------------------------ side street dressing (reference 3)
hdg=math.atan2(-LD[1],-LD[0])
def lbike(s,o,v,rev=False): p=LF(s,o,.112); put_bike(p,hdg+(np.pi if rev else 0),(-.10 if not rev else .10)*-1*(1 if o<0 else -1),0,v)
lbike(45.0,-4.62,1,True); lbike(38.2,-4.62,0); lbike(36.2,-4.62,0,True); lbike(31.8,-4.62,1); lbike(26.4,-4.62,0); lbike(24.3,-4.62,0)
def lput(me,s,o,name,k=1.): p=LF(s,o,.11); obj(name,me,'Street_furniture',p,s,k)
lput(pt[1],42.95,-4.45,'Cafe_conifer_1',1.0); lput(pt[0],40.35,-4.45,'Cafe_conifer_2',1.08); lput(pb[0],47.1,-4.4,'Cafe_shrub'); lput(pb[1],39.0,4.55,'Lane_shrub_1',.8); lput(pb[2],35.0,4.55,'Lane_shrub_2',.7)
# ------------------------------------------------------------ lamps, trees, benches
LAMPS=[]; lm=lamp().mesh('Street_lamp')
def put_lamp(p,rz=0,e=1.): obj(f'Street_lamp_{len(LAMPS)}',lm,'Street_lamps',p,rz).visible_shadow=False; LAMPS.append((np.array(p)+[0,0,3.84],e))
for s in(-50,-28,-13,-2,10.2,22.2,37.4,56,70,84,99,113,133,153,175,200): put_lamp(F(s,-8.95,.07),hd(s)+np.pi/2)
for s in(-48,-24.5,-4.4,): put_lamp(F(s,8.98,.07),np.pi/2)
for s in(13.2,27.4,38.4): put_lamp(F(s,16.15,.07),np.pi/2)
for s in(74.5,112,128,142,158): put_lamp(F(s,8.98,.07),hd(s)+np.pi/2)
for s in(58,80,99,120,146,184): put_lamp(F(s,rc(s)-2.75,.07),hd(s)+np.pi/2)
put_lamp((13.4,82.5,.07)); 
for s,o in((33.6,-3.25),(20.,-3.2),(9.5,3.2)): put_lamp(LF(s,o,.11),la)
tr=[tree(i+1,H_).mesh(f'Winter_tree_{i}') for i,H_ in enumerate((11.5,12.5,10.5))]; k=0
for s,o in [(-45,-10.2),(-20.8,-10.2),(-7.5,-10.2),(16.2,-10.2),(30.4,-10.2),(61.5,-10.2),(76,-10.2),(90,-10.2),(104,-10.2),(114,-10.2),(130,-10.2),(146,-10.2),(164,-10.2),(186,-10.2),(-40,14.9),(-14,14.9),(53.5,22.6),(72,26),(118,12.),(132,11.5),(147,11.5),(164,11.5),(188,11.5),(65,29.3)]:
    p=F(s,o); obj(f'Tree_{k}',tr[k%3],'Trees',(p[0],p[1],.05),k*1.9,.92+.05*((k*5)%4)); k+=1
bn=bench().mesh('Bench')
for i,(s,o,a) in enumerate(((1.2,-9.6,np.pi/2),(20.5,-9.6,np.pi/2),(-31,-17.2,-np.pi/2+np.pi),(63.8,-9.6,np.pi/2),(90,-9.6,np.pi/2))): p=F(s,o); obj(f'Bench_{i}',bn,'Street_furniture',(p[0],p[1],.07 if o>-12 else .1),a+np.pi)
for i,(s,o) in enumerate(((3,22.4),(4.2,22.5),(17,22.4),(18.3,22.45),(30,22.4),(-8,22.4),(-20,22.4),(26.5,22.45))): p=F(s,o); obj(f'Street_pot_{i}',pb[i%3],'Street_furniture',(p[0],p[1],.1),i)
# ------------------------------------------------------------ lights
def light(name,kind,p,e,c,r=.12,sh=True,**k):
    l=bpy.data.lights.new(name,kind); l.energy=e; l.color=c; l.use_shadow=bool(sh)
    if kind in('POINT','SPOT'): l.shadow_soft_size=r
    for a,b in k.items(): setattr(l,a,b)
    o=bpy.data.objects.new(name,l); o.location=p; col('Lights').objects.link(o); return o
WARM=(1.,.56,.22)
for i,(p,e) in enumerate(LAMPS): light(f'Lamp_{i}','POINT',p,620*e,WARM,.13,sh=p[1]<112,specular_factor=3.4)
p=LF(41.0,-4.30,3.55) ; light('Cafe_wall_lantern','POINT',p,240,WARM,.12)
for i,(x,y) in enumerate(((-.9,-2.2),(.9,-.1),(-.9,2.2),(0,-3.9))): light(f'Cafe_festoon_{i}','POINT',(CX+x,CY+y,2.15 if i<3 else 2.6),75,(1.,.60,.27),.35)
def aim(o,d): o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
for i,(s,off,rt,w_) in enumerate(AREA):
    sg=-1 if rt else 1; p=F(s,off+sg*.35,1.75); o=light(f'Shop_{i}','AREA',p,85,(1.,.66,.34),sh=False,shape='RECTANGLE',size=w_*.55,size_y=1.6); aim(o,(sg,0,-.35))
for i,(ds,z,w_) in enumerate(((43.0+1.6,2.2,2.0),(39.6,2.1,1.4))): o=light(f'Cafe_window_{i}','AREA',LF(ds,-4.85,z),70,(1.,.62,.30),sh=False,shape='RECTANGLE',size=w_,size_y=2.4); aim(o,(LN[0],LN[1],-.3))
for i,a in enumerate((-2.55,-1.75,-.95,.1)):
    d=np.array([math.cos(a),math.sin(a),0]); q=MP+d*9.3+[0,0,.3]; o=light(f'Mill_uplight_low_{i}','SPOT',q,2600,(1.,.74,.36),.15,spot_size=1.25,spot_blend=.8,sh=False); aim(o,MP+d*4.5+[0,0,7.5]-q)
    q=MP+d*8.0+[0,0,11.6]; o=light(f'Mill_uplight_gallery_{i}','SPOT',q,4000,(1.,.76,.38),.15,spot_size=1.15,spot_blend=.8,sh=False); aim(o,MP+d*3.2+[0,0,20.5]-q)
moon=light('Twilight_fill','SUN',(0,0,60),  .16,(.55,.66,1.),sh=False); moon.data.angle=1.2; moon.rotation_euler=(.55,.35,0)
# ------------------------------------------------------------ deep blue twilight sky
W=bpy.data.worlds.new('Twilight_sky'); S.world=W; W.use_nodes=True; t=W.node_tree; t.nodes.clear(); N=t.nodes.new; Lk=t.links.new
tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'],sx.inputs[0]); cr=N('ShaderNodeValToRGB'); Lk(sx.outputs[2],cr.inputs[0]); el=cr.color_ramp.elements
el[0].position=0.; el[0].color=(*HAZE,1); el[1].position=.75; el[1].color=(.0055,.0100,.028,1)
for p_,c in((.07,(.064,.070,.100)),(.22,(.031,.040,.072)),(.44,(.0115,.0190,.045))): x=el.new(p_); x.color=(*c,1)
nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.7; nz.inputs['Detail'].default_value=4; mp=N('ShaderNodeMapping'); mp.inputs[3].default_value=(1,1,2.6); Lk(tc.outputs['Generated'],mp.inputs[0]); Lk(mp.outputs[0],nz.inputs['Vector'])
mr_=N('ShaderNodeMapRange'); Lk(nz.outputs[0],mr_.inputs[0]); mr_.inputs[3].default_value=.80; mr_.inputs[4].default_value=1.22
mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; Lk(cr.outputs[0],mx.inputs[6]); Lk(mr_.outputs[0],mx.inputs[7])
vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=62; Lk(tc.outputs['Generated'],vo.inputs['Vector']); st=N('ShaderNodeMapRange'); Lk(vo.outputs['Distance'],st.inputs[0]); st.inputs[1].default_value=.022; st.inputs[2].default_value=.010; st.inputs[3].default_value=0; st.inputs[4].default_value=1
cs=N('ShaderNodeSeparateColor'); Lk(vo.outputs['Color'],cs.inputs[0]); g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.90; Lk(cs.outputs[0],g.inputs[0]); m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; Lk(st.outputs[0],m2.inputs[0]); Lk(g.outputs[0],m2.inputs[1]); m3=N('ShaderNodeMath'); m3.operation='MULTIPLY'; m3.inputs[1].default_value=.13; Lk(m2.outputs[0],m3.inputs[0])
ad=N('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=1; Lk(mx.outputs[2],ad.inputs[6]); Lk(m3.outputs[0],ad.inputs[7])
bg=N('ShaderNodeBackground'); Lk(ad.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.05; ow=N('ShaderNodeOutputWorld'); Lk(bg.outputs[0],ow.inputs[0])
# ------------------------------------------------------------ cameras matching the five references
def cam(name,p,look,lens,shift=0.):
    c=bpy.data.cameras.new(name); c.lens=lens; c.clip_end=1500; c.clip_start=.05; c.shift_y=shift; o=bpy.data.objects.new(name,c); o.location=p; o.rotation_euler=(Vector(look)-Vector(p)).to_track_quat('-Z','Y').to_euler(); col('Cameras').objects.link(o); return o
def yaw(p,deg,d=10): return (p[0]+d*math.sin(math.radians(deg)),p[1]+d*math.cos(math.radians(deg)),p[2])
pA=(12.0,2.2,2.25); cam('Cam_1_quay_cafe',pA,yaw(pA,-13.),24,.05)
pB=(.3,-35.3,dzN(.3)+1.95); cam('Cam_2_bridge_bicycles',pB,yaw(pB,-1.5),24,-.01)
q=LF(52.6,.7,1.78); cam('Cam_3_cafe_street',tuple(q),yaw(q,math.degrees(math.atan2(-LD[0],-LD[1]))-9.5),24,.08)
pD=(11.3,51.3,1.95); cam('Cam_4_windmill',pD,yaw(pD,-10.5),24,.12)
pE=(-2.4,-36.,21.); cam('Cam_5_aerial',pE,(-10.5,38.,3.),24,0.)
S.camera=bpy.data.objects['Cam_1_quay_cafe']
# ------------------------------------------------------------ light snowfall (own collection, hide it to switch it off)
fl=MB(); r=np.random.default_rng(77); eye=np.array([pA,pB,tuple(q0 for q0 in LF(52.6,.7,1.78)),pD,pE]); n_=0
while n_<5200:
    c=np.array([r.uniform(-75,45),r.uniform(-40,120),r.uniform(.3,34)]); k_=r.uniform(.009,.019)
    if np.linalg.norm(eye-c,axis=1).min()<9.: continue
    fl.add(c+np.array([[k_,0,0],[-k_*.5,k_*.86,0],[-k_*.5,-k_*.86,0],[0,0,k_],[0,0,-k_]]),[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)],'flake'); n_+=1
obj('Snowfall',fl.mesh('Snowfall'),'Snowfall').visible_shadow=False
# ------------------------------------------------------------ render settings
S.render.engine='BLENDER_EEVEE'; e=S.eevee; e.use_raytracing=True; e.ray_tracing_method='SCREEN'; e.ray_tracing_options.resolution_scale='1'; e.ray_tracing_options.trace_max_roughness=.45; e.ray_tracing_options.screen_trace_quality=.6; e.ray_tracing_options.screen_trace_thickness=.6; e.use_fast_gi=True; e.fast_gi_method='AMBIENT_OCCLUSION_ONLY'; e.fast_gi_distance=2.5; e.fast_gi_resolution='2'
e.taa_render_samples=48; e.shadow_ray_count=1; e.shadow_step_count=4; e.use_shadows=True; e.shadow_pool_size='1024'; e.shadow_resolution_scale=.5; e.light_threshold=.01
S.render.resolution_x,S.render.resolution_y=1920,1280; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.92
# soft halo around lamps (compositor)
ng=bpy.data.node_groups.new('Lamp_glow','CompositorNodeTree'); S.compositing_node_group=ng; ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=ng.nodes.new('CompositorNodeRLayers'); gl=ng.nodes.new('CompositorNodeGlare'); go=ng.nodes.new('NodeGroupOutput'); ng.links.new(rl.outputs['Image'],gl.inputs['Image']); ng.links.new(gl.outputs['Image'],go.inputs[0])
for k_,v_ in(('Type','Bloom'),('Threshold',1.6),('Strength',.16),('Size',.42),('Smoothness',.4),('Maximum',12.)):
    try: gl.inputs[k_].default_value=v_
    except Exception as ex: print('glare',k_,ex,[i.name for i in gl.inputs])
print('objects',len(S.objects),'meshes',len(bpy.data.meshes),'unique tris',sum(len(m.loops)-2*len(m.polygons) for m in bpy.data.meshes),'scene tris',sum(len(o.data.loops)-2*len(o.data.polygons) for o in S.objects if o.type=='MESH'))
if ARGS:   # textures stay external (../textures) so the .blend stays under GitHub's 100 MB file limit
    out=os.path.abspath(ARGS[0]); S.unit_settings.system='METRIC'
    for i in bpy.data.images:
        if i.source=='FILE': i.filepath='//'+os.path.relpath(bpy.path.abspath(i.filepath),os.path.dirname(out)).replace(os.sep,'/')
    bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,relative_remap=False)
