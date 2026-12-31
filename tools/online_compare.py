#!/usr/bin/env python3
"""Did two PCs compute the same online match? Compares their recordings ([Multiplayer] Record, or online-test.txt).

    online_compare.py <first PC> <second PC> [--names Me,Alex] [--min-ticks 1000]
    online_compare.py --selftest

Each PC: the folder BepInEx/plugins/DoW4Factions/online, or a zip of it. A folder in there is one battle: checksums.tsv, orders.tsv, replay.json,
factions.log. Battles are paired by map and random seed, which the server gives to all players. For each pair: what the two PCs started with, every
tick compared, the first system that differs, the first order that differs, what the server and our own watch reported.
Exit code 0 = every pair the same, 1 = something differs, 2 = no answer (nothing to pair, too few ticks).
"""
import argparse
import os
import re
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checksum_compare as cc  # noqa: E402


def battles(root):
    """-> {(scenario, seed): folder}, [notes]"""
    found, notes = {}, []
    for folder, _, files in sorted(os.walk(root)):
        if "checksums.tsv" not in files:
            continue
        try:
            heads, rows = cc.read(os.path.join(folder, "checksums.tsv"))
        except cc.Bad as e:
            notes.append(f"not usable: {os.path.basename(folder)}: {str(e).split(': ', 1)[-1]}")
            continue
        key = (cc.values(heads, "scenario") or ["?"])[0], (cc.values(heads, "seed") or ["?"])[0]
        if key in found:
            notes.append(f"two battles with the same map and seed, the later one counts: {os.path.basename(folder)}")
        found[key] = folder
    return found, notes


# a PC reports that it has shown a notification: sent by the picture's side, at another tick on every PC when they do not share a server
NOT_ORDERS = "TriggerNotificationReceived"


def commands(folder):
    """The orders of all players as the battle executed them: [(tick, text without the running number)]"""
    try:
        with open(os.path.join(folder, "orders.tsv"), encoding="utf-8", errors="replace") as f:
            rows = [x.rstrip("\n").split("\t", 2) for x in f if x.endswith("\n")]
    except OSError:
        return None
    return [(int(r[0]), re.sub(r" request \d+ ", " ", r[2])) for r in rows if len(r) == 3 and r[1] == "command" and NOT_ORDERS not in r[2]]


def orders(a, b, names, last, out):
    x, y = commands(a), commands(b)
    if x is None or y is None:
        out("orders: not recorded on " + " and ".join(n for n, v in zip(names, (x, y)) if v is None))
        return True
    x, y = [r for r in x if r[0] <= last], [r for r in y if r[0] <= last]
    for i in range(max(len(x), len(y))):
        p, q = (v[i] if i < len(v) else None for v in (x, y))
        if p != q:
            out(f"orders: DIFFERENT from number {i + 1} on")
            for n, r in zip(names, (p, q)):
                out(f"    {n}: " + (f"tick {r[0]}, {r[1]}" if r else "no more orders"))
            return False
    out(f"orders: the same {len(x)} on both")
    return True


def entries(folder, name):
    """{(kind, id): code} of a list the plugin wrote beside the recording (plugin/Fingerprint.cs), None without one."""
    try:
        with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as f:
            rows = [x.rstrip("\n").split("\t") for x in f if not x.startswith("#")]
    except OSError:
        return None
    return {(r[0], r[1]): r[2] for r in rows if len(r) == 3}


def data(a, b, names, out):
    """Units, weapons, abilities ... whose numbers differed between the PCs when the battle began."""
    same = True
    for name, what in (("data_battle.tsv", "the game's data"), ("data_copies.tsv", "the packs' copies")):
        x, y = entries(a, name), entries(b, name)
        if not x or not y:
            out(f"{what}: no list on " + " and ".join(n for n, v in zip(names, (x, y)) if not v))
            continue
        differ = sorted(k for k in x.keys() | y.keys() if x.get(k) != y.get(k))
        if not differ:
            out(f"{what}: the same {len(x)} entries on both")
            continue
        same = False
        out(f"{what}: DIFFERENT in {len(differ)} entries: another mod, version or setting on one PC")
        for k in differ[:20]:
            only = [n for n, v in zip(names, (x, y)) if k in v]
            out(f"    {k[0]} {k[1]}" + (f" (only {only[0]})" if len(only) == 1 else ""))
        if len(differ) > 20:
            out(f"    and {len(differ) - 20} more")
    return same


