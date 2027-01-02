"""krieg_foot.py [figure ...]: figure files of the Death Korps on foot, all but the trooper himself (krieg_trooper.json): written from joints, weapons and a few words.
"bones" and "soft" (which cut part hangs where) come from parts.py --write and are kept when the file is written again; "fixed" here is the word that wins.
Places: height 1.0, facing -Y, his left at +X. Work folder of a figure: <work>/<figure>/tripo/ with body.glb (or body_slit.glb), seg.glb and the weapons."""
import json, os, re, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ""); TROOPER = json.load(open(OUT + "krieg_trooper.json"))


def joints(pelvis, spine, chest, neck, head, top, sh, el, wr, fist, hip, kn, an, toe, pad=None, py=None):
    """trunk: (y, z) from the hips up; limbs of his left side: (x, y, z)"""
    T = [(0, *q) for q in (pelvis, spine, chest, neck, head, top)]; J = {b: [list(T[i]), list(T[i + 1]), p] for i, (b, p) in enumerate((("pelvis", None), ("spine", "pelvis"), ("chest", "spine"), ("neck", "chest"), ("head", "neck")))}
    J.update(uarml=[sh, el, "chest"], farml=[el, wr, "uarml"], handl=[wr, fist, "farml"], padl=[sh, pad or [sh[0] + .05, sh[1], sh[2] + .03], "uarml"], thighl=[hip, kn, "pelvis"], calfl=[kn, an, "thighl"], footl=[an, toe, "calfl"], hipl=[[hip[0] + .03, hip[1], hip[2] + .03], [hip[0] + .06, hip[1], hip[2] - .1], "pelvis"])
    return {b: [list(h), list(t), p] for b, (h, t, p) in J.items()}


GUNS = {          # where they are held, in the file's own measure: muzzle at -X, length 1, lowest point 0
    "rifle": dict(yaw=90, length=.69, triangles=2200, grip=[.29, 0, .065], front=[-.02, 0, .10], muzzle=[-.338, 0, .133]),
    "flamer": dict(yaw=90, length=.56, triangles=2200, grip=[.325, 0, .09], front=[.025, 0, .11], muzzle=[-.5, 0, .25]),
    "hellgun": dict(yaw=90, length=.50, triangles=2000, grip=[.20, 0, .07], front=[-.17, 0, .165], muzzle=[-.5, 0, .27]),
    "plasma": dict(yaw=-90, length=.52, triangles=2400, grip=[.235, 0, .08], front=[-.17, 0, .155], muzzle=[-.5, 0, .255]),
    "launcher": dict(yaw=90, length=.50, triangles=2200, grip=[.16, 0, .07], front=[-.29, 0, .12], muzzle=[-.5, 0, .28]),
    "boltpistol": dict(yaw=90, length=.185, triangles=1000, grip=[.36, 0, .32], front=[.26, 0, .32], muzzle=[-.5, 0, .55]),
    "laspistol": dict(yaw=90, length=.20, triangles=1000, grip=[.39, 0, .30], front=[.29, 0, .30], muzzle=[-.5, 0, .51]),
    "plasmapistol": dict(yaw=-90, length=.20, triangles=1200, grip=[.36, 0, .27], front=[.26, 0, .27], muzzle=[-.5, 0, .50]),
    "chainsword": dict(yaw=90, length=.50, triangles=1500, grip=[.41, 0, .12], front=[.31, 0, .12], muzzle=[-.48, 0, .10]),
    "sabre": dict(yaw=90, length=.50, triangles=1200, grip=[.42, 0, .115], front=[.32, 0, .115], muzzle=[-.48, 0, .115]),
    "marshalsword": dict(yaw=90, length=.56, triangles=1300, grip=[.335, 0, .118], front=[.235, 0, .118], muzzle=[-.48, 0, .118]),
    "staff": dict(yaw=90, length=1.08, triangles=2200, grip=[-.04, 0, .175], front=[-.17, 0, .175], muzzle=[-.5, 0, .22]),
}
def gun(name, fist, points, top, hand="handr", **o): return dict(glb=f"tripo/{name}.glb", hand=hand, fist=fist, points=points, top=top, **{**GUNS[name], **o})
def left(q): return [-q[0], q[1], q[2]]
STEEL = dict(steel_look=[.55, .78, [1.02, 1, .96]], steel_metal=.25, steel_rough=.66)          # darker and duller than the draft: bright snow made the plates almost white
COAT = dict(style="trench", brass=1.15, leather_look=[.35, .9, [1.02, 1, .97]], **STEEL)
PLATE = {"head": .9, "padr": .8, "padl": .8, "handr": .6, "handl": .6, "footr": .4, "footl": .4}; FINE = {"head": .93, "handr": .8, "handl": .8}
BASE = dict(skeleton="MARINE", skin="one", body="tripo/body.glb", parts="tripo/seg.glb", yaw=-90, texture=2048, detail_force=1.0, soften=8, rigid=.55, stiff=PLATE, detail=FINE)
F = {}

