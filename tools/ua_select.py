#!/usr/bin/env python3
"""Name lists of a model job, shared by draft_art.py (writes them), pack_convert.sh (stamps them) and
ua_convert.py (applies them). No Blender and no art in here: only names.

A job file is JSON written by draft_art.py next to art.tsv (pack/art/<model>.json):
    { "show": [..], "hide": [..], "vis": [..], "clips": [..],     the lists the converter applies (each optional)
      "derived": ["clips"],                                      lists nobody wrote by hand (see below)
      "info": {..} }                                             notes for people and later tools; not applied
Names are whole strings: spaces and commas are part of the name ("wych cult arena", "merged material-[a,b]").
"clips": [] means "export no animation".

    ua_select.py stamp <job file>     prints "<sha1 of the content> <1|0>": the second field is 1 when the job
                                      only narrows the clip list by derivation, so a model converted earlier
                                      with every clip still satisfies it (pack_convert.sh uses this)
    ua_select.py models <pack repo>   prints the model names of pack/sources.json, one per line; exit code 3
                                      when the repo has no readable sources.json (pack_sheet.sh and
                                      pack_cards.sh leave out converted files of models that are no longer there)
"""
import hashlib
import json
import os
import re
import sys

LIST_KEYS = ("show", "hide", "vis", "clips")


def pack_models(repo):
    """The model names of a pack's sources.json in file order, None when the folder has no readable one."""
    path = os.path.join(repo, "pack", "sources.json")
    try:
        with open(path, encoding="utf-8") as f:
            models = json.loads(re.sub(r"^\s*//.*$", "", f.read(), flags=re.M)).get("models", {})
    except (OSError, ValueError):
        return None
    return list(models) if isinstance(models, dict) else None


def split_csv(text):
    """The old command-line form: comma-separated, blanks trimmed, empty items dropped."""
    return [x.strip() for x in (text or "").split(",") if x.strip()]


def load_job(path):
    with open(path, encoding="utf-8") as f:
        job = json.load(f)
    if not isinstance(job, dict):
        raise ValueError(f"{path}: a job file is a JSON object")
    for k in LIST_KEYS:
        if k in job and not (isinstance(job[k], list) and all(isinstance(x, str) for x in job[k])):
            raise ValueError(f"{path}: \"{k}\" must be a list of names")
    return job


def stamp(path):
    """(sha1 of the job's content, True when the job only narrows clips by derivation)."""
    job = load_job(path)
    digest = hashlib.sha1(json.dumps(job, sort_keys=True, ensure_ascii=True).encode()).hexdigest()
    lists = [k for k in LIST_KEYS if k in job]
    return digest, lists == ["clips"] and job.get("derived") == ["clips"]


def pick(wanted, items, exact=True):
    """Which items do the wanted names select?

    items: one tuple of names per item (a mesh answers to its object name and its mesh-data name).
    exact=True  (job files): a name selects the items carrying exactly that name; a name that matches nothing
                that way is tried again ignoring case and reported in `loose`.
    exact=False (the old comma lists): names compare lower-cased, as they always did.
    Returns (set of item indexes, names that selected nothing, names that only matched ignoring case).
    """
    chosen, missing, loose = set(), [], []
    for w in wanted:
        if exact:
            hit = {i for i, names in enumerate(items) if w in names}
            if not hit:
                lw = w.lower()
                hit = {i for i, names in enumerate(items) if any(n.lower() == lw for n in names)}
                if hit:
                    loose.append(w)
        else:
            lw = w.lower()
            hit = {i for i, names in enumerate(items) if any(n.lower() == lw for n in names)}
        if hit:
            chosen |= hit
        else:
            missing.append(w)
    return chosen, missing, loose


def _plain(name):
    # Blender numbers a second object of the same name "<name>.001"
    n = name[:-4] if len(name) > 4 and name[-4] == "." and name[-3:].isdigit() else name
    return n.lower()


def shadow_copies(items):
    """Indexes of the shadow copies among meshes. items: one tuple of names per mesh.
    Base-game buildings carry a shadow volume per mesh, which the importer turns into a mesh named <mesh>_shadow.
    Only a mesh whose name is another mesh's name plus _shadow counts: "non_shadow" or "generator_no_shadow" are
    real parts and stay."""
    plain = [{_plain(n) for n in names} for names in items]
    every = set().union(*plain) if plain else set()
    return {i for i, names in enumerate(plain)
            if any(n.endswith("_shadow") and n[:-len("_shadow")] in every for n in names)}


