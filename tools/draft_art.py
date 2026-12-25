#!/usr/bin/env python3
"""Draft a pack's model tables from your own survey of the source art.

    draft_art.py <survey dir> <pack repo> [--force]

Reads <repo>/pack/sources.json:
    { "race": "<survey race key>", "teamcolour": "<file under the team colour folder>",
      "models": { "<model name>": { "source": "<source model basename>", "donor": ["<donor stem>", ...],
                                    "building": false, "args": "--hide a,b" } } }
and the survey made by ua_roster.py / ua_probe.py / ua_survey_report.py (probe/<race>__<source>.json for the file
path, automap/<race>.json for clip names). Writes
    <repo>/pack/mapping.json   models (clips) and units (donor puppet ids -> model)
    <repo>/pack/art.tsv        one conversion job per model, for tools/pack_convert.sh
Nothing is converted here and no art is read: these are tables of names. They are DRAFTS: clip choices come from
clip names alone, and UA models carry every wargear option at once, so look at each converted model and add
--hide/--show lists to "args" where needed.
"""
import json
import os
import re
import sys

CLIPS = ("idle", "move", "melee", "fire", "die")
WORD = {"SpaceMarine": "spm", "Ork": "ork", "Necron": "nec", "AdeptusMechanicus": "adm"}


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2:
        sys.exit(__doc__)
    survey, repo = (os.path.abspath(os.path.expanduser(a)) for a in args[:2])
    force = "--force" in sys.argv
    pack = load_jsonc(os.path.join(repo, "pack", "pack.json"))
    src = load_jsonc(os.path.join(repo, "pack", "sources.json"))
    race, pid, word = src["race"], pack["id"], WORD[pack["donor"]]
    automap = json.load(open(os.path.join(survey, "automap", race + ".json")))
    mpath = os.path.join(repo, "pack", "mapping.json")
    old = load_jsonc(mpath) if os.path.exists(mpath) else {}
    if old.get("models") and not force:
        sys.exit("mapping.json already has models: pass --force to replace the draft")
    models, units, jobs, notes = {}, {}, [], []
    for name, spec in src["models"].items():
        base = spec["source"]
        probe = os.path.join(survey, "probe", f"{race}__{base}.json")
        if not os.path.exists(probe):
            notes.append(f"{name}: no probe for {base}")
            continue
        p = json.load(open(probe))
        if not p.get("ok"):
            notes.append(f"{name}: {base} does not load ({str(p.get('error'))[:60]})")
            continue
        am = automap.get(base, {})
        # no "height": the plugin then draws the model as tall as the donor it stands on (times "fit", default 1).
        # The survey's height is the source model's own size in its own units, about twice a DoW4 infantryman.
        m = {"source": name}
        keys = ("idle",) if spec.get("building") else CLIPS
        for k in keys:
            if am.get(k):
                m[k] = am[k][:1] if spec.get("building") else am[k][:3]
        if not spec.get("building") and not m.get("move") and not am.get("move"):
            m["_note"] = "no move clip by name (fine for tanks and skimmers)"
        # hand corrections live in sources.json so a redraft keeps them: "mapping": {"fit": 1.15, "idle": [...]}
        # ("height": metres, sets the size outright instead of fitting the donor)
        m.update(spec.get("mapping", {}))
        models[name] = m
        for stem in spec.get("donor", []):
            if spec.get("building"):
                units[f"bdg_{pid}_{stem}*"] = name
            else:
                for pre in (f"{word}_{stem}", f"mod_{word}_{stem}", f"{pid}_{stem}"):
                    units[pre + "*"] = name
        extra = ["--bake", "all"]
        if am.get("xref"):
            extra.append("--xref-auto")
        if spec.get("args"):
            extra.append(spec["args"])
        jobs.append("\t".join([name, p["whm"], src.get("teamcolour", ""), " ".join(extra)]))
    json.dump({"models": models, "units": units}, open(mpath, "w"), indent=2)
    open(mpath, "a").write("\n")
    open(os.path.join(repo, "pack", "art.tsv"), "w").write("\n".join(jobs) + "\n")
    print(f"{pid}: {len(models)} models, {len(units)} donor keys, {len(jobs)} conversion jobs")
    for n in notes:
        print("  !", n)


if __name__ == "__main__":
    main()
