"""Our own infantry skeletons, one per build of body. Units: the figure is 1.0 high in its rest pose, faces -Y, its left hand is at +X, soles on 0.

Names are those of our print-kit figures (plugin/SyncMoves.cs, `Families`), so paired moves of the game find hips, chest, arms and legs without a change to the plugin.
Rest pose = the pose the generated model stands in. A new body of the same build only needs its joints measured (a figure file may override any of them)."""

# broad power armour: short thighs, long greaves, pauldrons, backpack
MARINE = {
    "pelvis": ((0, -.02, .50), (0, -.02, .58), None), "spine": ((0, -.02, .58), (0, -.02, .66), "pelvis"), "chest": ((0, -.02, .66), (0, -.03, .84), "spine"),
    "neck": ((0, -.035, .84), (0, -.05, .875), "chest"), "head": ((0, -.05, .875), (0, -.06, .96), "neck"),
    "uarml": ((.165, -.03, .795), (.212, -.03, .650), "chest"), "farml": ((.212, -.03, .650), (.250, -.06, .535), "uarml"), "handl": ((.250, -.06, .535), (.252, -.085, .487), "farml"),
    "padl": ((.165, -.03, .795), (.215, -.03, .86), "uarml"),
    "thighl": ((.078, -.025, .495), (.108, -.040, .320), "pelvis"), "calfl": ((.108, -.040, .320), (.125, -.015, .085), "thighl"), "footl": ((.125, -.015, .085), (.135, -.13, .03), "calfl"),
    "hipl": ((.135, -.035, .575), (.150, -.05, .45), "pelvis"),
}


def skeleton(table, **over):
    """{bone: (head, tail, parent)} with the right side mirrored, the weapon's bone in the right fist"""
    J = {**table, **over}; out = {}
    for b, (h, t, p) in J.items():
        out[b] = (tuple(h), tuple(t), p)
        if b.endswith("l") and b[:-1] + "l" in J and h[0] > 0:
            m = lambda q: (-q[0], q[1], q[2]); out[b[:-1] + "r"] = (m(h), m(t), p[:-1] + "r" if p.endswith("l") and p[:-1] in ("uarm", "farm", "thigh", "calf") else p)
    return out
