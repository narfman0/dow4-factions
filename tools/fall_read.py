#!/usr/bin/python3
"""fall_read.py <run dir> ...      how the soldiers of a pack died in a run with Census=true (tools/fall_test.sh, or any match)

Per model: how many fell on the game's corpse object, died otherwise (in a paired move, or with no corpse object), and how many of those left no body;
then the donor's loose pieces (armour, weapons): ours, kept out of the picture or not. The log's lists are capped (bodies 400, falls 120, pieces 240):
in a long match go by the counts of its last line, "fell on the corpse object"."""
import collections, re, sys

for run in sys.argv[1:]:
    log = open(run.rstrip("/") + "/factions/factions.log", "rb").read().decode("utf-8", "replace")
    fell, body, kinds = collections.OrderedDict(), {}, collections.defaultdict(lambda: [0, 0])
    for m in re.finditer(r"^(\S+) (?:falls (\S+) e(\d+) slot \d+: (\S+) on (\S+), (.*)|body (\S+) e(\d+): (?!.*after 1 s)clip (\S+) t (\S+) at|"
                         r"sync debris (\S+): ours (True|False) \(scope \S+?(?:, kept out of the entity renderer (\d+)x)?\))", log, re.M):
        if m[2]:
            fell.setdefault(int(m[3]), (m[1], m[2], m[4], m[5], m[6].strip()))
        elif m[7]:
            body[int(m[8])] = (m[1], m[7], m[9], m[10])
        elif m[12] == "True":
            kinds[m[11]][0 if int(m[13] or 0) else 1] += 1
    print(f"== {run}")
    models = collections.OrderedDict()
    for e, f in fell.items():
        models.setdefault(f[1], []).append(e)
    for e, b in body.items():
        if e not in fell: models.setdefault(b[1], [])
    for name, es in models.items():
        lost = [e for e in es if e not in body]
        other = [e for e, b in body.items() if b[1] == name and e not in fell]
        late = [float(body[e][3]) for e in es if e in body]
        print(f"{name:18} fell {len(es):3}, other deaths with a body {len(other):3}, fell WITHOUT a body {len(lost)}{' ' + str(lost) if lost else ''}"
              f"{f'; into the fall when the corpse object went: {min(late):.1f}-{max(late):.1f} s' if late else ''}")
    notes = collections.Counter(f[4] for f in fell.values())
    if notes: print("  ", "; ".join(f"{n} x {k}" for k, n in notes.most_common()))
    print(f"   loose pieces of our dead: {sum(k[0] for k in kinds.values())} kept out of the picture, {sum(k[1] for k in kinds.values())} not" +
          "".join(f"\n      NOT: {k} x{v[1]}" for k, v in kinds.items() if v[1]))
    last = re.findall(r"^\S+ (?:status: .*?)?(sync moves .*)$", log, re.M)
    if last: print("  ", re.sub(r"\) rigs .*", ")", last[-1].strip()))
    print("   faults:", len(re.findall(r"FAULT|overlay error", log)))
