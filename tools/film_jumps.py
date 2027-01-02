#!/usr/bin/python3
"""jumps.py <film.mp4>...   frames that jump away and back (test of mot4.py for whole films): whole picture, and tile by tile (16x9) so a single building counts"""
import subprocess, sys, numpy as np
W,H=640,360
for p in sys.argv[1:]:
    ff=subprocess.Popen(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
    last=[]; n=0; cuts=[]; hits=[]; whole=[]
    def tiles(a): return a[:,:].reshape(9,40,16,40).mean((1,3))
    while True:
        b=ff.stdout.read(W*H)
        if len(b)<W*H: break
        f=np.frombuffer(b,np.uint8).reshape(H,W).astype(np.float32); f[:30,:260]=0; n+=1
        if last and abs(f-last[-1][1]).mean()<.15: continue      # the same picture again
        last.append((n/24,f))
        if len(last)<3: continue
        last=last[-3:]; (ta,a),(t,m),(tc,c)=last
        d1,d2,bk=abs(m-a),abs(m-c),abs(c-a)
        if d1.mean()>18: cuts.append(round(t,1))
        out=min(d1.mean(),d2.mean())
        if out>4 and out>2.5*bk.mean(): whole.append((round(t,2),round(float(out),1)))
        o=np.minimum(tiles(d1),tiles(d2)); k=tiles(bk); q=(o>9)&(o>2.5*k)
        if q.any(): hits.append((round(t,2),int(q.sum()),round(float(o[q].max()),1),tuple(int(v) for v in np.argwhere(q)[0])))
    print(p.split('/')[-1],n,'frames, cuts',len(cuts),'| whole picture:',whole,'| tiles:',hits,flush=True)
