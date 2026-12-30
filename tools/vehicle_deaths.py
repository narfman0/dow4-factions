#!/usr/bin/env python3
"""vehicle_deaths.py [--md] <pack repo>...: which models stand on donor vehicles, and what they show when they die.

A donor vehicle keeps its entity for some seconds after its death (docs/vehicle-deaths.md), so the plugin has to be told of the death
(Overlay.DestructionStarted). Lists, per donor vehicle, the model each pack draws for it, its "die" clips and how the first of them ends
(die_check.py: ok, STANDS, SINKS, UNDER; "tips over" = no clip, the plugin lets it fall). --md: as a table for the docs."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from die_check import Tyrm, loads  # noqa: E402

# the donor vehicles that are no commanders (game build 27447005: UnitData.Vehicles)
DONORS = {
    "SpaceMarine": ("spm", ["dreadnoughtrdm_onsgatling", "dreadnoughtrdm_plasmainci", "invictor_incendium", "invictor_twinautocannon", "gladiator_reaper",
                            "gladiator_valiant", "repulsorexec_plasmainci", "repulsorexec_lasdestroyer", "outrider_standard"]),
    "Ork": ("ork", ["deffdread_bigshoota", "deffdread_megablasta", "deffdread_skorcha", "deffdread_melee", "deffdread_rokkit", "gorkanaut_megashoota",
                    "gunwagon_kannon", "gunwagon_killkannon", "gunwagon_zzapgun", "deffkopta_rokkit", "squighogboy_standard"]),
    "AdeptusMechanicus": ("adm", ["dunecrawler_eradicbeamer", "dunecrawler_daedalus", "dunecrawler_neutronlaser", "ironstrider_cognisauto",
                                  "ironstrider_cognislas", "kastelan_incencomb", "kastelan_hvyphosphor", "knightcastellan_standard",
                                  "skorpius_belleroscannon", "skorpius_ferrumitecannon"]),
}


def model_for(units, name):
    keys = [k for k in units if k == name or (k.endswith("*") and name.startswith(k[:-1]))]
    return units[max(keys, key=len)] if keys else None


def ending(repo, m, spec):
    f = os.path.join(repo, "out", "models", spec.get("file", m + ".tyrm"))
    if not os.path.exists(f):
        return "not built"
    t = Tyrm(f)
    die = [c for c in spec.get("die") or [] if c in t.clips]
    if not die:
        return "tips over"
    idle = [c for c in spec.get("idle", []) if c in t.clips]
    y = t.heights(idle[0], 0) if idle else t.pos[:, 1]
    top = np.percentile(y, 98) or 1
    lo, mid, hi = np.percentile(t.heights(die[0], -1) / top, (1, 50, 98))
    fps, frames = t.clips[die[0]]
    word = "UNDER" if mid < 0 else "SINKS" if lo < -.15 else "STANDS" if hi > .85 else "ok"
    return f"{die[0]} {(len(frames) - 1) / fps:.1f} s, {word}"


def main():
    md = "--md" in sys.argv
    seen, rows = {}, {}
    for repo in [a for a in sys.argv[1:] if not a.startswith("--")]:
        pack = loads(os.path.join(repo, "pack", "pack.json"))
        mapping = loads(os.path.join(repo, "pack", "mapping.json"))
        word, vehicles = DONORS[pack["donor"]]
        for v in vehicles:
            m = model_for(mapping["units"], word + "_" + v)
            if m is None or m == "none":
                continue
            if (repo, m) not in seen:
                seen[repo, m] = ending(repo, m, mapping["models"].get(m, {}))
            rows.setdefault((pack["donor"], v), []).append((pack["id"], m, seen[repo, m]))
    if md:
        # variants of a vehicle with the same models share a line
        note = {"STANDS": "stays upright", "UNDER": "lifted to the floor", "tips over": "no clip, tips over", "not built": "not built"}
        lines = {}
        for (donor, v), l in rows.items():
            text = ", ".join(f"{i} {m}" + next((f" ({n})" for k, n in note.items() if e.endswith(k)), "") for i, m, e in l)
            lines.setdefault((donor, text), []).append(v)
        for (donor, text), vs in lines.items():
            print(f"| {donor} | " + ", ".join(f"`{v}`" for v in vs) + f" | {text} |")
        return
    for (donor, v), l in rows.items():
        for i, m, e in l:
            print(f"{donor:18} {v:26} {i} {m:22} {e}")


if __name__ == "__main__":
    main()
