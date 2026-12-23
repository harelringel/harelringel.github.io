"""Draws every pixel-art asset of the site. Run: python tools/art/build.py  (needs pillow, numpy)"""
from pathlib import Path
from collections import deque
import numpy as np
from PIL import Image, ImageDraw
HERE=Path(__file__).parent; OUT=HERE.parent.parent/'assets'
hx=lambda s:tuple(int(s[i:i+2],16) for i in (1,3,5))
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47

# ---------- Nemala at the desk: resample to its real pixel grid, cut out the background ----------
def nemala():
    a=np.asarray(Image.open(HERE/'nemala-desk-source.png').convert('RGB')).astype(int); H,W,_=a.shape
    px,py=3.397,3.534; nx,ny=int(W/px),int(H/py); s=np.zeros((ny,nx,3),int)
    for j in range(ny):
        for i in range(nx):
            y,x=int((j+.5)*py),int((i+.5)*px); s[j,i]=np.median(a[max(0,y-1):y+1,max(0,x-1):x+1].reshape(-1,3),axis=0)
    gone=np.zeros((ny,nx),bool)
    def flood(seeds,col,tol,ymin=0):
        d=np.abs(s-np.array(col)).sum(2); q=deque(seeds); seen=np.zeros_like(gone)
        while q:
            j,i=q.popleft()
            if not(ymin<=j<ny and 0<=i<nx) or seen[j,i] or (d[j,i]>tol and not gone[j,i]): continue
            seen[j,i]=True; gone[j,i]=True; q.extend([(j+1,i),(j-1,i),(j,i+1),(j,i-1)])
    cream=(253,240,211); gone[:9]=True; gone[:,:50]=True; gone[:,232:]=True; gone[186:]=True
    flood([(0,0)],cream,30)
    holes=[(142,167),(150,170),(156,146),(146,150),(148,194),(157,76),(157,100),(132,69),(107,164),(109,197),(155,118)]
    d=np.abs(s-np.array(cream)).sum(2)
    for y,x in holes:                                   # snap each seed to the nearest background pixel
        c=[(abs(yy-y)+abs(xx-x),yy,xx) for yy in range(y-5,y+6) for xx in range(x-5,x+6) if d[yy,xx]<25]
        if c: flood([min(c)[1:]],cream,30)
    sh=(231,209,173); ds=np.abs(s-np.array(sh)).sum(2)  # the painted floor shadow
    flood([(y,x) for y in range(160,186) for x in range(58,228) if ds[y,x]<24 and not(108<x<148 and y<183)],sh,34,150)
    lum=s.sum(2)/3
    for _ in range(2):                                  # pale fringe left by the old background
        n=np.zeros_like(gone); n[1:]|=gone[:-1]; n[:-1]|=gone[1:]; n[:,1:]|=gone[:,:-1]; n[:,:-1]|=gone[:,1:]
        keep=np.zeros_like(gone); keep[60:128,153:226]=True; keep[90:112,112:130]=True; keep[165:184,109:148]=True; keep[112:130,126:186]=True
        gone|=n&(lum>150)&~keep; gone|=n&keep&(d<44)&(np.arange(ny)[:,None]<128)&~((np.arange(ny)[:,None]>=88)&(np.arange(nx)<131))
    r,g,b=s[...,0],s[...,1],s[...,2]
    box=np.zeros_like(gone); box[65:97,159:194]=True
    yy,xx=np.mgrid[:ny,:nx]
    scr=box&(((g>r+8)&(g>b+20))|((yy>67)&(yy<95)&(xx>161)&(xx<191)))
    im=np.dstack([s,np.where(gone,0,255)]).astype('uint8')
    ys,xs=np.where(~gone); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    sy,sx=np.where(scr); S=(sx.min(),sy.min(),sx.max()+1,sy.max()+1)
    Image.fromarray(im[S[1]:S[3],S[0]:S[2]]).convert('RGB').save(HERE/'screen-golana.png')
    im[scr]=0; Image.fromarray(im[y0:y1,x0:x1]).quantize(96,method=Image.Quantize.FASTOCTREE).save(OUT/'nemala-desk.png',optimize=True)
    im2=np.dstack([s,np.where(gone,0,255)]).astype('uint8')
    print('sprite',x1-x0,y1-y0,'screen at',S[0]-x0,S[1]-y0,'size',S[2]-S[0],S[3]-S[1])
    head=Image.fromarray(im2[10:98,50:134]); fav=Image.new('RGBA',(96,96),hx('#fef0d3')+(255,)); fav.alpha_composite(head,(6,6)); fav.save(HERE/'head.png')
    fav.resize((192,192),0).save(OUT/'icon.png',optimize=True)
    return S[2]-S[0],S[3]-S[1]

