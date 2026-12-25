#!/usr/bin/env python3
"""Clear spots around a start position on a dumped map, for tools/showcase.sh position lists.

    showcase_spots.py <battlefield.json> <x> <y> [--count 12] [--clearance 12] [--spacing 30] [--radius 130]
                      [--keep "x;y|x;y..."] [--avoid "x;y;r|..."] [--within "x0;y0;x1;y1|..."] [--check "x;y|..."]

Prints "x;y|x;y|..." (the form of the plugin's StructPositions / UnitPositions keys): spots with at least
--clearance to blocked ground, --spacing apart from each other and from the --keep spots, nearest to the start
first. --avoid keeps a radius around other things free (the HQ, a unit grid). --within takes spots only inside
the given rectangles (a slot's own yard: a spot in a neighbour's base is built over by that neighbour's AI).
--check prints the clearance of given spots instead (and, with --within, whether each lies inside). Needs ../dow4-mods/tools/mapgeo.py (env MAPGEO overrides the folder); the battlefield file is your
own dump of the game's map data and is not part of this repository.
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.environ.get("MAPGEO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "dow4-mods", "tools")))
from mapgeo import MapGeo  # noqa: E402


def pts(s, n=2):
    out = []
    for part in (s or "").split("|"):
        a = [float(v) for v in part.split(";") if v != ""]
        if len(a) >= n:
            out.append(tuple(a[:n]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("battlefield")
    ap.add_argument("x", type=float)
    ap.add_argument("y", type=float)
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--clearance", type=float, default=12)
    ap.add_argument("--spacing", type=float, default=30)
    ap.add_argument("--radius", type=float, default=130)
    ap.add_argument("--keep", default="")
    ap.add_argument("--avoid", default="")
    ap.add_argument("--within", default="")
    ap.add_argument("--check", default="")
    a = ap.parse_args()
    boxes = [(min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])) for b in pts(a.within, 4)]

    def inside(x, y):
        return not boxes or any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in boxes)

    bf = json.load(open(a.battlefield))
    geo = MapGeo(bf.get("Data", bf) if "ConvexPolygons" not in bf else bf)
    if a.check:
        for x, y in pts(a.check):
            print(f"{x:g};{y:g} clearance {geo.clearance(x, y):.1f}" + ("" if inside(x, y) else "  OUTSIDE --within"))
        return
    keep, avoid = pts(a.keep), pts(a.avoid, 3)
    cand = []
    step = 4
    n = int(a.radius // step)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = round(a.x) + i * step, round(a.y) + j * step
            d = math.hypot(x - a.x, y - a.y)
            if d > a.radius or not inside(x, y) or geo.clearance(x, y) < a.clearance:
                continue
            if any(math.hypot(x - ax, y - ay) < r for ax, ay, r in avoid):
                continue
            cand.append((d, x, y))
    cand.sort()
    got = []
    for _, x, y in cand:
        if len(got) >= a.count:
            break
        if all(math.hypot(x - px, y - py) >= a.spacing for px, py in keep + got):
            got.append((x, y))
    print("|".join(f"{x:g};{y:g}" for x, y in got))
    if len(got) < a.count:
        print(f"only {len(got)} of {a.count} spots", file=sys.stderr)


if __name__ == "__main__":
    main()
