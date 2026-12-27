"""01_Terrain + ground height function H(x,y)."""
from lib import *
import bmesh
C1='01_Terrain'
_r=np.random.default_rng(3)
W=[(_r.uniform(0,6.28),_r.uniform(0,6.28)) for _ in range(12)]
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def catmull(P,n=24):
    P=np.array(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(-P[i-1]+3*P[i]-3*P[i+1]+P[i+2])*t**3))
    return np.array(o+[P[-2]])
# dune crests: (points, height, windward length, slip-face length)   slip face is on the right-hand side of travel
CR=[([(-9,19.5),(-4.5,17.8),(-1.6,15.9),(.6,14.4),(2.4,12.4),(4.0,10.9),(6.5,9.6)],.50,3.2,.85),
    ([(-2.6,20.5),(.2,23.2),(3.2,25.5),(7,27),(13,29.5),(22,33)],.75,5.5,1.9),
    ([(-1.5,30),(1.2,31.5),(4,32),(7,34)],1.0,4.5,1.7),
    ([(-34,38),(-25,34),(-17,33),(-11,35)],2.3,9,3.4),
    ([(-46,62),(-34,56),(-24,57),(-17,61)],3.2,13,5),
    ([(26,50),(36,47),(50,52)],2.4,12,4.5),
    ([(-16,9.8),(-9.5,10.6),(-5.8,10.2),(-3,8.8)],.30,2.2,.7)]
CRP=[(catmull(p),h,a,b) for p,h,a,b in CR]
PYC=(14.0,118.0)
def H(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); d0=np.hypot(x,y)
    z=.16*np.sin(x*.21+W[0][0]+.5*np.sin(y*.13))*np.sin(y*.17+W[0][1])+.07*np.sin(x*.55+y*.33+W[1][0])*np.sin(y*.47-x*.2+W[1][1])
    far=ss(d0,45,140); z=z+far*(1.3*np.sin(x*.035+W[2][0]+np.sin(y*.02))*np.sin(y*.041+W[2][1]))
    # distant dune fields on the horizon
    hz=ss(y,190,420); ridge=np.abs(np.sin(x*.0125+W[3][0]+.6*np.sin(y*.008)+.3*np.sin(x*.031)))**1.6
    z=z+hz*(15*(1-ridge)*(.55+.45*np.sin(x*.0061+1.2))+2)
    for P,h,a,b in CRP:
        q=np.stack([x.ravel(),y.ravel()],1); lo=P.min(0)-3*a; hi=P.max(0)+3*a; ok=((q>lo)&(q<hi)).all(1)
        if not ok.any(): continue
        Q=q[ok]; D=Q[:,None,:]-P[None]; dd=(D**2).sum(2); k=dd.argmin(1); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
        v=D[np.arange(len(Q)),k]; side=T[k,0]*v[:,1]-T[k,1]*v[:,0]; dist=np.sqrt(dd[np.arange(len(Q)),k])
        s=k/(len(P)-1); tp=np.sin(np.pi*np.clip(s*1.06-.03,0,1))**.7
        prof=np.where(side>0,np.clip(1-dist/a,0,1)**1.7,ss(1-dist/b,0,1)*.0+np.clip(1-dist/b,0,1)**1.35)
        e=np.zeros(len(q)); e[ok]=h*tp*prof; z=z+e.reshape(x.shape)
    # wind ripples (geometry): patches, fade with distance
    pch=ss(np.sin(x*.33+W[4][0])*np.sin(y*.29+W[4][1])+.35*np.sin(x*.9+y*.6),-.1,.6)*(1-ss(d0,22,40))
    ph=(y*1.0-x*.42)*8.2+1.3*np.sin(x*.9+W[5][0])+.9*np.sin(y*1.3+x*.4)
    z=z+pch*.013*(np.sin(ph)+.35*np.sin(2*ph+.8))
    # keep pyramid pad level; soft drifts at the gate foot
    r=np.hypot(x-PYC[0],y-PYC[1]); k=1-ss(r,40,58); z=z*(1-k)
    r2=np.hypot(x-73,y-262); k=1-ss(r2,48,85); z=z*(1-k)
    g=np.hypot((x+4.75),(y-15.2)); z=z*(1-.7*(1-ss(g,2,5)))+.20*np.exp(-(g/2.1)**2)
    s=np.hypot(x-4.6,y-16.3); z=z*(1-.75*(1-ss(s,3,5.5)))
    return z
def h1(x,y): return float(H(np.array([x]),np.array([y]))[0])
def sand_col(n,b):
    pos=n('ShaderNodeNewGeometry').outputs['Position']
    a=n.noise(pos,.11,4.,.6,.6); c=n.mix(n.ss(a,.42,.60),lin('#e2a24a'),lin('#efbd6a'))
    g=n.noise(pos,38.,2.,.6); return n.mix(n.m('MULTIPLY',n.ss(g,.60,.68),.16),c,lin('#b9762f'))
