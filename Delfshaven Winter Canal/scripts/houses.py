"""Modular Dutch canal houses. Local space: facade on y=0 facing -y, x along street, z up, depth +y."""
from lib import *
import random
def cell_uv(c,pad=.02):
    u=(c%4)/4;v=1-(c//4+1)/4; p=pad/4; return u+p,v+p,u+.25-p,v+.25-p
def wall(m,x0,x1,z0,z1,ops,y,mt,rev=.15,rmt=None):
    xs=sorted({x0,x1,*[v for o in ops for v in o[:2]]}); zs=sorted({z0,z1,*[v for o in ops for v in o[2:4]]})
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            a,b,c,d=xs[i],xs[i+1],zs[j],zs[j+1]; cx,cz=(a+b)/2,(c+d)/2
            if any(o[0]<cx<o[1] and o[2]<cz<o[3] for o in ops): continue
            m.quad((a,y,c),(b,y,c),(b,y,d),(a,y,d),mt)
    for o in ops: reveal(m,*o[:4],y,rev,rmt or mt)
def reveal(m,a,b,c,d,y,r,mt):
    m.quad((a,y,c),(a,y,d),(a,y+r,d),(a,y+r,c),mt); m.quad((b,y,c),(b,y+r,c),(b,y+r,d),(b,y,d),mt)
    m.quad((a,y,d),(b,y,d),(b,y+r,d),(a,y+r,d),mt); m.quad((a,y,c),(a,y+r,c),(b,y+r,c),(b,y,c),mt)
def frame(m,a,b,c,d,y,w,t,mt):
    m.box((a,y,c),(a+w,y+t,d),mt,skip='Y'); m.box((b-w,y,c),(b,y+t,d),mt,skip='Y'); m.box((a+w,y,d-w),(b-w,y+t,d),mt,skip='Y'); m.box((a+w,y,c),(b-w,y+t,c+w),mt,skip='Y')
def window(m,a,b,c,d,y,gl,cell,nx=2,nz=4,sash='sash',lod=0,sill=True,arch=True,fr='cream',fw=.085):
    """sliding sash window in opening a..b, c..d"""
    frame(m,a,b,c,d,y+.03,fw,.12,fr); A,B,C,D=a+fw,b-fw,c+fw,d-fw; Y=y+.075
    u0,v0,u1,v1=cell_uv(cell); m.quad((A,Y+.045,C),(B,Y+.045,C),(B,Y+.045,D),(A,Y+.045,D),gl,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    s=.045; mid=C+(D-C)*.5
    if lod==0:
        frame(m,A,B,C,D,Y,s,.05,sash); m.box((A,Y-.015,mid-.03),(B,Y+.05,mid+.03),sash,skip='Y')
        for i in range(1,nx): x=A+(B-A)*i/nx; m.box((x-.014,Y+.012,C),(x+.014,Y+.045,D),sash,skip='YzZ')
        for i in range(1,nz):
            z=C+(D-C)*i/nz
            if abs(z-mid)>.05: m.box((A,Y+.014,z-.014),(B,Y+.045,z+.014),sash,skip='YxX')
    else:
        m.box((A,Y,mid-.035),(B,Y+.045,mid+.035),sash,skip='YxX'); x=(A+B)/2; m.box((x-.02,Y+.01,C),(x+.02,Y+.045,D),sash,skip='YzZ')
    if sill: m.box((a-.07,y-.09,c-.09),(b+.07,y+.05,c),'stone',skip='Y')
    if arch and lod==0:
        h=.24; e=.08; P=[(a-.02,y-.012,d),(b+.02,y-.012,d),(b+e,y-.012,d+h),(a-e,y-.012,d+h)]; L=b-a+.1
        m.poly(P,'brick_arch',[(0,0),(0,L),(h,L+.06),(h,-.06)]); m.quad((a-e,y-.012,d+h),(b+e,y-.012,d+h),(b+e,y,d+h),(a-e,y,d+h),'brick_arch')
def door(m,a,b,c,d,y,lit,cell,rng,mt='door',lod=0,fr='cream'):
    frame(m,a,b,c-.1,d,y+.02,.09,.14,fr); A,B,D=a+.09,b-.09,d-.09; tz=D-.45
    m.box((A,y+.05,tz-.06),(B,y+.16,tz),fr,skip='Y'); u0,v0,u1,v1=cell_uv(cell)
    m.quad((A,y+.12,tz),(B,y+.12,tz),(B,y+.12,D),(A,y+.12,D),lit,[(u0,v0+.12),(u1,v0+.12),(u1,v1),(u0,v1)])
    if lod==0:
        for i in(1,2): x=A+(B-A)*i/3; m.box((x-.014,y+.08,tz),(x+.014,y+.12,D),'sash',skip='YzZ')
    m.box((A,y+.09,c),(B,y+.15,tz-.06),mt,skip='Y')
    if lod==0:
        w=B-A
        for z0,z1 in((c+.18,c+.85),(c+1.0,tz-.2)):
            for x0,x1 in((A+.1,A+w/2-.04),(A+w/2+.04,B-.1)): frame(m,x0,x1,z0,z1,y+.075,.035,.02,mt)
        m.ball((B-.09,y+.06,c+.98),.03,'chrome',6,4)
    m.box((a-.05,y-.34,0),(b+.05,y+.1,c),'stone',skip='Yz')
def shopfront(m,x0,x1,h,rng,gl,lod,y=0):
    """cream timber shopfront: pilasters, fascia, transom lights"""
    W=x1-x0; fz=h-.52; m.box((x0-.05,y-.10,fz),(x1+.05,y+.18,h-.10),'cream',skip='Y'); m.box((x0-.12,y-.24,h-.10),(x1+.12,y+.18,h),'cream',skip='Y')
    if lod==0: m.box((x0-.08,y-.15,fz-.06),(x1+.08,y+.1,fz),'cream',skip='Y')
    dw=1.05; two=W>5.2; left=rng.random()<.5
    seg=[('d',dw),('w',(W-dw*(2 if two else 1)-.2*(4 if two else 3)))]+([('d',dw)] if two else [])
    if not two and left: seg=seg[::-1]
    x=x0
    for k,w in seg+[(None,0)]:
        m.box((x,y-.07,0),(x+.2,y+.2,fz),'cream',skip='Yz')
        if lod==0: m.box((x-.03,y-.10,0),(x+.23,y+.1,.30),'stone',skip='Yz')
        x+=.2
        if not k: break
        if k=='d': door(m,x,x+w,.14,fz,y,'glass_dim' if gl!='glass_shop' else 'glass_shop',rng.randrange(8,16),rng,lod=lod)
        else:
            m.box((x,y+.0,0),(x+w,y+.2,.55),'stone' if rng.random()<.5 else 'cream',skip='Yz'); m.box((x-.02,y-.06,.55),(x+w+.02,y+.14,.61),'cream',skip='Y')
            tz=fz-.62; c=rng.randrange(8,16); u0,v0,u1,v1=cell_uv(c); m.quad((x,y+.14,.6),(x+w,y+.14,.6),(x+w,y+.14,fz),(x,y+.14,fz),gl,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
            frame(m,x,x+w,.6,fz,y+.05,.06,.09,'sash'); m.box((x,y+.04,tz-.03),(x+w,y+.14,tz+.03),'sash',skip='Y'); n=max(3,int(w/.42))
            for i in range(1,n):
                X=x+w*i/n; m.box((X-.013,y+.08,tz),(X+.013,y+.14,fz),'sash',skip='YzZ')
            nb=2 if w<2.6 else 3
            for i in range(1,nb): X=x+w*i/nb; m.box((X-.025,y+.06,.6),(X+.025,y+.14,tz),'sash',skip='YzZ')
        x+=w
def tiles_hi(m,o,U,V,LU,LV,mt):
    """real pantile geometry on slope: o eave corner, U along eave, V up slope"""
    o=np.array(o,float);U=nrm(U);V=nrm(V);Nn=np.cross(U,V); Nn*=np.sign(Nn[2]); nu=int(round(LU/.25)); nv=int(round(LV/.30)); su=6
    fx=np.array([0,.16,.31,.46,.62,.81]); w=np.where(fx<.62,-.35*np.sin(np.pi*fx/.62),.65*np.sin(np.pi*(fx-.62)/.38))*.05
    us=np.concatenate([(i+fx) for i in range(nu)]+[[nu]])/nu*LU; hs=np.concatenate([np.tile(w,nu),[0]]); rows=[];uv=[]
    for j in range(nv):
        for t,h in((0,.034),(.97,.004)):
            v=(j+t)/nv*LV; rows.append(o+us[:,None]*U+v*V+(hs+h+.02)[:,None]*Nn); uv.append(np.stack([us,np.full_like(us,v*.30/.30)],1))
    m.grid(np.stack(rows),mt,False,np.stack(uv))
def slope(m,a,b,c,d,mt,hi=False):
    """a,b eave ; c,d ridge (d above a)"""
    if hi: a,b,c,d=map(np.array,(a,b,c,d)); m.quad(a,b,c,d,'lead'); tiles_hi(m,a,b-a,d-a,np.linalg.norm(b-a),np.linalg.norm(d-a),mt)
    else: m.quad(a,b,c,d,mt)
def chimney(m,x,y,z0,z1,w=.75,t=.55):
    m.box((x-w/2,y-t/2,z0),(x+w/2,y+t/2,z1),'brick',skip='z'); m.box((x-w/2-.07,y-t/2-.07,z1-.22),(x+w/2+.07,y+t/2+.07,z1-.06),'brick'); m.box((x-w/2,y-t/2,z1),(x+w/2,y+t/2,z1+.07),'stone')
    for i in(-.18,.18): m.lathe([(.10,z1+.05),(.085,z1+.42),(.11,z1+.44)],8,'terracotta',(x+i,y,0))
def dormer(m,x,yd,zb,sl,w,h,gl,cell,lod):
    """sl = dz/dy of the slope; front plane at yd whose slope height is zb"""
    yb=yd+h/sl; m.box((x-w/2,yd,zb-.12),(x+w/2,yd+.12,zb+h),'cream',skip='Yz') if False else None
    for s in(-1,1): X=x+s*w/2; m.poly([(X,yd,zb-.05),(X,yd,zb+h),(X,yb,zb+h)],'lead')
    wall(m,x-w/2,x+w/2,zb-.06,zb+h,[(x-w/2+.14,x+w/2-.14,zb+.10,zb+h-.12)],yd,'cream',.05); window(m,x-w/2+.14,x+w/2-.14,zb+.10,zb+h-.12,yd-.02,gl,cell,2,2,lod=lod,sill=False,arch=False,fw=.05)
    m.box((x-w/2-.14,yd-.18,zb+h),(x+w/2+.14,yb+.1,zb+h+.10),'cream'); m.snowpad(x-w/2-.12,x+w/2+.12,yd-.16,yb+.35,zb+h+.098,.085)
def profile(kind,w,H,T):
    h=w/2
    if kind=='step':
        n=5; dz=(T-H)/n; dx=(h-.42)/(n-1); P=[(H,h)]
        for i in range(n): P.append((H+dz*(i+1),P[-1][1])); P.append((H+dz*(i+1),h-dx*(i+1))) if i<n-1 else None
        return P
    if kind=='spout': return [(H,h),(H+.55,h),(H+.55,h-.36),(T-.95,.40),(T,.40)]
    if kind=='bell':
        P=[(H,h),(H+.35,h),(H+.35,h-.18)]; a=H+.35; b=T-1.15
        for i in range(1,9): s=i/8; P.append((a+(b-a)*s,.98+(h-.18-.98)*(1-s)**2.0))
        P.append((b+.10,1.10))
        for i in range(1,7): t=i/6*np.pi/2; P.append((b+.10+1.05*np.sin(t),max(1.10*np.cos(t),.02)))
        return P
    if kind=='neck': return [(H,h),(H+.3,h),(H+.3,1.30),(T-.85,1.30),(T-.85,1.52),(T-.70,1.52),(T,.03)]
def gable(m,P,y,t,ops,cop='coping'):
    """closed gable slab from outline, front face y, thickness t, ops = attic openings centred on x=0: (hw,z0,z1)"""
    zs=sorted({z for z,_ in P}|{z for o in ops for z in o[1:]}); seg=[(P[i],P[i+1]) for i in range(len(P)-1) if P[i+1][0]-P[i][0]>1e-6]
    def hw(z,up):
        for (za,ha),(zb,hb) in seg:
            if (za<=z<zb if up else za<z<=zb): return ha+(hb-ha)*(z-za)/(zb-za)
    for a,b in zip(zs[:-1],zs[1:]):
        ha,hb=hw(a,True),hw(b,False); o=[q for q in ops if q[1]<=a+1e-6 and q[2]>=b-1e-6]; zc=(a+b)/2
        for yy in(y,y+t):
            if o and yy==y:
                k=o[0][0]; m.quad((-ha,yy,a),(-k,yy,a),(-k,yy,b),(-hb,yy,b),'brick'); m.quad((k,yy,a),(ha,yy,a),(hb,yy,b),(k,yy,b),'brick')
            else: m.quad((-ha,yy,a),(ha,yy,a),(hb,yy,b),(-hb,yy,b),'brick')
    for o in ops: reveal(m,-o[0],o[0],o[1],o[2],y,.15,'brick')
    for i in range(len(P)-1):
        (za,ha),(zb,hb)=P[i],P[i+1]
        for s in(-1,1):
            if abs(ha-hb)<1e-6: m.quad((s*ha,y,za),(s*ha,y+t,za),(s*hb,y+t,zb),(s*hb,y,zb),'brick'); continue
            a=np.array([s*ha,0,za]);b=np.array([s*hb,0,zb]); d=nrm(b-a); n=np.array([-d[2],0,d[0]]); n*=np.sign(n[2]) if abs(n[2])>1e-6 else 1; o=n*.09; e=d*.03; Y0=np.array([0,y-.05,0]);Y1=np.array([0,y+t+.05,0])
            q=[a-e-n*.01,b+e-n*.01,b+e+o,a-e+o]
            V=[p+Y0 for p in q]+[p+Y1 for p in q]; m.add(V,[(0,1,2,3),(4,5,6,7),(3,2,6,7),(0,1,5,4),(0,3,7,4),(1,2,6,5)],cop)
    z,h=P[-1]
    if h>.1: m.box((-h-.07,y-.07,z),(h+.07,y+t+.07,z+.11),cop)
def pick(rng,p): r=rng.random(); return 'glass_lit' if r<p else ('glass_dim' if r<p+.16 else 'glass_dark')
def house(seed,kind='bell',w=6.,floors=(3.5,3.0,2.8),rise=4.2,roof='roof_slate',shop=True,shoplit=True,p=.42,bays=2,depth=10.,lod=0,hi=False,sash='sash',dorm=1,ridgewin=True,hip=False,sidewin=False):
    rng=random.Random(seed); m=MB(); h=w/2; H=sum(floors); T=H+rise; t=.38; ops=[];wins=[];z=floors[0]
    bw=min(1.25,(w-.9)/bays*.70)
    for fi,fh in enumerate(floors[1:]):
        wh=min(1.95,fh-1.0); xs=[(-h+.45)+(w-.9)*(i+.5)/bays for i in range(bays)]; litf=rng.random()<.35
        for x in xs: o=(x-bw/2,x+bw/2,z+.72,z+.72+wh); ops.append(o); wins.append((o,pick(rng,.95 if litf else p)))
        z+=fh
    g=floors[0]
    if shop: base=(-h+.22,h-.22,0,g-.30); ops.append(base)
    else:
        dx=(-h+.45) if rng.random()<.5 else h-1.55; dop=(dx,dx+1.1,.0,2.75); ops.append(dop); rem=[(-h+.4,dx-.35),(dx+1.45,h-.4)]
        gw=[]
        for a,b in rem:
            n=int((b-a)//1.55) or (1 if b-a>1.0 else 0)
            for i in range(n): c=a+(b-a)*(i+.5)/n; o=(c-.6,c+.6,.75,2.85); ops.append(o); gw.append((o,pick(rng,p+.1)))
    wall(m,-h,h,0,H,ops,0,'brick')
    for o,gl in wins: window(m,*o[:4],0,gl,rng.randrange(0,8),2,4,sash,lod)
    if shop: shopfront(m,-h+.24,h-.24,g-.32,rng,'glass_shop' if shoplit else 'glass_dark',lod); m.quad((-h+.22,.2,0),(h-.22,.2,0),(h-.22,.2,g-.3),(-h+.22,.2,g-.3),'sash')
    else:
        door(m,dop[0],dop[1],.16,dop[3],0,pick(rng,.6),rng.randrange(8),rng,lod=lod)
        for o,gl in gw: window(m,*o[:4],0,gl,rng.randrange(0,8),2,4,sash,lod)
        for a,b in((-h,dop[0]-.02),(dop[1]+.02,h)): m.box((a,-.04,0),(b,.02,.35),'stone',skip='Yz')
    # sides, rear
    if not sidewin: m.quad((-h,depth,0),(-h,0,0),(-h,0,H),(-h,depth,H),'brick')
    if sidewin:
        s=MB(); so=[]; z=0
        for fh in floors:
            for i in range(3): c=1.8+(depth-3.6)*(i+.5)/3; so.append((c-.6,c+.6,z+.85,z+2.45))
            z+=fh
        wall(s,0,depth,0,H,so,0,'brick'); [window(s,*o,0,pick(rng,.4),rng.randrange(8),2,4,sash,lod) for o in so]; m.merge(s,rotz(np.pi/2),(h,0,0))
        s=MB(); wall(s,0,depth,0,H,so,0,'brick'); [window(s,*o,0,pick(rng,.4),rng.randrange(8),2,4,sash,lod) for o in so]; m.merge(s,rotz(-np.pi/2),(-h-.004,depth,0))
    else: m.quad((h,0,0),(h,depth,0),(h,depth,H),(h,0,H),'brick')
    r=MB(); ro=[]; z=0
    for fh in floors: ro+= [(x-.55,x+.55,z+.9,z+2.3) for x in(-w/4,w/4)]; z+=fh
    wall(r,-h,h,0,H,ro,0,'brick'); [window(r,*o,0,pick(rng,.35),rng.randrange(8),2,2,sash,1) for o in ro]; m.merge(r,rotz(np.pi),(0,depth,0))
    if kind!='cornice':
        P=profile(kind,w,H,T); aw=.46 if kind in('bell','neck','step') else .5; az=H+.55; at=min(az+1.5,H+rise*.52); A=[(aw,az,at)] if ridgewin else []
        gable(m,P,0,t,A)
        if A: window(m,-aw,aw,az,at,0,pick(rng,.28),rng.randrange(8),2,3,sash,lod)
        R=T-(.55 if kind in('step','spout') else 1.1); y0=t+.02
        m.poly([(-h,y0,H),(h,y0,H),(0,y0,R)],'brick'); m.poly([(-h,depth,H),(h,depth,H),(0,depth,R)],'brick')
        slope(m,(-h-.06,depth+.12,H-.04),(-h-.06,y0,H-.04),(0,y0,R),(0,depth+.12,R),roof,hi); slope(m,(h+.06,y0,H-.04),(h+.06,depth+.12,H-.04),(0,depth+.12,R),(0,y0,R),roof,hi)
        m.tube([(0,y0,R+.03),(0,depth+.12,R+.03)],.13,8,roof if roof=='roof_red' else 'lead'); 
        for s in(-1,1): m.box((s*h-.07,y0,H-.10),(s*h+.07,depth+.1,H-.01),'lead')
        cy=depth*(.45+.3*rng.random()); chimney(m,w*.13*rng.choice((-1,1)),cy,R-1.2,R+1.0)
        if kind=='neck':
            for s in(-1,1): m.add([(s*1.3,-.03,H+.4),(s*(h-.25),-.03,H+.4),(s*1.9,-.03,H+1.0),(s*1.5,-.03,H+1.9),(s*1.3,-.03,H+2.3),(s*1.3,.12,H+.4),(s*(h-.25),.12,H+.4),(s*1.9,.12,H+1.0),(s*1.5,.12,H+1.9),(s*1.3,.12,H+2.3)],[(0,1,2,3,4),(1,6,7,2),(2,7,8,3),(3,8,9,4),(5,6,7,8,9)],'cream')
            m.box((-1.5,-.14,T-.95),(1.5,.4,T-.80),'cream')
        if lod==0:
            for zz in(H-.25,H-floors[-1]-.05):
                for x in(-h+.32,0,h-.32): m.box((x-.025,-.05,zz-.28),(x+.025,0,zz+.28),'iron',skip='Y')
    else:
        R=H+rise*.92; q=depth/2; e=-.34
        for z0,z1,o in((H-.62,H-.30,.05),(H-.30,H-.16,.20),(H-.16,H+.02,.36)): m.box((-h,-o,z0),(h,.05,z1),'cream',skip='Y')
        if lod==0:
            for i in range(int(w/.55)): x=-h+.3+i*.55; m.box((x-.05,-.17,H-.46),(x+.05,-.05,H-.30),'cream',skip='Y')
        sl=(R-H)/(q-e); i=q*.62 if hip else 0
        slope(m,(-h,e,H+.02),(h,e,H+.02),(h-i,q,R),(-h+i,q,R),roof,hi and not hip); slope(m,(h,depth+.1,H),(-h,depth+.1,H),(-h+i,q,R),(h-i,q,R),roof,hi and not hip)
        if hip: m.poly([(-h,depth+.1,H),(-h,e,H+.02),(-h+i,q,R)],roof); m.poly([(h,e,H+.02),(h,depth+.1,H),(h-i,q,R)],roof)
        else:
            for s in(-1,1):
                X=s*(h-.01); m.poly([(X,0,H),(X,depth,H),(X,q,R-.03)],'brick')
                for y0,z0 in((e+.3,H+.10),(depth-.1,H+.10)): m.beam((s*(h-.14),y0,z0+.09),(s*(h-.14),q,R+.12),.28,.20,'coping')
        m.tube([(-h+i,q,R+.03),(h-i,q,R+.03)],.13,8,roof if roof=='roof_red' else 'lead')
        for k in range(dorm):
            x=0 if dorm==1 else -w/4+k*w/2; yd=.75; dormer(m,x,yd,H+.02+(yd-e)*sl,sl,1.35,1.40,pick(rng,.4),rng.randrange(8),lod)
        chimney(m,(h-.6-i)*rng.choice((-1,1)),q+.5,R-1.0,R+1.1)
    if lod==0: m.tube([(h-.10,-.09,H-.5),(h-.10,-.09,.1)],.05,8,'lead')
    return m
def lantern_wall(m,x,y,z):
    m.tube([(x,y,z+.45),(x,y-.25,z+.62),(x,y-.5,z+.52)],.018,6,'iron'); m.tube([(x,y,z-.05),(x,y-.2,z+.05),(x,y-.42,z+.40),(x,y-.5,z+.5)],.014,6,'iron'); m.box((x-.04,y-.03,z-.15),(x+.04,y,z+.6),'iron'); lantern_head(m,(x,y-.5,z-.12),.92)
def lantern_head(m,c,k=1.):
    c=np.array(c,float); a=np.pi/4; f=lambda r,z:(r*k*1.414,z*k); R=rotz(a)
    m.lathe([f(.115,.02),f(.185,.40)],4,'lampglass',c,False,R); m.lathe([f(.0,-.03),f(.12,-.02),f(.12,.02),f(.0,.02)],4,'iron_green',c,False,R)
    m.lathe([f(.21,.40),f(.215,.43),f(.12,.55),f(.07,.57),f(.07,.63),f(.0,.68)],4,'iron_green',c,False,R)
    for i in range(4):
        q=i*np.pi/2+np.pi/4; d=np.array([np.cos(q),np.sin(q),0])*1.414; m.beam(c+d*.116*k+[0,0,.02*k],c+d*.187*k+[0,0,.40*k],.016,.016,'iron_green')
    m.ball(c+[0,0,.71*k],.03*k,'iron_green',6,4)
def cafe_house():
    """corner cafe of reference 3: big frosted windows, lantern, chalk sign, red door"""
    m=MB(); w=9.4;h=w/2;H=4.6;T=10.2; ops=[(-3.7,-1.55,.75,3.65),(-.55,.75,0,3.35),(1.75,3.15,.75,3.45)]
    wall(m,-h,h,0,H,ops,0,'brick'); P=profile('spout',w,H,T); gable(m,P,0,.38,[])
    window(m,*ops[0],0,'glass_cafe',12,3,4,sill=True,fw=.11); window(m,*ops[2],0,'glass_cafe',14,2,4,fw=.11)
    door(m,-.55,.75,.14,3.35,0,'glass_cafe',13,random.Random(1),'door_red'); u0,v0,u1,v1=cell_uv(15)
    m.quad((-.30,.07,1.25),(.50,.07,1.25),(.50,.07,2.5),(-.30,.07,2.5),'glass_cafe',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]); frame(m,-.34,.54,1.2,2.55,.04,.05,.05,'door_red'); m.box((.085,.05,1.25),(.115,.08,2.5),'door_red'); m.box((-.3,.05,1.86),(.5,.08,1.89),'door_red')
    for a,b in((-2.0,-.75),(1.15,2.35)):  # upper windows sit proud in the gable with their own reveal frame
        m.box((a-.02,-.06,5.15),(b+.02,.03,7.2),'cream',skip='yY'); window(m,a,b,5.15,7.2,-.13,'glass_dark',2,3,4,fw=.10)
    m.quad((-.98,-.05,1.55),(-.62+-.0,-.05,1.55),(-.62,-.05,2.55),(-.98,-.05,2.55),'chalk',[(.55,.02),(.95,.02),(.95,.98),(.55,.98)]) if False else None
    m.box((-1.42,-.05,1.55),(-.72,0,2.75),'wood_timber',skip='Y'); m.quad((-1.37,-.055,1.60),(-.77,-.055,1.60),(-.77,-.055,2.70),(-1.37,-.055,2.70),'chalk',[(.56,.0),(.94,.0),(.94,1),(.56,1)])
    m.box((.98,-.09,1.65),(1.52,0,2.35),'iron',skip='Y'); m.quad((1.03,-.095,1.70),(1.47,-.095,1.70),(1.47,-.095,2.30),(1.03,-.095,2.30),'menu')
    lantern_wall(m,1.0,0,3.75)
    for x in(-4.3,-1.05,1.3,4.0): m.box((x-.025,-.05,4.0),(x+.025,0,4.6),'iron',skip='Y')
    d=9.; R=T-.55; m.quad((-h,d,0),(-h,0,0),(-h,0,H),(-h,d,H),'brick'); m.quad((h,0,0),(h,d,0),(h,d,H),(h,0,H),'brick'); m.quad((-h,d,0),(h,d,0),(h,d,H),(-h,d,H),'brick')
    m.poly([(-h,.4,H),(h,.4,H),(0,.4,R)],'brick'); m.poly([(-h,d,H),(h,d,H),(0,d,R)],'brick')
    slope(m,(-h-.06,d,H-.04),(-h-.06,.4,H-.04),(0,.4,R),(0,d,R),'roof_slate',True); slope(m,(h+.06,.4,H-.04),(h+.06,d,H-.04),(0,d,R),(0,.4,R),'roof_slate',True); m.tube([(0,.4,R+.03),(0,d,R+.03)],.13,8,'lead'); chimney(m,.9,5,R-1,R+1)
    m.tube([(-h+.12,-.09,H-.1),(-h+.12,-.09,.05)],.055,8,'lead'); m.box((-h,-.04,0),(-.58,.02,.42),'stone',skip='Yz'); m.box((.78,-.04,0),(h,.02,.42),'stone',skip='Yz'); return m
