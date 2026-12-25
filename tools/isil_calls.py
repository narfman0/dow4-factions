#!/usr/bin/env python3
"""Per-method call summary of ISIL files: which calls of interest each method makes.

    tools/isil_calls.py <dir or file>... [--match REGEX] [--unnamed]

For an id audit: lists per method the named calls matching the regex (default: anything that
reads, compares or looks up an identifier) so the methods where two id sources meet stand out.
`--unnamed` prints the most frequent call addresses that have no name (to identify generic
instantiations such as Dictionary<string,int>.TryGetValue by hand).
"""
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import isil  # noqa: E402

DEFAULT = (r"Identifier|String\.(op_|Equals|Compare|StartsWith|Contains)|Contains|TryGetValue|ContainsKey|GetValueOrDefault|IndexOf|"
           r"Blackboard\.|System\.|TryGetData|TryGetEntry|get_Item|GamePhase|Option|Whitelist|Research|Upgrade|Stratagem")


def main():
    args = sys.argv[1:]
    rx = DEFAULT
    if "--match" in args:
        i = args.index("--match")
        rx = args[i + 1]
        del args[i:i + 2]
    unnamed = "--unnamed" in args
    args = [a for a in args if not a.startswith("--")]
    rx = re.compile(rx)
    addr = isil.addresses()
    files = []
    for a in args:
        if os.path.isdir(a):
            for root, _, fs in os.walk(a):
                files += [os.path.join(root, f) for f in fs if f.endswith(".txt")]
        else:
            files.append(isil.find(a))
    freq = collections.Counter()
    for path in sorted(files):
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().split("\n")
        starts = [i for i, l in enumerate(lines) if l.startswith("Method: ")]
        shown = False
        for n, i in enumerate(starts):
            end = starts[n + 1] if n + 1 < len(starts) else len(lines)
            body = lines[i:end]
            if "ISIL:" not in body:
                continue
            calls = collections.OrderedDict()
            lits = []
            for l in body[body.index("ISIL:") + 1:]:
                m = re.search(r"Call(?:NoReturn)? (\S+?),", l + ",")
                if m and "Call" in l:
                    t = m.group(1)
                    if t.startswith("0x"):
                        names = addr.get(int(t, 16))
                        if names:
                            t = names[0] + ("(+%d)" % (len(names) - 1) if len(names) > 1 else "")
                        else:
                            freq[t] += 1
                            continue
                    if rx.search(t):
                        calls[t] = calls.get(t, 0) + 1
                for s in re.findall(r'"((?:bdg|unit|con|upg|res|strat|abi|mod|gp)_[a-z0-9_]+)"', l):
                    lits.append(s)
            if not calls and not lits:
                continue
            if not shown:
                print("#### " + os.path.basename(path)[:-4])
                shown = True
            sig = lines[i][8:]
            name = sig.split("(")[0].split()[-1]
            print("  %s: %s%s" % (name, ", ".join(k + ("x%d" % v if v > 1 else "") for k, v in calls.items()),
                                  ("  LITERALS " + ",".join(sorted(set(lits)))) if lits else ""))
    if unnamed:
        for t, c in freq.most_common(60):
            print(c, t)


if __name__ == "__main__":
    main()
