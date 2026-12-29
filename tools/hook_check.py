#!/usr/bin/env python3
"""hook_check.py <factions.log>... : hooked game functions whose first instructions contain a jump.

A hook copies the first 14 or more bytes of a function elsewhere. A jump among them (also "je near") lands in the wrong place in the copy: the
game dies without a word as soon as the jump is taken. Found that way: VisualPuppetCorpseHelper.SpawnFragments (test rcx,rcx; je),
fatal for every body without fragments. Reads the "hooked Type.Method" lines and the ISIL dump of dow4-modding (~/.cache/dow4-dump).
A name printed here needs a prefix that never lets the original run in the case where the jump is taken, or another function to hook.
"""
import collections, glob, os, re, sys

DUMP = os.environ.get("ISIL", os.path.expanduser("~/.cache/dow4-dump/cpp2il/out-isil/IsilDump"))
SIZE = 14


def size(i):
    """lower bound of an instruction's bytes"""
    op, _, a = i.partition(" ")
    if op in ("push", "pop"): return 1
    if op.startswith("j"): return 2 if "short" in a else (6 if op != "jmp" else 5)
    if op == "call": return 5
    n = 2 + bool(re.search(r"\b(r[a-ds]?[a-z0-9]{1,2}|xmm\d+)\b", a)) + op.startswith(("movs", "movaps", "movups", "movd"))
    m = re.search(r"\[([^\]]*)\]", a)
    if m: n += 4 if re.search(r"^[0-9A-F]{8,}h$|[0-9A-F]{3,}h", m[1]) else 1 if re.search(r"[+-]", m[1]) else 0; n += "rsp" in m[1]
    k = re.search(r",\s*(-?[0-9A-F]+)h?$", a)
    if k: n += 1 if len(k[1].lstrip("-0")) <= 2 else 4
    return n


files = collections.defaultdict(list)
for p in glob.glob(DUMP + "/**/*.txt", recursive=True): files[os.path.basename(p)[:-4]].append(p)
hooks = sorted({m for f in sys.argv[1:] for m in re.findall(r"hooked (\w+)\.(\w+)", open(f, errors="replace").read())}); seen = bad = 0
for t, m in hooks:
    found = False
    for p in files.get(t, []):
        s = open(p, errors="replace").read()
        for x in re.finditer(r"^Method: (.*? %s\(.*)\n\nDisassembly:\n((?:\t.*\n)+)" % re.escape(m), s, re.M):
            found = True; at = 0
            for i in x[2].splitlines():
                i = i.strip()
                if at >= SIZE: break
                if i.startswith("j"): bad += 1; print(f"JUMP at byte ~{at}: {t}.{m}  ({i})"); break
                if i == "ret" and at < SIZE: bad += 1; print(f"SHORT, ends at byte ~{at}: {t}.{m}"); break
                at += size(i)
    seen += found
    if not found: print("not in the dump:", f"{t}.{m}")
print(f"{len(hooks)} hooked functions, {seen} read, {bad} doubtful")
sys.exit(bad > 0)