def compare(root_a, root_b, names, min_ticks, out=print):
    (a, na), (b, nb) = battles(root_a), battles(root_b)
    for n, notes in zip(names, (na, nb)):
        for t in notes:
            out(f"{n}: {t}")
    worst, pairs = 0, [k for k in a if k in b]
    for n, mine, other in ((names[0], a, b), (names[1], b, a)):
        for k in mine:
            if k not in other:
                out(f"only {n} has {os.path.basename(mine[k])} ({k[0]}, seed {k[1]})")
    if not pairs:
        out("RESULT: NO ANSWER, no battle was recorded on both PCs")
        return 2
    for i, k in enumerate(pairs, 1):
        out("")
        fa, fb = (os.path.join(r[k], "checksums.tsv") for r in (a, b))
        rc = cc.compare(fa, fb, f"battle {i}", min_ticks, out, names)
        (ha, ra), (hb, rb) = cc.read(fa), cc.read(fb)
        same = orders(a[k], b[k], names, min(max(ra), max(rb)), out)
        same = data(a[k], b[k], names, out) and same
        for n, h in zip(names, (ha, hb)):
            for key, words in (("async-error", "the server found the PCs out of sync, ticks"), ("fault", "a part of the plugin failed at tick")):
                for v in cc.values(h, key):
                    out(f"{n}: {words} {v}")
                    rc = 1
            if not cc.values(h, "end"):
                out(f"{n}: the recording has no end: the game was closed or crashed during the battle")
        rc = max(rc, 0 if same else 1) if rc != 2 or same else 1
        worst = 1 if 1 in (rc, worst) else max(worst, rc)
    out("")
    out("RESULT: " + {0: f"SAME, {len(pairs)} battle(s)", 1: "DIFFERENT, see above", 2: "NO ANSWER for at least one battle"}[worst])
    return worst


# --------------------------------------------------------------------------------------------------------- self-test

def selftest():
    failed = []
    with tempfile.TemporaryDirectory() as d:
        def make(pc, name, seed, ticks=2000, differs=None, cmds=((5, "Move"), (9, "Attack")), heads=(), end=True, lion=None):
            p = os.path.join(d, pc, "online", name)
            os.makedirs(p)
            with open(os.path.join(p, "checksums.tsv"), "w", encoding="utf-8") as f:
                f.write(f"# checksums 1\n# scenario Map_1\n# seed {seed}\n" + "".join(f"# {h}\n" for h in heads) + "tick\tsum\trandom\tEntitySystem\n")
                for t in range(ticks):
                    f.write(f"{t}\t{t:08X}\t{t * 7:016X}\t{'BAD' if differs is not None and t >= differs else format(t * 3, '08X')}\n")
                f.write("# end 1 battle unloaded\n" if end else "")
            with open(os.path.join(p, "orders.tsv"), "w", encoding="utf-8") as f:
                f.writelines(f"{t}\tcommand\t{c}\n" for t, c in cmds)
            if lion:
                with open(os.path.join(p, "data_battle.tsv"), "w", encoding="utf-8") as f:
                    f.write(f"# the game's data 1\nunit\tunit_a\t00\nunit\tunit_lion\t{lion}\n")
            return os.path.join(d, pc)

        one = make("one", "a", 11, lion="AA")
        make("one", "b", 22)
        cases = [("both battles the same, one PC ran longer", make("same", "x", 11, 2100), 0, "SAME, 1 battle"),
                 ("a difference", make("diff", "x", 11, differs=1500), 1, "DIVERGED at tick 1500"),
                 ("another order", make("order", "x", 11, cmds=((5, "Move"), (10, "Attack"))), 1, "orders: DIFFERENT from number 2"),
                 ("only a notification differs", make("note", "x", 11, cmds=((5, "Move"), (7, "operator 0 request 1 " + NOT_ORDERS), (9, "Attack"))), 0, "orders: the same 2"),
                 ("the server's report", make("async", "x", 11, heads=("async-error 100 200",)), 1, "out of sync, ticks 100 200"),
                 ("another mod changed a unit", make("lion", "x", 11, lion="BB"), 1, "    unit unit_lion"),
                 ("the same unit data", make("nolion", "x", 11, lion="AA"), 0, "the same 2 entries"),
                 ("no common battle", make("none", "x", 33), 2, "no battle was recorded on both"),
                 ("a short battle", make("short", "x", 11, 100), 2, "only 100 ticks"),
                 ("closed by force", make("open", "x", 11, end=False), 0, "has no end")]
        make("same", "y", 22)
        cases[0] = (cases[0][0], cases[0][1], 0, "SAME, 2 battle")
        for what, other, code, words in cases:
            lines = []
            got = compare(one, other, ("Me", "Alex"), 1000, lines.append)
            ok = got == code and words in "\n".join(lines)
            print(("ok   " if ok else "FAIL ") + f"{what} -> {got} {lines[-1]}")
            if not ok:
                failed.append(what)
    print(f"{len(cases)} checks, {len(failed)} failed")
    return 1 if failed else 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("first")
    p.add_argument("second")
    p.add_argument("--names", default="first,second")
    p.add_argument("--min-ticks", type=int, default=1000)
    o = p.parse_args()
    names = tuple(o.names.split(",", 1)) if "," in o.names else ("first", "second")
    with tempfile.TemporaryDirectory() as d:
        roots = []
        for i, a in enumerate((o.first, o.second)):
            if zipfile.is_zipfile(a) if os.path.isfile(a) else False:
                a, z = os.path.join(d, str(i)), a
                with zipfile.ZipFile(z) as f:
                    f.extractall(a)   # zipfile drops absolute paths and ".."
            elif not os.path.isdir(a):
                sys.exit(f"{a}: no folder and no zip")
            roots.append(a)
        return compare(roots[0], roots[1], names, o.min_ticks)


if __name__ == "__main__":
    sys.exit(main())
