"""Bridge, tjalk sailboats, motor boats, windmill, cafe pergola, bicycles, trees, lamps, street furniture."""
from lib import *
from houses import lantern_head, cell_uv, frame
import random
# --------------------------------------------------------------- bicycle (front wheel towards +x, ground z=0)
def bike(basket=False):
    m=MB(); r=.345; wx=(-.56,.56); K='iron'
    for x in wx:
        a=np.linspace(0,2*np.pi,29); 
        m.tube(np.stack([x+r*np.cos(a),0*a,r+.012+r*np.sin(a)],1),.019,6,'rubber',False); m.tube(np.stack([x+(r-.026)*np.cos(a),0*a,r+.012+(r-.026)*np.sin(a)],1),.010,4,'chrome',False)
        for i in range(18):
            t=i*2*np.pi/18; s=.02*(1 if i%2 else -1); m.tube([(x+.02*np.cos(t+1.2),s,r+.012+.02*np.sin(t+1.2)),(x+(r-.03)*np.cos(t),0,r+.012+(r-.03)*np.sin(t))],.0016,3,'chrome',False)
        m.tube([(x,-.06,r+.012),(x,.06,r+.012)],.017,6,'chrome')
        b=np.linspace(-.25,np.pi*.98,13) if x<0 else np.linspace(.35,np.pi*1.05,12); b=np.pi-b if x<0 else b
        R=r+.035; P=np.stack([x+R*np.cos(b),0*b,r+.012+R*np.sin(b)],1); W=.026; m.grid(np.stack([P+[0,-W,-.008],P+[0,0,.004],P+[0,W,-.008]],1),K)
    ax=(-.56,0,.357); bb=(-.10,0,.30); seat=(-.235,0,.80); hd0=(.375,0,.62); hd1=(.335,0,.86)
    m.tube([seat,(-.18,0,.55),bb],.016,8,K); m.tube([bb,(.06,0,.34),(.24,0,.47),hd0],.019,8,K); m.tube([(-.17,0,.50),(.02,0,.50),(.22,0,.63),(.355,0,.76)],.014,8,K)
    m.tube([(.56,0,.357),(.47,0,.50),hd0],.0145,8,K) if False else None
    for s in(-.05,.05): m.tube([bb,(-.33,s,.33),(-.56,s,.357)],.010,6,K); m.tube([(-.56,s,.357),(-.40,s,.58),(-.215,s*.4,.74)],.009,6,K); m.tube([(.56,s,.357),(.50,s,.50),(.385,s*.8,.62)],.011,6,K); m.tube([(-.56,s*1.6,.357),(-.60,s*1.6,.755)],.006,5,K)
    m.tube([hd0,hd1],.021,8,K); m.tube([hd1,(.315,0,1.0)],.013,8,'chrome'); m.tube([(.12,-.29,.99),(.24,-.27,1.02),(.33,-.14,1.03),(.325,0,1.0),(.33,.14,1.03),(.24,.27,1.02),(.12,.29,.99)],.011,7,'chrome')
    for s in(-1,1): m.tube([(.10,s*.295,.985),(.21,s*.278,1.015)],.017,7,'rubber')
    m.tube([seat,(-.255,0,.90)],.012,8,'chrome'); th=np.linspace(0,2*np.pi,13)[:-1]
    V=[];
    for zz,k in((.90,.75),(.935,1.),(.965,.82)): V+= [(-.25+(.135*np.cos(t)-.02)*k,(.085-.045*np.cos(t))*np.sin(t)*k,zz) for t in th]
    m.add(V,[(i+12*j,(i+1)%12+12*j,(i+1)%12+12*j+12,i+12*j+12) for j in(0,1) for i in range(12)]+[tuple(range(24,36))],'rubber',True)
    m.add([(v[0],v[1]*.9,.968+(.0 if i<12 else .035)) for i,v in enumerate(V[12:24]+[( -.25+(a[0]+.25)*.75,a[1]*.7,0) for a in V[12:24]])],[(i,(i+1)%12,(i+1)%12+12,i+12) for i in range(12)]+[tuple(range(12,24))],'snowcap',True)
    for y in(-.065,-.022,.022,.065): m.tube([(-.86,y,.755),(-.30,y,.755)],.005,5,K)
    for x in(-.86,-.72,-.58,-.44,-.30): m.tube([(x,-.07,.755),(x,.07,.755)],.005,5,K)
    m.snowpad(-.85,-.32,-.066,.066,.757,.022); m.box((-.86,-.025,.60),(-.80,.025,.65),'red_lens')
    m.tube([(-.10,-.075,.30),(-.10,.075,.30)],.013,6,'chrome'); m.tube([(-.10,.075,.30),(.02,.08,.18)],.009,5,'chrome'); m.tube([(-.10,-.075,.30),(-.22,-.08,.42)],.009,5,'chrome')
    m.box((-.02,.07,.165),(.07,.17,.19),'rubber'); m.box((-.27,-.17,.41),(-.18,-.07,.435),'rubber')
    P=[(-.60,.05,.42),(-.02,.05,.40),(.02,.05,.30),(-.02,.05,.20),(-.60,.05,.30)]; m.poly(P,'iron'); m.poly([(a,.066,c) for a,_,c in P],'iron'); m.tube(P+[P[0]],.012,5,'iron',False)
    m.lathe([(0,0),(.05,.0),(.055,.05),(.0,.09)],10,'iron',(.40,0,.80),R=roty(np.pi/2)); m.tube([(-.52,.09,.34),(-.46,.17,.014)],.009,5,'chrome')
    if basket:
        x0,x1,y,z0,z1=.38,.72,.20,.78,1.03
        for k in range(6): z=z0+(z1-z0)*k/5; m.tube([(x0,-y,z),(x1,-y,z),(x1,y,z),(x0,y,z),(x0,-y,z)],.007 if k<5 else .011,4,'iron',False,False)
        for k in range(9): X=x0+(x1-x0)*k/8; Y=-y+2*y*k/8; [m.box((X-.005,s*y-.005,z0),(X+.005,s*y+.005,z1),'iron') for s in(-1,1)]; [m.box((q-.005,Y-.005,z0),(q+.005,Y+.005,z1),'iron') for q in(x0,x1)]
        m.box((x0,-y,z0),(x1,y,z0+.02),'iron')
    return m
