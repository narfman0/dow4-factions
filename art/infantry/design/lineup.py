"""Design sheets of the Chaos infantry (card t_5e61cda2): sheet1_lineup.jpg (squad man of today's yes + the new ones at one scale, outlines at game size) and sheet2_old_new.jpg (in the pack now | new).
Run with the python named in art/infantry/glview.py; FACTIONS = checkout, CHAOS = pack."""
import os,sys,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
H=Path.home(); sys.path.insert(0,os.environ.get('FACTIONS',str(H/'workspace/dow4-factions'))+'/art/infantry'); import glview as G
PACK=Path(os.environ.get('CHAOS',H/'workspace/dow4-chaos'))/'out/glb'; P=200; GAME=24.6; BG=(150,160,166)
#  key: (title, words, picture, px a metre, model of today, its height, idle clip)
N=[('champion_a','Squad champion  A','tusks like a gate, nailed bare skull,\niron jaw, hide and fur cloak','champion_a_v1.png',426,'aspiring_champion',2.6,'idle_1'),
('champion_b','Squad champion  B','halo of dead men\'s blades, horned\nhelmet, cloak of flayed faces','champion_b_v1.png',374,'aspiring_champion',2.6,'idle_1'),
('havoc','Havoc','furnace with two broken stacks,\nface shield, cannon with a jaw','havoc_v1.png',472,'havoc',3.0,'marine_lascannon_idle_1'),
('berzerker','Berzerker','butcher\'s beam with skulls and hooks,\nblade crest, cable mane, chain axe','berzerker_v2.png',476,'berzerker',3.05,'idle_1'),
('berzerker_champion','Berzerker champion','gallows of skulls, iron grin,\nfur cloak, glowing war axe','berzerker_champion_v2.png',463,'berzerker_champion',2.85,'idle_1'),
('noise_marine','Noise Marine','organ of screaming iron throats,\nbat ears, maw in the breast, sonic gun','noise_marine_v3.png',461,'noise_marine',3.0,'sb_idle_1'),
('noise_champion','Noise champion','two fanged war sirens, needle crest,\ncorpse face, skirt of old skin','noise_champion_v3.png',447,'noise_champion',3.2,'idle_1'),
('plague_marine','Plague Marine','sewn-up hump, funeral bell, horned\ngas mask, burst belly, poison thrower','plague_marine_v2.png',447,'plague_marine',2.7,'idle_1'),
('cultist','Cultist','penitent\'s wheel and rags, riveted mask,\none looted plate, saw cleaver','cultist_v1.png',702,'cultist',2.3,'idle_1')]
F=lambda s,b=True: ImageFont.truetype('/usr/share/fonts/open-sans/OpenSans-%s.ttf'%('Bold' if b else 'Regular'),s)
def cut(f,ppm):
    q=np.asarray(Image.open(f).convert('RGB')).astype(float); bg=np.median(np.concatenate([q[:40].reshape(-1,3),q[:,:25].reshape(-1,3)]),0)
    lum=q.sum(2)+1; tint=np.abs(q/lum[...,None]-bg/bg.sum()).sum(2); like=((tint<.045)&(lum>.55*bg.sum()))|(np.abs(q-bg).sum(2)<45)
    lab,n=nd.label(like); size=np.bincount(lab.ravel()); edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))); ok=np.zeros(n+1,bool); ok[[i for i in range(1,n+1) if i in edge or size[i]>260]]=True
    fg=nd.binary_opening(~ok[lab],iterations=1); lab,n=nd.label(fg,np.ones((3,3))); size=np.bincount(lab.ravel()); size[0]=0; big=sorted(np.argsort(size)[-3:],key=lambda i:nd.center_of_mass(lab==i)[1]); print(f,[int(size[i]) for i in big]); out=[]
    for b in big:
        m=lab==b; s=nd.find_objects(m.astype(int))[0]
        for i in np.unique(lab[s]):
            if i and i not in big and size[i]>400: m|=lab==i
        a=nd.gaussian_filter(m.astype(float),.8); ys,xs=np.where(m); out.append((Image.fromarray(np.dstack([q,a*255]).astype(np.uint8)).crop((max(0,xs.min()-2),max(0,ys.min()-2),xs.max()+3,ys.max()+3)),1/ppm))
    return out
