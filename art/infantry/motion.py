"""A generated motion (tripo_text_to_motion: a GLB with a skeleton and no mesh) -> places and turns of its joints, 30 a second, Z up, facing -Y. Needs numpy only.

    motion.py <motion.glb> <strip.png> [every n-th frame]      stick figures from the front and the side: look at every motion before using it

Its rest pose is a T-pose with all turns at zero, so a joint's turn is at once the turn away from rest and goes onto our skeleton as it is."""
import json,struct,sys
import numpy as np
CT={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32}; NC={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}

def qmat(q):
    x,y,z,w=np.moveaxis(q,-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def load(p,fps=30):
    d=open(p,'rb').read(); n=struct.unpack_from('<I',d,12)[0]; j=json.loads(d[20:20+n]); b=d[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k=NC[a['type']]; return np.frombuffer(b,CT[a['componentType']],a['count']*k,o).reshape(-1,k).astype(float)
    N=j['nodes']; par=[-1]*len(N)
    for i,x in enumerate(N):
        for c in x.get('children',[]): par[c]=i
    A=j['animations'][0]; T=max(acc(s['input'])[-1,0] for s in A['samplers']); t=np.arange(0,T,1/fps); F=len(t)
    R={i:np.tile(x.get('rotation',[0,0,0,1]),(F,1)).astype(float) for i,x in enumerate(N)}; P={i:np.tile(x.get('translation',[0,0,0]),(F,1)).astype(float) for i,x in enumerate(N)}
    for c in A['channels']:
        s=A['samplers'][c['sampler']]; x=acc(s['input'])[:,0]; y=acc(s['output']).copy(); i=c['target']['node']; path=c['target']['path']
        if path=='rotation':
            for k in range(1,len(y)):
                if y[k]@y[k-1]<0: y[k]*=-1
        v=np.stack([np.interp(t,x,y[:,k]) for k in range(y.shape[1])],1)
        if path=='rotation': R[i]=v/np.linalg.norm(v,axis=1,keepdims=True)
        elif path=='translation': P[i]=v
    G,X={},{}
    for i in range(len(N)):            # parents come first in these files
        m=qmat(R[i])
        if par[i]<0: G[i],X[i]=m,P[i]
        else: p=par[i]; X[i]=X[p]+np.einsum('fij,fj->fi',G[p],P[i]); G[i]=G[p]@m
    U=np.array([[1,0,0],[0,0,-1],[0,1,0.]])   # (x,y,z) y-up -> (x,-z,y)
    names=[x.get('name') for x in N]; return names,par,{names[i]:X[i]@U.T for i in X},{names[i]:U@G[i]@U.T for i in G}
if __name__=='__main__':
    from PIL import Image,ImageDraw
    names,par,X,G=load(sys.argv[1]); F=len(X['Hips']); print(F,'frames','hips',X['Hips'][::30].round(2).tolist(),'top',X['Head'][0].round(2))
    step=int(sys.argv[3]) if len(sys.argv)>3 else 8; fr=list(range(0,F,step)); W=130; cols=14; rows=-(-len(fr)//cols); im=Image.new('RGB',(cols*W,rows*2*W),'white'); d=ImageDraw.Draw(im)
    for q,f in enumerate(fr):
        for v in (0,1):
            ox=(q%cols)*W+W//2; oy=(q//cols)*2*W+v*W+W-12; h=X['Hips'][f]
            f2=lambda p:(ox+(p[v]-h[v])*60,oy-p[2]*60)
            for i,n in enumerate(names):
                if par[i]>=0: d.line([f2(X[names[par[i]]][f]),f2(X[n][f])],fill='red' if 'Left' in n else 'blue' if 'Right' in n else 'black',width=3)
            d.line([(ox-60,oy),(ox+60,oy)],fill='grey'); d.text((ox-60,oy-W+14),f'{f} '+('front','side')[v],fill='black')
    im.save(sys.argv[2])
