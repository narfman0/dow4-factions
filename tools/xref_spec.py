#!/usr/bin/env python3
"""--xref argument for tools/ua_convert.py: which animations a model borrows and from which files.

usage: xref_spec.py OUT_DIR MODEL_REL     (OUT_DIR = out/ua-survey, MODEL_REL like
       art/ebps/races/sisters/troops/battle_sister_rt2.whm; needs xrefs.json and probe/ from the survey)
Prints "src.whm=anim,anim;src2.whm=..." (empty when the model borrows nothing).
"""
import json
import pathlib
import sys

out = pathlib.Path(sys.argv[1])
rel = sys.argv[2].lower()
xr = json.loads((out / 'xrefs.json').read_text()).get(rel) or {}
files = {}
for f in (out / 'probe').glob('*.json'):
    d = json.loads(f.read_text())
    files[d['whm'].lower().split('/art/ebps/')[-1]] = d['whm']
parts = []
for src, anims in xr.items():
    whm = files.get(src.split('art/ebps/')[-1] + '.whm')
    if whm:
        parts.append(whm + '=' + ','.join(dict.fromkeys(anims)))
print(';'.join(parts))