# --------------------------------------------------------------- lamp post, bollards, posts
def lamp():
    m=MB(); G='iron_green'
    m.lathe([(.17,0),(.17,.10),(.13,.14),(.13,.55),(.15,.58),(.15,.64),(.085,.72),(.07,.85),(.085,.88),(.085,.93),(.055,.98),(.045,2.5),(.065,2.53),(.065,2.58),(.042,2.62),(.036,3.45),(.07,3.50),(.03,3.56)],10,G)
    m.tube([(-.30,0,3.05),(.30,0,3.05)],.016,6,G); [m.ball((s*.31,0,3.05),.03,G,6,4) for s in(-1,1)]
    for i in range(4): q=i*np.pi/2+np.pi/4; d=np.array([np.cos(q),np.sin(q)]); m.tube([(0,0,3.48),(*(d*.10),3.54),(*(d*.165),3.63)],.010,5,G)
    lantern_head(m,(0,0,3.62),1.0); return m
def bollard():
    m=MB(); m.lathe([(.30,0),(.30,.05),(.19,.09),(.165,.15),(.16,.42),(.20,.47),(.27,.50),(.285,.56),(.26,.63),(.12,.68),(0,.69)],20,'iron'); m.lathe([(.272,.60),(.25,.665),(.13,.715),(0,.725)],20,'snowcap')
    for k in range(3): a=np.linspace(0,2*np.pi,25); m.tube(np.stack([(.185-k*.002)*np.cos(a),(.185-k*.002)*np.sin(a),.20+k*.045+.012*np.sin(a)],1),.024,6,'rope',False)
    return m
def post(h=2.6,below=2.):
    m=MB(); m.lathe([(.17,-below),(.165,h),(0,h)],10,'wood_grey'); m.lathe([(.18,h-.01),(.17,h+.07),(.09,h+.12),(0,h+.13)],10,'snowcap'); return m
def bench():
    m=MB()
    for y in(-.18,-.05,.08): m.box((-.9,y-.055,.44),(.9,y+.055,.48),'wood_timber')
    for z in(.62,.76): m.box((-.9,.17,z-.05),(.9,.20,z+.05),'wood_timber')
    for x in(-.75,.75): m.box((x-.03,-.2,0),(x+.03,-.14,.44),'iron'); m.box((x-.03,.15,0),(x+.03,.2,.86),'iron'); m.box((x-.03,-.2,.40),(x+.03,.2,.44),'iron')
    return m
def pot_tree(seed,h=1.15):
    m=MB(); r=random.Random(seed); m.lathe([(.0,.02),(.19,.0),(.27,.40),(.30,.40),(.30,.48),(.25,.48),(.24,.42),(0,.42)],14,'terracotta'); m.tube([(0,0,.4),(0,0,.4+h)],[.03,.008],6,'bark')
    n=0
    for i in range(150):
        t=(i+.5)/150; z=.52+t*(h-.10); R=.46*(1-t)**.85+.05; a=i*2.399+r.random()*.4; L=R*(.75+.4*r.random()); d=np.array([np.cos(a),np.sin(a),0]); s=np.array([-d[1],d[0],0]); b=np.array([0,0,z]); tip=b+d*L+[0,0,.05-.14*L]
        w=.065+.05*(1-t); mid=(b+tip)/2+[0,0,.03]; m.add([b,mid+s*w,tip,mid-s*w,mid+[0,0,.045]],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'leaf')
        for q in(.45,.75):
            c=b+(tip-b)*q
            for k in(-1,1): e=c+(s*k*.9+d*.7)*w*1.15+[0,0,-.02]; m.add([c-d*.02,e,c+d*.06+[0,0,.035]],[(0,1,2)],'leaf')
    return m
def pot_bush(seed):
    m=MB(); r=random.Random(seed); m.lathe([(.0,.02),(.21,0),(.29,.42),(.32,.42),(.32,.50),(.27,.50),(.26,.44),(0,.44)],14,r.choice(['terracotta','stone']))
    for i in range(170):
        u=r.random();a=r.random()*6.283; z=u; R=.40*math.sqrt(1-(z*.95)**2)*(.75+.35*r.random()); c=np.array([R*np.cos(a),R*np.sin(a),.50+z*.42]); n=nrm([np.cos(a),np.sin(a),.3+z]); t=nrm(np.cross(n,[0,0,1.])+np.array([r.random()-.5 for _ in range(3)])*.6); b=np.cross(n,t); w=.05+.04*r.random(); m.quad(c-t*w,c-b*w*.6,c+t*w,c+b*w*.6+[0,0,.03],'leaf')
    m.lathe([(.30,.46),(.26,.72),(.12,.86),(0,.88)],8,'leaf'); return m
# --------------------------------------------------------------- bare winter tree
def tree(seed,H=11.):
    r=np.random.default_rng(seed); m=MB()
    def grow(p,d,L,R,lev):
        n=[8,6,4,3,3][lev]; k=[7,6,5,4,3][lev]; P=[p];q=p.copy();e=d.copy()
        for i in range(k-1): e=nrm(e+r.normal(size=3)*[.045,.13,.17,.2,.22][lev]+np.array([0,0,[.0,.055,.05,.03,.0][lev]])); q=q+e*L/(k-1); P.append(q.copy())
        P=np.array(P); rad=np.linspace(R,R*(.62 if lev==0 else .35),k); m.tube(P,rad,n,'bark',lev<2)
        if lev==4: return
        nc=[9,7,6,5][lev]
        for i in range(nc):
            t=(.50+.5*(i+.5)/nc) if lev==0 else (.25+.75*(i+r.random()*.8)/nc); f=t*(k-1); j=min(int(f),k-2); b=P[j]+(P[j+1]-P[j])*(f-j); T=nrm(P[j+1]-P[j]); a=i*2.4+r.random()*1.; x=nrm(np.cross(T,[.31,.17,.93] if abs(T[2])<.9 else [1,0,0])); y=np.cross(T,x); sp=[.80,.72,.75,.8][lev]*(1-.25*t)+.1*r.normal()
            dd=nrm(T*np.cos(sp)+(x*np.cos(a)+y*np.sin(a))*np.sin(sp)); 
            if lev>0 and dd[2]<-.15: dd[2]*=-.4; dd=nrm(dd)
            grow(b,dd,L*[.86,.56,.54,.52][lev]*(1.1-.45*t)*(.85+.3*r.random()),np.interp(t,np.linspace(0,1,k),rad)*[.52,.55,.55,.6][lev],lev+1)
        grow(P[-1],e,L*[.62,.5,.5,.5][lev],rad[-1]*.95,lev+1)
    grow(np.array([0,0,-.1]),np.array([0,0,1.]),H*.47,H*.0215,0); m.lathe([(H*.034,-.1),(H*.026,.15),(H*.0215,.5)],8,'bark'); return m
