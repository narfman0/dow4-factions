"""turns.py <pack repo> <model> ... : the largest turn of a joint within one frame, clip by clip (only what is over 28 degrees, or 18 more than the frame before): finds arms that roll over and knees that flip"""
import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','tools')); import leg_speed as L, numpy as np
for m in sys.argv[2:]:
    names,par,h,clips=L.load(f'{sys.argv[1]}/out/models/{m}.tyrm')[:4]
    for c,(fps,a) in clips.items():
        q=a[:,:,3:7]; q=q/np.linalg.norm(q,axis=2,keepdims=True); ang=np.degrees(2*np.arccos(np.abs((q[1:]*q[:-1]).sum(2)).clip(0,1))); acc=np.abs(np.diff(ang,axis=0))
        for j in np.nonzero((ang.max(0)>28)|(acc.max(0)>18))[0]: print(m,c,names[j],'%.0f at %d, jump %.0f at %d'%(ang[:,j].max(),ang[:,j].argmax(),acc[:,j].max(),acc[:,j].argmax()))
