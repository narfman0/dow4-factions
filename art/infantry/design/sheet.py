"""The design sheet of the Chaos Marine: today's two figures and three designs at one scale, outlines at the size of the game's camera -> sheet_design2.jpg.
Run in the work folder (pictures there, `t/` from today.py) with a Python that has scipy. For another figure change SRC, T and the lines at the bottom."""
import numpy as np, glob, os
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
P=220; GAME=24.6                                     # px a metre on the sheet; in the game's normal camera at 1920 x 1080
SRC={'A':('a_v3.png',278),'B':('b_v3.png',255),'C':('c_v2.png',281)}   # picture, px a metre at 1536 px width (sole to eyes = 2.05 m, C 2.17 m)
def cut(f,ppm):
    im=Image.open(f).convert('RGB'); q=np.asarray(im).astype(float); H,W,_=q.shape; bg=np.median(np.concatenate([q[:40].reshape(-1,3),q[:,:25].reshape(-1,3)]),0)
    lum=q.sum(2)+1; tint=np.abs(q/lum[...,None]-bg/bg.sum()).sum(2); like=(tint<.045)&(lum>.55*bg.sum()); like|=(np.abs(q-bg).sum(2)<45)
    lab,n=nd.label(like); size=np.bincount(lab.ravel()); edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    ok=np.zeros(n+1,bool); ok[[i for i in range(1,n+1) if i in edge or size[i]>260]]=True; fg=~ok[lab]; fg=nd.binary_opening(fg,iterations=1)
    lab,n=nd.label(fg,np.ones((3,3))); size=np.bincount(lab.ravel()); size[0]=0; big=sorted(np.argsort(size)[-3:],key=lambda i:nd.center_of_mass(lab==i)[1]); print(f,'parts',[int(size[i]) for i in big])
    box=[nd.find_objects((lab==i).astype(int))[0] for i in big]; out=[]
    for b,s in zip(big,box):
        m=lab==b; pad=12
        for i in range(1,n+1):
            if i in big or size[i]<400: continue
            y,x=nd.center_of_mass(lab==i)
            if s[0].start-5<y<s[0].stop and s[1].start-5<x<s[1].stop and (q[lab==i].mean()<.72*bg.mean()): m|=lab==i
        a=nd.gaussian_filter(m.astype(float),.8); rgba=np.dstack([q,a*255]).astype(np.uint8); ys,xs=np.where(m); c=Image.fromarray(rgba).crop((max(0,xs.min()-2),max(0,ys.min()-2),xs.max()+3,ys.max()+3)); k=P/(ppm*W/1536); out.append((c,k))
    return out
def small(im,k): return im.convert('RGBa').resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS).convert('RGBA')
cols=[]
for w in ('pack','rejected'):
    v=[]
    for n in ('front','back','above'): i=Image.open(f't/{w}_{n}.png'); v.append((i.crop(i.getbbox()),P/300))
    cols.append(v)
for k in 'ABC': cols.append(cut(*SRC[k]))
F=lambda s,b=True: ImageFont.truetype('/usr/share/fonts/dejavu-sans-fonts/DejaVuSans%s.ttf'%('-Bold' if b else ''),s) if os.path.exists('/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf') else ImageFont.load_default(s)
CW=520; L=40; W=L*2+CW*5; RH=(790,790,790); Z=5; OH=490
T=[('In the pack now','borrowed model'),('Turned down today','our first design'),('A  The trophy bearer','stakes with impaled helmets and skulls,\nflayed hide, iron face on the breast, chains'),('B  The gnawed one','flesh bursts out of the armour: fanged maw,\nclaw arm, bone spikes, ram horns, ribs'),('C  The iron apostle','eight-pointed iron star, tall horns, screaming\nmask, gold face, banner rags, censers')]
TOP=250; H=TOP+sum(RH)+2*OH+330; S=Image.new('RGB',(W,H),(30,28,27)); d=ImageDraw.Draw(S); gold=(236,200,110); dim=(190,186,180)
d.text((L,24),'Chaos Marine, second design: three ways to go. Design pictures, nothing is modelled yet.',font=F(40),fill='white')
for c,(a,b) in enumerate(T): d.text((L+c*CW+10,100),a,font=F(32),fill=gold if c>1 else 'white'); d.multiline_text((L+c*CW+10,145),b,font=F(20,False),fill=dim,spacing=6)
y=TOP
for r,n in enumerate(('front','back','from above, 45 degrees like the game camera')):
    S.paste((150,160,166) if 1 else 0,(L,y,W-L,y+RH[r]-8))
    for c,v in enumerate(cols):
        i,k=v[r]; i=small(i,k); S.paste(i,(L+c*CW+(CW-i.width)//2,y+RH[r]-24-i.height),i)
    d.text((L+12,y+8),n,font=F(24),fill=(25,25,25)); y+=RH[r]
def tiny(c): i,k=cols[c][2]; return small(i,k*GAME/P)
for m in (0,1):
    S.paste((140,140,140) if m==0 else (62,60,57),(L,y,W-L,y+OH-8))
    for c in range(5):
        t=tiny(c); 
        if m==0: a=t.getchannel('A').point(lambda v:255 if v>=110 else 0); t=Image.merge('RGBA',(*[Image.new('L',t.size,0)]*3,a))
        b=t.resize((t.width*Z,t.height*Z),Image.NEAREST); S.paste(b,(L+c*CW+30,y+OH-22-b.height),b); S.paste(t,(L+c*CW+CW-t.width-22,y+OH-22-t.height),t)
        if m==0: print('tiny',c,t.size)
    d.text((L+12,y+6),('outline alone: ' if m==0 else 'colours on dark ground: ')+f'small = real size in the normal game camera (1920 x 1080), large = the same pixels {Z} times bigger',font=F(22),fill=(20,20,20) if m==0 else 'white'); y+=OH
for j,(t,f,col) in enumerate((("My pick: A as the body and the stakes for the men, C's star and banner rags on one man in the squad, C's tall horns made taller still. From B only the maw, on one man.",F(27),gold),
    ("At game size: A and C say Chaos by their outline, B is only a lump with spikes. Horns vanish against the backpack in all three. Rust and black sink into dark ground: the edges and gold have to be painted lighter.",F(21,False),'white'),
    ("Faults of the pictures, to be put right in the model: B was drawn with three arms (he would get two), C's rifle still has a winged badge (goes), the crouch is weaker than asked (the animations make it).",F(21,False),'white'),
    ("Scale of A, B and C is set by eye height, good to about 10 %. Their view from above is drawn by the generator, not by a measured camera. Made from our own descriptions only, no outside picture went in.",F(21,False),dim),
    ("Tripo credits: 240 of the first 400 used (by the price table, without textures), none for these designs; up to 400 more are allowed for this figure.",F(21,False),dim))): d.text((L,y+14+j*50),t,font=f,fill=col)
S.save('sheet_design2.jpg',quality=90); print(S.size)