# --------------------------------------------------------------- boats: bow +y, waterline z=0
def hull(m,L,B,sheer,cols,full=3.,stern=.62,bowup=.62):
    ns=33; T=np.sin(np.linspace(-1,1,ns)*np.pi/2); st=[]
    hb=lambda t: B/2*((1-abs(t)**full)**.62 if t>0 else (1-(1-stern*.55)*abs(t)**(full*1.1)))
    zs=lambda t: sheer+(bowup if t>0 else bowup*.62)*abs(t)**2.4
    us=np.array([0,.12,.28,.45,.6,.62,.8,.97,1.0])
    for t in T:
        b=max(hb(t),.03); z0=-.55+.50*abs(t)**5; z1=zs(t); sec=[]
        for u in us: sec.append((b*(u**.36 if u else 0)*(1+.02*np.sin(u*3)),t*L/2+(.18*(u-.6) if t>.9 else 0)*(1 if t>0 else 0),z0+(z1-z0)*u))
        st.append(sec)
    S=np.array(st)
    for sg in(1,-1):
        G=S*[sg,1,1]; m.grid(G[:,:5],cols[0]); m.grid(G[:,5:],cols[1]); m.tube(G[:,4]+[sg*.02,0,0],.045,6,cols[2]); m.tube(G[:,8]+[0,0,.02],.05,6,cols[3],True)
        inn=G[:,8]*[.965,.985,1]; dk=inn-[0,0,.16]; m.grid(np.stack([G[:,8],inn],1),cols[3]); m.grid(np.stack([inn,dk],1),cols[1])
    c=S[:,8]*[.965,.985,1]-[0,0,.15]; m.grid(np.stack([c*[-1,1,1],c*[0,1,1]+[0,0,.05],c],1),'wood_grey')
    tr=S[0]; m.add(np.concatenate([tr*[-1,1,1],tr[::-1]]),[tuple(range(2*len(us)))],cols[1]) # transom
    return hb,zs
def catenary(a,b,sag,n=9): a=np.array(a,float);b=np.array(b,float); t=np.linspace(0,1,n)[:,None]; return a+(b-a)*t-np.array([0,0,1])*sag*4*t*(1-t)
def sailcloth(m,a,b,r,mt,seed,n=26):
    """furled canvas bundle with irregular folds and lashings"""
    q=np.random.default_rng(seed); t=np.linspace(0,1,n); P=np.array(a)+(np.array(b)-np.array(a))*t[:,None]; T=nrm(np.array(b)-np.array(a)); up=np.array([0,0,1.]) if abs(T[2])<.8 else np.array([0,1.,0]); x=nrm(np.cross(T,up)); y=np.cross(x,T); k=14; V=[]
    ph=q.random(4)*6; 
    for i in range(n):
        e=np.sin(np.pi*min(max(t[i]*.94+.03,0),1))**.35; la=.88+.12*abs(np.sin(t[i]*np.pi*6)); R=r*e*la*(1.+.045*q.normal())
        for j in range(k): an=j*2*np.pi/k; rr=R*(1+.13*np.sin(3*an+ph[0]+t[i]*9)+.10*np.sin(5*an+ph[1]-t[i]*14)); V.append(P[i]+x*np.cos(an)*rr*.85+y*(np.sin(an)*rr*1.15+r*.45))
    m.add(V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k)),tuple(range((n-1)*k,n*k))],mt,True)
    for i in range(1,6): c=P[int(i/6*(n-1))]+y*r*.45; a_=np.linspace(0,2*np.pi,11); m.tube(c+np.outer(np.cos(a_)*r*.86,x)+np.outer(np.sin(a_)*r*1.12,y),.012,4,'rope',False)
