#!/usr/bin/env python3
"""Summary of one match test run (tools/matchrun.sh): reads the run folder's logs and writes <run dir>/match.md.

  tools/match_summary.py <run dir> <pack id> [--pack-repo <dir>] [--no-write]

Reads (whatever is there; a missing file is said, not an error):
  autoplay.log, status.json, spawns.tsv, Player.log        from dow4-mods' AutoPlay
  factions/factions.log, lockeys.tsv, imagekeys.tsv         from this plugin (Census=true)
What it reports: result and length of the match; what EVERY slot's AI built and produced, side by side (structures per kind
with upgrade stages, production buildings, generators, research centres, units), and the plugin's AI census lines
(phase per slot over time); units the pack's slot produced per unit id; pack models drawn at
least once / never; buildings; voice lines per voice set and shouts without a line; texts answered and unit/building
name keys left without one; unit card pictures served / missed; the pack's own resource (what each source of
its income rule gave, the meter over time, a stock slot of the donor faction beside it); HUD sprite names of the
local player's HUD; every
<Error> class and exception type with a count; 'Battle Disposed' before the end; 'failed to find its
SharedAimBoneWeapon'; donor effects removed and effects playing at the pictures; models that move backwards.
Works on any run folder (a showcase run too): sections without data say so.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().replace("\r", "")
    except OSError:
        return None


def clock(line):
    m = re.match(r"(\d\d):(\d\d):(\d\d)\.(\d+)", line)
    return None if not m else int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + float("0." + m.group(4))


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows]
    return out


def listing(items, limit=60):
    items = list(items)
    more = f" ... (+{len(items) - limit})" if len(items) > limit else ""
    return (" ".join(f"`{i}`" for i in items[:limit]) + more) if items else "(none)"


def resource_section(flines, pid):
    """The pack's own resource (plugin/Resource.cs, pack.json "resource"): totals per source and the meter over
    time from the once-a-minute `resource <pack> slot N: ...` lines, and the meter of one stock slot of the same
    donor faction (`resource stock slot N (<Faction>): ...`) beside it."""
    md = ["", "## Resource"]
    add = md.append
    num = r"([0-9.?]+)"
    rule = [l.split(" resource ", 1)[1] for l in flines if re.search(rf" resource {pid} slot \d+: .* slot of the \w+ broker", l)]
    loaded = [l.split(f" {pid}: ", 1)[1] for l in flines if re.search(rf" {pid}: (resource \"|pack\.json resource)", l)]
    hooks = [l for l in flines if " hooked " in l and "(resource)" in l]
    off = [l for l in flines if "not used (Resources = false)" in l]
    mine, stock = collections.defaultdict(list), collections.defaultdict(list)
    for l in flines:
        m = re.search(rf" resource (\w+) slot (\d+): (.*?), meter {num}/(\S+)(?: \(step (\d+) of (\d+)\))?, \+{num} kills \((-?\d+)\), \+{num} losses \((-?\d+)\), "
                      rf"\+{num} time, \+{num} damage, \+{num} capture \((-?\d+)\) since the last line, donor income calls skipped (-?\d+); totals: (.*)$", l)
        if m and m.group(1) != "stock":
            mine[(int(m.group(2)), m.group(1))].append((clock(l), m))
            continue
        m = re.search(rf" resource stock slot (\d+) \(([^)]*)\): (\w+), meter {num}/(\S+)(?: \(step (\d+) of (\d+)\))?, damage the broker counted {num} \(\+{num} since the last line\)", l)
        if m:
            stock[(int(m.group(1)), m.group(2))].append((clock(l), m))
    for l in loaded[:4]:
        add(f"- pack.json: `{l.strip()[:400]}`")
    for l in rule[:4]:
        add(f"- rule in this battle: `{l.strip()[:400]}`")
    if off:
        add(f"- **Resources = false** in this run: no rule and no name of the pack's own ({len(off)} packs said so); the stock lines below show the donor's own income")
    add(f"- hooks installed for it: {len(hooks)}" + (" (`" + "`, `".join(sorted({re.search(r'hooked (\S+)', h).group(1) for h in hooks})) + "`)" if hooks else ""))
    faults = [l for l in flines if re.search(r" resource: .* failed: | resource: could not hook", l)]
    add(f"- faults (`resource: ... failed`, `could not hook`): **{len(faults)}**" + (f", first: `{faults[0].strip()[:200]}`" if faults else ""))

    def over_time(rows, value):
        t0 = rows[0][0]
        return ", ".join(f"{((t - t0) if t is not None and t0 is not None else 0):.0f} s {value(m)}" for t, m in rows[:40])

    donors = set()
    if not mine:
        add(f"- no `resource <pack> slot N:` census line (Census off, a plugin before batch 8, no \"resource\" block, or Resources=false)")
    for (n, who), rows in sorted(mine.items()):
        last = rows[-1][1]
        tot = last.group(17)
        t = re.search(rf"kills {num} \((\d+)\), losses {num} \((\d+)\), time {num}, damage {num}, capture {num} \((\d+)\), all {num} in (\d+) grants over (\d+) s, skipped (\d+); "
                      rf"(\w+) slot, donor income (\w+), income modifier {num}, damage the donor counted {num}", tot)
        add("")
        add(f"### slot {n}: `{who}` {last.group(3)}" + (" (the pack under test)" if who == pid else ""))
        if t:
            secs = max(1, int(t.group(11)))
            donors.add(t.group(13))
            add(f"- {t.group(13)} slot, donor income **{t.group(14)}**, income modifier {t.group(15)}; {len(rows)} census lines over {secs} s of simulation")
            add("")
            rows_t = [("kills", t.group(1), t.group(2)), ("losses", t.group(3), t.group(4)), ("time", t.group(5), ""), ("damage", t.group(6), ""),
                      ("capture", t.group(7), t.group(8)), ("**all**", t.group(9), f"{t.group(10)} grants")]
            md.extend(table([(a, b, c, f"{float(b) * 60 / secs:.2f}" if re.fullmatch(r"[0-9.]+", b) else "") for a, b, c in rows_t],
                            ("source", "points", "events", "points a minute")))
            add("")
            add(f"- donor income calls skipped: **{t.group(12)}**; damage the donor's broker counted for the slot: {t.group(16)}")
        else:
            add(f"- last line: `{tot[:300]}`")
        add("- meter over time: " + over_time(rows, lambda m: f"{m.group(4)}/{m.group(5)}" + (f" step {m.group(6)}" if m.group(6) else "")))
        add("- earned per line (kills / losses / time / damage / capture): " + over_time(rows, lambda m: "/".join((m.group(8), m.group(10), m.group(12), m.group(13), m.group(14)))))
    control = None
    for (n, who), rows in sorted(stock.items()):
        if "pack" not in who and (not donors or rows[0][1].group(3) in donors) and control is None:
            control = (n, who)
    for (n, who), rows in sorted(stock.items()):
        if control is not None and (n, who) != control and "pack" not in who:
            continue
        last = rows[-1][1]
        secs = (rows[-1][0] - rows[0][0]) if rows[-1][0] is not None and rows[0][0] is not None else 0
        add("")
        add(f"### slot {n}: stock {who}" + (" (the control: the donor's own income)" if (n, who) == control else ""))
        add("- meter over time: " + over_time(rows, lambda m: f"{m.group(4)}/{m.group(5)}" + (f" step {m.group(6)}" if m.group(6) else "")))
        d0, d1 = rows[0][1].group(8), last.group(8)
        add(f"- damage its broker counted: {d1}" + (f" ({(float(d1) - float(d0)) * 60 / secs:.0f} a minute between the first and the last line)"
                                                    if secs > 0 and re.fullmatch(r"[0-9.]+", d1) and re.fullmatch(r"[0-9.]+", d0) and len(rows) > 1 else ""))
        if len(rows) > 1 and secs > 0 and all(re.fullmatch(r"[0-9.]+", r[1].group(4)) for r in (rows[0], rows[-1])):
            gain = float(rows[-1][1].group(4)) - float(rows[0][1].group(4))
            add(f"- meter change between the first and the last line: {gain:+.2f} in {secs:.0f} s ({gain * 60 / secs:+.2f} a minute, spending included)")
    if stock and control is None and not any("pack" in who for _n, who in stock):
        add("- no stock slot of the donor's resource in this match")
    return md


def pack_models(repo):
    """Model names of a pack repo's mapping.json that have a built file, or None."""
    if not repo:
        return None
    text = read(os.path.join(repo, "pack", "mapping.json"))
    if text is None:
        return None
    try:
        doc = json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))
    except ValueError:
        return None
    models = list(doc.get("models", {}))
    built = os.path.join(repo, "out", "models")
    if os.path.isdir(built):
        models = [m for m in models if os.path.exists(os.path.join(built, m + ".tyrm"))]
    return models


