#!/usr/bin/python3
"""jump_read.py <run dir>...      every jump of a run made with [Test] JumpWatch (tools/jump_melee_test.sh), by the orders it belongs to

One line a jump: seconds in the air, height, and for one that ended early the clip that took its place. Sums at the end: whole, broken off by what.
"Broken off" = the jump's own clip was replaced while the hips were still 2 m up or more, by anything but another jump clip. A whole jump takes 1.8 to 2.1 s."""
import collections, re, sys

for run in sys.argv[1:]:
    txt = open(run.rstrip("/") + "/factions/factions.log", errors="replace").read().replace("\r", "")
    sums, scene, order, up = collections.defaultdict(collections.Counter), "?", [], {}
    print("==", run)
    for l in txt.splitlines():
        if m := re.search(r"(?:stage film|film)\D*\d* (\w+?\d)\b", l):
            if m[1] != scene and re.fullmatch(r"(free|away|near|meet|close|through)\d", m[1]): scene = m[1]
        if not (m := re.search(r"^(\S+) jump watch: (\S+) e(\d+) (.*)", l)): continue
        at, what, e, rest = m.groups()
        if " up, clip" in rest: up[e] = [None, scene]
        elif (m := re.search(r"([\d.]+) s in the air, hips ([-\d.]+) m up \(last frame ([-\d.]+)\): clip now (\S+)", rest)) and "jumppack" not in m[4] and "recovery" not in m[4] and float(m[3]) >= 2:
            up.setdefault(e, [None, scene])[0] = f"{m[4]} at {m[1]} s, {m[3]} m up"
        elif m := re.search(r"(DOWN|GONE in the air) after ([\d.]+) s(?:, top ([\d.]+) m, ([\d.]+) m on, in the frame before ([\d.]+) m up)?", rest):
            by, sc = up.pop(e, [None, scene])
            if m[1] != "DOWN": by = by or rest.split(";")[0]
            elif not by and float(m[2]) < 1.7: by = f"? from {m[5]} m"     # (a slow frame at the end of a whole jump is no fall)
            kind = "whole" if not by else re.sub(r" at .*|_\d.*| after .*", "", by)
            sums[sc[:-1]][kind] += 1
            print(f"{at[:8]} {sc:8} {what.replace('(Clone)', ''):32} e{e:5} {m[2]} s, top {m[3] or '-'} m, {m[4] or '-'} m far: " + (f"BROKEN OFF by {by}" if by else "whole"))
    for k, c in sums.items(): print(f"{k:8}", ", ".join(f"{n} {w}" for w, n in c.most_common()))