def sailboat(seed,L=9.6,B=3.3,mast=12.5,top='wood_varnish',low='hull_black',cloth='canvas',cabin='wood_varnish',lit=False,long=False):
    m=MB(); hb,zs=hull(m,L,B,.82,(low,top,'white' if top!='wood_varnish' else 'wood_varnish','wood_varnish')); h=L/2; dz=lambda y: zs(y/h)-.12
    # cabin
    y0,y1=-L*.20,L*.13; w=B*.31; zb=.72; zt=zb+.72
    for (a,b,ww,tt) in ([(y0,y1,w,zt)] if not long else [(-h*.72,-h*.36,w*1.0,zb+1.35),(-h*.30,h*.22,w*1.15,zb+.62)]):
        m.box((-ww,a,zb-.2),(ww,b,tt),cabin,skip='zZ'); x=np.linspace(-1,1,9); R=np.stack([np.stack([x*(ww+.09),np.full(9,y),tt+.13*(1-x**2)],1) for y in np.linspace(a-.10,b+.10,5)]); m.grid(R,'wood_grey' if cabin=='wood_varnish' else 'white'); 
        m.box((-ww-.09,a-.10,tt-.05),(ww+.09,b+.10,tt+.005),'wood_varnish')
        for s in(-1,1):
            n=4
            for i in range(n):
                y=a+(b-a)*(i+.5)/n; X=s*(ww+.004)
                if tt-zb>1.: m.box((min(X,X+s*.02),y-.22,tt-.62),(max(X,X+s*.02),y+.22,tt-.18),'white'); m.box((min(X,X+s*.03),y-.17,tt-.57),(max(X,X+s*.03),y+.17,tt-.23),'glass_dim' if lit else 'glass_dark')
                else: m.lathe([(.10,0),(.10,.025),(.075,.03)],14,'chrome',(X,y,zb+.36),False,R=roty(s*np.pi/2)); m.lathe([(.078,.012),(0,.012)],14,'glass_lit' if lit else 'glass_dark',(X,y,zb+.36),False,R=roty(s*np.pi/2))
        m.box((-.30,a-.02,zb-.1),(.30,a,tt-.08),'glass_lit' if lit else 'wood_dark'); frame(m,-.35,.35,zb-.1,tt-.03,a-.05,.05,.05,'wood_varnish'); m.box((-.33,a-.03,tt+.10),(.33,a+.9,tt+.19),'wood_varnish')
    # cockpit coaming, hatch, bitts
    for s in(-1,1): m.box((s*w*1.12-.03,-h*.66,.70),(s*w*1.12+.03,y0-.12,1.08),'wood_varnish') if not long else None
    m.box((-.42,h*.52,dz(h*.52)-.05),(.42,h*.68,dz(h*.52)+.20),'wood_varnish'); m.box((-.05,h*.80,.9),(.05,h*.82,zs(.8)+.22),'wood_varnish'); m.box((-.18,h*.80,zs(.8)+.10),(.18,h*.825,zs(.8)+.16),'wood_varnish')
    # rudder and tiller
    zz=zs(-1)+.42; Y=-h; P=[(0,Y+.02,-.6),(0,Y-.72,-.6),(0,Y-.78,.15),(0,Y-.45,.55),(0,Y-.34,zz),(0,Y+.02,zz)]
    for x in(-.05,.05): m.poly([(x,b,c) for _,b,c in P],'wood_varnish',[(c,b) for _,b,c in P])
    n=len(P); m.add([(x,b,c) for x in(-.05,.05) for _,b,c in P],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'wood_varnish'); m.beam((0,Y-.38,zz-.05),(0,Y+1.7,zz+.10),.07,.08,'wood_varnish'); [m.box((-.065,Y-.40,z),(.065,Y+.05,z+.06),'iron') for z in(.25,.95)]
    # leeboards
    for s in(-1,1):
        yb=h*.12; X=s*(hb(.1)*1.02+.10); a=np.linspace(0,2*np.pi,18,endpoint=False); q=[]
        for t in a: rr=.60+.34*max(np.cos(t+2.55),0)**1.2; q.append((yb-.55+1.55*rr*np.cos(t)*.95,.40+.62*rr*np.sin(t)*1.25))
        A=[(X-s*.035,y,z) for y,z in q];C=[(X+s*.035,y,z) for y,z in q]; m.poly(A,'wood_varnish'); m.poly(C,'wood_varnish'); m.add(A+C,[(i,(i+1)%18,(i+1)%18+18,i+18) for i in range(18)],'iron'); m.tube([(X,yb+.45,.62),(s*hb(.1)*.96,yb+.5,1.0)],.03,6,'iron')
    # mast, pennant, boom, gaff, sail
    my=h*.36 if not long else h*.34; mz=dz(my)-.1; m.tube([(0,my,mz),(0,my,mz+mast*.55),(0,my,mz+mast*.80)],[.125,.115,.095],10,'wood_mast'); m.tube([(0,my,mz+mast*.80),(0,my,mz+mast)],[.095,.045],8,'hull_black'); m.lathe([(.17,0),(.17,.5),(.14,.52)],10,'iron',(0,my,mz)); m.lathe([(.12,0),(.12,.12)],8,'iron',(0,my,mz+mast*.72))
    zt=mz+mast; m.tube([(0,my,zt),(0,my,zt+.45)],.012,5,'iron'); fx=np.linspace(0,1,8); F=np.stack([np.stack([fx*.10+np.sin(fx*5)*.05,my-fx*.85,zt+.42-fx*.10-.16*fx**2],1),np.stack([fx*.10+np.sin(fx*5)*.05,my-fx*.85,zt+.20+fx*.04-.20*fx**2],1)]); m.grid(F,'flag')
    bl=L*.52 if not long else L*.46; bz=zb+1.55 if not long else zb+1.75; e=np.array([0,my-bl,bz+.22]); s0=np.array([0,my-.16,bz]); m.tube([s0,e,e+(e-s0)*.05],[.06,.06,.05],8,'wood_mast'); sailcloth(m,s0+[0,-.15,.02],e+[0,.35,.0],.235,cloth,seed); m.tube([s0+[0,-.1,.50],s0+(e-s0)*.62+[0,0,.52]],[.05,.035],8,'wood_mast')
    m.tube([e,(0,my-.06,mz+mast*.76)],.009,4,'rig'); m.tube([s0+(e-s0)*.6+[0,0,.52],(0,my-.06,mz+mast*.70)],.009,4,'rig')
    ys=e[1]; [m.tube([e+[0,.1,-.05],(s*.5,ys+.35 if ys+.35>-h*.9 else -h*.88,1.02)],.014,5,'rope') for s in(-1,1)]
    bow=np.array([0,h*.97,zs(.97)+.05]); m.tube([bow,(0,my,mz+mast*.78)],.011,4,'rig'); sailcloth(m,bow+[0,-.25,.10],bow+(np.array([0,my,mz+mast*.78])-bow)*.17,.17,cloth,seed+3,12)
    for s in(-1,1):
        for k,(dy,tz) in enumerate(((-.75,.78),(-.35,.76),(.12,.78))): yy=my+dy; m.tube([(s*hb(yy/h)*.97,yy,zs(yy/h)+.03),(s*.05,my,mz+mast*tz)],.010,4,'rig'); m.tube([(s*hb(yy/h)*.97,yy,zs(yy/h)+.03),(s*(hb(yy/h)*.97*.93+.004),yy-dy*.07,zs(yy/h)+.03+(mast*tz)*.07)],.025,5,'wood_dark')
    m.tube([(0,-h*.93,zs(-1)),(0,my,mz+mast*.79)],.009,4,'rig') if not long else None
    for s in(-1,1): [m.lathe([(.0,-.30),(.09,-.26),(.11,0),(.09,.26),(0,.30)],8,'canvas_dark' if long else 'canvas',(s*(hb(y/h)+.13),y,.62)) for y in(-h*.45,h*.30)]
    return m
