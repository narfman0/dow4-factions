# The Furnace Arena, the World Eaters' sacrificial building: a horned skull of iron over a furnace, lava runs out of its jaws into a ring (generated with Tripo from our own description).
# 1.74 high without the smoke, faces -Y; R and L are its own right (-X) and left. Every piece hangs on the root, so that it can be built and fall by itself. What the fire needs comes on top:
# lava (the bright skin over the crust in the ring), stream (what runs over the jaw), throat (the glow in the maw), cloR cloL (the cloth of the two banners).
PIECES = ["base", "lowR", "lowL", "topR", "topL", "pilR", "pilL", "jaw", "skull", "hornR", "hornL", "banR", "banL", "chimA", "chimB", "stream"]
_up = lambda p, d=(0, 0, .15): (p, tuple(a + b for a, b in zip(p, d)))
J = {"root": _up((0, 0, 0)), "base": _up((0, 0, 0)), "jaw": ((0, -.14, .52), (0, -.40, .48)), "skull": ((0, .02, 1.10), (0, -.30, 1.05)), "chimA": _up((-.08, .10, 1.40)), "chimB": _up((.19, .10, 1.40)),
     "stream": _up((0, -.39, .50), (0, 0, -.25)), "lava": _up((0, -.45, .19)), "throat": _up((0, .03, .62))}
for s, k in (("R", -1), ("L", 1)):
    J.update({"low" + s: _up((k * .24, .20, .44)), "top" + s: _up((k * .24, .20, 1.0)), "pil" + s: _up((k * .40, -.15, .59)), "horn" + s: ((k * .31, 0, 1.15), (k * .68, 0, 1.45)), "ban" + s: _up((k * .70, -.04, .40)), "clo" + s: ((k * .70, -.04, .97), (k * .70, -.04, .50))})
PAR = {b: None if b == "root" else "root" for b in J}; PAR["cloR"], PAR["cloL"] = "banR", "banL"
ORG_RIG, K_RIG = [0, 0, 0], 1.0
