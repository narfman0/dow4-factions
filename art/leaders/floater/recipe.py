"""Placeholder: a capsule on every bone, to prove the path from recipe to clips."""
from leader import K, Leader


def build(fast):
    R = Leader("floater"); g = K.flat("grey", (.18, .17, .16)); p = K.Part("body")
    for b, (h, t) in R.J.items():
        if R.len(b) > .02: p.add(K.tube([h, R.at(b, .5), t], max(.02, R.len(b) * .16), n=12), g, bone=b)
    p.object(R.arm)
    return R
