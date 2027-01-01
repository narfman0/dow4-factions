#!/usr/bin/python3
"""film_beside.py <run old> <run new> <out.mp4> name=caption[@a-b] ...   the same scenes of two runs (tools/work_test.sh film) side by side, 1920x540. env OLD, NEW: what stands on each half"""
import glob,os,re,subprocess,sys,zlib
from PIL import Image,ImageDraw,ImageFont
F=lambda s: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf",s)
def frames(run):
    by={}
    for p in glob.glob(run+"/factions/uf_*.rgbz"):
        _,n,name,ms=os.path.basename(p)[:-5].split("_"); by.setdefault(name,[]).append((int(ms),p))
    return {k:sorted(v) for k,v in by.items()}
o,n=frames(sys.argv[1]),frames(sys.argv[2]); out=sys.argv[3]
ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x540","-r","24","-i","-","-c:v","libx264","-crf","21","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
load=lambda p: Image.frombytes("RGB",(1280,720),zlib.decompress(open(p,"rb").read())).transpose(Image.FLIP_TOP_BOTTOM)
tot=0
for a in sys.argv[4:]:
    m=re.fullmatch(r"([\w-]+)=([^@]*)(?:@([\d.]+)-([\d.]+))?",a); name,cap=m[1],m[2]; t0,t1=float(m[3] or 0),float(m[4] or 1e9)
    A,B=o[name],n[name]; end=min(t1,(A[-1][0]-A[0][0])/1000,(B[-1][0]-B[0][0])/1000); c=int((end-t0)*24); i=j=0
    print(f"{tot/24:6.1f} s {name} {c/24:.1f} s"); tot+=c
    for k in range(c):
        ms=(t0+k/24)*1000
        while i+1<len(A) and A[i+1][0]-A[0][0]<=ms: i+=1
        while j+1<len(B) and B[j+1][0]-B[0][0]<=ms: j+=1
        im=Image.new("RGB",(1920,540))
        for x,p,t in ((0,A[i][1],os.environ.get("OLD","before")),(960,B[j][1],os.environ.get("NEW","new"))):
            im.paste(load(p).resize((960,540),Image.LANCZOS),(x,0)); ImageDraw.Draw(im).text((x+16,10),t,font=F(24),fill="white",stroke_width=3,stroke_fill="black")
        ImageDraw.Draw(im).text((960,500),cap,font=F(24),fill="white",stroke_width=3,stroke_fill="black",anchor="ma"); ff.stdin.write(im.tobytes())
ff.stdin.close(); sys.exit(ff.wait())