def sand_nor(n):
    pos=n('ShaderNodeNewGeometry').outputs['Position']; mp=n('ShaderNodeMapping',pos,(0,0,0),(0,0,-.4),(1,1,1)).outputs[0]
    w=n('ShaderNodeTexWave',mp,ins={'Scale':1.15,'Distortion':5.,'Detail':2.,'Detail Scale':.7},bands_direction='Y').outputs[1]
    msk=n.ss(n.noise(pos,.22,2.),.42,.62); cd=n('ShaderNodeCameraData').outputs['View Distance']
    st=n.m('MULTIPLY',n.m('MULTIPLY',msk,n.m('SUBTRACT',1.,n.ss(cd,18.,60.))),.75)
    return n('ShaderNodeBump',st,.05,ins={'Height':w}).outputs[0]
def rock(M,c,r,m,seed,flat=.62):
    q=np.random.default_rng(seed); bm=bmesh.new(); p=q.normal(size=(13,3)); p/=np.linalg.norm(p,axis=1)[:,None]; p*=np.array([r*q.uniform(.9,1.35),r*q.uniform(.7,1.),r*flat])*q.uniform(.8,1.05,(13,1))
    for a in p: bm.verts.new(a)
    h=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.delete(bm,geom=[g for g in h['geom_interior'] if isinstance(g,bmesh.types.BMVert)],context='VERTS'); bmesh.ops.dissolve_limit(bm,angle_limit=.22,verts=bm.verts,edges=bm.edges); bm.normal_update()
    bm.verts.index_update(); M.add([v.co+Vector(c) for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces],m); bm.free()
def build(glyph_mat):
    toon('Sand_Ochre','#e8ad58',shadow=(.60,.36,.40,1),scale=.5,amount=.10,color=sand_col,normal=sand_nor)
    toon('Rock_Desert','#b98a5a',scale=2.,amount=.16); toon('Sandstone_Loose','#dba862',scale=1.2,amount=.14)
    u=np.linspace(-1,1,341); t=.72*u+.55*u**5; ny1=290; y1=np.linspace(0,1,ny1); yy=np.concatenate([4+30*y1**1.25,34*np.exp(np.linspace(0,np.log(900/34),150))[1:]])
    yy=np.concatenate([np.linspace(-9,4,14)[:-1],yy]); X=t[None]*(yy[:,None]+14); Y=np.repeat(yy[:,None],len(t),1); Z=H(X,Y)
    nx=len(t); f=[(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j) for i in range(len(yy)-1) for j in range(nx-1)]
    M=MB(); M.add(np.stack([X.ravel(),Y.ravel(),Z.ravel()],1),f,'Sand_Ochre'); o=M.obj('Terrain_Dunes',C1,angle=180,origin=(0,0,0))
    R=[(-6.3,12.6,.62,1),(-5.4,12.1,.16,2),(5.45,11.75,.46,4),(-3.55,24.,.42,5),(-.35,18.6,.24,6),(-.9,12.4,.17,7),(-2.1,14.,.1,8),(4.2,12.0,.13,9),(8.6,19.,.2,10),(-1.6,26,.3,11),(3.4,21,.17,12),(-8.5,30,.6,13),(-3.0,38.5,.35,14),(-1.2,39,.26,15),(13,37,.7,16),(20,52,1.1,17),(-14,48,1.,18),(2.2,45,.4,19)]
    for i,(x,y,r,s) in enumerate(R): M=MB(); rock(M,(x,y,h1(x,y)+r*.12),r,'Rock_Desert',s); M.obj(f'Desert_Rock_{i+1:02d}',C1,flat=True)
    B=[(-1.4,42,(2.0,1.5,1.05),.35,True),(-3.4,68,(3.2,2.4,2.0),-.25,True),(1.6,61,(2.6,1.9,1.4),.9,False),(24,74,(3.,2.2,1.7),.5,True),(-12,82,(2.8,2.2,1.6),.2,False)]
    for i,(x,y,d,a,g) in enumerate(B):
        M=MB(); X=Matrix.Translation((x,y,h1(x,y)-.10))@rotz(a)@Matrix.Rotation(.03,4,'X'); M.bbox((0,0,d[2]/2),d,.05,'Sandstone_Loose',X,.03)
        if g: # carved inscription panel on the camera side
            w,hh=d[0]*.8,d[2]*.5; yq=-d[1]/2-.035; k_=max(2,round(w/hh/.75)); w=k_*.75*hh; u0=(5*i%28)/32; M.add([(-w/2,yq,d[2]/2-hh/2),(w/2,yq,d[2]/2-hh/2),(w/2,yq,d[2]/2+hh/2),(-w/2,yq,d[2]/2+hh/2)],[(0,1,2,3)],glyph_mat,[[(u0,.02),(u0+k_/32,.02),(u0+k_/32,.98),(u0,.98)]],X)
        M.obj(f'Carved_Sandstone_Block_{i+1:02d}',C1)