def motorboat(seed,L=7.5,B=2.6,low='hull_black',top='hull_white'):
    m=MB(); hb,zs=hull(m,L,B,.80,(low,top,'white','wood_varnish'),2.4); h=L/2
    a,b,w,z0,z1=-L*.26,L*.10,B*.34,.7,1.75; V=[(-w,a,z0),(w,a,z0),(w,b+.35,z0),(-w,b+.35,z0),(-w*.92,a+.05,z1),(w*.92,a+.05,z1),(w*.92,b,z1),(-w*.92,b,z1)]; m.add(V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'hull_white'); m.box((-w*1.05,a-.15,z1),(w*1.05,b+.2,z1+.09),'white'); m.snowpad(-w*1.04,w*1.04,a-.14,b+.19,z1+.088,.075)
    for s in(-1,1):
        for i in range(3): y=a+.35+(b-a-.5)*i/2; X=s*w*.985; m.box((min(X,X+s*.02),y-.24,1.22),(max(X,X+s*.02),y+.24,1.60),'glass_dark')
    m.box((-w*.7,b+.13,1.22),(w*.7,b+.19,1.60),'glass_dark'); m.box((-w*.8,b+.4,.75),(w*.8,b+1.3,1.12),'hull_white')
    for i in range(9):
        t=.30+.66*i/8; [m.tube([(s*hb(t)*.95,t*h,zs(t)),(s*hb(t)*.95,t*h,zs(t)+.45)],.011,5,'chrome') for s in(-1,1)]
    for s in(-1,1): T=np.linspace(.30,.985,10); m.tube([(s*hb(t)*.95,t*h,zs(t)+.45) for t in T],.013,5,'chrome')
    for s in(-1,1): [m.lathe([(.0,-.26),(.08,-.22),(.09,0),(.08,.22),(0,.26)],8,'canvas',(s*(hb(y/h)+.11),y,.55)) for y in(-h*.4,h*.25)]
    return m
# --------------------------------------------------------------- arched bridge: spans x, road along x, width in y
def bridge(half=8.,ramp=14.,W=7.2,hump=1.5,wz=-1.6,balls=False,span=4.9,lod=0):
    """returns brick/iron mesh plus deck mesh (snow attribute)"""
    m=MB(); dz=lambda x: hump*np.cos(np.clip(np.pi*x/(2*ramp),-np.pi/2,np.pi/2))**2; hw=W/2
    crown=dz(0)-.62; spring=wz-.35; rise=crown-spring; arch=lambda x: spring+rise*np.sqrt(max(1-(x/span)**2,0)); xa=span*np.sin(np.linspace(-1,1,33)*np.pi/2)
    for s in(-1,1):
        y=s*hw; top=lambda x: dz(x)-.10
        for a,b in zip(xa[:-1],xa[1:]): m.quad((a,y,arch(a)),(b,y,arch(b)),(b,y,top(b)),(a,y,top(a)),'brick_bridge')
        for sd in(-1,1):
            xs=np.linspace(span,ramp,14)*sd
            for a,b in zip(xs[:-1],xs[1:]): lo=wz-1.2 if abs(a)<half+.01 else -.3; m.quad((a,y,lo),(b,y,lo),(b,y,top(b)),(a,y,top(a)),'brick_bridge')
            m.box((sd*(span+.02) if sd>0 else -span-.62,y-.12 if s<0 else y-.02,wz-1.2),(span+.62 if sd>0 else sd*(span+.02),y+.02 if s<0 else y+.12,spring+.75),'stone')
        n=23; an=np.linspace(np.pi,0,n+1)     # voussoirs
        for i in range(n):
            q=[]
            for t,k in((an[i],0),(an[i+1],0),(an[i+1],.42),(an[i],.42)): q.append((np.cos(t)*(span+k),y+s*.045,spring+np.sin(t)*(rise+k)))
            m.poly(q,'brick_arch',[(0,.21*i),(0,.21*i+.2),(.42,.21*i+.2),(.42,.21*i)]) if i!=n//2 else m.add([(a,b,c) for b in(y+s*.12,y) for a,_,c in q],[(0,1,2,3),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'stone')
        for i in range(n):
            t0,t1=an[i],an[i+1]; f=lambda t:(np.cos(t)*(span+.42),spring+np.sin(t)*(rise+.42)); a,b=f(t0),f(t1); m.quad((a[0],y,a[1]),(b[0],y,b[1]),(b[0],y+s*.045,b[1]),(a[0],y+s*.045,a[1]),'brick_arch')
        X=np.linspace(-ramp,ramp,41)
        for a,b in zip(X[:-1],X[1:]): # stone string course / kerb
            y0,y1=sorted((y+s*.10,y-s*.34)); V=[(a,y0,dz(a)-.22),(a,y1,dz(a)-.22),(a,y1,dz(a)+.04),(a,y0,dz(a)+.04),(b,y0,dz(b)-.22),(b,y1,dz(b)-.22),(b,y1,dz(b)+.04),(b,y0,dz(b)+.04)]; m.add(V,[(3,2,6,7),(0,4,5,1),(0,3,7,4),(1,5,6,2)]+([(0,1,2,3)] if a==X[0] else [])+([(4,7,6,5)] if b==X[-1] else []),'stone')
        # wrought iron railing
        yr=y-s*.10; np_=int(round(2*(ramp-1.2)/2.2)); xp=np.linspace(-(ramp-1.2),ramp-1.2,np_+1); Hh=1.08; rail=lambda x: dz(x)
        for x in xp:
            z=rail(x)
            if balls: m.lathe([(.10,0),(.10,.10),(.075,.14),(.062,.34),(.075,.36),(.062,.40),(.055,.78),(.075,.80),(.075,.84),(.05,.90),(.055,Hh),(.075,Hh+.02),(.05,Hh+.06)],8,'iron_green',(x,yr,z)); m.ball((x,yr,z+Hh+.13),.085,'iron_green',12,8)
            else: m.lathe([(.075,0),(.075,.12),(.042,.18),(.036,Hh-.05),(.055,Hh-.02),(.055,Hh+.03),(.03,Hh+.06)],8,'iron',(x,yr,z)); m.ball((x,yr,z+Hh+.10),.05,'iron',8,6)
        D=np.linspace(xp[0],xp[-1],np_*4+1)
        for zz,rr in ((Hh-.06,.034),(.50,.024)) if balls else ((Hh-.02,.024),(Hh-.22,.013),(.14,.016)): m.tube([(x,yr,rail(x)+zz) for x in D],rr,8 if lod==0 else 4,'iron_green' if balls else 'iron')
        if not balls and lod==0:
            for x in np.arange(xp[0]+.14,xp[-1],.147): m.box((x-.007,yr-.007,rail(x)+.14),(x+.007,yr+.007,rail(x)+Hh-.04),'iron',skip='zZ')
            for i in range(np_):  # scroll rings between top rails
                for k in range(4): x=xp[i]+(xp[i+1]-xp[i])*(k+.5)/4; a=np.linspace(0,2*np.pi,11); m.tube(np.stack([x+.075*np.cos(a),np.full(11,yr),rail(x)+Hh-.12+.075*np.sin(a)],1),.008,4,'iron',False)
    for a,b in zip(xa[:-1],xa[1:]): m.quad((a,-hw,arch(a)),(b,-hw,arch(b)),(b,hw,arch(b)),(a,hw,arch(a)),'brick_bridge',[(-hw,a),(-hw,b),(hw,b),(hw,a)])
    for sd in(-1,1): m.quad((sd*span,-hw,wz-1.2),(sd*span,hw,wz-1.2),(sd*span,hw,spring),(sd*span,-hw,spring),'brick_bridge')
    # deck
    d=MB(); att=[]; X=np.linspace(-ramp,ramp,71); fw=1.5; ys=np.linspace(-hw+.34,hw-.34,33); P=np.array([[ (x,y,dz(x)+.012+(.07 if abs(y)>hw-fw else 0)) for y in ys] for x in X])
    for j in range(len(ys)-1):
        c=abs((ys[j]+ys[j+1])/2); mt='cobble' if c>hw-fw else 'paver'; d.grid(P[:,j:j+2],mt,True,P[:,j:j+2][...,[1,0]])
        for x in X:
            for y in ys[j:j+2]: ay=abs(y); att.append(.88 if ay>hw-fw+.05 else (.80 if ay>hw-fw-.35 else .22+.38*abs(math.cos(math.pi*y/1.5))**2))
    return m,(d,att),dz