J_ = joints
waist = lambda a, b: [["chest", "spine", [0, 0, a], [0, 0, -1], .03], ["spine", "pelvis", [0, 0, b], [0, 0, -1], .02]]
CAPE = ["cape1", "cape2", "cape3"]
F["commander"] = dict(BASE, body="tripo/body_slit.glb", title="Company Commander: combed helmet, shoulder cape, plasma pistol and sabre", 
    bones=dict(head=[20,21,22,25,28,33,34,35,38,40], chest=[6,14,23,27,36,37,39,42,43], pelvis=[5,7,16,30,31,32,41], farmr=[19], farml=[26], handr=[10], handl=[15], calfr=[11], calfl=[8], footr=[12], footl=[13]),
    mix={"29": dict(head=.5, chest=.5), "18": dict(thighl=.5, calfl=.5), "24": dict(thighr=.5, calfr=.5)}, soft={"0": ["pelvis", "thighl", "thighr"], "3": ["chest", "uarmr"], "4": ["chest", "uarml"], "9": ["uarml", "farml"], "17": ["uarmr", "farmr"]},
    bends=waist(.668, .625), cloth=dict(parts=[1, 2], top=.575, full=.40, middle=.03, calf=[.25, 0]), metres=2.15, triangles=16500, legs=[1.08, .5],
    joints=J_((0, .505), (0, .575), (0, .655), (0, .815), (-.005, .85), (-.01, .95), [.095, .01, .785], [.165, .005, .645], [.205, -.01, .525], [.207, -.018, .465], [.045, 0, .505], [.073, -.005, .238], [.078, .025, .065], [.09, -.07, .02]),
    weapon=gun("plasmapistol", [-.207, -.03, .470], [-.25, -.45, -1], [0, -1, .45]), props=[gun("sabre", [.207, -.03, .470], [.05, -.8, -.6], [0, -.6, .8], "handl")], clips="clips_officer", coat=dict(COAT, cloth=[0,1,2,3,4,9,14,17,19,26], steel=[6,18,21,22,24,25]))
F["commissar"] = dict(BASE, body="tripo/body_slit.glb", title="Commissar: high cap, leather coat, bolt pistol and chain sword", 
    bones=dict(head=[12,16,23,36,50], chest=[3,17,18,19,20,24,29,32,35,37,38,39,40,41,42,43,47,48,49,51,53], pelvis=[14,22,31,44,45,46,52], padl=[7], padr=[33], farmr=[21], farml=[28], handr=[13], handl=[15], calfr=[10], calfl=[6], footr=[11], footl=[27]),
    mix={"30": dict(padr=.6, chest=.4), "34": dict(padl=.6, chest=.4)}, soft={"26": ["chest", "padr"], "8": ["uarmr", "farmr"], "25": ["uarml", "farml"], "4": ["pelvis", "thighl", "thighr"], "5": ["pelvis", "thighr"], "9": ["pelvis", "thighl"]},
    bends=waist(.67, .625), cloth=dict(parts=[0, 1, 2], top=.555, full=.38, middle=.03, calf=[.25, 0]), metres=2.1, triangles=16500, legs=[1.08, .5],
    joints=J_((.01, .515), (.01, .585), (.01, .66), (.01, .82), (.0, .86), (-.02, .955), [.115, .02, .79], [.175, .015, .645], [.205, -.01, .53], [.215, -.02, .47], [.05, .01, .51], [.075, 0, .255], [.09, .02, .065], [.10, -.08, .02]),
    weapon=gun("boltpistol", [-.215, -.033, .475], [-.25, -.45, -1], [0, -1, .45]), props=[gun("chainsword", [.215, -.033, .475], [.05, -.8, -.6], [0, -.6, .8], "handl")], clips="clips_officer", coat=dict(COAT, leather=[0,1,3,8,17,18,21,24,25,26,28,10,6,16]))
