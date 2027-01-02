"""The Defiler's design sheet: today's model, three designs, the mix -> sheet_design.jpg. Run in the work folder's design/ (pictures, cut/ from cut.py, t/ from views.py)."""
from PIL import Image,ImageDraw,ImageFont
FB='/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-%s.otf'; F=lambda s,b=True: ImageFont.truetype(FB%('Bold' if b else 'Medium'),s)
CW=760; L=40; W=L*2+5*CW; RH=640; OH=560; TOP=250; GAME=24.6; PX=100; gold=(236,200,110); dim=(190,186,180); ground=(150,160,166)
C=[('now',None,'In the pack now','borrowed model, in today\'s paint'),('da','a_star','A  The iron star','eight-pointed iron star, daemon head with the\ncannon in its mouth, torn banner, blades'),
   ('db','b_furnace','B  The soul furnace','fire cage with screaming faces, four broken\nchimneys, chains that hold it shut'),
   ('dc','c_impaler','C  The trophy reaper','tusks, stakes with impaled helmets, cages of\nskulls, helmet as turret'),('dd',None,'D  Mix of A and B   (my pick)','B\'s fire cage, chains, legs and claws;\nA\'s daemon head, star and banner; short chimneys')]
H=TOP+4*RH+2*OH+320; S=Image.new('RGB',(W,H),(30,28,27)); d=ImageDraw.Draw(S)
d.text((L,24),'Defiler: three designs of our own and a mix. Look only: no skeleton, no movement yet.',font=F(44),fill='white')
for c,(p,k,a,b) in enumerate(C):
    d.text((L+c*CW+12,105),a,font=F(32),fill='white' if c==0 else gold); d.multiline_text((L+c*CW+12,152),b,font=F(23,False),fill=dim,spacing=6)
def fit(i,w,h): k=min(w/i.width,h/i.height); return i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS)
def sm(i,k): return i.convert('RGBa').resize((round(i.width*k),round(i.height*k)),Image.LANCZOS).convert('RGBA')
y=TOP; cen=lambda c,i: L+c*CW+(CW-i.width)//2
S.paste(ground,(L,y,W-L,y+RH-8)); d.text((L+12,y+8),'design picture, from our own words',font=F(25),fill=(25,25,25))
for c,(p,k,a,b) in enumerate(C):
    if k: i=fit(Image.open(f'cut/{k}_main.png'),CW-50,RH-80); S.paste(i,(cen(c,i),y+RH-26-i.height),i)
    else: d.multiline_text((L+c*CW+CW//2,y+RH//2),'(no picture: old model)' if c==0 else '(no picture of its own: put together\nroughly from the drafts of A and B)',font=F(25,False),fill=(50,50,50),anchor='mm',align='center')
y+=RH
for n,t in (('front','model draft, front (all five drawn with the same longest side, 8.6 m; A to D stand 6.7 to 8 m high with star, chimneys or stakes)'),('back','model draft, back'),('above','model draft from above, 45 degrees like the game camera')):
    S.paste(ground,(L,y,W-L,y+RH-8))
    for c,(p,*_) in enumerate(C):
        i=Image.open(f't/{p}_{n}.png'); i=sm(i.crop(i.getbbox()),.62 if n!='above' else .59); S.paste(i,(cen(c,i),y+RH-26-i.height),i)
    d.text((L+12,y+8),t,font=F(25),fill=(25,25,25)); y+=RH
for m in (0,1):
    S.paste((140,140,140) if m==0 else (62,60,57),(L,y,W-L,y+OH-8))
    for c,(p,*_) in enumerate(C):
        i=Image.open(f't/{p}_above.png'); i=sm(i.crop(i.getbbox()),GAME/PX)
        if m==0: a=i.getchannel('A').point(lambda v:255 if v>=110 else 0); i=Image.merge('RGBA',(*[Image.new('L',i.size,0)]*3,a)); print(p,i.size)
        b=i.resize((i.width*2,i.height*2),Image.NEAREST); S.paste(b,(L+c*CW+20,y+OH-24-b.height),b); S.paste(i,(L+c*CW+CW-i.width-14,y+OH-24-i.height),i)
    d.text((L+12,y+8),('outline alone: ' if m==0 else 'colours on dark ground: ')+'small = real size in the normal game camera (1920 x 1080), large = the same twice as big',font=F(25),fill=(20,20,20) if m==0 else 'white'); y+=OH
for j,(t,f,col) in enumerate((("My pick is D. The fire is the strongest mark on dark ground, the star the clearest outline, and the daemon head makes the gun part of the beast. A alone has a plain front, B alone a dull turret.",F(29),gold),
    ("C is the weakest: with tusks and a knight's helmet it looks like a war elephant, and the stakes thin out at game size.",F(25,False),'white'),
    ("The daemon head of A and D has hollow eye sockets, no eyes. They can be closed with iron plates if they bother you.",F(25,False),'white'),
    ("Put right when it is built, whichever you choose: claws are as bright as chrome (dark scraped steel), armour bluish (black), B's left turret horn a stump, hard cuts in D. All have six legs, two claws, a turret, a flame nozzle.",F(25,False),'white'),
    ("Today's model is drawn in idle, the drafts stand still. Pictures and models come from our own descriptions only; no outside picture went in. Tripo: 90 credits by the price table plus textures; pictures 0.42 dollars.",F(25,False),dim))): d.text((L,y+18+j*56),t,font=f,fill=col)
S.save('sheet_design.jpg',quality=90); print(S.size)
