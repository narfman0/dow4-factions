#!/usr/bin/env python3
"""Compare the per-tick checksums of two runs of one battle (plugin [Test] Checksums, debug/checksums.tsv).

    checksum_compare.py [--label B] [--min-ticks 1000] <recorded.tsv> <replayed.tsv>
    checksum_compare.py --selftest

Prints what the two launches started with, how many ticks were compared, the first tick that differs, the game systems
that differ there, and one line "VERDICT <label>: SAME | DIVERGED | NO ANSWER ...".
Exit code 0 = same, 1 = diverged, 2 = no answer (too few ticks, a hole, an unreadable or empty file). Too little data is
never "same".

A system's sum covers that system alone, so the systems named at the first tick are the ones that really differed.
"random" is the state of the battle's random generator at the end of the tick: when only it differs, one run drew
another number of random values than the other.
"""
import argparse
import os
import sys
import tempfile

SHOWN = 12
# what the game itself sums as shipped (Patch 2), so what a server compares; the generator goes into the sum as well
ONLINE = ("random", "SpatialSystem", "EntitySystem", "OutcomeSystem", "ResourceSystem")


class Bad(Exception):
    pass


def read(path):
    """-> (heads: list of (key, value), rows: tick -> {column: value})"""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as e:
        raise Bad(f"{path}: {e.strerror}")
    if not text.strip():
        raise Bad(f"{path}: empty file")
    lines = text.split("\n")
    lines.pop()   # behind the last newline: nothing, or a line a crash cut short
    heads, rows, columns = [], {}, None
    for n, line in enumerate(lines, 1):
        if line.startswith("# "):
            key, _, value = line[2:].partition(" ")
            heads.append((key, value))
        elif line.startswith("tick\t"):
            columns = line.split("\t")
            if len(set(columns)) != len(columns):
                raise Bad(f"{path}:{n}: a column name twice")
        elif line:
            cells = line.split("\t")
            if columns is None or len(cells) != len(columns) or not cells[0].lstrip("-").isdigit():
                raise Bad(f"{path}:{n}: not a checksum line")
            tick = int(cells[0])
            if tick in rows:
                raise Bad(f"{path}:{n}: tick {tick} twice")
            rows[tick] = dict(zip(columns[1:], cells[1:]))
    if not rows:
        raise Bad(f"{path}: no ticks")
    return heads, rows


def values(heads, key):
    return [v for k, v in heads if k == key]


def start_state(a, b, names=("recorded", "replayed")):
    """Lines about what the two processes started the battle with."""
    out = []
    for key in ("plugin", "scenario", "multiplayer", "seed", "operators", "slot", "pack", "twins", "registry"):
        x, y = values(a, key), values(b, key)
        if x == y:
            out.append(f"  {key}: same ({len(x)})" if len(x) != 1 else f"  {key}: same ({x[0]})")
            continue
        out.append(f"  {key}: DIFFERENT")
        out += [f"    only {names[0]}: {v}" for v in x if v not in y]
        out += [f"    only {names[1]}: {v}" for v in y if v not in x]
        if sorted(x) == sorted(y):
            out.append("    (same entries in another order)")
    return out


def differing(x, y):
    """Columns that differ, in the game's order; 'sum' (the total) left out."""
    names = [c for c in x if c != "sum"] + [c for c in y if c not in x]
    return [c for c in names if x.get(c) != y.get(c)]


def compare(path_a, path_b, label, min_ticks, out=print, names=("recorded", "replayed")):
    def verdict(code, text):
        out(f"VERDICT {label}: {text}")
        return code

    try:
        (ha, a), (hb, b) = read(path_a), read(path_b)
    except Bad as e:
        return verdict(2, f"NO ANSWER, {e}")

    out(f"{label}: {names[0]} {len(a)} ticks ({min(a)}..{max(a)}), {names[1]} {len(b)} ticks ({min(b)}..{max(b)})")
    out("start state:")
    for line in start_state(ha, hb, names):
        out(line)
    for name, heads in ((names[0], ha), (names[1], hb)):
        ex = values(heads, "exception")
        if ex:
            sim = sum(1 for v in ex if " simulation " in f" {v} ")
            out(f"exceptions in the {name} run: {len(ex)} ({sim} on the simulation thread)")
            for v in ex[:5]:
                out("    " + v)
        for v in values(heads, "game-says-invalid"):
            out(f"the game's own check in the {name} run: first invalid tick {v}")

    common = sorted(set(a) & set(b))
    if not common:
        return verdict(2, "NO ANSWER, the two runs have no tick in common")
    first = next((t for t in common if a[t] != b[t]), None)
    if common[0] > 1:
        out(f"note: the first ticks are missing, comparison starts at tick {common[0]}")
    # inside the common range both files must be complete, else "same" would hide something
    holes = [t for t in range(common[0], common[-1] + 1) if t not in a or t not in b]
    done = len(common) if first is None else common.index(first)
    out(f"ticks compared: {len(common)} ({common[0]}..{common[-1]}), equal before the first difference: {done}")

    if first is None:
        if holes:
            return verdict(2, f"NO ANSWER, {len(holes)} ticks missing inside the range (first {holes[0]})")
        if len(common) < min_ticks:
            return verdict(2, f"NO ANSWER, only {len(common)} ticks compared (all equal), {min_ticks} wanted")
        return verdict(0, f"SAME, {len(common)} ticks equal ({len(common) / 16:.0f} s of play)")

    if any(c in a[first] for c in ONLINE[1:]):
        t = next((t for t in common if any(a[t].get(c) != b[t].get(c) for c in ONLINE)), None)
        out("in the systems the game compares online: " + ("no difference in any tick" if t is None else f"first difference at tick {t}"))
    systems = differing(a[first], b[first])
    out(f"first differing tick: {first} ({first / 16:.1f} s)")
    out("systems that differ there:")
    for c in systems[:SHOWN]:
        out(f"    {c}: {a[first].get(c, 'absent')} / {b[first].get(c, 'absent')}")
    if len(systems) > SHOWN:
        out(f"    and {len(systems) - SHOWN} more")
    if not systems:
        out("    none: only the total differs")
    seen = set(systems)
    joined = []
    for t in common[done + 1:done + 65]:
        new = [c for c in differing(a[t], b[t]) if c not in seen]
        seen.update(new)
        if new:
            joined.append(f"    tick {t}: {', '.join(new[:SHOWN])}")
    if joined:
        out("systems that follow within 64 ticks:")
        for line in joined[:SHOWN]:
            out(line)
    if holes:
        out(f"note: {len(holes)} ticks missing inside the range (first {holes[0]})")
    return verdict(1, f"DIVERGED at tick {first} after {done} equal ticks, first in: {', '.join(systems[:5]) or 'total only'}"
                   + (f" and {len(systems) - 5} more" if len(systems) > 5 else ""))