# --------------------------------------------------------------- tower mill (stellingmolen). sails face +Y
def windmill():
    m=MB(); K='brick_mill'; rb,rt=6.3,3.55; Hg,Ht=11.2,24.; rad=lambda z: rb+(rt-rb)*(z/Ht)**.86+0
    z=np.linspace(0,Ht,26); m.lathe(np.stack([[rad(q) for q in z],z],1),56,K,uvr=5.); m.lathe([(rt+.02,Ht-.7),(rt+.20,Ht-.62),(rt+.20,Ht-.2),(rt+.34,Ht-.12),(rt+.34,Ht+.02),(rt-.4,Ht+.02)],56,'cream')
    def on(a,z,d=0.): r=rad(z)+d; return np.array([r*np.cos(a),r*np.sin(a),z])
    def arched(a,z0,w,h,gl,cell,dr=False):
        n=7; o=on(a,z0); T=np.array([-np.sin(a),np.cos(a),0]); sl=(rad(z0+h)-rad(z0))/h; U=np.array([np.cos(a)*sl,np.sin(a)*sl,1.]); N=np.array([np.cos(a),np.sin(a),0]); q=np.linspace(0,np.pi,n+1); up=0 if dr else 1
        def ring(k): R=w/2+k; return [(-R,-k*up),(R,-k*up)]+[(R*np.cos(t),h-w/2+R*np.sin(t)) for t in q]
        pt=lambda p,d: o+T*p[0]+U*p[1]+N*d; I=ring(0);O=ring(.10 if not dr else .16);A=ring(.30)
        c=len(I); m.add([pt(p,.0) for p in O]+[pt(p,.10) for p in O]+[pt(p,.10) for p in I]+[pt(p,.03) for p in I],[(i,(i+1)%c,(i+1)%c+c,i+c) for i in range(c)]+[(i+c,(i+1)%c+c,(i+1)%c+2*c,i+2*c) for i in range(c)]+[(i+2*c,(i+1)%c+2*c,(i+1)%c+3*c,i+3*c) for i in range(c)],'white' if not dr else 'stone')
        u0,v0,u1,v1=cell_uv(cell); m.poly([pt(p,.04) for p in I],gl,[(u0+(p[0]/w+.5)*(u1-u0),v0+p[1]/h*(v1-v0)) for p in I])
        if not dr:
            for i in(1,2): x=-w/2+w*i/3; m.beam(pt((x,0),.055),pt((x,h-w*.12),.055),.03,.03,'white')
            for i in(1,2,3): zz=(h-w*.3)*i/3; m.beam(pt((-w/2,zz),.055),pt((w/2,zz),.055),.03,.03,'white')
        for i in range(2,c-1): m.poly([pt(O[i],.02),pt(O[i+1],.02),pt(A[i+1],.02),pt(A[i],.02)],'brick_arch')
        m.beam(pt((0,-.10),.02)-T*(w/2+.15),pt((0,-.10),.02)+T*(w/2+.15),.24,.1,'stone') if not dr else None
    S=-np.pi/2
    arched(S-.06,.12,1.7,3.6,'door',0,True); arched(S-.55,2.2,.85,1.6,'glass_dim',1); arched(S+.02,7.2,.8,1.4,'glass_dark',2); arched(S+.78,7.4,.8,1.4,'glass_dark',3); arched(S-.72,7.4,.8,1.4,'glass_dim',4); arched(S-1.6,2.2,.85,1.6,'glass_lit',5)
    arched(S-.12,Hg+4.6,.85,1.5,'glass_lit',1); arched(S+.42,Hg+.35,1.05,2.2,'glass_dim',2); arched(S-.50,Hg+.9,.8,1.4,'glass_lit',5); arched(S-1.5,Hg+1.2,.8,1.4,'glass_dark',2); arched(S+1.2,Hg+4.6,.85,1.5,'glass_dark',3)
    # gallery (stelling)
    ri=rad(Hg)-.05; ro=ri+3.5; m.lathe([(ri,Hg-.16),(ro,Hg-.16),(ro,Hg),(ri,Hg)],56,'wood_grey',smooth=False); n=28
    for i in range(n*2): a=(i+.5)*np.pi/n; d=np.array([np.cos(a),np.sin(a),0]); m.beam(d*ri+[0,0,Hg-.26],d*(ro+.22)+[0,0,Hg-.26],.12,.18,'wood_dark')
    for i in range(n):
        a=i*2*np.pi/n; d=np.array([np.cos(a),np.sin(a),0]); m.beam(d*(rad(Hg-4.)-.05)+[0,0,Hg-4.],d*(ro-.35)+[0,0,Hg-.35],.17,.17,'wood_dark'); m.beam(d*(rad(Hg-2.6)-.05)+[0,0,Hg-2.6],d*(ri+1.5)+[0,0,Hg-.35],.13,.13,'wood_dark'); m.beam(d*(ro-.10)+[0,0,Hg-.1],d*(ro+.10)+[0,0,Hg+1.15],.09,.09,'white')
    a=np.linspace(0,2*np.pi,57)
    for zz,dr,w in((1.15,.10,.10),(.78,.04,.05),(.42,-.03,.05)):
        for i in range(56): p=[np.array([(ro+dr)*np.cos(t),(ro+dr)*np.sin(t),Hg+zz]) for t in(a[i],a[i+1])]; m.beam(p[0],p[1],w,w,'white')
    for rr in(ro-1.2,ri+1.1): m.tube(np.stack([rr*np.cos(a),rr*np.sin(a),0*a+Hg-.30],1),.09,5,'wood_dark',False)
    # cap: boat shaped, snow covered
    def capr(t): return np.sqrt(max(1-t**2.3,0))
    ts=np.linspace(0,1,10); m.lathe([( (rt+.42)*capr(t),Ht+.05+3.5*t) for t in ts],28,'lead',(0,0,0),sx=.93,sy=1.12); m.lathe([((rt+.50)*capr(t),Ht+.35+3.35*t) for t in ts[1:]],28,'snowcap',(0,0,0),sx=.93,sy=1.10)
    m.lathe([(rt+.42,Ht+.05),(rt+.55,Ht+.0),(rt+.55,Ht-.12),(rt+.3,Ht-.12)],28,'white',sx=.93,sy=1.12)
    m.box((-1.3,-rt-1.15,Ht+.15),(1.3,-rt+.6,Ht+2.1),'sash'); m.box((-1.42,-rt-1.22,Ht+.05),(1.42,-rt-1.05,Ht+.25),'white'); [m.box((x-.05,-rt-1.2,Ht+.2),(x+.05,-rt-1.1,Ht+2.1),'white') for x in(-1.3,-.45,.45,1.3)]; m.box((-1.5,-rt-1.3,Ht+2.1),(1.5,-rt+1.0,Ht+2.24),'white')
    # tail (staart) with braces, winding wheel
    zb=Ht+.35; tail=np.array([0,-ro+.35,Hg+.55]); m.beam((0,-rt+.2,Ht+1.6),tail,.34,.38,'white')
    for s in(-1,1):
        m.beam((s*(rt+1.25),-.6,zb),tail+[s*.18,.2,.35],.26,.28,'white'); m.beam((s*(rt+.7),-rt+.7,zb),tail+[s*.14,.5,1.4],.20,.22,'white')
    m.beam((-rt-1.45,-.6,zb),(rt+1.45,-.6,zb),.34,.36,'white'); m.beam((-rt-.95,-rt+.7,zb),(rt+.95,-rt+.7,zb),.28,.30,'white')
    c=tail+[.0,-.25,.55]; q=np.linspace(0,2*np.pi,21); m.tube(np.stack([0*q+c[0],c[1]+.80*np.cos(q),c[2]+.80*np.sin(q)],1),.035,6,'iron',False); [m.tube([c,c+[0,.98*np.cos(t),.98*np.sin(t)]],.022,5,'iron') for t in np.arange(8)*np.pi/4]; m.tube([c+[-.4,0,0],c+[.4,0,0]],.06,8,'iron')
    # sails: 4 lattice blades
    hub=np.array([0,rt+1.35,Ht+1.35]); m.beam((0,0,Ht+1.15),hub+[0,.35,.03],.6,.6,'wood_dark'); m.box((-.48,-.35,-.48),(.48,.55,.48),'iron',c=hub)
    for i in range(4):
        R=roty(i*np.pi/2+.10); b=MB(); Ls=12.6; b.beam((0,.12 if i%2 else -.12,-.2),(0,.12 if i%2 else -.12,Ls),.30,.26,'wood_dark',up=(0,1,0)); y=.12 if i%2 else -.12; x0,x1=.20,2.15
        for z in np.arange(2.5,Ls-.05,.36): b.box((-.42,y-.03,z-.022),(x1,y+.03,z+.022),'wood_dark')
        for x in(.72,1.24,1.76,2.15): b.box((x-.022,y-.05,2.5),(x+.022,y-.01,Ls-.1),'wood_dark')
        b.box((-.46,y-.05,2.5),(-.14,y-.015,Ls-.1),'wood_dark'); b.box((x1-.03,y-.06,2.4),(x1+.05,y+.04,Ls),'white') if False else None; b.beam((-.44,y,2.5),(-.44,y,Ls-.1),.05,.07,'white',up=(0,1,0))
        m.merge(b,R,hub+[0,.12,0])
    return m,dict(hub=hub,ro=ro,Hg=Hg)
