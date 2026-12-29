"""What a recipe gets: the rig of its leader in metres, and the shape kit of monster-forge as K.

    from leader import K, Leader
    def build(fast):
        R = Leader("heavy")                 # R.J[bone] = (head, tail) in metres, feet on z 0, faces -Y, his left is +X
        p = K.Part("chestplate"); p.add(VF, mat, bone="chest"); p.object(R.arm)
        return R
Bone names, places and parents are fixed by skeleton.py, because the clips are written for them.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
MF = os.environ.get("MONSTER_FORGE") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "monster-forge")
sys.path.insert(0, os.path.join(MF, "tools", "build"))
import kit as K


class Leader:
    def __init__(self, name):
        ns = {}
        exec(open(os.path.join(HERE, name, "skeleton.py")).read(), ns)
        org, k = np.array(ns["ORG_RIG"], float), ns["K_RIG"]
        self.name, self.PAR, self.k, self.org = name, ns["PAR"], k, org
        self.J = {b: (self.m(a), self.m(t)) for b, (a, t) in ns["J"].items()}
        self.arm = K.armature("rig", [(b, self.PAR[b], tuple(h), tuple(t), None, True) for b, (h, t) in self.J.items()])

    def m(self, p):
        """rig units -> metres"""
        return (np.asarray(p, float) - self.org) * self.k

    def at(self, bone, t=0.0):
        """the point a share t of the way along a bone"""
        a, b = self.J[bone]
        return a + (b - a) * t

    def dir(self, bone):
        a, b = self.J[bone]
        return (b - a) / np.linalg.norm(b - a)

    def len(self, bone):
        a, b = self.J[bone]
        return float(np.linalg.norm(b - a))