def no_clips(names, have):
    """The old way to ask for no animation was the made-up clip name "none": true for that list unless the
    model really has a clip called none."""
    return [n.lower() for n in names] == ["none"] and "none" not in {h.lower() for h in have}


def show_names(names):
    """A list of names for a log line; ' | ' because a name may hold commas."""
    return " | ".join(names)


def select_meshes(meshes, default_hidden, show=None, hide=None, show_exact=False, hide_exact=False):
    """Which meshes of a model are left out of the export.

    meshes: [(object name, mesh-data name, triangles)] in model order.
    default_hidden: lower-case names the default look hides (from the idle and vis_* animations); only used when
    neither list is given.
    show = exactly these meshes; hide = everything but these (after show, when both are given). An empty hide
    list, or the old made-up name "--hide none", means "hide nothing": every mesh is exported, which is how to
    switch the default look off.
    Shadow copies (shadow_copies) are always left out unless a show name selects them.
    When the default look would keep under a quarter of the triangles it is taken for wrong and everything is
    exported: that is reported as a warning, because it makes a wrong model look like a success.
    Returns {"hidden": set of indexes left out, "shadows": the indexes among them left out as shadow copies,
             "warns": [..], "notes": [..]}.
    """
    items = [(n, d) for n, d, _t in meshes]
    everything = set(range(len(meshes)))
    warns, notes = [], []
    kept_by_show = set()
    if show:
        kept_by_show, missing, loose = pick(show, items, show_exact)
        hidden = everything - kept_by_show
        if missing:
            warns.append("show names not in the model: " + show_names(missing))
        if loose:
            notes.append("NOTE: show names matched only ignoring case: " + show_names(loose))
        if not kept_by_show:
            warns.append("show matched no mesh: the model is exported without any mesh")
    else:
        hidden = set()
    if hide is not None:
        nothing = not hide or (not hide_exact and [h.lower() for h in hide] == ["none"]
                               and not any("none" in (n.lower(), d.lower()) for n, d in items))
        if nothing:
            if not show:
                notes.append("NOTE: nothing hidden: every mesh exported")
        else:
            gone, missing, loose = pick(hide, items, hide_exact)
            hidden |= gone
            if missing:
                warns.append("hide names not in the model: " + show_names(missing))
            if loose:
                notes.append("NOTE: hide names matched only ignoring case: " + show_names(loose))
            if not gone:
                warns.append("hide matched no mesh: nothing was taken off the model")
    shadows = shadow_copies(items) - kept_by_show
    if not show and hide is None:
        hidden = {i for i, (n, d) in enumerate(items) if n.lower() in default_hidden or d.lower() in default_hidden}
        real = everything - shadows
        kept = sum(meshes[i][2] for i in real - hidden)
        total = sum(meshes[i][2] for i in real)
        if meshes and kept < 0.25 * total:
            notes.append(f"NOTE: default-visibility heuristic kept only {kept} tris; exporting all meshes")
            warns.append(f"the default look kept only {kept} of {total} triangles: every mesh is exported instead "
                         "(name the meshes with a show list)")
            hidden = set()
    hidden |= shadows
    if shadows:
        notes.append(f"NOTE: {len(shadows)} shadow copies (<mesh>_shadow) left out")
    return {"hidden": hidden, "shadows": shadows, "warns": warns, "notes": notes}


def select_clips(have, wanted, exact):
    """Which of a model's clips to keep. -> (names to keep as the model spells them, wanted names it lacks).
    An empty list keeps nothing: the model is exported without animation."""
    if not exact and no_clips(wanted, have):
        return [], []
    chosen, missing, _loose = pick(wanted, [(h,) for h in have], exact)
    return [h for i, h in enumerate(have) if i in chosen], missing


def black_share(px, dark=0.004):
    """Share of a baked picture's pixels that are black. px: float array (height, width, 4), linear RGBA as Blender
    holds it. Only the pixels the bake wrote count (alpha above 0.5: a cleared bake target is transparent black);
    when none are marked that way the whole picture counts. dark: the largest channel value still called black."""
    brightest = px[:, :, :3].max(axis=2)
    written = px[:, :, 3] > 0.5
    sel = brightest[written] if written.any() else brightest.ravel()
    return float((sel < dark).mean()) if sel.size else 1.0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "stamp":
        d, narrow = stamp(sys.argv[2])
        print(d, 1 if narrow else 0)
    elif len(sys.argv) == 3 and sys.argv[1] == "models":
        names = pack_models(sys.argv[2])
        if names is None:
            sys.exit(3)
        print("\n".join(names))
    else:
        sys.exit(__doc__)
