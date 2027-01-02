"""The army colour zones (tools/paint_zones.py) of several buildings in ONE Blender.   blender -b --python zones_batch.py -- <model.blend> <out.png> <size> <zones.json> ..."""
import os
import sys

import bpy

A = sys.argv[sys.argv.index("--") + 1:]
script = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paint_zones.py")
for i in range(0, len(A), 4):
    bpy.ops.wm.open_mainfile(filepath=A[i])
    sys.argv = ["blender", "--"] + A[i + 1:i + 4]
    exec(compile(open(script).read(), script, "exec"), {"__name__": "__main__", "__file__": script})