def find_repo(root, pid):
    for pj in glob.glob(os.path.join(root, "..", "dow4-*", "pack", "pack.json")):
        text = read(pj) or ""
        if re.search(r'"id"\s*:\s*"%s"' % re.escape(pid), text):
            return os.path.dirname(os.path.dirname(pj))
    return None


def kind_of(ident):
    """A structure or unit id without its family and faction word: bdg_adm_listeningpost_s2 -> listeningpost_s2."""
    m = re.match(r"(?:bdg|unit)_[a-z0-9]+_(.+)$", ident)
    return m.group(1) if m else ident


def ai_section(spawns, flines, plines, slots, diff, slot, pid):
    """What each slot's AI built and produced, side by side (spawns.tsv), and what the plugin's AI census says.

    spawns.tsv names the id the spawn action was created with, so a pack slot's rows carry the donor's ids: the
    table compares kinds (the id without `bdg_<faction>_`), which are the same for a pack and its donor."""
    md = ["", "## AI: what every slot built (side by side)"]
    add = md.append
    info = {int(s[0]): s for s in slots if int(s[0]) > 0}
    struct, unit = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for l in (spawns or "").split("\n")[1:]:
        c = l.split("\t")
        if len(c) < 6 or not c[3].lstrip("-").isdigit() or int(c[3]) <= 0:
            continue
        (unit if c[1] == "unit" else struct)[int(c[3])][c[2]] += 1
    ids = sorted(set(struct) | set(unit) | set(info))
    if not ids or spawns is None:
        add("- no spawns.tsv rows of player slots: nothing to compare")
    else:
        def head(n):
            s = info.get(n)
            who = (s[1] + (" PACK " + s[4] if s[4] else "")) if s else "?"
            return f"slot {n} {who}" + (f" {diff[str(n)]}" if str(n) in diff else "")

        kinds = collections.Counter()
        for n in ids:
            for i, c in struct[n].items():
                kinds[kind_of(i)] += c

        def order(k):
            m = re.match(r"(.*?)(\d*)_s(\d+)$", k)
            return (m.group(1), m.group(2), int(m.group(3))) if m else (k, "", 0)

        rows = [[f"`{k}`"] + [sum(c for i, c in struct[n].items() if kind_of(i) == k) or "" for n in ids] for k in sorted(kinds, key=order)]
        add("Structures per slot from `spawns.tsv` (starting structures included; a kind is the id without `bdg_<faction>_`, `_s2`/`_s3` are upgrade stages):")
        add("")
        md.extend(table(rows, ["structure kind"] + [head(n) for n in ids]))
        add("")
        tot = []
        for n in ids:
            st = struct[n]
            k = collections.Counter()
            for i, c in st.items():
                k[kind_of(i)] += c
            up = sum(c for kk, c in k.items() if re.search(r"_s[2-9]$", kk))
            prod = sum(c for kk, c in k.items() if re.match(r"production\d+_s1$", kk))
            ptypes = len([kk for kk in k if re.match(r"production\d+_s1$", kk)])
            gen = sum(c for kk, c in k.items() if kk.startswith("powergenerator"))
            res = sum(c for kk, c in k.items() if kk.startswith("researchcenter"))
            lp = sum(c for kk, c in k.items() if kk == "listeningpost_s1")
            tot.append((head(n), sum(st.values()), lp, up, f"{prod} ({ptypes} kinds)", gen, res, sum(unit[n].values()), len(unit[n])))
        md.extend(table(tot, ("slot", "structures", "listening posts", "upgrade stages (_s2+)", "production buildings", "power generators", "research centres", "units", "unit kinds")))
        add("")
        for n in ids:
            if unit[n]:
                add(f"- {head(n)} units: " + ", ".join(f"`{kind_of(i)}` x{c}" for i, c in unit[n].most_common()))
        if slot is not None:
            same = [n for n in ids if n != slot and n in info and slot in info and info[n][1] == info[slot][1] and not info[n][4]]
            if same:
                add(f"- control for the pack (same donor faction, stock AI): slot {', '.join(str(n) for n in same)}")
            else:
                add("- no stock slot of the pack's donor faction in this match: compare with the stock allies of the same AI level")
    # the pack's own ids the game was asked to spawn (Player.log has no slot, but only the pack's slot uses its ids)
    own = collections.Counter()
    for l in plines:
        m = re.search(r"Trying to spawn Structure with Identifier: (\S+)", l)
        if m and f"_{pid}_" in m.group(1):
            own[kind_of(m.group(1))] += 1
    if own:
        rep = [f"`{k}` x{c}" for k, c in own.most_common() if c >= 6]
        add(f"- Player.log, structures spawned under `{pid}` ids: {sum(own.values())} of {len(own)} kinds" +
            (f"; **the same building many times: {', '.join(rep)}** (an AI that cannot see what it owns)" if rep else "; none more than 5 times"))
    own_units = collections.Counter()
    for l in plines:
        m = re.search(r"Trying to spawn Unit #\d+ with Identifier: (\S+)", l)
        if m and f"_{pid}_" in m.group(1):
            own_units[kind_of(m.group(1))] += 1
    if own_units:
        add(f"- Player.log, units spawned under `{pid}` ids: {sum(own_units.values())} of {len(own_units)} kinds (starting units and the commander included; "
            "spawns.tsv misses units whose id is translated after its hook): " + ", ".join(f"`{k}` x{c}" for k, c in own_units.most_common()))
    wl = [l for l in plines if "Could not find Whitelist entry for" in l]
    wl_own = [l for l in wl if f"_{pid}_" in l]
    add(f"- `Could not find Whitelist entry` warnings in Player.log: {len(wl)}, naming a `_{pid}_` id: **{len(wl_own)}**")

    # ---- the plugin's AI lines
    setup = [l for l in flines if re.search(r" (ai \w+: |ai: |whitelists: )", l) and " slot " not in l.split(": ", 1)[0]]
    setup += [l for l in flines if re.search(r" ai \w+ slot \d+: (\d+ phases|build spots|planning in|stratagem agents|\d+ upgrade ids)", l)]
    setup += [l for l in flines if re.search(r" hive: \d+ slot lookups ", l)]
    # batch 7: which construction options a pack slot's lookups reach, what the build scheduler made of each spawned
    # building, and the lookup counters (the last line holds the totals)
    options = [l for l in flines if re.search(r" hive: slot \d+ construction option for ", l)]
    sites = [l for l in flines if re.search(r" ai \w+ slot \d+: structure \S+ entity \d+ spawned as ", l)]
    lookups = [l for l in flines if " hive lookups (" in l]
    census = collections.defaultdict(list)
    for l in flines:
        m = re.search(r" ai ((?:stock )?\w+) slot (\d+): phase (\S+) ?([^,]*),", l)
        if m:
            census[(int(m.group(2)), m.group(1))].append((clock(l), m.group(3), m.group(4).strip(), l))
    add("")
    add("### AI census (factions.log, `Census=true`)")
    if not setup and not census:
        add("- no `ai ...` lines in factions.log (a plugin before engine batch 6, or Census off)")
        return md
    for l in setup[:40]:
        add(f"- `{l.strip()[:420]}`")
    if options or sites or lookups:
        add(f"- construction options asked for a pack slot: {len(options)} lines" + (", first ones:" if options else ""))
        for l in options[:6]:
            add(f"  - `{l.strip()[:300]}`")
        confirmed = sum(1 for l in sites if ": confirmed a build request" in l)
        add(f"- spawned buildings seen by a pack slot's build scheduler: {len(sites)} lines, {confirmed} confirmed a build request" + (", first ones:" if sites else ""))
        for l in sites[:8]:
            add(f"  - `{l.strip()[:300]}`")
        if lookups:
            add(f"- `{lookups[-1].strip()[:900]}`")
    for (n, who), rows in sorted(census.items()):
        t0 = rows[0][0]
        steps, last = [], None
        for t, idx, name, _l in rows:
            if idx != last:
                steps.append(f"{idx} {name} at {((t - t0) if t is not None and t0 is not None else 0):.0f} s")
                last = idx
        add(f"- slot {n} ({who}): {len(rows)} census lines; phases: " + "; ".join(steps))
        line = rows[-1][3].strip()
        add(f"  - last: `{line[:3200]}`")
    return md