F["marshal"] = dict(BASE, title="Krieg Marshal: death mask, spiked helmet, fur and cloak, power sword", 
    bones=dict(head=[20,33,35,36,39,40,42,44], chest=[0,3,4,23,24,37,38], pelvis=[8,18,25,27,31,32,43], padr=[30,28], padl=[19,34], uarmr=[29,41], uarml=[22], handr=[15], handl=[16], calfr=[12], calfl=[11], footr=[17], footl=[21]),
    mix={"26": dict(head=.5, chest=.5), "13": dict(thighl=.5, calfl=.5), "14": dict(thighr=.5, calfr=.5)}, soft={"5": ["uarmr", "farmr"], "6": ["uarml", "farml"], "7": ["pelvis", "thighl", "thighr"], "1": CAPE, "2": CAPE},
    bends=waist(.655, .61), cloth=dict(parts=[9, 10], top=.56, full=.38, middle=.03, calf=[.25, 0]), chains=[dict(bones=CAPE, stiff=.14, behind=.8)], metres=2.3, triangles=18500,
    joints=dict(J_((-.02, .515), (-.02, .585), (-.02, .655), (-.02, .80), (-.035, .84), (-.05, .93), [.125, -.02, .77], [.20, -.02, .635], [.235, -.05, .515], [.237, -.06, .45], [.055, -.01, .50], [.065, -.02, .28], [.07, .01, .07], [.075, -.09, .02]), cape1=[[0, .055, .72], [0, .09, .53], "chest"], cape2=[[0, .09, .53], [0, .12, .32], "cape1"], cape3=[[0, .12, .32], [0, .15, .11], "cape2"]),
    weapon=gun("boltpistol", [-.237, -.07, .455], [-.25, -.45, -1], [0, -1, .45]), props=[gun("marshalsword", [.237, -.07, .455], [.05, -.8, -.6], [0, -.6, .8], "handl")], clips="clips_officer", coat=dict(COAT, cloth=[7,9,10], steel=[4,11,12,13,14,19,20,22,28,29,30,33,34,35]))
F["astropath"] = dict(BASE, body="tripo/body_slit.glb", title="Astropath: blindfold of iron, soldier's coat over a torn robe, staff", 
    bones=dict(head=[12,16,33], chest=[0,5,6,7,11,19,30,38,44,45,46,52,53,54], pelvis=[13,23,25,34,36,42,47,48], farmr=[14], farml=[17], handr=[32], handl=[20], calfl=[21], calfr=[22], footl=[18,28,35], footr=[27,31,37]),
    mix={n: dict(chest=.7, neck=.3) for n in ("26", "40", "43", "49", "57")}, soft={"15": ["uarmr", "farmr"], "29": ["uarml", "farml"]},
    bends=waist(.655, .61), cloth=dict(parts=[1,2,3,4,8,9,10,24,39,41,50,51,55,56], top=.55, full=.36, middle=.04, calf=[.25, .35], most=.92), metres=2.1, triangles=17500,
    joints=J_((0, .525), (0, .595), (0, .665), (0, .815), (-.035, .855), (-.055, .96), [.105, 0, .775], [.175, 0, .645], [.222, -.075, .58], [.235, -.115, .545], [.05, 0, .50], [.07, 0, .265], [.085, .025, .07], [.095, -.07, .02]),
    weapon=gun("staff", [-.238, -.118, .545], [0, -.05, 1], [0, -1, 0]), clips="clips_magus", coat=dict(COAT, cloth=[2,3,4,7,9,11,14,15,17,24,29,39,41,50,51,55,56]))
G_ = J_((.01, .52), (.01, .59), (.01, .665), (.01, .82), (-.005, .855), (-.01, .96), [.115, .015, .79], [.175, .01, .655], [.225, -.01, .55], [.237, -.03, .485], [.06, .01, .51], [.092, 0, .315], [.105, .015, .075], [.12, -.09, .02])
GRIP = ([-.237, -.045, .49], [-.15, -.30, -1.0], [0, -1, .3])
for n_, w_, t_, c_ in (("grenadier", "hellgun", "hellgun", "clips_trench"), ("grenadier_plasma", "plasma", "plasma gun", "clips_trench"), ("grenadier_flamer", "flamer", "flamer", "clips_flamer")):
    F[n_] = dict(BASE, body="tripo/body_slit.glb", title="Krieg Grenadier, " + t_, 
        bones=dict(head=[6,25,26,39,44,45], chest=[8,24,38,41,43,48,51,59], pelvis=[13,18,20,22,32,37,40,46,50,52], padr=[19], padl=[17], uarmr=[23], uarml=[21], farmr=[15,47], farml=[16,49], handr=[30,54], handl=[12,55], thighr=[42], thighl=[56,57,58], calfr=[2], calfl=[5], footr=[10,35,53], footl=[11,31]),
        mix={"14": dict(head=.5, chest=.5), "36": dict(head=.6, chest=.4), "3": dict(padr=.7, chest=.3), "27": dict(padl=.7, chest=.3), "28": dict(thighr=.5, calfr=.5), "34": dict(thighr=.5, calfr=.5), "29": dict(thighl=.5, calfl=.5), "33": dict(thighl=.5, calfl=.5)},
        soft={"7": ["uarml", "farml"], "9": ["uarmr", "farmr"], "4": ["pelvis", "thighl", "thighr"]}, bends=waist(.64, .61), cloth=dict(parts=[0, 1], top=.575, full=.42, middle=.03, calf=[.25, 0]), metres=2.0, triangles=15000, joints=G_, weapon=gun(w_, *GRIP), clips=c_, coat=dict(COAT, cloth=[0,1,4,7,9,14], steel=[2,3,5,6,8,15,16,17,19,21,23,24,26,27,28,29,41,44,45,48]), stride=1.1)
