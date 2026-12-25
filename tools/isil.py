#!/usr/bin/env python3
"""Read one method of the Cpp2IL ISIL dump with its calls named.

    tools/isil.py <Type file stem or path> [method name substring] [--all] [--raw]

Cpp2IL's ISIL leaves most calls as bare addresses. This prints, per method, only the lines that
say something (calls, field loads and stores at an offset, string literals, compares), and names
the call targets from a method address list (LibCpp2IL: `<scratch>/il2dump/out/dump.cs`, made by
DoW-study's `scripts/il2cpp-dump`). An address shared by several methods (folded code) shows every
candidate count, e.g. `List<T>.Contains (+41 folded)`: read such a name as "something of this shape".

Environment: DOW4_SCRATCH (default ~/.hermes/cache/scratch).
Without a method name it lists the methods of the type. `--all` prints every ISIL line.
"""
import os
import pickle
import re
import sys

S = os.environ.get("DOW4_SCRATCH", os.path.expanduser("~/.hermes/cache/scratch"))
ISIL = os.path.join(S, "cpp2il/out-isil/IsilDump")
DUMP = os.path.join(S, "il2dump/out/dump.cs")
CACHE = os.path.join(S, "il2dump/out/addr.pickle")


def addresses():
    if os.path.exists(CACHE) and os.path.getmtime(CACHE) >= os.path.getmtime(DUMP):
        with open(CACHE, "rb") as f:
            return pickle.load(f)
    out = {}
    typ = None
    va = None
    head = re.compile(r"^(?:namespace \S+ // )?(?:class|struct|enum|interface) (\S+)")
    with open(DUMP, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("    // VA: 0x"):
                va = int(line.split()[2], 16)
                continue
            if va is not None:
                if va:
                    m = re.match(r"\s+(?:static )?\S.*? (\S+)\(", line)
                    name = (typ or "?").split(".")[-1] + "." + (m.group(1) if m else line.strip())
                    out.setdefault(va, []).append(name)
                va = None
                continue
            m = head.match(line)
            if m:
                typ = m.group(1)
    with open(CACHE, "wb") as f:
        pickle.dump(out, f)
    return out


def find(stem):
    if os.path.exists(stem):
        return stem
    hits = []
    for root, _, files in os.walk(ISIL):
        for fn in files:
            if fn == stem + ".txt":
                hits.append(os.path.join(root, fn))
    if not hits:
        sys.exit("no ISIL file named " + stem + ".txt")
    return sorted(hits, key=len)[0]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    everything = "--all" in sys.argv
    if not args:
        sys.exit(__doc__)
    path = find(args[0])
    want = args[1] if len(args) > 1 else None
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().split("\n")
    starts = [i for i, l in enumerate(lines) if l.startswith("Method: ")]
    if want is None:
        for i in starts:
            print(lines[i][8:])
        return
    addr = addresses()
    keep = re.compile(r"Call|\[r[a-z0-9]+\+\d+\]|\"")
    noise = re.compile(r"\[r[a-z0-9]+\+(309|228|224|24|16|32|40)\]|\[r[sb]p[+-]|bts |btr |il2cpp_runtime_class_init|il2cpp_value_box")
    field = re.compile(r"\[(r[a-z0-9]+)\+(\d+)\]")
    for n, i in enumerate(starts):
        sig = lines[i][8:]
        name = sig.split("(")[0].split()[-1]
        if want != name and want not in sig:
            continue
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        body = lines[i:end]
        try:
            at = body.index("ISIL:")
        except ValueError:
            continue
        print("==== " + sig)
        for l in body[at + 1:]:
            if not l.strip():
                continue
            if not everything and not keep.search(l):
                continue
            if not everything and "Call" not in l and noise.search(l):
                continue
            l = field.sub(lambda m: "[%s+0x%X]" % (m.group(1), int(m.group(2))), l)
            m = re.search(r"Call(?:NoReturn)? 0x([0-9A-Fa-f]+)", l)
            if m:
                names = addr.get(int(m.group(1), 16))
                if names:
                    extra = " (+%d folded)" % (len(names) - 1) if len(names) > 1 else ""
                    l = l.replace("0x" + m.group(1), names[0] + extra)
                    if "il2cpp_codegen" in l:
                        continue
            print(l[:230])


if __name__ == "__main__":
    main()
