"""cut.py: the three views of each design sheet, freed from the blue ground -> cut/<name>_<main|back|above>.png (clear) and cut/<name>_main_white.png for the generator"""
import numpy as np, os, sys
from PIL import Image
from scipy import ndimage as nd
os.makedirs('cut',exist_ok=True)
for f in sys.argv[1:] or ('a_star','b_furnace','c_impaler'):
    q=np.asarray(Image.open(f+'.png').convert('RGB')).astype(float); H,W,_=q.shape; bg=nd.gaussian_filter(q[:,8:20].mean(1),(30,0))[:,None,:]
    lum=q.sum(2)+1; tint=np.abs(q/lum[...,None]-bg/bg.sum(2,keepdims=True)).sum(2); like=(tint<.05)&(lum>.72*bg.sum(2)); like|=np.abs(q-bg).sum(2)<50; like|=(tint<.075)&(lum>.4*bg.sum(2))&(q[...,2]-q[...,0]>18)
    lab,n=nd.label(like); size=np.bincount(lab.ravel()); edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    ok=np.zeros(n+1,bool); ok[[i for i in range(1,n+1) if i in edge or size[i]>500]]=True; fg=nd.binary_opening(~ok[lab],iterations=2)
    lab,n=nd.label(fg,np.ones((3,3))); size=np.bincount(lab.ravel()); size[0]=0
    sl=nd.find_objects(lab); big=[i for i in np.argsort(size)[::-1] if i and min(sl[i-1][0].stop-sl[i-1][0].start,sl[i-1][1].stop-sl[i-1][1].start)>200][:3]
    main=big[0]; rest=sorted(big[1:],key=lambda i:sl[i-1][0].start); print(f,[int(size[i]) for i in big],[sl[i-1] for i in big])
    for nme,i in zip(('main','back','above'),[main]+rest):
        m=lab==i; s=sl[i-1]; cy=(s[0].start,s[0].stop); cx=(s[1].start,s[1].stop)
        for j in range(1,n+1):
            if size[j]>150 and j not in big:
                t=sl[j-1]
                if t[0].start>=cy[0]-30 and t[0].stop<=cy[1]+30 and t[1].start>=cx[0]-30 and t[1].stop<=cx[1]+30: m|=lab==j
        a=nd.gaussian_filter(nd.binary_erosion(m,iterations=1).astype(float),.8); im=Image.fromarray(np.dstack([q,a*255]).astype(np.uint8)); im=im.crop(im.getbbox() if 0 else Image.fromarray((m*255).astype(np.uint8)).getbbox()); im.save(f'cut/{f}_{nme}.png')
        if nme=='main':
            S=max(im.size)+120; w=Image.new('RGB',(S,S),'white'); w.paste(im,((S-im.width)//2,(S-im.height)//2),im); w.resize((1536,1536),Image.LANCZOS).save(f'cut/{f}_main_white.png')