# --------------------------------------------------------------------------------------------------------- self-test

def selftest():
    failed = []
    with tempfile.TemporaryDirectory() as d:
        def make(name, ticks, change=None, heads=(), skip=(), tail=""):
            p = os.path.join(d, name)
            with open(p, "w", encoding="utf-8") as f:
                f.write("# checksums 1\n# seed 42\n# registry unit 10 order AA set BB\n")
                for h in heads:
                    f.write("# " + h + "\n")
                f.write("tick\tsum\trandom\tEntitySystem\tAISystem\n")
                for t in ticks:
                    if t in skip:
                        continue
                    row = {"sum": f"{t:08X}", "random": f"{t * 7:016X}", "EntitySystem": f"{t * 3:08X}", "AISystem": f"{t * 5:08X}"}
                    if change:
                        change(t, row)
                    f.write("\t".join([str(t)] + list(row.values())) + "\n")
                f.write(tail)
            return p

        def ai_from(n):
            def change(t, row):
                if t >= n:
                    row["AISystem"] = "DEADBEEF"
                    row["sum"] = "BADC0DE0"
                if t >= n + 3:
                    row["EntitySystem"] = "DEADBEEF"
            return change

        def total_only(t, row):
            if t == 1500:
                row["sum"] = "0"

        full = make("full.tsv", range(2000))
        cases = [
            ("equal files", full, make("same.tsv", range(2000)), 0, "SAME, 2000 ticks"),
            ("replay ends earlier", full, make("short.tsv", range(1500)), 0, "SAME, 1500 ticks"),
            ("line cut by a crash", full, make("cut.tsv", range(1500), tail="1500\t00"), 0, "SAME, 1500 ticks"),
            ("mismatch", full, make("diff.tsv", range(2000), ai_from(1234)), 1, "DIVERGED at tick 1234 after 1234 equal ticks, first in: AISystem"),
            ("mismatch in a short file", full, make("diff2.tsv", range(20), ai_from(7)), 1, "DIVERGED at tick 7"),
            ("only the total differs", full, make("total.tsv", range(2000), total_only), 1, "total only"),
            ("few ticks", full, make("few.tsv", range(50)), 2, "only 50 ticks"),
            ("empty file", full, make("x", []), 2, "no ticks"),
            ("no common tick", full, make("late.tsv", range(5000, 7000)), 2, "no tick in common"),
            ("hole", full, make("hole.tsv", range(2000), skip=range(700, 710)), 2, "10 ticks missing"),
            ("tick twice", full, make("twice.tsv", list(range(2000)) + [5]), 2, "twice"),
            ("missing file", full, os.path.join(d, "none.tsv"), 2, "No such file"),
        ]
        zero = os.path.join(d, "zero.tsv")
        open(zero, "w").close()
        cases.append(("file of zero bytes", zero, zero, 2, "empty file"))
        heads = make("heads.tsv", range(2000), heads=["registry ability 1 order X set Y", "exception 5 simulation Resource.Plan NullReferenceException: x"])
        cases.append(("another start state", full, heads, 0, "SAME"))
        for what, a, b, code, words in cases:
            lines = []
            got = compare(a, b, "T", 1000, lines.append)
            text = "\n".join(lines)
            ok = got == code and words in lines[-1] and lines[-1].startswith("VERDICT T: ")
            if what == "another start state":
                ok = ok and "registry: DIFFERENT" in text and "1 on the simulation thread" in text
            if what == "mismatch":
                ok = ok and "tick 1237: EntitySystem" in text
            print(("ok   " if ok else "FAIL ") + what + " -> " + lines[-1])
            if not ok:
                failed.append(what)
    print(f"{len(cases)} checks, {len(failed)} failed")
    return 1 if failed else 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("recorded")
    p.add_argument("replayed")
    p.add_argument("--label", default="run")
    p.add_argument("--min-ticks", type=int, default=1000)
    o = p.parse_args()
    return compare(o.recorded, o.replayed, o.label, o.min_ticks)


if __name__ == "__main__":
    sys.exit(main())
