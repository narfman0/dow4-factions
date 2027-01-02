# every remake: texture overlap, inside-out parts, clips against the mapping, movement per clip through the game's format, guns turned 90 degrees
import sys,os,glob,json,re,subprocess
import numpy as np
ONLY=sys.argv[1:]     # audit.py [race | race/model]...   default: every remake
C=os.path.expanduser('~/.cache/dow4-remake/'); TMP=C+f'audit{os.getpid()}.tyrm'; WS=(os.environ.get('DOW4_WS') or os.path.expanduser('~/workspace')).rstrip('/')+'/'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tyrm.py")).read().split("for p in sys.argv")[0])
sys.path.insert(0,'tools'); import surface_glb
def overlap(g):
    p=g.j['meshes'][0]['primitives'][0]; uv=np.asarray(g.acc(p['attributes']['TEXCOORD_0']),float); I=np.asarray(g.acc(p['indices'])).reshape(-1,3); t=uv[I]*1024
    hit=np.zeros((1024,1024),np.uint8)
    for q in t:
        a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1: continue
        lo=np.clip(np.floor(q.min(0)).astype(int),0,1023); hi=np.clip(np.ceil(q.max(0)).astype(int),0,1023)
        y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]+.5
        u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d; v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d
        hit[lo[1]:hi[1]+1,lo[0]:hi[0]+1]+=((u>.03)&(v>.03)&(u+v<.97)).astype(np.uint8)
    return 100*(hit>1).sum()/max((hit>0).sum(),1)
def inside_out(g):
    p=g.j['meshes'][0]['primitives'][0]; P=np.asarray(g.acc(p['attributes']['POSITION']),float); I=np.asarray(g.acc(p['indices'])).reshape(-1,3)
    k,inv=np.unique(P.round(4),axis=0,return_inverse=True); F=inv.reshape(-1)[I]; par=np.arange(len(k))
    while True:
        m=par[F].min(1); n=par.copy()
        for i in range(3): np.minimum.at(n,F[:,i],m)
        n=n[n]
        if (n==par).all(): break
        par=n
    c=par[F[:,0]]; A,B,D=k[F[:,0]],k[F[:,1]],k[F[:,2]]
    vol=np.bincount(c,np.einsum('ij,ij->i',A,np.cross(B,D))/6,len(k)); ar=np.bincount(c,np.linalg.norm(np.cross(B-A,D-A),axis=1)/2,len(k))
    e=np.sort(np.c_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]].reshape(-1,2),axis=1); _,ei,cn=np.unique(e,axis=0,return_inverse=True,return_counts=True)
    op=np.bincount(np.repeat(c,3),(cn[ei.reshape(-1)]!=2).astype(float),len(k))
    bad=np.nonzero((vol<-1e-4)&(op==0))[0]; return len(bad),100*ar[bad].sum()/ar.sum()
for j in sorted(glob.glob(WS+'dow4-*/out/remake/*/report.json')):
    d=os.path.dirname(j); m=os.path.basename(d); race=j[len(WS):].split('/')[0][5:]
    if ONLY and race not in ONLY and race+'/'+m not in ONLY: continue
    mp=json.loads(re.sub(r'^\s*//.*$','',open(f'{WS}dow4-{race}/pack/mapping.json').read(),flags=re.M))['models'][m]
    want=[c for k in ('idle','fire','move','melee','die') for c in mp.get(k,[])]; g=surface_glb.Glb(f'{d}/{m}.glb'); have=[a.get('name') for a in g.j.get('animations',[])]
    bad,ba=inside_out(g); line=f"{race:11} {m.removeprefix('bld_'):18} overlap {overlap(g):.2f}% inside-out {bad} ({ba:.2f}%)"
    if have:
        subprocess.run(['/usr/bin/python3','tools/glb2tyrm.py',f'{d}/{m}.glb',TMP],capture_output=True); T=load(TMP)
        for c,f in T[5].items():
            V=[pose(T,x)[0] for x in f[::max(1,len(f)//24)]]; st=max(np.abs(b-a).max() for a,b in zip(V,V[1:])) if len(V)>1 else 0
            Q=f[:,:,3:7]; dots=np.abs((Q[1:]*Q[:-1]).sum(-1)); jump=np.degrees(2*np.arccos(np.clip(dots,0,1))).max() if len(f)>1 else 0
            line+=f" | {c}: moves {max(np.abs(v-V[0]).max() for v in V):.2f} m, max turn/frame {jump:.1f}, loop gap {np.abs(V[0]-pose(T,f[-1])[0]).max():.2f}"
        for a in mp.get('aim',[]):
            c0=next((v for c,v in T[5].items() if c in mp.get('fire',[])),next(iter(T[5].values())))[0]; r,_=pose(T,c0,None); q,_=pose(T,c0,a['yaw']); s=np.abs(q-r).max(1)>.01; line+=f" | aim {a['yaw']}: {100*s.mean():.0f}% of vertices turn, z {q[s,1].min():.2f}..{q[s,1].max():.2f}"
    miss=[c for c in want if c not in have]; print(line,'| mapping clips missing:',miss or 'none',flush=True)
if os.path.exists(TMP): os.remove(TMP)
