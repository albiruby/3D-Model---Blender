"""Generates every tileable PBR texture used by the Delfshaven scene (numpy + Pillow)."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)
def spec(n,beta,lo=1,hi=None,seed=0,aniso=(1,1)):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.standard_normal((n,n)))
    k=np.fft.fftfreq(n)*n; ky,kx=np.meshgrid(k,k,indexing='ij'); q=np.sqrt((kx*aniso[0])**2+(ky*aniso[1])**2); q[0,0]=1
    a=q**(-beta/2.); a[q<lo]=0
    if hi: a*=np.exp(-(q/hi)**2)
    a[0,0]=0; h=np.real(np.fft.ifft2(f*a)); return (h-h.mean())/h.std()
def u01(h,s=2.2): return np.clip(h/(2*s)+.5,0,1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def save(name,a):
    a=np.clip(a,0,1); Image.fromarray((a*255+.5).astype(np.uint8)).save(f'{OUT}/{name}.png'); print(name)
def normal(h,wx,wy,strength=1.):
    """h in metres, wx/wy metres per tile; image row 0 is the top (v=1)."""
    n=h.shape[0]; dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*wx/h.shape[1])*strength
    dy=-(np.roll(h,-1,0)-np.roll(h,1,0))/(2*wy/n)*strength
    v=np.stack([-dx,-dy,np.ones_like(h)],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True); return v*.5+.5
def lin(c): return np.array(c)/255.
def courses(N,W,H,ch,lens,gap,jit,rnd,seed):
    """row-laid units. returns id map, height 0..1, per unit random, edge distance (m)"""
    r=np.random.default_rng(seed); rows=int(round(H/ch)); y=(np.arange(N)+.5)/N*H; x=(np.arange(N)+.5)/N*W
    nx=spec(N,2.5,4,200,seed+5)*jit; ny=spec(N,2.5,4,200,seed+6)*jit
    X=(x[None,:]+nx)%W; Y=(y[:,None]+ny)%H
    row=np.minimum((Y/ch).astype(int),rows-1); fy=Y-row*ch
    ident=np.zeros((N,N),int); d=np.zeros((N,N)); base=0
    for i in range(rows):
        seq=[];t=0
        while t<W-1e-6:
            l=lens[r.integers(len(lens))]
            if W-t-l<min(lens)-1e-6: l=W-t
            seq.append(l);t+=l
        edges=np.concatenate([[0],np.cumsum(seq)]); off=r.random()*W
        m=row==i; xx=(X[m]+off)%W; j=np.clip(np.searchsorted(edges,xx,side='right')-1,0,len(seq)-1)
        dx=np.minimum(xx-edges[j],edges[j+1]-xx); dy=np.minimum(fy[m],ch-fy[m])
        rd=rnd; qx=np.maximum(rd-(dx-gap/2),0);qy=np.maximum(rd-(dy-gap/2),0)
        d[m]=np.where((qx>0)&(qy>0),rd-np.hypot(qx,qy),np.minimum(dx,dy)-gap/2)
        ident[m]=base+j; base+=len(seq)
    return ident,d,r.random((base,4)),base
N=2048
def pack(name,col,h_m,rough,h01,wx,wy,s=1.):
    save(name+'_albedo',col); save(name+'_normal',normal(h_m,wx,wy,s))
    save(name+'_rh',np.stack([rough,h01,np.zeros_like(h01)],-1))
# ---------- weathered Dutch brick 2.2 x 1.92 m
idm,d,rv,_=courses(N,2.2,1.92,.06,[.22,.22,.11],.010,.0009,.006,11)
f=spec(N,1.6,8,None,3); big=u01(spec(N,2.4,1,30,4)); m=ss(-.001,.004,d+f*.0006)
pal=lin([[112,66,50],[96,56,44],[126,78,58],[84,52,44],[104,70,58],[74,50,45],[134,88,66]])
c=pal[(rv[:,0]*len(pal)).astype(int)][idm]*(0.82+.36*rv[:,1][idm])[...,None]*(1+f*.07)[...,None]
mort=lin([118,107,96])*(.85+.25*big)[...,None]*(1+f*.08)[...,None]
col=mort*(1-m)[...,None]+c*m[...,None]; col=col*(.74+.42*big)[...,None]
lime=ss(1.2,2.3,spec(N,2.2,3,120,9))[...,None]*.25; col=col*(1-lime)+lin([165,158,150])*lime
h=m*(.7+.3*rv[:,2][idm])+f*.05
pack('brick',col,h*.007,np.clip(.82-.1*m+f*.04,0,1),np.clip(h,0,1),2.2,1.92)
# ---------- granite setts / cobbles 2.4 m
idm,d,rv,_=courses(N,2.4,2.4,.12,[.18,.2,.23,.16],.012,.003,.028,21)
f=spec(N,1.7,8,None,13); dome=ss(-.002,.034,d+f*.0012); 
pal=lin([[96,88,80],[82,78,75],[112,98,84],[74,70,70],[102,84,70],[90,90,92]])
c=pal[(rv[:,0]*len(pal)).astype(int)][idm]*(0.75+.45*rv[:,1][idm])[...,None]*(1+f*.09)[...,None]
j=ss(-.001,.006,d)[...,None]; col=lin([44,40,37])*(1-j)+c*j
h=dome*(.72+.28*rv[:,2][idm])+f*.03
pack('cobble',col,h*.022,np.clip(.34+.35*(1-dome)+f*.05,0,1),np.clip(h,0,1),2.4,2.4)
# ---------- clinker street pavers 2.0 m
idm,d,rv,_=courses(N,2.0,2.0,.1,[.2],.006,.0012,.008,31)
f=spec(N,1.7,8,None,23); dome=ss(-.001,.010,d+f*.0006)
pal=lin([[104,68,54],[88,60,50],[116,80,62],[76,58,52],[96,74,62]])
c=pal[(rv[:,0]*len(pal)).astype(int)][idm]*(0.78+.4*rv[:,1][idm])[...,None]*(1+f*.08)[...,None]
j=ss(-.001,.003,d)[...,None]; col=lin([46,40,36])*(1-j)+c*j
h=dome*(.7+.3*rv[:,2][idm])+f*.03
pack('paver',col,h*.010,np.clip(.36+.3*(1-dome)+f*.05,0,1),np.clip(h,0,1),2.0,2.0)
# ---------- pantile roof: 8 x 8 tiles = 2.0 x 2.4 m  (v up the slope)
x=(np.arange(N)+.5)/N*8; y=(np.arange(N)[::-1]+.5)/N*8; X,Y=np.meshgrid(x,y); f=spec(N,1.7,6,None,41)
fx=X%1; fy=Y%1; ti=(X.astype(int)+8*Y.astype(int)); rv=np.random.default_rng(5).random((64,3))
wave=np.where(fx<.62,-.35*np.sin(np.pi*fx/.62),.65*np.sin(np.pi*(fx-.62)/.38)); step=(1-fy)
h=wave*.045+step*.028; h01=(h-h.min())/(h.max()-h.min()); gap=ss(0,.05,fy)*ss(0,.02,1-fy)
col=np.full((N,N,3),.62)*(.75+.5*rv[:,0][ti])[...,None]*(1+f*.08)[...,None]*(.45+.55*gap)[...,None]
pack('pantile',col*.9,h+f*.0006,np.clip(.5+f*.06,0,1),h01,2.0,2.4)
# ---------- timber planks 1.6 m, grain along u
idm,d,rv,_=courses(N,1.6,1.6,.1,[1.6],.004,.0002,.002,51)
g=spec(N,1.5,4,None,52,(9,1)); g2=spec(N,1.8,2,None,53,(14,1)); m=ss(0,.003,d)
c=np.full((N,N,3),1.)*(.62+.3*rv[:,1][idm]+g*.055+g2*.05)[...,None]*(.35+.65*m)[...,None]
pack('wood',c*.9,m*.003+g*.00025,np.clip(.5+g*.05,0,1),m,1.6,1.6)
# ---------- noise / footprints / water
save('noise',np.stack([u01(spec(1024,2.6,2,40,61)),u01(spec(1024,2.0,6,160,62)),u01(spec(1024,1.2,20,None,63))],-1))
r=np.random.default_rng(71); im=Image.new('L',(N,N),0); D=ImageDraw.Draw(im); S=N/6.
def foot(cx,cy,a):
    ca,sa=np.cos(a),np.sin(a)
    for (o,l,w) in((.055,.095,.05),(-.085,.05,.04)):
        px=[((cx+(o+l*np.cos(t))*ca-w*np.sin(t)*sa),(cy+(o+l*np.cos(t))*sa+w*np.sin(t)*ca)) for t in np.linspace(0,6.28,14)]
        for ox in(-6,0,6):
            for oy in(-6,0,6): D.polygon([((p+ox)*S,(q+oy)*S) for p,q in px],fill=int(170+r.random()*85))
for w in range(15):
    x0,y0=r.random(2)*6; a=(np.pi/2 if r.random()<.75 else r.random()*6.28)+r.normal()*.2
    if r.random()<.5:a+=np.pi
    for i in range(int(r.integers(6,13))):
        s=1 if i%2 else -1; foot(x0-np.sin(a)*.1*s,y0+np.cos(a)*.1*s,a+r.normal()*.12); x0+=np.cos(a)*.62;y0+=np.sin(a)*.62; a+=r.normal()*.07
save('footprints',np.asarray(im.filter(ImageFilter.GaussianBlur(5)))/255.)
n=1024; k=np.fft.fftfreq(n)*n; ky,kx=np.meshgrid(k,k,indexing='ij'); q=np.hypot(kx,ky); q[0,0]=1; th=np.arctan2(ky,kx)
amp=(np.exp(-((np.log(q)-np.log(13))/.55)**2)+.30*np.exp(-((np.log(q)-np.log(42))/.5)**2))/q*(.35+.65*np.abs(np.sin(th))**2)
hw=np.real(np.fft.ifft2(np.fft.fft2(np.random.default_rng(8).standard_normal((n,n)))*amp)); hw=hw/hw.std()
save('water_normal',normal(hw*.011,8.,8.))
# ---------- interior atlas 4 x 4 (rows from top: 0-1 homes with curtains, 2-3 shops / cafe)
C=512; at=Image.new('RGB',(4*C,4*C)); r=np.random.default_rng(99)
for i in range(16):
    im=Image.new('RGB',(C,C)); D=ImageDraw.Draw(im); shop=i>=8
    top=np.array([255,190,96]) ; bot=np.array([150,78,26]) if not shop else np.array([205,130,54]); br=.8+.25*r.random()
    for y in range(C): D.line([(0,y),(C,y)],fill=tuple(int(v) for v in np.clip((top*(1-y/C)+bot*y/C)*br*(.8 if not shop else .92),0,255)))
    if shop:
        for sy in range(120,430,int(r.integers(62,84))):
            x=30
            while x<C-40:
                w=int(r.integers(10,40)); hh=int(r.integers(16,52)); t=r.random()
                D.rectangle([x,sy-hh,x+w,sy],fill=tuple(int(v) for v in np.array([[110,56,26],[240,205,150],[90,70,40],[170,84,40],[70,40,24]])[int(t*5)]*(.7+.4*r.random()))); x+=w+int(r.integers(4,26))
            D.rectangle([14,sy,C-14,sy+8],fill=(92,50,22))
        D.rectangle([int(C*.12),430,int(C*.8),C],fill=(110,60,28))
    else:
        fx=int(r.integers(130,300)); D.rectangle([fx,170,fx+90,290],fill=(110,62,32),outline=(70,36,16),width=8)
        D.rectangle([int(r.integers(60,280)),380,int(r.integers(320,460)),C],fill=(84,42,20)); D.rectangle([40,300,64,C],fill=(100,54,26))
    for _ in range(3 if shop else 1):
        lx=int(r.integers(90,C-90)); ly=int(r.integers(60,130)); D.line([(lx,0),(lx,ly)],fill=(60,30,14),width=4)
        gl=Image.new('L',(C,C),0); ImageDraw.Draw(gl).ellipse([lx-70,ly-60,lx+70,ly+80],fill=210); gl=gl.filter(ImageFilter.GaussianBlur(34))
        im.paste((255,226,160),(0,0),gl); D=ImageDraw.Draw(im); D.ellipse([lx-20,ly-14,lx+20,ly+20],fill=(255,246,214))
    im=im.filter(ImageFilter.GaussianBlur(3.2 if shop else 5)); D=ImageDraw.Draw(im)
    if not shop and i%4!=3:
        for side in(0,1):
            w=int(r.integers(70,150))
            for x in range(w):
                s=.72+.2*np.sin(x*.24+i)+.06*np.sin(x*.71); cx=x if side==0 else C-1-x; D.line([(cx,0),(cx,C)],fill=(int(250*s),int(196*s),int(124*s)))
    at.paste(im.filter(ImageFilter.GaussianBlur(1.5)),((i%4)*C,(i//4)*C))
at.save(f'{OUT}/interior.png')
# ---------- chalkboards (left half: A-frame menu, right half: cafe wall sign)
im=Image.new('RGB',(2048,1024),(24,25,25)); D=ImageDraw.Draw(im); import glob
def font(sz,cur=True):
    c=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if ('Oblique' in p or 'Italic' in p) and 'Mono' not in p and 'Bold' not in p]
    a=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)]
    return ImageFont.truetype((sorted(c) or sorted(a))[0],sz)
def txt(cx,y,s,z,col=(228,226,214)): 
    fo=font(z); w=D.textlength(s,font=fo); D.text((cx-w/2,y),s,font=fo,fill=col)
txt(512,60,'Winterkaart',120)
D.line([(180,215),(844,215)],fill=(210,206,190),width=6)
for i,s in enumerate(['Erwtensoep','Warme chocomel','Glühwein','Appeltaart','Bitterballen','Koffie & thee']): txt(512,260+i*112,s,82,(214,212,200))
txt(1536,90,'Café',220); 
for i,s in enumerate(['Bier','&','Warme','Dranken']): txt(1536,380+i*145,s,130)
sm=u01(spec(2048,2.4,2,60,81))[:1024]; a=np.asarray(im)/255.+(sm[...,None]*.09); save('chalk',a)
# ---------- distant skyline windows
im=Image.new('RGB',(1024,1024),(0,0,0)); D=ImageDraw.Draw(im); r=np.random.default_rng(3)
for a in range(32):
    for b in range(32):
        if r.random()<.22: c=[(255,190,110),(255,214,150),(210,220,240)][int(r.random()*2.4)]; s=.3+.7*r.random(); D.rectangle([a*32+5,b*32+9,a*32+26,b*32+23],fill=tuple(int(v*s) for v in c))
im.save(f'{OUT}/skyline.png')
