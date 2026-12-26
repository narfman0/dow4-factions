#!/usr/bin/env python3
"""Test snapshots of packs with a "resource" block added, without touching the pack repositories.

    tools/pack_snapshot.py <dest dir> [<pack repo>...] [--tables <json>] [--only id,id] [--donor-income true|false]

For each pack repo (default: every sibling ../dow4-*/pack/pack.json) it writes <dest>/<repo name>/pack/ (a copy of
the repo's pack/ folder) and <dest>/<repo name>/out (a link to the repo's out/, so built models, cards and audio are
installed as usual). A pack's resource numbers live in its own pack.json; with --tables <json> (pack id ->
"resource" block) a block from that file is put into the copy's pack.json when the pack has none of its own.
The result is what PACKS= of tools/matchrun.sh / tools/testrun.sh takes; the last line printed is that PACKS value.
--donor-income overrides "donorIncome" in every block written (a run with the donor's income kept, for comparison).
Nothing is written outside <dest>.
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_jsonc(text):
    return json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))


def with_block(text, block):
    """pack.json text (comments kept) with a "resource" member added before the closing brace."""
    end = text.rstrip().rfind("}")
    body = json.dumps(block, indent=2).replace("\n", "\n  ")
    head = text[:end].rstrip()
    return head + (",\n" if not head.endswith(",") else "\n") + '  "resource": ' + body + "\n}\n"


def main():
    argv = sys.argv[1:]
    opt = {}
    for k in ("--tables", "--only", "--donor-income"):
        if k in argv:
            i = argv.index(k)
            opt[k] = argv[i + 1]
            del argv[i:i + 2]
    if not argv:
        sys.exit(__doc__)
    dest = os.path.abspath(os.path.expanduser(argv[0]))
    repos = [os.path.abspath(os.path.expanduser(r)) for r in argv[1:]]
    if not repos:
        root = os.path.dirname(os.path.dirname(HERE))
        repos = sorted(os.path.join(root, d) for d in os.listdir(root)
                       if d.startswith("dow4-") and os.path.isfile(os.path.join(root, d, "pack", "pack.json")))
    # the numbers live in each pack's own pack.json; --tables <json> (pack id -> block) is for trying other ones
    tables = json.load(open(opt["--tables"], encoding="utf-8")) if "--tables" in opt else {}
    only = set(opt["--only"].split(",")) if "--only" in opt else None
    force = {"true": True, "false": False}.get(opt.get("--donor-income", "").lower())
    if "--donor-income" in opt and force is None:
        sys.exit("--donor-income takes true or false")
    made = []
    for repo in repos:
        src = os.path.join(repo, "pack")
        text = open(os.path.join(src, "pack.json"), encoding="utf-8").read()
        pack = load_jsonc(text)
        pid = pack["id"]
        if only is not None and pid not in only:
            continue
        out = os.path.join(dest, os.path.basename(repo))
        shutil.rmtree(os.path.join(out, "pack"), ignore_errors=True)
        shutil.copytree(src, os.path.join(out, "pack"))
        link = os.path.join(out, "out")
        if os.path.islink(link):
            os.unlink(link)
        if os.path.isdir(os.path.join(repo, "out")) and not os.path.exists(link):
            os.symlink(os.path.join(repo, "out"), link)
        note = "its own resource block kept" if "resource" in pack else "no block in the tables: left without one"
        if "resource" not in pack and pid in tables:
            block = dict(tables[pid])
            if force is not None:
                block["donorIncome"] = force
            new = with_block(text, block)
            load_jsonc(new)  # must still parse
            open(os.path.join(out, "pack", "pack.json"), "w", encoding="utf-8").write(new)
            note = f"resource \"{block.get('name')}\" added (donorIncome {str(block.get('donorIncome', True)).lower()})"
        print(f"{pid}: {out}: {note}")
        made.append(out)
    print("PACKS=" + repr(" ".join(made)))


if __name__ == "__main__":
    main()
