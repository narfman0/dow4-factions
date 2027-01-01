#!/usr/bin/env python3
"""Draft a pack's model tables from your own survey of the source art.

    draft_art.py <survey dir> <pack repo> [--force] [--out <dir>]

Reads <repo>/pack/sources.json:
    { "race": "<survey race key>", "teamcolour": "<file under the team colour folder>",
      "units": { "<puppet key>": "<model name>" | "none" },   extra mapping "units" entries, written as given
      "cards": { "<part of a donor picture key, lower case>": "<model name>" },     copied into mapping.json: whose
                                              picture a donor card key shows when it does not carry the unit's name
      "models": { "<model name>": {
          "source": "<source model basename>",
          "donor": ["<donor stem>", ...],        donor units/buildings this model is drawn over (prefix keys)
          "keys": ["tls_bdg_dke_mekgun*", ...],  extra mapping "units" keys, written exactly as given
          "race": "daemons",                     survey race of this model, when it is not the pack's own
          "building": false,
          "lender": true,                        converted only to lend parts or clips to a "graft": not in mapping.json, not in the game
          "graft": {...},                        in place of "source": made out of two other models of the pack, no conversion
                                                 (tools/pack_graft.py)
          "show": ["mesh", ...],                 export exactly these meshes
          "hide": ["mesh", ...],                 export everything but these (after "show" when both are given);
                                                 [] = hide nothing, export every mesh
          "vis": ["vis_animation", ...],         the vis_* animations that make up the look
          "clips": ["clip", ...],                the animations to export; [] = none; "all" = every clip
          "teamcolour": "<file>",                this model's team colour file instead of the pack's (same folder
                                                 rule; the path is part of the model's stamp, so changing it
                                                 converts that model again)
          "args": "--allparts 0",                any other converter options, one string split on blanks
                                                 ("--borrow <sibling model>=<clip,clip>": clips of a model in the same folder)
          "mapping": { "fit": 1.15, "idle": [...] } } } }     hand corrections to the drafted mapping entry
and the survey made by ua_roster.py / ua_probe.py / ua_survey_report.py (probe/<race>__<source>.json for the file
path, automap/<race>.json for clip names). Writes
    <repo>/pack/mapping.json      models (clips) and units (donor puppet ids -> model)
    <repo>/pack/art.tsv           one conversion job per model, for tools/pack_convert.sh
    <repo>/pack/art/<model>.json  the job's name lists, handed to the converter as --job (the folder ignores
                                  itself in git, like art.tsv should be)
--out <dir> writes all of that into <dir> instead (to look at a draft without touching the pack).

Name lists: "show", "hide", "vis" and "clips" are JSON arrays of whole names, spelled as the model spells them
(tools/whm_info.py <model.whm> lists them), so names with spaces or commas work ("wych cult arena",
"merged material-[a,b]", "melee 2"). The older form, --show a,b / --hide a,b / --vis a,b / --clips a,b inside
"args", keeps working for names without blanks or commas.
Clips: a model without a "clips" list (and without --clips in "args") exports the clips its final mapping entry
plays (idle, move, melee, fire, die and any other list of names in it), so the list is not written twice.
"clips": "all" on a model, or at the top of sources.json for the whole pack, exports every clip as before.
A model that has its own export list only keeps the drafted clip names that are in it, so "clips": [] gives a
model without animation and a mapping entry without clips.
Every name is checked against the source model (read with tools/whm_info.py: names only, nothing is converted)
and unknown ones are reported; the model's own height, and that of the shown meshes, go into the job file's "info".
The model's own animations are asked about the look as well (look_notes): a "show" name that the finished look
hides, and a default look (no "show", no "hide") that drops meshes other vis animations show, are reported.

Nothing is converted here: these are tables of names. They are DRAFTS: clip choices come from clip names alone,
and UA models carry every wargear option at once, so look at each converted model and adjust the lists.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ua_select  # noqa: E402
import whm_info  # noqa: E402

CLIPS = ("idle", "move", "melee", "fire", "die")
WORD = {"SpaceMarine": "spm", "Ork": "ork", "Necron": "nec", "AdeptusMechanicus": "adm"}
LISTS = ("show", "hide", "vis", "clips")


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M))


def clip_names(entry):
    """The clips a mapping entry plays: the five states first, then any other list of names in it."""
    out = []
    keys = [k for k in CLIPS if k in entry] + [k for k in entry if k not in CLIPS]
    for k in keys:
        v = entry[k]
        if isinstance(v, list) and all(isinstance(x, str) for x in v):
            out += [c for c in v if c not in out]
    return out


def arg_lists(args):
    """The comma lists inside an old-style "args" string: {"show": [...], ...} for the options it holds."""
    toks = (args or "").split()
    return {k: ua_select.split_csv(toks[i + 1]) for k in LISTS
            for i, t in enumerate(toks[:-1]) if t == "--" + k}


def narrow_to_exported(entry, spec):
    """A model with its own export list ("clips": [...] or --clips in "args") can only play what is exported:
    clip lists drafted from clip names lose the others (so "clips": [] leaves a mapping entry without clips), and
    hand-written ones that name a clip outside the export list are reported."""
    old = arg_lists(spec.get("args"))
    exported = spec.get("clips") if isinstance(spec.get("clips"), list) else old.get("clips")
    if exported is None:
        return []
    low = {c.lower() for c in exported}
    if "clips" in old and not isinstance(spec.get("clips"), list) and low == {"none"}:
        low = set()
    hand, lost = spec.get("mapping", {}), []
    for k in list(entry):
        v = entry[k]
        if not (isinstance(v, list) and all(isinstance(x, str) for x in v)):
            continue
        if k in hand:
            lost += [c for c in v if c.lower() not in low and c not in lost]
        else:
            entry[k] = [c for c in v if c.lower() in low]
            if not entry[k]:
                del entry[k]
    return [f'"mapping" plays clips that are not exported: {ua_select.show_names(lost)}'] if lost else []


def name_lists(spec, entry, pack_clips):
    """(lists for the job file, which of them were derived, notes). A list in the job file replaces the comma
    option of the same name in "args"."""
    lists, derived, notes = {}, [], []
    old = arg_lists(spec.get("args"))
    for k in LISTS:
        v = spec.get(k)
        if v is None or (k == "clips" and v == "all"):
            continue
        if not (isinstance(v, list) and all(isinstance(x, str) for x in v)):
            notes.append(f'"{k}" must be a list of names' + (' (or "all")' if k == "clips" else "") + "; ignored")
            continue
        if k in ("show", "vis") and not v:
            continue  # an empty show or vis list says nothing ("hide": [] hides nothing: every mesh is exported)
        lists[k] = v
        if k in old:
            notes.append(f'"{k}" is given as a list and as --{k} in "args": the list is used')
    if "clips" not in lists and "clips" not in old and spec.get("clips", pack_clips) != "all":
        lists["clips"] = clip_names(entry)
        derived.append("clips")
    return lists, derived, notes


def check_names(lists, old, info, borrowed):
    """Names that the source model does not have. lists: the job file's (whole names); old: the comma lists in
    "args"; borrowed: clip names the model takes from other models (.whe XREF)."""
    notes = []
    meshes, anims = info["meshes"], info["animations"]
    low_mesh = {m.lower() for m in meshes}

    def mesh_ok(n):
        low = n.lower()
        if len(low) > 4 and low[-4] == "." and low[-3:].isdigit():
            low = low[:-4]  # the converter numbers a second mesh of the same name "<name>.001"
        return low in low_mesh or (low.endswith("_shadow") and low[:-7] in low_mesh)

    def clip_ok(n):
        return whm_info.find(anims, n) is not None or n.lower() in borrowed

    for k in LISTS:
        ok = clip_ok if k in ("clips", "vis") else mesh_ok
        what = "animations" if k in ("clips", "vis") else "meshes"
        for src, names in ((f'"{k}"', lists.get(k)), (f"--{k}", old.get(k) if k not in lists else None)):
            if not names or (src.startswith("--") and k in ("clips", "hide") and [n.lower() for n in names] == ["none"]):
                continue  # the old made-up name: --clips none = no animation, --hide none = every mesh
            bad = [n for n in names if not ok(n)]
            if bad:
                notes.append(f"{src} names no {what} of the model: {ua_select.show_names(bad)}")
            if not src.startswith("--") and k in ("show", "hide"):
                off = [n for n in names if ok(n) and n not in meshes and not n.lower().endswith("_shadow")]
                if off:
                    notes.append(f"{src} names spelled differently in the model (matched ignoring case): "
                                 + ua_select.show_names(off))
    return notes


def look_notes(lists, old, info):
    """What the model's own animations say about the look an entry asks for. DoW hides and shows meshes through
    animations: idle sets the finished look, each vis_* animation switches one wargear option on.
    - a "show" list that names a mesh the finished look hides: hidden by a vis animation the entry itself names,
      or hidden by idle and shown by no vis animation at all (placement markers, landing anchors, heat shields
      that only a build animation shows);
    - an entry without "show" or "hide" (the converter's default look) that drops meshes which only an animation
      called plain "vis" shows (the default look reads vis_<name> animations only), or that drops a third or more
      of the model's meshes to the vis animations it did not take (it takes one; a body spread over several
      loses the rest without a word)."""
    notes = []
    anims, meshes = info["animations"], info["meshes"]
    # the animation the converter takes for the finished look: "idle" itself, else the first name (in its order,
    # which is by name) with idle and without combat in it. Only a real "idle" is trusted for the "show" warning.
    by_name = sorted(anims, key=str.lower)
    real_idle = whm_info.find(anims, "idle")
    idle = real_idle or next((n for n in by_name if "idle" in n.lower() and "combat" not in n.lower()), None) \
        or next((n for n in by_name if "idle" in n.lower()), None)
    # the converter knows a vis animation by the name vis_<something>; a model may also call one plain "vis"
    vis_anims = [n for n in by_name if n.lower().startswith("vis_")]
    vis_like = [n for n in by_name if n.lower() == "vis" or n.lower().startswith(("vis_", "vis ", "vis-"))]
    shown_by = {}
    for n in vis_like:
        for m, v in anims[n]["vis"].items():
            if v:
                shown_by.setdefault(m.lower(), []).append(n)
    idle_hides = {m.lower() for m, v in anims[idle]["vis"].items() if not v} if idle else set()
    asked = lists.get("vis") if "vis" in lists else old.get("vis")
    named = [k for k in (whm_info.find(anims, v) for v in (asked or [])) if k]
    vis_shows = {m.lower() for v in named for m, val in anims[v]["vis"].items() if val}
    vis_hides = {}
    for v in named:
        for m, val in anims[v]["vis"].items():
            if not val and m.lower() not in vis_shows:
                vis_hides.setdefault(m.lower(), v)
    show = lists.get("show") or old.get("show")
    if show:
        bad = []
        for n in show:
            low = (whm_info.find(meshes, n) or n).lower()
            if low in vis_shows or low not in {m.lower() for m in meshes}:
                continue
            if low in vis_hides:
                bad.append(f"{n} (hidden by {vis_hides[low]})")
            elif real_idle and low in idle_hides and low not in shown_by:
                bad.append(f"{n} (hidden by {real_idle}, shown by no vis animation)")
        if bad:
            notes.append('"show" names meshes the model\'s own finished look hides (a marker, an anchor, a build-only part?): '
                         + ua_select.show_names(bad))
    elif "hide" not in lists and "hide" not in old and idle:
        # the converter's default look: what idle hides, minus what the chosen vis animations show. Without a vis
        # list it takes one vis animation (the events file's default weapon, else the first by name) plus
        # vis_normal / vis_base / vis_body.
        look = named or (vis_anims[:1] + [n for n in vis_anims[1:] if n.lower() in ("vis_normal", "vis_base", "vis_body")])
        kept = {m.lower() for v in look for m, val in anims[v]["vis"].items() if val}
        lost = sorted(m for m in meshes if m.lower() in idle_hides and m.lower() not in kept and m.lower() in shown_by)
        total = sum(v.get("verts", 0) for v in meshes.values())
        left = sum(v.get("verts", 0) for m, v in meshes.items() if m.lower() not in idle_hides or m.lower() in kept)
        if lost and left >= 0.25 * total:  # under a quarter the converter exports everything and says so itself
            def listed(names):
                names = list(names)
                return ua_select.show_names(f"{m} ({shown_by[m.lower()][0]})" for m in names[:12]) \
                    + (f" and {len(names) - 12} more" if len(names) > 12 else "")

            # an animation called plain "vis" is no vis_<name>: the default look never reads it, and what only it
            # shows is gone without a word (Daemons fiend: 4 of 9 meshes)
            plain = [n for n in vis_like if n not in vis_anims]
            unread = [m for m in lost if all(a in plain for a in shown_by[m.lower()])]
            if unread:
                notes.append(f"the default look ({' + '.join([idle] + look)}) leaves out {len(unread)} of {len(meshes)} meshes that "
                             f"only the animation {' / '.join(repr(n) for n in plain)} shows, which the default look does not read "
                             f"(it reads vis_<name> animations): {listed(unread)}; name the look with \"show\", \"hide\" or \"vis\"")
            # the options of other vis_* animations are left out by design; said only when they are a third of the model
            others = [m for m in lost if m not in unread]
            if 3 * len(others) >= len(meshes):
                notes.append(f"the default look ({' + '.join([idle] + look)}) leaves out {len(others)} of {len(meshes)} meshes that "
                             f"other vis animations of the model show: {listed(others)}; name the look with \"show\" or \"vis\" if they belong to it")
    return notes


def main():
    argv = sys.argv[1:]
    out_dir = None
    if "--out" in argv:
        i = argv.index("--out")
        out_dir = os.path.abspath(os.path.expanduser(argv[i + 1]))
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) < 2:
        sys.exit(__doc__)
    survey, repo = (os.path.abspath(os.path.expanduser(a)) for a in args[:2])
    force = "--force" in argv
    pack = load_jsonc(os.path.join(repo, "pack", "pack.json"))
    src = load_jsonc(os.path.join(repo, "pack", "sources.json"))
    race, pid, word = src["race"], pack["id"], WORD[pack["donor"]]
    maps = {}

    def automaps(r):
        if r not in maps:
            maps[r] = json.load(open(os.path.join(survey, "automap", r + ".json")))
        return maps[r]

    xpath = os.path.join(survey, "xrefs.json")
    xrefs = json.load(open(xpath)) if os.path.exists(xpath) else {}
    dest = out_dir or os.path.join(repo, "pack")
    mpath = os.path.join(dest, "mapping.json")
    old = load_jsonc(mpath) if os.path.exists(mpath) else {}
    if old.get("models") and not force:
        sys.exit("mapping.json already has models: pass --force to replace the draft")
    models, units, jobs, notes, jobfiles = {}, {}, [], [], {}
    for name, spec in src["models"].items():
        if "graft" in spec:
            g, other = spec["graft"], src["models"]
            notes += [f"{name}: \"graft\" names {x}, which is no converted model of the pack" for x in (g["on"], g["from"]) if "source" not in other.get(x, {})]
            models[name] = dict({"source": name}, **spec.get("mapping", {}))
            units.update({pre + "*": name for stem in spec.get("donor", []) for pre in (f"{word}_{stem}", f"mod_{word}_{stem}", f"{pid}_{stem}")})
            units.update({key: name for key in spec.get("keys", [])})
            continue
        base = spec["source"]
        mrace = spec.get("race", race)
        probe = os.path.join(survey, "probe", f"{mrace}__{base}.json")
        if not os.path.exists(probe):
            notes.append(f"{name}: no probe for {base}")
            continue
        p = json.load(open(probe))
        if not p.get("ok"):
            notes.append(f"{name}: {base} does not load ({str(p.get('error'))[:60]})")
            continue
        am = automaps(mrace).get(base, {})
        # no "height": the plugin then draws the model as tall as the donor it stands on (times "fit", default 1).
        # The survey's height is the source model's own size in its own units, about twice a DoW4 infantryman.
        m = {"source": name}
        keys = ("idle",) if spec.get("building") else CLIPS
        for k in keys:
            if am.get(k):
                m[k] = am[k][:1] if spec.get("building") else am[k][:3]
        # hand corrections live in sources.json so a redraft keeps them: "mapping": {"fit": 1.15, "idle": [...]}
        # ("height": metres, sets the size outright instead of fitting the donor)
        m.update(spec.get("mapping", {}))
        lnotes = narrow_to_exported(m, spec)
        if not spec.get("building") and not m.get("move") and "_note" not in m:
            m["_note"] = "no move clip by name (fine for tanks and skimmers)"
        if not spec.get("lender"):
            models[name] = m
        for stem in spec.get("donor", []):
            if spec.get("building"):
                units[f"bdg_{pid}_{stem}*"] = name
            else:
                for pre in (f"{word}_{stem}", f"mod_{word}_{stem}", f"{pid}_{stem}"):
                    units[pre + "*"] = name
        # extra keys exactly as written: Last Stand ids, or a unit model that also stands in for a building
        for key in spec.get("keys", []):
            units[key] = name

        lists, derived, more = name_lists(spec, m, src.get("clips"))
        lnotes += more
        job = dict(lists)
        if derived:
            job["derived"] = derived
        info = None
        try:
            info = whm_info.read(p["whm"])
        except (OSError, ValueError) as e:
            lnotes.append(f"source model not read, names not checked ({e})")
        if info is not None:
            rel = p["whm"].lower().replace("\\", "/").split("/art/ebps/")[-1]
            borrowed = {a.lower() for anims in (xrefs.get("art/ebps/" + rel) or {}).values() for a in anims}
            lnotes += check_names(lists, arg_lists(spec.get("args")), info, borrowed)
            lnotes += look_notes(lists, arg_lists(spec.get("args")), info)
            job["info"] = {"source": base, "meshes": len(info["meshes"]), "height": whm_info.height(info)}
            shown = lists.get("show") or arg_lists(spec.get("args")).get("show")
            if shown:
                # no "height" is written for it: the plugin fits the model to its donor. The shown meshes' own
                # height is kept here for whoever needs the model's real proportions later.
                job["info"]["shown_height"] = whm_info.height(info, shown)
        notes += [f"{name}: {n}" for n in lnotes]

        extra = ["--bake", "all"]
        if am.get("xref"):
            extra.append("--xref-auto")
        if spec.get("args"):
            extra.append(spec["args"])
        if lists:
            fn = re.sub(r"[^A-Za-z0-9._-]", "_", name) + ".json"
            jobfiles[fn] = job
            extra += ["--job", "art/" + fn]
        # a model's own "teamcolour" wins over the pack's (each Chaos god's daemons in that god's colours)
        jobs.append("\t".join([name, p["whm"], spec.get("teamcolour") or src.get("teamcolour", ""), " ".join(extra)]))
    os.makedirs(dest, exist_ok=True)
    # puppet keys written by hand, exactly as given: "none" draws nothing for that puppet (an escort that would stand
    # inside a large commander model), a model name draws that model
    if isinstance(src.get("units"), dict):
        for k, v in src["units"].items():
            units[k] = v
            if v != "none" and v not in models:
                notes.append(f'units: "{k}" names {v!r}, which is neither a model nor "none"')
    table = {"models": models, "units": units}
    # donor picture keys that do not carry the donor's unit name (Icon_UnitCard_SPM_Cyrus): part of the key -> model
    if isinstance(src.get("cards"), dict) and src["cards"]:
        table["cards"] = src["cards"]
        notes += [f'cards: "{k}" names {v!r}, which is not a model' for k, v in src["cards"].items() if v not in models]
    json.dump(table, open(mpath, "w"), indent=2)
    open(mpath, "a").write("\n")
    open(os.path.join(dest, "art.tsv"), "w").write("\n".join(jobs) + "\n")
    # the job files: a folder that ignores itself in git (generated, like art.tsv); files of dropped models go
    adir = os.path.join(dest, "art")
    os.makedirs(adir, exist_ok=True)
    open(os.path.join(adir, ".gitignore"), "w").write("*\n")
    for f in os.listdir(adir):
        if f.endswith(".json") and f not in jobfiles:
            os.remove(os.path.join(adir, f))
    for fn, job in jobfiles.items():
        with open(os.path.join(adir, fn), "w", encoding="utf-8") as f:
            json.dump(job, f, indent=1, sort_keys=True)
            f.write("\n")
    print(f"{pid}: {len(models)} models, {len(units)} donor keys, {len(jobs)} conversion jobs, {len(jobfiles)} job files")
    for n in notes:
        print("  !", n)


if __name__ == "__main__":
    main()
