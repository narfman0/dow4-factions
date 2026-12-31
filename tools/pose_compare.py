#!/usr/bin/python3
"""pose_compare.py <run A> <run B>: do two versions of the plugin give pack models the same poses in paired moves?
Both runs were made with PoseLog=true (debug/poses.tsv: model, height, donor, clip, frame, checksum of all its joints). A pose that both runs made is
the same or it is not; a match never makes exactly the same ones. Measure two runs of one
version first: move_TOhostile_F and hostile_TOmove_F are two clips each of that name (motion/ and sync-combat/), and a single frame can differ by a rounding. Prints per model: poses in both, equal, different. Exit code 1 when a model
without the mark "leftHanded" differs; name the marked ones with --marked a,b."""
import collections, os, sys


def read(d):
    p = next(x for x in (d, d + "/factions/poses.tsv", d + "/poses.tsv") if os.path.isfile(x))
    return {tuple(l[:5]): l[5] for l in (x.rstrip("\r\n").split("\t") for x in open(p)) if len(l) == 6}


def main():
    a = sys.argv[1:]; marked = set(a.pop(a.index("--marked") + 1).split(",")) if "--marked" in a else set(); a = [x for x in a if x != "--marked"]
    A, B = read(a[0]), read(a[1]); n = collections.defaultdict(lambda: [0, 0, set()]); bad = 0
    for k in A.keys() & B.keys():
        r = n[k[0]]; r[A[k] != B[k]] += 1
        if A[k] != B[k]: r[2].add(k[3])
    print("model\tposes in both\tequal\tdifferent\tclips that differ")
    for m, (same, other, clips) in sorted(n.items()):
        print(f"{m}{' (marked)' if m in marked else ''}\t{same + other}\t{same}\t{other}\t{len(clips)}"); bad += m not in marked and other > 0
    sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
