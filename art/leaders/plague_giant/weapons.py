#!/usr/bin/python3
"""The weapons of the kit: every object of a .3mf in place, one after the other.   weapons.py <file.3mf> <out.npz>      v, f, sizes = (vertices, faces) of each object"""
import re, sys, zipfile
import numpy as np
m = zipfile.ZipFile(sys.argv[1]).read("3D/3dmodel.model").decode(); V, F, S, n = [], [], [], 0
for o in re.findall(r"<object .*?</object>", m, re.S):
    v = np.array([[float(x) for x in t] for t in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', o)])
    if len(v): t = np.array([[int(x) for x in q] for q in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', o)]); S.append((len(v), len(t))); V.append(v); F.append(t + n); n += len(v)
np.savez(sys.argv[2], v=np.concatenate(V).astype(np.float32), f=np.concatenate(F).astype(np.int32), sizes=np.array(S)); print(len(S), "objects")