# --------------------------------------------------------------- cafe pergola + furniture
def chair():
    m=MB(); W='wood_grey'
    for s in(-1,1): m.beam((s*.20,-.20,0),(s*.20,.17,.46),.03,.04,W); m.beam((s*.18,.26,0),(s*.18,-.16,.45),.03,.04,W); m.beam((s*.20,.14,.42),(s*.20,.26,.88),.03,.04,W)
    for i in range(5): y=-.19+i*.085; m.box((-.21,y-.034,.45),(.21,y+.034,.468),W)
    for z in(.60,.71,.82): y=.14+(z-.42)*.26; m.box((-.20,y-.012,z-.035),(.20,y+.012,z+.035),W)
    m.snowpad(-.205,.205,-.205,.17,.466,.022); return m
def table(w=1.5,d=.8,snow=False):
    m=MB(); n=5
    for i in range(n): y=-d/2+d*(i+.5)/n; m.box((-w/2,y-d/n/2+.006,.72),(w/2,y+d/n/2-.006,.755),'wood_timber')
    for s in(-1,1): x=s*(w/2-.22); m.beam((x,-d/2+.05,0),(x,d/2-.08,.72),.05,.05,'wood_timber'); m.beam((x+.052,d/2-.05,0),(x+.052,-d/2+.08,.72),.05,.05,'wood_timber')
    m.beam((-w/2+.22,0,.36),(w/2-.22,0,.36),.05,.05,'wood_timber')
    if snow: m.snowpad(-w/2+.01,w/2-.01,-d/2+.01,d/2-.01,.753,.032)
    else:
        m.lathe([(.045,.756),(.05,.85),(.04,.86)],8,'glass_dark',(0,0,0)); m.lathe([(.0,.77),(.022,.78),(.012,.82),(0,.84)],6,'bulb',(0,0,0)); [m.lathe([(.035,.756),(.04,.84),(.03,.84),(.03,.77)],8,'white',(x,y,0)) for x,y in((.35,.18),(-.38,-.17),(.42,-.2))]
    return m
