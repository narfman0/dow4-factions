#!/usr/bin/python3
"""bought_film.py <out dir> <run dir>[:scene,scene...] ...   (/usr/bin/python3: needs Pillow; ffmpeg for the video)

The scenes of [Test] UnitFilm with "bought" (an upgrade as a player buys it: before, after, walk, fight) -> film.mp4 with captions, sheet<N>.jpg
(eight pictures a scene) and index.txt. Several runs: their scenes one after the other, ":3,7" = only these scenes of that run."""
import glob,os,re,subprocess,sys,zlib
from PIL import Image,ImageDraw,ImageFont
out=sys.argv[1]; os.makedirs(out,exist_ok=True); F=lambda s: ImageFont.truetype('/usr/share/fonts/open-sans/OpenSans-Bold.ttf',s)
sc=[]; NAMES={}
for a in sys.argv[2:]:
    run,_,only=a.partition(":"); d=run+"/factions" if os.path.isdir(run+"/factions") else run; log=open(d+"/factions.log",encoding="utf-8",errors="replace").read()
    for l in open(d+"/lockeys.tsv",encoding="utf-8",errors="replace"):
        c=l.rstrip("\r\n").split("\t")
        if len(c)>1: NAMES.setdefault(c[0],c[1])
    for m in re.finditer(r"unit film (\d+) bought: unit #\d+ (\S+), (\S+): (\S+) > (\S+)",log):
        n=int(m[1])
        if only and str(n) not in only.split(","): continue
        ph=[(x[1],int(x[2])) for x in re.finditer(rf"unit film {n:02d} bought (\w+): \S+ at (\d+) ms",log)]
        fr=sorted((int(p.rsplit("_",1)[1][:-5]),p) for p in glob.glob(f"{d}/uf_{n:02d}_bought_*.rgbz"))
        if fr: sc.append(dict(title=f"{NAMES.get(m[2]+'_name',m[2])}: {NAMES.get(m[3]+'_name',m[3])}",ph=ph,fr=fr))
load=lambda p: Image.frombytes("RGB",(1280,720),zlib.decompress(open(p,"rb").read())).transpose(Image.FLIP_TOP_BOTTOM)
ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r","24","-i","-","-c:v","libx264","-crf","25","-preset","fast","-pix_fmt","yuv420p","-movflags","+faststart",out+"/film.mp4"],stdin=subprocess.PIPE)
t=0; idx=[]; rows=[]; W=dict(before="before",after="after the purchase",walk="walking",fight="fighting")
for s in sc:
    l=s["fr"]; end=l[-1][0]; cnt=int(end/1000*24); k=0; last=None; idx.append(f"{t//60}:{t%60:02d} {s['title']}")
    at=lambda ms: next((n for n,m in reversed(s["ph"]) if m<=ms+60),"before")
    for i in range(cnt):
        ms=i*1000/24
        while k+1<len(l) and l[k+1][0]<=ms: k+=1
        if last!=(k,at(ms)):
            last=(k,at(ms)); im=load(l[k][1]); d=ImageDraw.Draw(im); d.text((24,18),s["title"],font=F(30),fill="white",stroke_width=3,stroke_fill="black"); d.text((24,60),W[at(ms)],font=F(24),fill=(255,190,90),stroke_width=3,stroke_fill="black"); buf=im.tobytes()
        ff.stdin.write(buf)
    t+=cnt//24; P=dict(s["ph"]); g=lambda x: min(l,key=lambda q:abs(q[0]-x))[1]
    rows.append((s["title"],[g(P.get("before",0)+900),g(P.get("after",0)+1200),g(P.get("walk",0)+1700),g(P.get("walk",0)+3600),g(P.get("fight",0)+2500),g(P.get("fight",0)+4500),g(P.get("fight",0)+6500),g(P.get("fight",0)+9000)]))
ff.stdin.close(); ff.wait(); open(out+"/index.txt","w").write("\n".join(idx)+"\n"); print("\n".join(idx))
for p in range(0,len(rows),4):
    q=Image.new("RGB",(4*480,len(rows[p:p+4])*2*270)); d=ImageDraw.Draw(q)
    for y,(n,ps) in enumerate(rows[p:p+4]):
        for x,f in enumerate(ps): q.paste(load(f).resize((480,270)),(x%4*480,(y*2+x//4)*270))
        d.text((8,y*540+4),n,font=F(20),fill="white",stroke_width=2,stroke_fill="black")
    q.save(f"{out}/sheet{p//4}.jpg",quality=88)