# ---------- Nemala alive: the body plus small sheets of frames, stacked top to bottom, frame 0 = at rest ----------
def alive():
    a=np.asarray(Image.open(OUT/'nemala-desk.png').convert('RGBA')).astype(int).copy(); h,w,_=a.shape; Y,X=np.mgrid[:h,:w]
    on=a[...,3]>0; r,g,b=a[...,0],a[...,1],a[...,2]; lum=(r+g+b)/3; none=np.zeros_like(a)
    def sheet(name,box,frames):
        x0,y0,x1,y1=box; o=np.concatenate([f[y0:y1,x0:x1] for f in frames]).astype('uint8')
        i=Image.fromarray(o); i=i.quantize(160,method=Image.Quantize.FASTOCTREE) if name=='arms' else i; i.save(OUT/f'nemala-{name}.png',optimize=True); print(name,'at',(x0,y0),'frame',(x1-x0,y1-y0),'x',len(frames))
    # antennae: everything above the cap; a twitch leans the rows further the higher they are
    ant=on&(Y<25); left=ant&(X<54); right=ant&(X>=54)
    def lean(m,amp):
        f=none.copy()
        for y in range(25):
            s=int(round((24-y)/24*amp)); xs=np.where(m[y])[0]; f[y,xs+s]=a[y,xs]
        return f
    both=lambda l,q:np.where(l[...,3:]>0,l,q)
    sheet('antennae',(26,0,88,25),[both(lean(left,0),lean(right,0)),both(lean(left,-3),lean(right,0)),both(lean(left,0),lean(right,3))])
    # steam: the pale curls above the mug
    st=on&(lum>165)&(X>=62)&(X<=75)&(Y>=75)&(Y<=87)
    def drift(k):
        f=none.copy()
        for y,x in zip(*np.where(st)):
            s=[0,1,-1][(k+y//4)%3] if k else 0; f[y,x+s]=a[y,x]
        return f
    sheet('steam',(58,74,80,89),[drift(0),drift(1),drift(2)])
    # eyelids: skin over the inside of each lens, then a lash line
    skin,edge,lash=(104,148,168,255),(78,112,134,255),(42,40,50,255)
    def lids(closed):
        f=none.copy()
        for sy,sx,x0,x1,y0,y1 in((55,36,31,50,46,63),(55,71,59,76,45,62)):
            inside=(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1)&((lum>88)|(r>b+14)); seen=np.zeros_like(on); q=deque([(sy,sx)])
            while q:
                j,i=q.popleft()
                if seen[j,i] or not inside[j,i]: continue
                seen[j,i]=True; q.extend([(j+1,i),(j-1,i),(j,i+1),(j,i-1)])
            ys=np.where(seen)[0]; top,bot=ys.min(),ys.max(); cut=bot-4 if closed else (top+bot)//2-1
            f[seen&((Y<=cut)|closed)]=skin; f[seen&(Y==cut)]=lash if closed else edge
            if closed: xs=np.where(seen[cut])[0]; f[cut,xs.min()]=skin; f[cut-1,xs.min()]=lash; f[cut,xs.max()]=skin; f[cut-1,xs.max()]=lash
        return f
    sheet('lids',(30,44,78,64),[none,lids(False),lids(True)])
    # typing: two groups of fingers lift off the keys in turn
    hand=on&(X>=80)&(X<=101)&(Y>=92)&(Y<=103)&((b>r+8)|((lum<80)&(b>=r)))
    def tap(x0,x1):
        f=none.copy()
        for x in range(x0,x1):
            ys=np.where(hand[:,x])[0]
            if not len(ys): continue
            for y in(ys.max(),ys.max()-1): f[y,x]=a[ys.max()+1+(ys.max()-y),x]
            for y in ys: f[y-2,x]=a[y,x]
        return f
    # arms: full pictures of everything in this box, so a raised arm also shows what was behind it
    B=(18,20,106,122); box=(X>=B[0])&(X<B[2])&(Y>=B[1])&(Y<B[3]); rest=a.copy(); rest[ant|st]=0; rest[~box]=0
    over=lambda base,top:np.where(top[...,3:]>0,top,base)
    BLUE,LIGHT,SHADE,LINE=(104,148,168,255),(122,168,186,255),(78,112,138,255),(48,54,80,255)
    def limb(f,p,q,r,r2=None,open_end=False):   # a tapered, outlined and shaded tube from p to q
        r2=r if r2 is None else r2; dx,dy=q[0]-p[0],q[1]-p[1]; t=np.clip(((X-p[0])*dx+(Y-p[1])*dy)/(dx*dx+dy*dy),0,1)
        ox,oy=X-p[0]-t*dx,Y-p[1]-t*dy; dist=np.hypot(ox,oy)-(r+(r2-r)*t); side=-.6*ox-.8*oy
        f[(dist<=1)&(f[...,3]>=0)]=LINE; f[dist<=0]=BLUE; f[(dist<=0)&(side<-r*.35)]=SHADE; f[(dist<=0)&(side>r*.45)]=LIGHT
    mug=on&(X>=60)&(X<=75)&(Y>=99)&(Y<=116); grip=on&(X>=46)&(X<=61)&(Y>=104)&(Y<=116)&((b>r+4)|((lum<75)&(b>=r)))|(on&(X>=56)&(X<=61)&(Y>=102)&(Y<=106))
    def sip(dx,dy):
        f=rest.copy()
        for y in range(108,117):                 # shirt behind the lowered forearm and hand
            for x in range(28,62): f[y,x]=a[118,x] if x<54 else a[118,min(x,57)]
        f[108,28:50]=LINE
        for y in range(99,119):                  # keyboard and table behind the mug
            for x in range(62,76): f[y,x]=a[max(y,104),151-x]
        f[104:119,61]=(74,40,42,255)
        f[(X>=62)&(X<=79)&(Y>=74)&(Y<=98)]=0     # no steam without a mug
        f[(X>=59)&(X<62)&(Y>=86)&(Y<=98)&(lum>150)]=0
        limb(f,(47,105),(77,99),2.4,2.6)
        f[(X>=80)&(Y<104)]=rest[(X>=80)&(Y<104)]
        limb(f,(25,110),(47+dx,110+dy),3.4,3)    # the arm that lifts
        for m in(mug,grip):
            ys,xs=np.where(m); f[ys+dy,xs+dx]=a[ys,xs]
        return f
    # the glasses come off: bare is the face without them, specs is the frame alone
    eye=((X>=31)&(X<50)&(Y>=46)&(Y<63)|(X>=59)&(X<76)&(Y>=45)&(Y<62))&((lum>150)|(r>b+14))
    for _ in range(2):                           # close pinholes inside the eyes
        p=np.pad(eye,1); eye=eye|((p[1:-1,:-2].astype(int)+p[1:-1,2:]+p[:-2,1:-1]+p[2:,1:-1])>=3)
    grow=lambda m:m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    eye=eye&(sum(np.roll(eye,q,c).astype(int) for q in(1,-1) for c in(0,1))>=3)   # and drop stray corners
    lens=(X>=28)&(X<=78)&(Y>=44)&(Y<=64); nose=(X>=52)&(X<=56)&(Y>=58)
    specs=lens&on&~eye&~nose&(lum<82); temple=on&(X>=18)&(X<=29)&(Y>=50)&(Y<=52); skin3=(104,148,168,255)
    bare=rest.copy(); wipe=(lens&~eye&~nose&((lum<128)|(b<r+40)))|((X>=20)&(X<=28)&(Y>=49)&(Y<=52))
    side=np.interp(Y,[44,54,64],[63,67,68]); bare[wipe&(X<side)]=skin3; bare[wipe&(X>=side)]=LINE; bare[lens&~eye&(X>=side+1)]=0
    rim=grow(eye)&~eye; bare[rim]=LINE; bare[rim&(X<side)]=SHADE
    def lifted(f):                               # the typing hand has left the keyboard
        f=f.copy(); f[(X>=77)&(X<=101)&(Y>=92)&(Y<=98)]=0
        for y in range(92,99): f[y,84:98]=a[91,84:98]
        f[98,84:98]=(74,40,42,255)
        for y in range(99,104):
            for x in range(76,102): f[y,x]=a[99,104+x%10] if y<101 else a[y+3,x]
        return f
    def put_specs(f,dx,dy,glass=False):
        if glass:
            for y,x in zip(*np.where(eye)):
                q=f[y+dy,x+dx]; f[y+dy,x+dx]=[*(q[:3]*.65+np.array((165,211,230))*.35),255] if q[3] else (165,211,230,80)
        ys,xs=np.where(specs if glass else specs|temple); f[ys+dy,xs+dx]=a[ys,xs]
    def fist(f,x,y,tips):                        # a palm with fingers that end at the given points
        for t in tips: limb(f,(x,y),t,1.9,1.5)
        limb(f,(x,y),(x+.1,y+1),4.4)
    def forearm(f,elbow,wrist): limb(f,(70,98),elbow,2.6,2.8); limb(f,elbow,wrist,2.8,2.3); f[mug]=a[mug]
    def adjust(up):
        f=lifted(bare if up else rest); up and put_specs(f,0,-up); forearm(f,(84,95),(84,64-up)); fist(f,84,59-up,[(77,53-up),(76,57-up),(77,61-up)]); return f
    def off():
        f=lifted(bare); f[(X>=62)&(X<=79)&(Y>=74)&(Y<=90)&(lum>165)]=0
        forearm(f,(80,100),(90,100)); put_specs(f,22,30,True); fist(f,93,98,[(88,93),(92,91),(96,92)]); return f
    def scratch(k):
        f=lifted(rest); iris=eye&(lum<140)&((X>=39)&(X<=46)&(Y>=48)&(Y<=60)|(X>=61)&(X<=68)&(Y>=48)&(Y<=58)); f[eye&(b<r+15)&(lum<205)]=(254,240,211,255)
        ys,xs=np.where(iris); ok=eye[ys-3,xs+1]; f[ys[ok]-3,xs[ok]+1]=a[ys[ok],xs[ok]]
        m=(X>=37)&(X<=58)&(Y>=66)&(Y<=77)&((r>b-12)|(lum<122)); f[m]=skin3; f[72,46:54]=LINE; f[71,54]=LINE
        forearm(f,(87,93),(82,46)); limb(f,(82,46),(71,34),2.5); fist(f,66+k*.7,31,[(57+k,26),(55+k,30),(56+k,34),(59+k,37)]); return f
    arms=[rest,over(rest,tap(92,102)),over(rest,tap(82,92)),sip(-7,-13),sip(-14,-26),adjust(2),adjust(0),off(),scratch(0),scratch(3)]
    sheet('arms',B,arms)
    a[ant|st|box]=0; Image.fromarray(a.astype('uint8')).quantize(96,method=Image.Quantize.FASTOCTREE).save(OUT/'nemala-body.png',optimize=True)

# ---------- planets ----------
def noise(x,y,z,seed):
    r=np.random.RandomState(seed); g=r.rand(17,17,17)
    def n(x,y,z):
        xi,yi,zi=[np.floor(v).astype(int) for v in(x,y,z)]; f=lambda t:t*t*(3-2*t); u,v,w=f(x-xi),f(y-yi),f(z-zi); o=0
        for a in(0,1):
            for b in(0,1):
                for c in(0,1): o=o+g[(xi+a)%17,(yi+b)%17,(zi+c)%17]*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
        return o
    return .6*n(x,y,z)+.3*n(2*x+3,2*y,2*z)+.1*n(4*x,4*y+5,4*z)
def sphere(r,mat,seed,ring=None):
    m=int(r*(1.0 if ring else 0))+2; w=2*r+2*m; h=2*r+4; Y,X=np.mgrid[:h,:w]; x=(X-w/2+.5)/r; y=(Y-h/2+.5)/r
    q=x*x+y*y; z=np.sqrt(np.clip(1-q,0,1)); im=np.zeros((h,w,4),'uint8')
    l=np.clip(-.52*x-.55*y+.65*z,0,1); lvl=np.clip(4.2*l+.35+BAYER[Y%4,X%4]*.9,0,3.99).astype(int)
    a=.45; ca,sa=np.cos(a),np.sin(a); xr,yr=x*ca+y*sa,-x*sa+y*ca
    ramps,idx=mat(xr,yr,z,lambda s,o=0:noise(xr*s+8,yr*s+8,z*s+8,seed+o)); R=np.array([[hx(c) for c in p] for p in ramps])
    im[...,:3]=R[idx,lvl]; im[...,3]=np.where(q<=1,255,0)
    if ring:
        t=-.32; rx,ry=x*np.cos(t)-y*np.sin(t),x*np.sin(t)+y*np.cos(t); rr=np.sqrt(rx*rx+(ry/.26)**2)
        on=(rr>1.38)&(rr<1.86)&~((rr>1.58)&(rr<1.66)); front=on&((ry>0)|(q>1)); c=np.array([hx(c) for c in ring])
        im[front]=np.concatenate([c[((rr>1.6).astype(int))][front],np.full((front.sum(),1),255)],1)
    return Image.fromarray(im)
def m_nemala(x,y,z,n): # hat navy seas, blue land, anthill dots
    v=n(2.6); return [['#16203c','#26406a','#3a6c96','#5b97bf'],['#24466b','#3f7ba6','#6ba9cc','#a5d3e6'],['#4a2325','#7a3533','#a5524a','#c9745f']],np.where(v>.6,2,np.where(v>.47,1,0))
def m_golana(x,y,z,n): # green highlands, basalt, water, snow on top
    v=n(2.4); i=np.where(v>.57,1,0); i=np.where(v<.4,2,i); i=np.where(y<-.72+.35*(n(5,3)-.5),3,i)
    return [['#24391f','#3f6229','#6d9438','#a3c052'],['#38281f','#5c4430','#8a6a44','#b8935e'],['#1c3550','#2f5f86','#4e90b5','#8cc4d8'],['#7f94a8','#b4c6d2','#e4edee','#ffffff']],i
def m_foyer(x,y,z,n): # terracotta city blocks
    u=np.floor((x+2)*7).astype(int); v=np.floor((y+2)*7).astype(int); h=((u*7+v*13)%5); g=(((x+2)*7)%1<.2)|(((y+2)*7)%1<.2)
    return [['#43201c','#77392a','#b5603c','#de8f5c'],['#5a3428','#94614a','#d0a27c','#f3d5ab'],['#2c1719','#4e2622','#7a3d2f','#a35a40']],np.where(g,2,np.where(h<2,1,0))
def m_agent(x,y,z,n): # banded giant in the colours of Nemala's shirt
    b=np.floor((y+.09*np.sin(x*5)+.1*(n(2)-.5))*6.5+20).astype(int)%3
    return [['#421a1e','#6f2f30','#a5524a','#d98a72'],['#5a3428','#94614a','#d9b48a','#fbe3c0'],['#2f1420','#5a2527','#8a3f3c','#bd6a5a']],b
def planets():
    P={'golana':sphere(44,m_golana,5),'nemala':sphere(40,m_nemala,11),'foyer':sphere(34,m_foyer,2),'agent':sphere(30,m_agent,4,['#a5d3e6','#4f84a8'])}
    for k,p in P.items(): p.save(OUT/f'planet-{k}.png',optimize=True); print(k,p.size)

# ---------- horizons: the curved edge of a world, top or bottom ----------
def horizon(name,ramp,seed,flip=False,w=1100,h=88,R=3200):
    r=np.random.RandomState(seed); Y,X=np.mgrid[:h,:w]; top=5.99+((X-w/2)**2)/(2*R); dep=Y-top; c=[np.array(hx(v)) for v in ramp]
    f=np.where(dep<2,0,1)+0.0; im=np.zeros((h,w,4),'uint8'); im[dep>=0]=np.append(c[1],255)
    band=(dep>=0)&(dep<2); im[band]=np.append(c[0 if not flip else 3],255)
    if flip:
        for t,k in((5,3),(11,2)):
            m=(dep>=0)&(dep+BAYER[Y%4,X%4]*5<t)&(im[...,3]>0); im[m&(dep>=2)&(~((k==2)&(dep+BAYER[Y%4,X%4]*5<5)))]=np.append(c[k],255)
    cr=[]
    for _ in range(400):
        x,rx=r.randint(20,w-20),r.choice([4,5,7,9,13,18]); y=int(6+(x-w/2)**2/(2*R)+r.randint(9,46)); ry=max(2,int(rx*.36))
        if y+ry>h-8 or any(abs(x-a)<rx+b+10 and abs(y-d)<ry+e+4 for a,b,d,e in cr) or(not flip and abs(x-w/2-r.randint(0,1))<0): continue
        cr.append((x,rx,y,ry)); q=((X-x+.5)/rx)**2+((Y-y+.5)/ry)**2; q2=((X-x+.5)/rx)**2+((Y-y-1.4)/ry)**2
        im[q<=1]=np.append(c[2],255); im[(q<=1)&(q2>1)]=np.append(c[3],255); im[(q>1)&(((X-x+.5)/rx)**2+((Y-y-.8)/ry)**2<=1)]=np.append(c[0],255)
        if len(cr)>34: break
    i=Image.fromarray(im); i=i.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if flip else i
    i.quantize(8,method=Image.Quantize.FASTOCTREE).save(OUT/f'{name}.png',optimize=True)

# ---------- stars tile ----------
def stars():
    for n,(size,count,seed) in {'stars-far':(320,120,1),'stars-near':(400,26,3)}.items():
        r=np.random.RandomState(seed); im=Image.new('RGBA',(size,size)); p=im.load()
        for _ in range(count):
            x,y=r.randint(3,size-3,2); x,y=int(x),int(y)
            if n=='stars-far': p[x,y]=[(110,130,165,255),(80,98,134,255),(150,168,196,255)][r.randint(3)]
            else:
                c=[(254,240,211),(165,211,230),(240,190,160)][r.randint(3)]; p[x,y]=c+(255,)
                if r.rand()>.45:
                    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): p[x+dx,y+dy]=c+(130,)
        im.save(OUT/f'{n}.png',optimize=True)

# ---------- what is on Nemala's monitor ----------
def screens(w,h):
    strip=[Image.open(HERE/'screen-golana.png')]
    def new(bg): i=Image.new('RGB',(w,h),hx(bg)); return i,ImageDraw.Draw(i)
    i,d=new('#1a2b4a') # Nemala: a task list ticking itself off
    for n in range(4):
        y=5+n*5; d.rectangle((5,y,7,y+2),fill=hx('#a3c052' if n<3 else '#47618a')); d.line((11,y+1,(26,22,27,20)[n],y+1),fill=hx('#fef0d3' if n<3 else '#6ba9cc'))
    strip.insert(0,i)
    i,d=new('#17233f') # NemalaAgent: a chat answered at night
    d.rectangle((4,5,20,11),fill=hx('#fef0d3')); d.point((4,12),fill=hx('#fef0d3')); d.line((7,8,17,8),fill=hx('#8a7f6d'))
    d.rectangle((13,15,w-5,21),fill=hx('#6ba9cc')); d.point((w-5,22),fill=hx('#6ba9cc')); d.line((16,18,w-9,18),fill=hx('#17233f')); strip.append(i)
    i,d=new('#e9c79b') # Foyer: a floor plan
    k=hx('#5a2a26'); d.rectangle((4,4,w-6,h-6),outline=k,fill=hx('#fef0d3')); d.line((17,4,17,14),fill=k); d.line((4,18,12,18),fill=k); d.line((17,18,w-6,18),fill=k); d.line((17,18,17,h-6),fill=k)
    d.rectangle((7,7,12,13),fill=hx('#6ba9cc')); d.rectangle((21,8,26,11),fill=hx('#b5603c')); d.rectangle((20,21,27,24),fill=hx('#6d9438')); strip.append(i)
    s=Image.new('RGB',(w,h*len(strip)))
    for n,f in enumerate(strip):
        a=np.asarray(f).copy()
        if n!=1: a[::3]=(a[::3]*.86).astype('uint8')
        s.paste(Image.fromarray(a),(0,n*h))
    s.save(OUT/'screens.png',optimize=True)
def ant():
    rows=["..1....1...","...1..1....","22.333.44..","2222334444.","22.333.4494","..1.1.1.44.",".1..1..1..."]
    c={'1':'#6ba9cc','2':'#3f7ba6','3':'#5b97bf','4':'#6ba9cc','9':'#fef0d3'}; i=Image.new('RGBA',(11,7))
    for y,r in enumerate(rows):
        for x,v in enumerate(r):
            if v!='.': i.putpixel((x,y),hx(c[v])+(255,))
    i.save(OUT/'ant.png')
if __name__=='__main__':
    sz=nemala(); alive(); screens(*sz); planets(); stars(); ant()
    moon=['#fffaf0','#fef0d3','#ecd5a8','#c9a877']; red=['#a5524a','#6f2f30','#5a2527','#421a1e']
    horizon('moon-top',moon,3); horizon('moon-bottom',moon,6,True); horizon('red-top',red,8); horizon('red-bottom',red,9,True)
