# The Rotting Belfry, the Death Guard's sacrificial building (draft 1, "The Crooked Finger"). One unit = 6 m; the tower stands at -X and bends to +X over the pit.
# st0..st5 = storeys, roof; hangX swings where the bell's chain is fixed, bellX at the crown, clapX its clapper, strX the water off it (A largest); props, stay = chain;
# rim, water (dark, always there), glow (its bright heart, comes up through it), drop1/2. Everything hangs on the root, so that it can be built and fall piece by piece.
import math
AX = [(-.98, .16, 0), (-.98, .14, .55), (-.80, .09, 1.15), (-.42, .04, 1.70), (.10, 0, 2.04)]; WIDTHS = [.33, .27, .22, .18, .16]; LEVELS = 7
def _cat(P, q):
    n = len(P) - 1; x = min(max(q, 0), 1) * n; i = min(int(x), n - 1); u = x - i; p = lambda k: [2 * a - b for a, b in zip(P[0], P[1])] if k < 0 else [2 * a - b for a, b in zip(P[n], P[n - 1])] if k > n else P[k]; a, b, c, d = (p(k) for k in (i - 1, i, i + 1, i + 2))
    return tuple(.5 * (2 * b_ + (c_ - a_) * u + (2 * a_ - 5 * b_ + 4 * c_ - d_) * u * u + (3 * b_ - a_ - 3 * c_ + d_) * u ** 3) for a_, b_, c_, d_ in zip(a, b, c, d))
C = [_cat(AX, i / (LEVELS - 1)) for i in range(LEVELS)]; _up = lambda p, d=(0, 0, .15): (p, tuple(a + b for a, b in zip(p, d)))
add = lambda p, d: tuple(a + b for a, b in zip(p, d))
#            where the chain is fixed        its length  radius  tilt
BELLS = {"A": (add(C[6], (.20, -.02, -.10)), .22, .31, 5), "B": (add(C[4], (.09, -.46, .04)), .12, .20, -4), "C": (add(C[3], (-.55, -.09, .08)), .10, .145, 3)}
PIT_R, RIM, LOW, HIGH = .95, .17, .070, .150      # pit: radius, height of the rim, water at the start and with the meter full
J = {"root": _up((0, 0, 0)), "rim": _up((0, 0, 0)), "water": _up((0, 0, LOW)), "glow": _up((0, 0, LOW)), "roof": (C[6], add(C[6], (.3, 0, .1))), "propA": _up((-1.62, .30, 0)), "propB": _up((-1.50, -.32, 0)), "stay": _up(C[6]), "drop1": _up((0, 0, 1.0)), "drop2": _up((0, 0, 1.0))}
for i in range(LEVELS - 1): J["st%d" % i] = (C[i], C[i + 1])
for k, (at, drop, R, tilt) in BELLS.items(): t = add(at, (0, 0, -drop)); J.update({"hang" + k: (at, t), "bell" + k: _up(t, (0, 0, -R)), "clap" + k: _up(add(t, (0, 0, -.09 * R)), (0, 0, -R)), "str" + k: _up(add(t, (0, 0, -1.5 * R)), (0, 0, -.1))})
PAR = {b: None if b == "root" else "root" for b in J}
# (all on the root: anim.py works the places out, so that a bell can fall without its chain)
ORG_RIG, K_RIG = [-.24, 0, 0], 1.0               # the middle of tower and pit together comes to the building's own middle
