#!/usr/bin/env python3
"""Add word pairs to <pack repo>/pack/names.json so texts borrowed from the donor name the pack's units.

    pack_words.py <pack repo>

For every "prefixes" entry (unit_<id>_<stem> / bdg_<id>_<stem> -> pack name) whose stem has a display name in
tools/donor_names.json, adds [<donor name>, <pack name>] to "words"; for a Space Marine unit ["<donor name> Squad", <pack name>]
too. The donor's weapons go by names.json "weapons": stem -> pack name (only this tool reads that block).
Pairs already there (same donor word) are kept as they are, so hand edits win. The plugin applies words longest first in one
pass, whole words only, and carries a plural over: "Deffkoptas" needs no pair beside "Deffkopta" unless the pack's plural is
not made with an s ("Eyes of Terror"): the usual ones are added too (Sanctums -> Holy Reliquaries, Armouries -> Machine Pits,
Terminator Squads -> Wraithguard), and for buildings "a" or "an" where the pack's name needs the other one. Check the result with
tools/text_check.py.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def dumps(names):
    """names.json as the packs keep it: a pair is one line."""
    string = r'("(?:[^"\\]|\\.)*")'
    return re.sub(r"\[\s+" + string + r",\s+" + string + r"\s+\]", r"[\1, \2]", json.dumps(names, indent=2, ensure_ascii=False)) + "\n"


def plural(name):
    head, of, rest = name.partition(" of ")
    if re.search("(guard|men|kin|[^a-z])$", head, re.I) and head[-1] not in "yY":
        many = head
    elif re.search("[^aeiou]y$", head):
        many = head[:-1] + "ies"
    else:
        many = head + ("es" if head.endswith("ss") else "" if head[-1] in "sz" else "s")
    return many + of + rest


def forms(word, mine, article):
    """the pairs a name needs beside its own: a plural the plugin's added s would get wrong, and for a building the other article"""
    out = []
    by_plugin = mine + ("s" if mine[-1].isalnum() and mine[-1] not in "sSz" else "")
    if plural(word) not in (word, word + "s") or plural(mine) != by_plugin:
        out.append((plural(word), plural(mine)))
    an = [("an " if w[0] in "AEIOU" else "a ") for w in (word, mine)]
    return out + ([(an[0] + word, an[1] + mine)] if article and an[0] != an[1] else [])


def pairs(names, donor, squads):
    """-> [(donor word, pack word)] for what donor_names.json knows of this pack's stems."""
    found = []
    for key, mine in names.get("prefixes", {}).items():
        kind, _, stem = key.split("_", 2)
        found.append((kind, stem, mine))
    found += [("weapon", stem, mine) for stem, mine in names.get("weapons", {}).items()]
    out = []
    for kind, stem, mine in found:
        shown = donor.get(kind, {}).get(stem) or []
        for word in [shown] if isinstance(shown, str) else shown:
            if word != mine:
                for w in ([word + " Squad"] if squads and kind == "unit" else []) + [word]:
                    out += [(w, mine)] + (forms(w, mine, kind == "bdg") if kind != "weapon" else [])
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    repo = os.path.abspath(os.path.expanduser(sys.argv[1]))
    pack = load_jsonc(os.path.join(repo, "pack", "pack.json"))
    path = os.path.join(repo, "pack", "names.json")
    names = load_jsonc(path)
    donor = load_jsonc(os.path.join(HERE, "donor_names.json")).get(pack["donor"], {})
    words = names.setdefault("words", [])
    have = {w[0] for w in words}
    added = 0
    for word, mine in pairs(names, donor, pack["donor"] == "SpaceMarine"):
        if word not in have:
            words.append([word, mine])
            have.add(word)
            added += 1
    words.sort(key=lambda w: -len(w[0]))
    with open(path, "w", encoding="utf-8") as f:
        f.write(dumps(names))
    print(f"{pack['id']}: {added} word pairs added, {len(words)} in all")


if __name__ == "__main__":
    main()
