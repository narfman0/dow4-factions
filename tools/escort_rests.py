#!/usr/bin/env python3
"""escort_rests.py <factions.log>...: the "track" lines of a run (tools/escort_test.sh), one line for every rest of a commander:
where he stood still for 3 seconds or more, how long, and how near the nearest of his escort and of the squad he has joined stood
to his middle at the end of it. Below 1.5 m a model touches the Tau Commander's suit."""
import re, sys

LINE = re.compile(r"track tick (\d+): \S+ #(\d+) at \S+ circle \S+; \S+ at (\S+?); metres from it: ([^;\r\n]*)(?:; with #(\d+), its (\d+) from (\S+))?")
for path in sys.argv[1:]:
    now, rests = {}, []
    for m in LINE.finditer(open(path, errors="replace").read()):
        tick, him, at = int(m[1]), m[2], m[3]
        own = [float(x) for x in re.findall(r" (\d+\.\d+)", " " + m[4])]
        r = now.get(him)
        if not r or r["at"] != at or r["with"] != m[5]:
            now[him] = r = {"him": him, "at": at, "with": m[5], "from": tick, "n": 0, "least": 1e9}
            rests.append(r)
        r["n"] += 1
        near = [min(own) if own else 99, float(m[7]) if m[7] and float(m[7]) >= 0 else 99]
        r["own"], r["squad"], r["to"] = near[0], near[1], tick
    rests = [r for r in rests if r["n"] >= 3]
    bad = [r for r in rests if min(r["own"], r["squad"]) < 1.5]
    print(f"== {path}")
    for r in rests:
        print(f"#{r['him']} ticks {r['from']}-{r['to']} at {r['at']}{' with #' + r['with'] if r['with'] else ' alone'}: escort {'%.2f m' % r['own'] if r['own'] < 99 else 'gone'}"
              + (f", squad {r['squad']:.2f} m" if r["squad"] < 99 else "") + ("   INSIDE" if r in bad else ""))
    if rests:
        print(f"{len(rests)} rests, {len(bad)} with a model inside him; nearest escort {min(r['own'] for r in rests):.2f} m"
              + (f", nearest of a squad {min(r['squad'] for r in rests):.2f} m" if any(r["squad"] < 99 for r in rests) else ""))