def aframe():
    m=MB(); 
    for s in(-1,1):
        b=MB(); b.box((-.40,-.02,0),(-.33,.02,1.35),'wood_timber'); b.box((.33,-.02,0),(.40,.02,1.35),'wood_timber'); b.box((-.33,-.02,1.28),(.33,.02,1.35),'wood_timber'); b.box((-.33,-.02,.20),(.33,.02,.27),'wood_timber'); b.box((-.33,-.004,.27),(.33,.012,1.28),'iron'); b.quad((-.33,-.006,.27),(.33,-.006,.27),(.33,-.006,1.28),(-.33,-.006,1.28),'chalk',[(.02,0),(.48,0),(.48,1),(.02,1)])
        m.merge(b,(rotz(0) if s<0 else rotz(np.pi))@rotx(-.20),(0,s*.285,0))
    m.box((-.40,-.05,1.315),(.40,.05,1.335),'wood_timber'); m.snowpad(-.41,.41,-.055,.055,1.333,.030); return m
def pergola(W=5.0,L=7.2,He=2.65,Hr=3.95):
    """gabled timber frame, ridge along y, cream canvas roof with snow, festoon lights. origin = centre at ground"""
    m=MB(); T='wood_timber'; h=W/2; q=L/2; ys=np.linspace(-q,q,4); B=[]
    for y in ys:
        for s in(-1,1):
            m.box((s*h-.07,y-.07,0),(s*h+.07,y+.07,He),T); m.box((s*h-.11,y-.11,0),(s*h+.11,y+.11,.12),'iron')
            m.beam((s*h,y,He-.85),(s*(h-.85),y,He-.02),.09,.10,T); m.beam((s*(h+.35),y,He-.13+.02),(0,y,Hr),.09,.14,T)
        m.beam((-h,y,He),(h,y,He),.10,.16,T); m.box((-.06,y-.06,He),(.06,y+.06,Hr-.05),T); [m.beam((0,y,He+.30),(s*.95,y,He+.78),.07,.08,T) for s in(-1,1)]
    for x,z in((-h,He+.10),(h,He+.10),(0,Hr)): m.beam((x,-q-.45,z),(x,q+.45,z),.11,.15,T)
    for a,b in zip(ys[:-1],ys[1:]):
        for s in(-1,1): m.beam((s*h,a,He-.7),(s*h,a+.7,He),.08,.08,T); m.beam((s*h,b,He-.7),(s*h,b-.7,He),.08,.08,T)
    nx,ny=9,15; sl=(Hr-He)/h
    for s in(-1,1):
        P=np.array([[ (s*(h+.42)*i/(nx-1),y,Hr+.22-sl*(h+.42)*i/(nx-1)-.05*np.sin(np.pi*((y+q)/L*3%1))*np.sin(np.pi*i/(nx-1))) for i in range(nx)] for y in np.linspace(-q-.5,q+.5,ny*2)]); m.grid(P,'canvas'); e=P[:,-1]; m.grid(np.stack([e,e+[s*.01,0,-.18]],1),'canvas')
        m.grid(P[1:-1,:-1]+[0,0,.035],'snowcap')
    def string(a,b,sag,n):
        C=catenary(a,b,sag,n*2+1); m.tube(C,.006,4,'rig',False)
        for c in C[1::2]: m.lathe([(.012,0),(.014,-.05)],5,'iron',c,False); m.ball(c-[0,0,.085],.036,'bulb',7,5,1.2); B.append(c-[0,0,.085])
    for a,b in zip(ys[:-1],ys[1:]):
        for s in(-1,1): string((s*(h+.36),a,He+.02),(s*(h+.36),b,He+.02),.16,5)
        string((0,a,He-.10),(0,b,He-.10),.18,4); string((-h+.1,a,He-.10),(0,b,He-.10),.2,4); string((h-.1,a,He-.10),(0,b,He-.10),.2,4)
    for y in(-q-.44,q+.44):
        for s in(-1,1): string((s*(h+.36),y,He+.0),(0,y,Hr-.10),.10,6)
    return m
