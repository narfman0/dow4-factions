#!/usr/bin/python3
"""Write what a pack's tables need for buildings that go up, work and open: mapping.json "stages" and effects.json "work".

    stage_tables.py <pack repo> [<pack repo whose out/remake holds the models>]      (a Chaos legion takes the buildings of dow4-chaos)

Reads art/buildings/points.json beside the recipes, by model: {"scale": metres a unit, "wide": a large building, "stages": what mapping.json gets, and places in the model's own units and axes
(x, y, z; the front is -y): "make_smoke" (smoke, then fume), "make_lamp", "study_lamp", "door_puffs", "door_lamp"}, and <pack>/pack/paint.json "work":
{"fire": "#rrggbb" (light and vapour), "set": "sparks" or "vapour" (what shows where a piece is set down)}. Both blocks are made anew on every run; the rest of the files is not touched.
"""
import json, os, re, sys

SPARKS, VAPOUR, SMOKE = "1590c8aaef1cd134dbca0e3c184d8d79", "a5384b1db1366944a8d7e9c5304cfdc4", "062c6c42a3e774c45817e82ee6985688"
jsonc = lambda p: json.loads(re.sub(r"^\s*//.*$", "", open(p, encoding="utf-8").read(), flags=re.M))


def main():
    repo = os.path.abspath(sys.argv[1]); src = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else repo
    mp, ep = repo + "/pack/mapping.json", repo + "/pack/effects.json"
    M, look = jsonc(mp), jsonc(repo + "/pack/paint.json").get("work", {})
    fire, vapour = look.get("fire", "#ff6a28"), look.get("set") == "vapour"
    text, lines = open(mp, encoding="utf-8").read(), []
    fog = lambda size, life=1.6, rate=.45, speed=1: dict(effect=VAPOUR, colour=f"{fire} greys=1 light=3", form=f"size={size} speed={speed} life={life} rate={rate} alpha=1.7")
    small, large, points = [], [], json.load(open(src + "/art/buildings/points.json"))
    for name, spec in M["models"].items():
        if name not in points:
            continue
        j = points[name]; k = j["scale"]
        j["stages"].pop("lift", None)
        new = '"stages": ' + json.dumps(j["stages"])
        m = re.search(r'"%s": (?=\{)' % re.escape(name), text)
        end = json.JSONDecoder().raw_decode(text, m.end())[1]
        body = re.sub(r',\s*"stages": \{[^}]*\}', "", text[m.end():end])
        q = re.search(r',(\s*)"_note"', body)                    # (a note stays last)
        gap = re.match(r"\{(\s*)", body)[1] or " "
        at = q.start() if q else len(body.rstrip("}").rstrip())
        text = text[:m.end()] + body[:at] + "," + gap + new + body[at:] + text[end:]
        ids = [u for u, v in M["units"].items() if v == name and not u.startswith("deploy_")]      # (a falling pod is no building: Pods.cs)
        if not ids:
            continue
        ids = [re.sub(r"(listeningpost)\*$", r"\1_s1*", re.sub(r"(turretsmall)\*$", r"\1_base*", u)) for u in ids]      # (the wide pattern would take in the later tiers, which have lines of their own)
        (large if j.get("wide") else small).extend(ids)
        put = lambda ps: [[round(-x * k, 1), round(z * k / spec["height"], 2), round(-y * k, 1)] for x, y, z in ps]
        row = lambda when, **r: lines.append(dict({"for": ids, "when": when}, **r))
        if j.get("make_smoke") and "make" in j["stages"]:
            at = put(j["make_smoke"])
            lines.append(dict({"note": f"{name}: smoke and a fume in the pack's colour while something is made, its light; the opening", "for": ids, "when": "make"},
                              effect=SMOKE, form="size=0.34 speed=1.6 life=1.8 rate=0.5 trail", at=at[:1]))
            row("make", **fog(2.0), at=at[1:] or at)
        if j.get("make_lamp") and ("make" in j["stages"] or "work" in j["stages"]):
            row("make", lamp=dict(colour=fire, power=40000, range=16), at=put(j["make_lamp"]))
        if j.get("study_lamp"):
            row("study", lamp=dict(colour=fire, power=16000, range=12), at=put(j["study_lamp"][:1]))
        if "door" in j["stages"]:
            row("door", seconds=1.5, **fog(2.6, 1.3, .8, 1.6), at=put(j["door_puffs"]))
            row("door", seconds=60, lamp=dict(colour=fire, power=50000, range=20), at=put(j["door_lamp"]))
    first = []
    for ids, n, size in ((large, 3, 1.6), (small, 2, 1)):
        e = dict(fog(1.8 * size, 1.2, .6)) if vapour else dict(effect=SPARKS, form="light=0", size=size)
        if ids:
            first.append(dict({"note": "where a piece is set down" + (", large buildings" if n == 3 else ", small ones"), "for": ids, "when": "build", "at": "set", "count": n}, **e))
    block = '  "work": [\n' + ",\n".join("    " + json.dumps(x, ensure_ascii=False) for x in first + lines) + "\n  ]"
    e = open(ep, encoding="utf-8").read()
    e = re.sub(r',\n  "work": \[\n.*?\n  \]', "", e, flags=re.S).rstrip()
    assert e.endswith("}")
    e = e[:-1].rstrip() + ",\n" + block + "\n}\n"
    open(mp, "w", encoding="utf-8").write(text); open(ep, "w", encoding="utf-8").write(e)
    jsonc(mp), jsonc(ep)
    print(f"{os.path.basename(repo)}: {sum('stages' in v for v in jsonc(mp)['models'].values())} buildings with stages, {len(first) + len(lines)} lines of work effects")


if __name__ == "__main__":
    main()