def summary(run, pid, repo):
    md = []
    add = md.append
    infix = f"_{pid}_"
    auto = read(os.path.join(run, "autoplay.log"))
    player = read(os.path.join(run, "Player.log"))
    flog = read(os.path.join(run, "factions", "factions.log"))
    spawns = read(os.path.join(run, "spawns.tsv"))
    request = read(os.path.join(run, "request.taken.json"))
    status = read(os.path.join(run, "status.json"))
    missing = [n for n, t in (("autoplay.log", auto), ("Player.log", player), ("factions/factions.log", flog), ("spawns.tsv", spawns)) if t is None]
    alines = (auto or "").split("\n")
    plines = (player or "").split("\n")
    flines = (flog or "").split("\n")

    scen = "?"
    if request:
        try:
            scen = json.loads(request).get("scenario", "?")
        except ValueError:
            pass
    add(f"# Match test: pack `{pid}` on `{scen}`")
    add("")
    add(f"Run folder `{os.path.basename(os.path.normpath(run))}`." + (f" Missing: {', '.join(missing)}." if missing else ""))
    if request:
        add(f"Request: `{request.strip()}`")

    # ---- slots
    slot = None
    slots = []
    for l in flines:
        m = re.search(r"battle slot (-?\d+): (\w+), heroes \[([^\]]*)\], AI (\w+)(?:, PACK (\w+))?", l)
        if m:
            slots.append(m.groups())
            if m.group(5) == pid and slot is None:
                slot = int(m.group(1))
    diff = {}
    for l in alines:
        m = re.search(r"slot (\d+): difficulty set to (\w+)", l)
        if m:
            diff[m.group(1)] = m.group(2)

    # ---- result
    add("")
    add("## Result")
    fin = [l for l in alines if " finished: " in l]
    res = [l for l in alines if re.search(r"-> (MatchResult|IngameSequence) at", l)]
    quit_ = [l for l in alines if "phase Quitting" in l]
    start = next((clock(l) for l in alines if "phase Running" in l), None)
    played = None
    for l in res[:1]:
        m = re.search(r"at (\d+) s of play", l)
        if m:
            played = float(m.group(1))
    if played is None and fin and start is not None and clock(fin[0]) is not None:
        played = clock(fin[0]) - start
    # the game writes this line several times: at the first tick with a placeholder ("loss" at game time 0.06) and
    # once at the end with the result; the one with the latest game time is the result
    timed = re.findall(r'"MissionGameTime"\s*:\s*([0-9.]+)\s*,\s*"player_match_outcome"\s*:\s*"(\w+)"', player or "")
    if timed:
        outcome = [max(timed, key=lambda t: float(t[0]))[1]] if max(float(t[0]) for t in timed) > 30 else []
    else:
        outcome = re.findall(r'player_match_outcome"\s*:\s*"(\w+)"', player or "")[-1:]
    # The result screen does not always open after the last headquarters falls, with or without Steam. AutoPlay then says "no result screen 12 s after the end
    # of the match" and quits; without Steam (DIRECT=1) that line has been missing and the run went on to the end of its time. The game has ended the match
    # all the same when its music went over to the end screen.
    silent = not (fin or res) and bool(outcome) and "'Game' -> 'EndScreen'" in (player or "")
    over = bool(fin or res) or silent
    add(f"- match decided: **{'yes' if over else 'NO (the run ended first)'}**" + (f", after {played:.0f} s of play ({played / 60:.1f} min)" if played is not None else ""))
    add(f"- outcome for the local player (slot {slot if slot is not None else '?'}, the pack): **{outcome[0] if outcome else 'not in Player.log'}**" +
        ("" if over or not outcome else " (written when the run was closed, not a result)"))
    if silent:
        when = f"ended at {max(float(t[0]) for t in timed):.0f} s of game time" if timed else "ended, game time not in Player.log"
        add(f"- {when} (telemetry `match_result` and the end screen's music in Player.log); the result screen did not open")
    for l in fin[:1] + res[:2] + quit_[:1]:
        add(f"- AutoPlay: `{l.strip()[:200]}`")
    if status:
        add(f"- status.json: `{status.strip()[:200]}`")
    for l in alines:
        if " teams: team" in l:
            add(f"- {l.split(' teams: ')[1].strip()}")
    if slots:
        add("- slots: " + "; ".join(f"{s[0]} {s[1]}{' PACK ' + s[4] if s[4] else ''} AI {s[3]}{' ' + diff[s[0]] if s[0] in diff else ''}" for s in slots if int(s[0]) > 0))
    disposed = [i for i, l in enumerate(plines) if "-- Battle Disposed --" in l]
    end = next((i for i in range(len(plines) - 1, -1, -1) if "player_match_outcome" in plines[i]), None)
    if disposed:
        early = end is None or disposed[0] < end
        add(f"- `Battle Disposed`: {len(disposed)} time(s), first at Player.log line {disposed[0] + 1}: **{'BEFORE the match result (the battle died)' if early else 'after the match result (normal)'}**")
    else:
        add("- `Battle Disposed`: not in Player.log")
    sim = [l for l in plines if "SimulationException" in l]
    if sim:
        add(f"- **SimulationException: {len(sim)} line(s)**, first: `{sim[0].strip()[:200]}`")

    # ---- every slot's AI side by side
    md.extend(ai_section(spawns, flines, plines, slots, diff, slot, pid))

    # ---- units
    add("")
    add("## Units the pack's slot produced")
    units = collections.Counter()
    for l in plines:
        m = re.search(r"Trying to spawn Unit #\d+ with Identifier: (\S+)", l)
        if m and infix in m.group(1):
            units[m.group(1)] += 1
    rows_u, rows_s = collections.Counter(), collections.Counter()
    first_s = {}
    for l in (spawns or "").split("\n")[1:]:
        c = l.split("\t")
        if len(c) < 6 or slot is None or c[3] != str(slot):
            continue
        (rows_u if c[1] == "unit" else rows_s)[c[2]] += 1
        first_s.setdefault(c[2], c[0])
    if units or rows_u:
        ids = sorted(set(units) | set(rows_u), key=lambda i: (-max(units[i], rows_u[i]), i))
        md.extend(table([(f"`{i}`", units[i], rows_u[i]) for i in ids], ("unit id", "Player.log 'Trying to spawn Unit'", f"spawns.tsv, slot {slot}")))
        add("")
        add(f"Total {sum(units.values())} spawn lines with `{infix}` ids, {len(units)} different units; spawns.tsv has {sum(rows_u.values())} unit rows for slot {slot}"
            " (starting units and the commander count too; spawns.tsv may carry the donor's id where the action was translated later).")
    else:
        add(f"No `Trying to spawn Unit` line with a `{infix}` id" + ("" if player else " (no Player.log)") + ".")

    # ---- models
    add("")
    add("## Pack models drawn")
    drawn_line = [l for l in flines if f" models {pid}: drawn " in l]
    loaded = sorted({m.group(1) for l in flines for m in [re.search(r"loaded model %s/(\S+?)(?: \(override\))?:" % re.escape(pid), l)] if m})
    if drawn_line:
        m = re.search(r"drawn (\d+) of (\d+) \[([^\]]*)\]; never drawn \[([^\]]*)\]", drawn_line[-1])
        add(f"- drawn at least once: {m.group(1)} of {m.group(2)}: {listing(m.group(3).split())}")
        add(f"- **never drawn**: {listing(m.group(4).split())}")
    else:
        all_models = pack_models(repo)
        add(f"- drawn at least once (their files were loaded): {len(loaded)}: {listing(loaded)}")
        if all_models is not None:
            add(f"- **never drawn** (of the {len(all_models)} built models in `{os.path.basename(repo)}`): {listing(sorted(set(all_models) - set(loaded)))}")
        else:
            add("- never drawn: not known (no `models <pack>: drawn` line in the log and no pack repo to compare with)")
    failed = [l for l in flines if re.search(r"model %s/\S+ failed" % re.escape(pid), l)]
    if failed:
        add(f"- **models that failed to load: {len(failed)}**: " + "; ".join(l.split(" model ", 1)[1][:120] for l in failed[:6]))
    blanks = [l.split(" overlay: ", 1)[1] for l in flines if " overlay: " in l and 'mapped to "none"' in l]
    for b in blanks:
        add(f"- {b}")
    facing = [l.split(" facing ", 1)[1] for l in flines if " facing " in l and f" facing {pid}/" in l]
    back = [f for f in facing if "BACKWARDS" in f]
    add(f"- facing while moving: {len(facing)} models measured, **{len(back)} move backwards**" + ("" if facing else " (no `facing` line: Census off, or nothing moved in view)"))
    for f in back:
        add(f"  - {f}")
    for f in facing:
        if "neither" in f:
            add(f"  - {f}")
    follow = [l for l in flines if f" follow {pid}: look " in l]
    if follow or any(" follow" in l for l in flines):
        army = sum(1 for l in follow if "to its army" in l)
        add(f"- follow camera: {len(follow)} looks ({army} at the army, {len(follow) - army} at the base)")
        for l in [l for l in flines if " follow: " in l][:4]:
            add(f"  - {l.split(' follow: ', 1)[1][:200]}")

    # ---- buildings
    add("")
    add("## Buildings")
    structs = collections.Counter()
    for l in plines:
        m = re.search(r"Trying to spawn Structure with Identifier:? (\S+)", l)
        if m and infix in m.group(1):
            structs[m.group(1)] += 1
    if rows_s or structs:
        ids = sorted(set(rows_s) | set(structs), key=lambda i: (float(first_s.get(i, 1e9)), i))
        md.extend(table([(f"`{i}`", rows_s[i], structs[i], first_s.get(i, "")) for i in ids], (f"structure id", f"spawns.tsv, slot {slot}", "Player.log spawn lines", "first at (s of run)")))
    else:
        add("No structure rows for the pack's slot.")

    # ---- voices
    add("")
    add("## Voices")
    vload = [l for l in flines if f" voices {pid}: " in l and "voice sets" in l]
    for l in vload[:1]:
        add(f"- loaded: {l.split(' voices ', 1)[1]}")
    vrep = [l for l in flines if f" voices {pid}: lines played " in l]
    if vrep:
        m = re.search(r"lines played (\d+) \[([^\]]*)\]; shouts without a line (\d+) \[(.*)\]$", vrep[-1])
        if m:
            add(f"- lines played: **{m.group(1)}**")
            for part in [p for p in m.group(2).split(", ") if p]:
                add(f"  - {part}")
            add(f"- shouts without a line: **{m.group(3)}**")
            for part in [p for p in m.group(4).split("; ") if p]:
                add(f"  - {part}")
    else:
        add("- no `voices <pack>: lines played` line (Census off, no voice files installed, or no shout of the pack's units was heard)")
    shouts = [l.split(" voices ", 1)[1] for l in flines if f" voices {pid}: shout " in l]
    if shouts:
        add(f"- shout ids seen ({len(shouts)}): " + ", ".join(sorted({re.search(r"shout '([^']*)'", s).group(1) for s in shouts})))
    st = [l for l in flines if " status: " in l]
    if st:
        m = re.search(r"voices (\d+) played/(\d+) silent/(\d+) clips", st[-1])
        if m:
            add(f"- plugin counters at the end (all packs): {m.group(1)} played, {m.group(2)} silent, {m.group(3)} clips decoded")
    vfail = [l for l in flines if re.search(r" voices(?: note)?: ", l) and "hooked" not in l]
    if vfail:
        add(f"- **voice errors: {len(vfail)}**: " + "; ".join(l.split(" voices", 1)[1][:120] for l in vfail[:5]))

    # ---- texts
    add("")
    add("## Texts")
    lk = read(os.path.join(run, "factions", "lockeys.tsv"))
    if lk is None:
        add("- no factions/lockeys.tsv (Census off)")
    else:
        by = collections.Counter()
        unanswered, old = [], 0
        for l in lk.split("\n"):
            c = l.split("\t")
            if len(c) < 2 or infix not in c[0]:
                continue
            if len(c) < 3:
                old += 1
                continue
            by[c[2]] += 1
            if c[2] == "none" and re.search(r"_(name|title)$", c[0]):
                unanswered.append(c[0])
        add(f"- keys with `{infix}` asked: {sum(by.values())}: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())) +
            " (pack = names.json text, prefix = names.json prefix rule, donor = the donor's text reworded, none = no text at all)")
        donor_names = sorted(c[0] for c in (l.split("\t") for l in lk.split("\n")) if len(c) >= 3 and infix in c[0] and c[2] == "donor" and c[0].endswith("_name"))
        add(f"- name keys answered with the DONOR's text ({len(donor_names)}): {listing(donor_names, 80)}")
        add(f"- **name/title keys with no text at all ({len(unanswered)})**: {listing(sorted(unanswered), 80)}")
        if old:
            add(f"- {old} rows without a source column (a plugin older than batch 5 wrote them)")

    # ---- cards
    add("")
    add("## Unit card pictures")
    ik = read(os.path.join(run, "factions", "imagekeys.tsv"))
    if ik is None:
        add("- no factions/imagekeys.tsv (Census off)")
    else:
        served, missed, plain = {}, {}, 0
        for l in ik.split("\n"):
            c = l.split("\t")
            if len(c) >= 3:
                (served if c[2] == "served" else missed)[c[0]] = c[1]
            elif c[0]:
                plain += 1
        add(f"- picture keys asked: {plain}; keys that name a pack model: {len(served) + len(missed)}; **served {len(served)}, missed {len(missed)}**")
        if served:
            add(f"- served models: {listing(sorted(set(served.values())))}")
        for k, m in sorted(missed.items()):
            add(f"  - missed: `{k}` -> model `{m}` has no picture in cards/")
        if not served and not missed:
            add("- no key named a pack model (a plugin older than batch 5 writes no outcome column, or the local player is not on the pack)")
    cst = [l for l in flines if " status: " in l]
    if cst:
        m = re.search(r"cards (\d+)/(\d+)/(\d+)/(\d+)", cst[-1])
        if m:
            add(f"- plugin counters at the end: {m.group(1)} replaced on bindings, {m.group(2)} sync, {m.group(3)} async, {m.group(4)} dropdown loads")

    # ---- resource (pack.json "resource", plugin/Resource.cs)
    md.extend(resource_section(flines, pid))

    # ---- hud
    add("")
    add("## HUD sprites (local player's HUD)")
    hud_head = [l.split(" hud ", 1)[1] for l in flines if re.search(r" hud \w+: (listing|recolouring)", l)]
    for h in hud_head[:2]:
        add(f"- {h}")
    sprites = collections.OrderedDict()
    for l in flines:
        m = re.search(r" hud sprite (.+?) tex (\S+) tint hue (\d+) sat ([\d.]+) at (.*)$", l)
        if m:
            at, _, pix = m.group(5).partition("; pixels")
            sprites.setdefault(m.group(1), (m.group(2), int(m.group(3)), float(m.group(4)), at, pix.lstrip(": ")))
    raws = [l.split(" hud raw ", 1)[1] for l in flines if " hud raw " in l]
    if sprites:
        groups = collections.Counter(re.split(r"[_ ]", n)[0] for n in sprites)
        add(f"- {len(sprites)} sprite names, {len(raws)} raw textures; by first word: " + ", ".join(f"{k} {v}" for k, v in groups.most_common(14)))
        tints = collections.Counter((t[1], round(t[2], 2)) for t in sprites.values() if t[2] > 0.25)
        add("- tints with colour (hue, saturation: sprites): " + (", ".join(f"({h}, {s}): {n}" for (h, s), n in tints.most_common(10)) or "none"))
        add("")
        md.extend(table([(f"`{n}`", re.sub(r"^sactx-\d+-\w+-[^-]+-(.*)-[0-9a-f]{8}$", r"\1", t[0]), t[1], t[2], t[3][:50], t[4]) for n, t in sprites.items()],
                        ("sprite", "atlas", "tint hue", "tint sat", "at", "its own pixels")))
    else:
        add("- no `hud sprite` line (Census off, or the local player is not on a pack)")
    st2 = [l for l in flines if " status: " in l]
    if st2:
        m = re.search(r"hud (\d+) swapped/(\d+) recoloured/(\d+) tinted", st2[-1])
        if m:
            add(f"- plugin counters at the end: {m.group(1)} swapped, {m.group(2)} recoloured, {m.group(3)} tinted")

    # ---- donor effects
    add("")
    add("## Donor effects")
    removed = collections.Counter()
    names = collections.defaultdict(set)
    for l in flines:
        m = re.search(r"donor effects: (\S+) slot \S+ '([^']*)' type (\S+) status (\S+) .* -> removed(?: \(([^)]*)\))?", l)
        if m:
            removed[m.group(5) or "before batch 5"] += 1
            names[m.group(5) or "before batch 5"].add(f"{m.group(4)} '{m.group(2)}'")
    if removed:
        for why, n in removed.most_common():
            add(f"- removed ({why}): {n} lines: " + ", ".join(sorted(names[why])[:12]))
    else:
        add("- no removal lines")
    pe = [l.split(" photo effects: ", 1)[1] for l in flines if " photo effects: " in l]
    if pe:
        add(f"- effects playing at the pictures ({len(pe)} pictures), last: {pe[-1][:400]}")

    # ---- errors
    add("")
    add("## Errors")
    if player is None:
        add("- no Player.log")
    else:
        errs = collections.Counter()
        sample = {}
        for l in plines:
            m = re.match(r"<Error>: \[([^\]]+)\] ?(.*)", l)
            if m:
                key = m.group(1)
                msg = re.sub(r"[0-9a-f]{16,}", "<hash>", m.group(2))
                msg = re.sub(r"#?\d+(\.\d+)?", "N", msg)[:90]
                errs[(key, msg)] += 1
                sample.setdefault((key, msg), l.strip()[:220])
        byclass = collections.Counter()
        for (k, _m), n in errs.items():
            byclass[k] += n
        add(f"- `<Error>` lines: {sum(errs.values())} in {len(byclass)} classes")
        add("")
        md.extend(table([(f"`{k}`", n, "; ".join(f"{c}x {msg}" for (kk, msg), c in errs.most_common() if kk == k)[:260]) for k, n in byclass.most_common()], ("class", "count", "messages (numbers replaced by N)")))
        add("")
        exc = collections.Counter(re.findall(r"\b([A-Z]\w*(?:\.\w+)*Exception)\b", player))
        add("- exception types named in Player.log: " + (", ".join(f"`{k}` {v}" for k, v in exc.most_common(15)) or "none"))
        aim = [l for l in plines if "failed to find its SharedAimBoneWeapon" in l]
        add(f"- `failed to find its SharedAimBoneWeapon`: **{len(aim)}**" + (f", first: `{aim[0].strip()[:200]}`" if aim else ""))
        ours = [l for l in plines if infix in l and l.startswith("<Error>")]
        add(f"- `<Error>` lines naming a `{infix}` id: **{len(ours)}**")
        for l in list(collections.OrderedDict.fromkeys(re.sub(r"#\d+", "#N", o.strip()[:200]) for o in ours))[:12]:
            add(f"  - `{l}`")
    pl = [l for l in flines if re.search(r"tick failed|overlay error|scan failed|photo failed|could not hook|not loaded:|hook failed|\bai: .*(Exception|failed)", l)]
    add(f"- plugin faults in factions.log (tick failed, overlay error, could not hook, ...): **{len(pl)}**")
    for l in pl[:8]:
        add(f"  - `{l.strip()[:220]}`")
    return "\n".join(md) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("pack")
    ap.add_argument("--pack-repo", help="the pack's repo (default: the sibling dow4-* repo whose pack.json has that id)")
    ap.add_argument("--no-write", action="store_true", help="print only, do not write match.md")
    a = ap.parse_args()
    if not os.path.isdir(a.run):
        sys.exit(f"no run folder {a.run}")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    repo = a.pack_repo or find_repo(root, a.pack)
    text = summary(a.run, a.pack, repo)
    if not a.no_write:
        with open(os.path.join(a.run, "match.md"), "w", encoding="utf-8") as f:
            f.write(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
