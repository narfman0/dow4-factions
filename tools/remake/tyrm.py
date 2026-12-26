import gzip,struct,sys,numpy as np
def load(p):
    b=gzip.open(p).read(); o=[8]
    def u(f):
        v=struct.unpack_from('<'+f,b,o[0]); o[0]+=struct.calcsize('<'+f); return v
    def st(): n=u('H')[0]; s=b[o[0]:o[0]+n].decode(); o[0]+=n; return s
    J=[]
    for _ in range(u('I')[0]): J.append((st(),)+u('i10f'))
    for _ in range(u('I')[0]): st(); n=u('I')[0]; o[0]+=n
    n=u('I')[0]; P=np.frombuffer(b,'<f4',3*n,o[0]).reshape(-1,3); o[0]+=12*n+12*n+8*n
    JI=np.frombuffer(b,'<u2',4*n,o[0]).reshape(-1,4); o[0]+=8*n; W=np.frombuffer(b,'<f4',4*n,o[0]).reshape(-1,4); o[0]+=16*n
    B=np.frombuffer(b,'<f4',16*len(J),o[0]).reshape(-1,4,4).transpose(0,2,1); o[0]+=64*len(J)
    for _ in range(u('I')[0]): _,k=u('iI'); o[0]+=4*k
    u('6f'); C={}
    for _ in range(u('I')[0]):
        s=st(); fps,nf,lp=u('fIB'); C[s]=np.frombuffer(b,'<f4',nf*len(J)*10,o[0]).reshape(nf,len(J),10); o[0]+=nf*len(J)*40
    return J,P,JI,W,B,C
def M(t):
    x,y,z,w=t[3:7]; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); m=np.eye(4); m[:3,:3]=R*t[7:10]; m[:3,3]=t[:3]; return m
def pose(d,fr,yaw=None):
    J,P,JI,W,B,C=d; G=[]
    for i,j in enumerate(J):
        m=M(fr[i]); 
        if yaw and j[0]==yaw: a=np.eye(4); a[0,0]=a[2,2]=0; a[0,2]=1; a[2,0]=-1; m=m@a
        G.append(m if j[1]<0 else G[j[1]]@m)
    S=np.array([g@b for g,b in zip(G,B)]); H=np.c_[P,np.ones(len(P))]
    return sum((np.einsum('nij,nj->ni',S[JI[:,k]],H)*W[:,k:k+1]) for k in range(4))[:,:3],{j[0]:g for j,g in zip(J,G)}
for p in sys.argv[1:]:
    d=load(p); J,P,JI,W,B,C=d
    print(p,len(J),'joints',len(P),'verts',{k:v.shape[0] for k,v in C.items()})
    for c,f in C.items():
        for k in (0,len(f)//2): v,G=pose(d,f[k]); print('  ',c,k,v.min(0).round(2),v.max(0).round(2),'aim at',G['aim_horizontal_main'][:3,3].round(2),'axis y',G['aim_horizontal_main'][:3,1].round(2))