def small(c,ppm): i,k=c; k*=ppm; return i.convert('RGBa').resize((max(1,round(i.width*k)),max(1,round(i.height*k))),Image.LANCZOS).convert('RGBA')
V=G.View(900,900)
def now(path,height,clip):
    g=G.Glb(str(path)); z=np.concatenate([p for _,p,_ in g.skinned()]); g.k=height/(z[:,2].max()-z[:,2].min()); m=np.array((0,0,1.6)); out=[]
    for a,e in ((0,2),(180,2),(-35,45)):
        t=G.things(g,clip,0,size=g.k); c=V.draw(t,m+G.way(a,e)*20,m,high=4.5,span=8,bg=(0,0,0),floor=None); w=V.draw([(p,n,u,f,(1.,1.,1.,3)) for p,n,u,f,_ in t],m+G.way(a,e)*20,m,high=4.5,span=8,bg=(0,0,0),floor=None); i=c.convert('RGB'); i.putalpha(w.convert('L')); out.append((i.crop(i.getbbox()),4.5/900))
    return out
new={n[0]:cut(n[3],n[4]) for n in N}; old={n[0]:now(PACK/(n[5]+'.glb'),n[6],n[7]) for n in N}; man=now(H/'workspace/dow4-own-art/chaos/chaos_marine/chaos_marine.glb',3.385,'idle_1')
star=now(H/'workspace/dow4-own-art/chaos/chaos_marine_star/chaos_marine_star.glb',3.2,'idle_1') if 0 else None
gold=(236,200,110); dim=(190,186,180)
def tiny(S,d,c,x,y,cw,hh,outline):
    t=small(c,GAME)
    if outline: a=t.getchannel('A').point(lambda v:255 if v>=110 else 0); t=Image.merge('RGBA',(*[Image.new('L',t.size,0)]*3,a))
    b=t.resize((t.width*4,t.height*4),Image.NEAREST); S.paste(b,(x+12,y+hh-18-b.height),b); S.paste(t,(x+cw-t.width-14,y+hh-18-t.height),t)
# sheet 1
C=[('Approved squad man','for comparison, already modelled',man,None)]+[(n[1],n[2],new[n[0]],1) for n in N]
CW=430; L=30; RH=800; OH=450; TOP=230; W=2*L+CW*len(C); S=Image.new('RGB',(W,TOP+2*RH+2*OH+30),(30,28,27)); d=ImageDraw.Draw(S)
d.text((L,18),'Chaos infantry: design pictures, nothing is modelled yet',font=F(44),fill='white')
for c,(a,b,_,k) in enumerate(C): d.text((L+c*CW+8,92),a,font=F(30),fill=gold if k else 'white'); d.multiline_text((L+c*CW+8,136),b,font=F(20,False),fill=dim,spacing=4)
y=TOP
for r,t in ((0,'front'),(2,'from above, 45 degrees like the game camera')):
    S.paste(BG,(L,y,W-L,y+RH-8))
    for c,(_,_,v,_) in enumerate(C): i=small(v[r],P); S.paste(i,(L+c*CW+(CW-i.width)//2,y+RH-24-i.height),i)
    d.text((L+10,y+6),t,font=F(22),fill=(25,25,25)); y+=RH
for o in (1,0):
    S.paste((140,140,140) if o else (62,60,57),(L,y,W-L,y+OH-8))
    for c,(_,_,v,_) in enumerate(C): tiny(S,d,v[2],L+c*CW,y,CW,OH,o)
    d.text((L+10,y+4),('outline alone: ' if o else 'colours on dark ground: ')+'small = real size in the normal game camera (1920 x 1080), large = the same pixels 4 times bigger',font=F(20),fill=(20,20,20) if o else 'white'); y+=OH
S.save('sheet1_lineup.jpg',quality=88); print(S.size)
# sheet 2: two columns of rows
CW=420; RH=720; cols=2; RW=6*CW+20; rows=(len(N)+1)//2; S=Image.new('RGB',(cols*RW+3*L,110+rows*(RH+60)),(30,28,27)); d=ImageDraw.Draw(S); d.text((L,20),'In the pack now (left three) and the new design (right three): front, back, from above. Same scale, good to about 10 %',font=F(40),fill='white')
for j,n in enumerate(N):
    x=L+(j%2)*(RW+L); y=110+(j//2)*(RH+60); d.text((x,y),n[1],font=F(30),fill=gold); d.text((x+3*CW+20,y),n[2].replace('\n',' '),font=F(22,False),fill=dim); y+=48
    S.paste((128,134,138),(x,y,x+3*CW,y+RH-8)); S.paste(BG,(x+3*CW+12,y,x+RW,y+RH-8))
    for q,v in enumerate(old[n[0]]+new[n[0]]): i=small(v,175); S.paste(i,(x+q*CW+(20 if q>2 else 0)+(CW-i.width)//2,y+RH-22-i.height),i)
S.save('sheet2_old_new.jpg',quality=88); print(S.size)
