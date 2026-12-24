#!/usr/bin/env python3
"""Add word pairs to <pack repo>/pack/names.json so texts borrowed from the donor name the pack's units.

    pack_words.py <pack repo>

For every "prefixes" entry (unit_<id>_<stem> / bdg_<id>_<stem> -> pack name) whose stem has a display name in
tools/donor_names.json, adds ["<donor name> Squad", <pack name>] and ["<donor name>", <pack name>] to "words".
Pairs already there (same donor word) are kept as they are, so hand edits win. The plugin applies words longest
first in one pass.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M))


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
    for key, mine in names.get("prefixes", {}).items():
        kind, _, stem = key.split("_", 2)
        shown = donor.get(kind, {}).get(stem)
        if not shown or shown == mine:
            continue
        forms = [shown + " Squad", shown] if kind == "unit" else [shown]
        for f in forms:
            if f not in have:
                words.append([f, mine])
                have.add(f)
                added += 1
    words.sort(key=lambda w: -len(w[0]))
    open(path, "w").write(json.dumps(names, indent=2, ensure_ascii=False) + "\n")
    print(f"{pack['id']}: {added} word pairs added, {len(words)} in all")


if __name__ == "__main__":
    main()
