#!/usr/bin/env python3
"""Works off a plan of dow4-balance (tools/arena_plan.py there) in the shared sandbox, one launch of about 14 minutes at a time, and gives the
sandbox free in between. Can be stopped and started again: finished fights are not repeated.

    tools/arena_run.py <plan.jsonl> <results.jsonl> [--launches N]
"""
import argparse, collections, json, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPOTS = [(-142, 47), (202, -201), (-22, 23), (90, -89), (314, -105), (-14, -201), (218, 15), (242, 151), (-62, -337)]   # open ground, OrkTest


def army(ids):
    return ",".join(f"{u}*{n}" for u, n in collections.Counter(ids).items())


def numbers(cards, facs):
    d = json.load(open(cards)); r = {u["id"]: u for u in d["units"] if u["id"].split("_")[1] in facs}
    for o in d["options"]:
        if o["building"].split("_")[1] in facs: r[o["building"] + " " + o["unit"]] = o
    return r


def main():
    p = argparse.ArgumentParser(); p.add_argument("plan"); p.add_argument("results"); p.add_argument("--launches", type=int, default=99)
    p.add_argument("--cards", help="unitcards.json the plan was made from: stop when a faction of the plan has other numbers in the game")
    a = p.parse_args()
    plan = [json.loads(l) for l in open(a.plan)]
    name = os.path.basename(a.results).rsplit(".", 1)[0]
    empty = 0
    for launch in range(a.launches):
        done = {json.loads(l)["id"] for l in open(a.results)} if os.path.exists(a.results) else set()
        todo = [f for f in plan if f["id"] not in done]
        print(time.strftime("%T"), f"{len(done & {f['id'] for f in plan})} of {len(plan)} done", flush=True)
        if not todo: return
        tsv = f"{ROOT}/out/{name}.tsv"; out = f"{ROOT}/out/runs/{name}-{int(time.time())}"
        with open(tsv, "w") as o:
            o.write("set\ttimeout\t150\nset\treal\t640\n")
            for x, y in SPOTS: o.write(f"spot\t{x}\t{y}\n")
            for f in todo[:900]:
                one, two = (f["ay"], f["ax"]) if f["swap"] else (f["ax"], f["ay"])
                o.write(f"fight\t{f['id']}\t{f['gap']}\t{army(one)}\t{army(two)}\n")
        with open(f"{ROOT}/out/{name}.log", "a") as log:
            subprocess.run([f"{ROOT}/tools/arena.sh", tsv, out], stdout=log, stderr=log)
        if a.cards and os.path.exists(f"{out}/factions/unitcards.json"):
            facs = {f[k] for f in plan for k in "xy"}; was, now = numbers(a.cards, facs), numbers(f"{out}/factions/unitcards.json", facs)
            diff = sorted(k for k in was.keys() | now.keys() if was.get(k) != now.get(k))
            if diff: sys.exit(f"numbers changed since the plan was made, this launch is not counted: {diff[:8]}")
        by = {f["id"]: f for f in todo}; new = 0
        raw = f"{out}/factions/arena.jsonl"
        if os.path.exists(raw):
            with open(a.results, "a") as o:
                for l in open(raw, encoding="utf-8"):
                    try: r = json.loads(l)
                    except ValueError: continue          # cut off when the game was closed
                    f = by.get(r["id"])
                    if f is None: continue
                    if f["swap"]: r["a"], r["b"] = r["b"], r["a"]; r["want"].reverse(); r["end"] = {"A": "B", "B": "A"}.get(r["end"], r["end"])
                    o.write(json.dumps({**{k: f[k] for k in ("tier", "x", "y", "wx", "wy", "swap")}, **r}) + "\n"); new += 1
        empty = 0 if new else empty + 1
        if empty == 3: sys.exit("three launches without a result: see the log")
        time.sleep(20)                                   # somebody else's turn


main()
