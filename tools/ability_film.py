#!/usr/bin/python3
"""ability_film.py <run dir> <out dir> [run dir with retakes]   (/usr/bin/python3: needs Pillow; ffmpeg for the video)

The ability scenes of [Test] UnitFilm -> film.mp4 (names on the picture, real time), index.txt (when each scene starts) and
sheet<N>.jpg (six pictures a scene, the seconds counted from the order). A scene of the third folder takes the place of the first
folder's scene of the same ability."""
import glob, os, re, subprocess, sys, zlib
from PIL import Image,ImageDraw,ImageFont
run,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
names={}
F=ImageFont.truetype('/usr/share/fonts/open-sans/OpenSans-Bold.ttf',30) if os.path.exists('/usr/share/fonts/open-sans/OpenSans-Bold.ttf') else ImageFont.load_default(30)
f=ImageFont.load_default(18)
log=open(run+'/factions/factions.log',encoding='utf-8',errors='replace').read()
sc={}
for m in re.finditer(r'unit film (\d+) ability: unit #\d+ (\S+), model (\S+), (\S+) > (\S+),',log): sc[int(m[1])]=dict(unit=m[2],model=m[3],ab=m[4],to=m[5])
for m in re.finditer(r'unit film (\d+): USED \S+ at (\d+) ms',log): sc[int(m[1])]['used']=int(m[2])
fr={}
for p in glob.glob(run+'/factions/uf_*_ability_*.rgbz'):
    m=re.search(r'uf_(\d+)_ability_(\d+)\.rgbz',p); fr.setdefault(int(m[1]),[]).append((int(m[2]),p))
for l in open(run+'/factions/lockeys.tsv',encoding='utf-8',errors='replace'):
    c=l.rstrip('\r\n').split('\t')
    if len(c)>1: names.setdefault(c[0],c[1])
if len(sys.argv)>3:      # retakes: another run's first scene of the same ability takes the place
    run2=sys.argv[3]; log2=open(run2+'/factions/factions.log',encoding='utf-8',errors='replace').read(); seen=set()
    for m in re.finditer(r'unit film (\d+) ability: unit #\d+ (\S+), model (\S+), (\S+) > (\S+),',log2):
        if m[4] in seen: continue
        seen.add(m[4]); n=next(k for k in sc if sc[k]['ab']==m[4]); u=re.search(r'unit film '+m[1]+r': USED \S+ at (\d+) ms',log2)
        sc[n]['used']=int(u[1]); fr[n]=[(int(q.rsplit('_',1)[1][:-5]),q) for q in glob.glob(run2+f'/factions/uf_{m[1]}_ability_*.rgbz')]
load=lambda p: Image.frombytes('RGB',(1280,720),zlib.decompress(open(p,'rb').read())).transpose(Image.FLIP_TOP_BOTTOM)
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','24','-preset','fast','-pix_fmt','yuv420p',out+'/film.mp4'],stdin=subprocess.PIPE)
rows=[]; t=0; index=[]
for n in sorted(fr):
    s=sc[n]; l=sorted(fr[n]); title=names.get('tooltip_'+s['ab']+'_title',s['ab']); who=names.get(s['unit']+'_name',s['unit']); used=s.get('used')
    index.append(f"{t//60}:{t%60:02d} {n:02d} {who}: {title}"); end=l[-1][0]; k=0; count=int(end/1000*24); last=None; img=None
    for i in range(count):
        ms=i*1000/24
        while k+1<len(l) and l[k+1][0]<=ms: k+=1
        if k!=last:
            img=load(l[k][1]); d=ImageDraw.Draw(img); d.text((24,20),f'{who}: {title}',font=F,fill='white',stroke_width=3,stroke_fill='black')
            if used and ms>=used: d.text((24,62),'ordered',font=F,fill=(255,210,80),stroke_width=3,stroke_fill='black')
            last=k
        ff.stdin.write(img.tobytes())
    t+=count//24
    u=used or 1000
    rows.append((f'{n:02d} {who}: {title}',[min(l,key=lambda x:abs(x[0]-u-dt)) for dt in ((-300,400,1100,2200,4000,7000) if used else (0,5000,10000,15000,20000,26000))],u))
ff.stdin.close(); ff.wait(); open(out+'/index.txt','w').write('\n'.join(index)+'\n'); print('\n'.join(index))
for p in range(0,len(rows),5):
    part=rows[p:p+5]; S=Image.new('RGB',(6*426,len(part)*240)); d=ImageDraw.Draw(S)
    for y,(tt,ps,u) in enumerate(part):
        for x,(ms,q) in enumerate(ps): S.paste(load(q).resize((426,240)),(x*426,y*240)); d.text((x*426+4,y*240+216),f'{(ms-u)/1000:+.1f}s',font=f,fill='yellow',stroke_width=2,stroke_fill='black')
        d.text((4,y*240+2),tt,font=f,fill='white',stroke_width=2,stroke_fill='black')
    S.save(f'{out}/sheet{p//5}.jpg',quality=88)
