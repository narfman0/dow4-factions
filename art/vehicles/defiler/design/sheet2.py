"""The Defiler's second sheet: today's model, the new draft as it came, the draft with its paint put right by rule -> sheet2.jpg.
Run in the work folder's design3/ (cut/ from cut.py, t/dj_* from views.py, t/dk_* from repaint.py; today's model ../design/t/now_*)."""
from PIL import Image,ImageDraw,ImageFont
FB='/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-%s.otf'; F=lambda s,b=True: ImageFont.truetype(FB%('Bold' if b else 'Medium'),s)
CW=1000; L=40; W=L*2+3*CW; RH=760; OH=600; PH=1180; TOP=110; GAME=24.6; PX=100; gold=(236,200,110); dim=(190,186,180); ground=(150,160,166)
C=[('../design/t/now','In the pack now','borrowed model'),('t/dj','New draft as it came','four legs, two claws; paint too pale and bluish'),('t/dk','New draft, paint put right','same model: iron dark, souls glowing; rough, not final')]
H=TOP+PH+130+3*RH+2*OH+190; S=Image.new('RGB',(W,H),(30,28,27)); d=ImageDraw.Draw(S); cen=lambda c,i: L+c*CW+(CW-i.width)//2
def fit(i,w,h): k=min(w/i.width,h/i.height); return i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS)
def sm(i,k): return i.convert('RGBa').resize((round(i.width*k),round(i.height*k)),Image.LANCZOS).convert('RGBA')
d.text((L,28),'Defiler, third round: the prisoner, now a war machine with a turret. Look only: no skeleton, no movement yet.',font=F(44),fill='white')
S.paste(ground,(L,TOP,W-L,TOP+PH)); N='cut/j_souls_break_out_'
i=fit(Image.open(N+'main.png'),1850,PH-90); S.paste(i,(L+40,TOP+70),i)
for n,y in (('back',20),('above',590)): i=fit(Image.open(N+n+'.png'),950,540); S.paste(i,(W-L-980,TOP+y+20),i)
d.text((L+12,TOP+10),'design picture, from our own words',font=F(28),fill=(25,25,25)); y=TOP+PH+10
for c,(p,a,b) in enumerate(C): d.text((L+c*CW+12,y+8),a,font=F(36),fill='white' if c==0 else gold); d.text((L+c*CW+12,y+62),b,font=F(28,False),fill=dim)
y+=120
for n,t in (('front','model, front (all drawn 8.6 m on the longest side)'),('back','model, back'),('above','model from above, 45 degrees like the game camera')):
    S.paste(ground,(L,y,W-L,y+RH-8))
    for c,(p,*_) in enumerate(C): i=Image.open(f'{p}_{n}.png'); i=sm(i.crop(i.getbbox()),.92 if n!='above' else .78); S.paste(i,(cen(c,i),y+RH-24-i.height),i); print(p,n,i.size)
    d.text((L+12,y+8),t,font=F(28),fill=(25,25,25)); y+=RH
for m in (0,1):
    S.paste((140,140,140) if m==0 else (62,60,57),(L,y,W-L,y+OH-8))
    for c,(p,*_) in enumerate(C):
        i=Image.open(f'{p}_above.png'); i=sm(i.crop(i.getbbox()),GAME/PX)
        if m==0: a=i.getchannel('A').point(lambda v:255 if v>=110 else 0); i=Image.merge('RGBA',(*[Image.new('L',i.size,0)]*3,a)); print(p,i.size)
        b=i.resize((i.width*2,i.height*2),Image.NEAREST); S.paste(b,(L+c*CW+40,y+OH-24-b.height),b); S.paste(i,(L+c*CW+CW-i.width-40,y+OH-24-i.height),i)
    d.text((L+12,y+8),('outline alone: ' if m==0 else 'colours on dark ground: ')+'small = real size in the normal game camera (1920 x 1080), large = the same twice as big',font=F(28),fill=(20,20,20) if m==0 else 'white'); y+=OH
for j,(t,f,col) in enumerate((('To put right in the build: lumpy belly, plain rear, small red eyes of the beast on the gun; worn edges and old gold must come back, or it drowns on dark ground.',F(30),'white'),
    ("Made from our own descriptions only; no outside picture went in. Pictures 0.28 dollars, one Tripo draft (about 30 credits by the price table, plus textures).",F(26,False),dim))): d.text((L,y+22+j*62),t,font=f,fill=col)
S.save('sheet2.jpg',quality=90); print(S.size)