F["engineer"] = dict(BASE, body="tripo/body_slit.glb", title="Combat Engineer: trench plates, fuel bottles, flamer", 
    bones=dict(head=[22,24,27,33,36,46,47], chest=[4,8,9,16,18,19,20,28,35,37,38,41,42,49], spine=[39,50], pelvis=[2,21,23,26,32,34,40,43,44,48,51], padl=[11], padr=[13], uarmr=[17], uarml=[30], farml=[7,45], handl=[12], calfr=[14], calfl=[29], footr=[6], footl=[5]),
    mix={"25": dict(head=.5, chest=.5), "15": dict(thighl=.5, calfl=.5), "31": dict(thighr=.5, calfr=.5)}, soft={"1": ["farmr", "handr"]},
    bends=waist(.65, .61), cloth=dict(parts=[0, 3, 10], top=.57, full=.42, middle=.045, calf=[.25, 0]), metres=2.05, triangles=16000,
    joints=J_((-.02, .52), (-.025, .59), (-.03, .665), (-.02, .82), (-.025, .855), (-.03, .95), [.12, 0, .775], [.195, 0, .645], [.245, -.03, .545], [.256, -.06, .49], [.06, -.01, .51], [.095, -.03, .30], [.11, 0, .075], [.125, -.11, .02]),
    weapon=gun("flamer", [-.256, -.075, .495], [-.15, -.30, -1.0], [0, -1, .3]), hose=dict(ends=[["chest", [-.105, .10, .665], [-.25, -.1, -1]], ["gun", [.47, 0, .25], [1, 0, 0]]], radius=.012, slack=.55, rings=22), clips="clips_flamer", coat=dict(COAT, cloth=[0,3,17,30], steel=[11,13,14,15,16,18,24,28,29,31,33,39]), stride=1.1)
F["grenadier_flamer"]["hose"] = dict(ends=[["pelvis", [-.05, .125, .60], [-1, .4, .3]], ["gun", [.47, 0, .25], [1, 0, 0]]], radius=.011, slack=.5, rings=22)
# the trooper's body with other things in his hands
def as_trooper(title, **o): f = dict(TROOPER); f.update(title=title, coat={**TROOPER["coat"], **STEEL}, **o); return f
FIST = dict(fist=TROOPER["weapon"]["fist"], points=TROOPER["weapon"]["points"], top=TROOPER["weapon"]["top"])
F["trooper_plasma"] = as_trooper("Death Korps trooper, plasma gun", weapon=gun("plasma", **FIST))
F["trooper_grenades"] = as_trooper("Death Korps trooper, grenade launcher", weapon=gun("launcher", **FIST))
F["leader"] = as_trooper("Watchmaster: crest across the helmet, pistol and chain sword", weapon=gun("laspistol", FIST["fist"], [-.25, -.45, -1], [0, -1, .45]), props=[gun("chainsword", left(FIST["fist"]), [.05, -.8, -.6], [0, -.6, .8], "handl", length=.46), dict(glb="tripo/crest.glb", hand="head", yaw=-90, length=.125, triangles=500, grip=[0, 0, .0], front=[.1, 0, 0], muzzle=[-.5, 0, .3], fist=[0, -.016, .975], points=[1, 0, 0], top=[0, 0, 1])], clips="clips_officer", hold=None)
F["crew"] = as_trooper("Gun crew: the trooper without a rifle", triangles=8500, weapon=None, clips="clips_crew")


def text(v, n=0): return "{\n" + ",\n".join(" " * (n + 1) + json.dumps(k) + ": " + text(x, n + 1 if n < 1 else 9) for k, x in v.items()) + "}" if isinstance(v, dict) and n < 2 else json.dumps(v)
def write(m):
    f = {k: v for k, v in F[m].items() if v is not None}; p = OUT + f"krieg_{m}.json"; old = json.load(open(p)) if os.path.exists(p) else {}
    for k in ("bones", "soft"):
        if k not in f: f[k] = old.get(k, {})
    fixed = {n for n in f.get("mix", {})} | {str(n) for n in f.get("cloth", {}).get("parts", [])}          # these do not come from parts.py
    f["bones"] = {b: [n for n in ns if str(n) not in fixed] for b, ns in f["bones"].items()}; f["soft"] = {n: b for n, b in f["soft"].items() if n not in fixed}; open(p, "w").write(text(f) + "\n"); print("wrote", p)
if __name__ == "__main__":
    for m in sys.argv[1:] or F: write(m)
