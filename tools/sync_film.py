#!/usr/bin/env python3
"""Frames of SyncFilm films side by side, cropped to the filmed unit: tools/sync_film.py out.png <run> <film>:<frame>,<frame>... ..."""
import sys,glob,os
from PIL import Image,ImageDraw,ImageOps
out=sys.argv[1]; rows=[]
run=None
for a in sys.argv[2:]:
    if ':' not in a: run=a; continue
    n,i=a.split(':'); rows.append((run,n,[int(x) for x in i.split(',')]))
C=max(len(r[2]) for r in rows); im=Image.new('RGB',(C*480,len(rows)*330))
for r,(run,n,idx) in enumerate(rows):
    f=sorted(glob.glob(os.path.expanduser(f'~/workspace/dow4-factions/out/runs/{run}/factions/film_{n}_*.jpg')))
    for k,i in enumerate(idx):
        a=Image.open(f[min(i,len(f)-1)]).crop((240,165,784,539)).resize((480,330),Image.LANCZOS); a=ImageOps.autocontrast(a,cutoff=1); ImageDraw.Draw(a).text((6,6),f'{run} {n}/{i}',fill=(255,255,0)); im.paste(a,(k*480,r*330))
im.save(out)
