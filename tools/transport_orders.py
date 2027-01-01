#!/usr/bin/env python3
"""The orders of tools/transport_test.sh WHAT=hulls | hold | holdgone | stock | stockork | stockoff (plugin/PlayerOrders.cs), and small answers for it.

    transport_orders.py hulls <pack repo> [<other pack repo> ...]     transport_orders.py stock|stockork|stockoff <any repo>
    transport_orders.py hold <pack repo on Space Marine or Ork rules>
    transport_orders.py holdgone
    transport_orders.py id <repo>        transport_orders.py slot <repo>    "3:csm", the slot of the six-player map with its donor
    transport_orders.py last <repo>      its last hull
    transport_orders.py drive <repo> ... hulls and squads for the computer players of WHAT=drive (STAGE=1)
    transport_orders.py trips <run dir>  computer players: every trip, distances, who was still inside at the end
    transport_orders.py read <run dir>   what the run's log says: per hull who boarded, was turned away, got out
"""
import json, os, re, sys

SM = ["repulsorexec_plasmainci_default", "gladiator_reaper_default", "gladiator_valiant"]
ORK = ["gunwagon_kannon_default"]
SQUADS = {"SpaceMarine": ["intercessor_boltrifle_default", "bladeguard_default", "terminator_stormbolter_default"],
          "Ork": ["choppaboy_choppa_default", "shootaboy_shoota_default", "meganob_kustomshoota_default"],
          "AdeptusMechanicus": ["skiranger_galvrifle_default", "skivanguard_radium_default"]}
WORD = {"SpaceMarine": "spm", "Ork": "ork", "AdeptusMechanicus": "adm"}
SLOT = {"SpaceMarine": 3, "Ork": 4, "AdeptusMechanicus": 2}
AT = {2: (-52, 140), 3: (60, 125), 4: (125, -312), 6: (344, -315)}


def load(repo, name):
    s = r'"(?:\\.|[^"\\])*"'
    text = open(f"{repo}/pack/{name}.json").read()
    return json.loads(re.sub(s + r"|//[^\n]*", lambda m: m.group(0) if m.group(0)[0] == '"' else " ", text))


class Pack:
    def __init__(self, repo):
        p, self.u = load(repo, "pack"), load(repo, "units")
        self.id, self.donor = p["id"], p["donor"]

    def rule(self, stem):
        """What units.json says about a donor's unit."""
        d = f"unit_{WORD[self.donor]}_{stem}"
        for e in self.u.get("units", []):
            if e.get("donor") == d: return e
        hits = [k for k in self.u.get("stats", {}) if d.startswith(k)]
        return self.u["stats"][max(hits, key=len)] if hits else {}

    def hulls(self):
        if self.donor == "AdeptusMechanicus":
            return [(k, e["transport"]["squads"]) for k, e in self.u.get("extra", {}).items() if "transport" in e]
        return [(f"unit_{self.id}_{s}", self.rule(s)["transport"]["squads"]) for s in SM + ORK if "transport" in self.rule(s)]

    def squads(self):
        return [f"unit_{self.id}_{s}" for s in SQUADS[self.donor]]

    def never(self):
        heroes = [e["id"] for e in self.u.get("units", []) if e.get("boards") is False]
        kinds = {"unit_spm_outrider": "outrider_standard_default", "unit_spm_asintjumppack": "asintjumppack_jump", "unit_ork_squighogboy": "squighogboy_standard_default",
                 "unit_ork_deffkopta": "deffkopta_rokkit_default", "unit_ork_beastboy": "beastboy_choppa_default", "unit_ork_bombsquig": "bombsquig_standard_default"}
        return heroes + [f"unit_{self.id}_{v}" for k, v in kinds.items() if self.u.get("stats", {}).get(k, {}).get("boards") is False]


class Script:
    def __init__(self, n=100):
        self.n, self.l = n, []

    def __call__(self, *w):
        self.l.append(f"{self.n} " + " ".join(str(x) for x in w)); self.n += 1

    def see(self, name):
        self("wait", 24); self("reserve", 1); self("shot", name)


def hulls(repos):
    me, others, o = Pack(repos[0]), [Pack(r) for r in repos[1:]], Script()
    X, Y = -125, 146
    for p in others:                                            # filled by the test, whoever plays the slot
        slot = SLOT[p.donor]; x, y = AT[slot]; hs, sq = p.hulls(), p.squads(); room = sum(n for _, n in hs)
        for i, (h, _) in enumerate(hs): o("foes", h, x + 12 * i, y, slot)
        for i in range(room + 1): o("foes", sq[i % len(sq)], x + 9 * i, y + 14, slot)
        for i, u in enumerate(p.never()): o("foes", u, x + 9 * i, y + 26, slot)
        o("wait", 60)
        for i in range(room + 1): o("stow", slot); o("wait", 12)
        o("reserve", slot); o("unstow", slot); o("wait", 40); o("reserve", slot)
    o("grant", 9000, 4000); o("look", X, Y)
    sq = me.squads()
    for i, s in enumerate(sq): o("spawn", s, X - 22, Y - 14 + 13 * i)
    o("wait", 60)
    hs = me.hulls()
    for k, (h, room) in enumerate(hs):
        o("spawn", h, X + 14, Y); o("wait", 60); o("select", h); o.see(f"{k}0_empty")
        for i in range(room + 1): o("board", sq[i], h); o("wait", 170)      # the last one finds no room
        o("select", h); o.see(f"{k}1_full")
        if k == len(hs) - 1 and os.environ.get("SWAP"):              # with squads inside; what comes of it may have no room
            up, then = os.environ["SWAP"], os.environ["BECOMES"]
            o("upgrade", h, up); o("swapped", then); o("wait", 60); o("select", then); o.see(f"{k}2_swapped"); h = then
        else:
            o("ability", h, f"abi_{me.id}_unload", "self"); o("wait", 60)
        o("select", h); o.see(f"{k}3_out")
        never = me.never() if k == 0 else []
        for i, u in enumerate(never): o("spawn", u, X - 10, Y - 20 + 12 * i)
        if never:
            o("wait", 60)
            for u in never: o("board", u, h); o("wait", 100)
            o.see(f"{k}4_never")
            for u in never: o("fell", u)
        o("fell", h); o("wait", 60)
    o("list"); o("reserve", 1)
    return o


def stock(kind, repo):
    ork = kind == "stockork"; o = Script()
    w, pid = ("ork", "stockork") if ork else ("spm", "stockspm")
    X, Y = (104, -291) if ork else (-125, 146)
    u = lambda s: f"unit_{w}_{s}"
    hull = u(ORK[0] if ork else SM[0]); sq = [u(s) for s in SQUADS["Ork" if ork else "SpaceMarine"]]; room = 2 if ork else 1
    if kind == "stockoff":                                         # a pack's hull in the old save too
        p = Pack(repo); o("foes", f"unit_{p.id}_" + SM[0], *AT[3], 3)
    o("grant", 9000, 4000, 500, 50); o("look", X, Y); o("spawn", hull, X + 14, Y)
    for i, s in enumerate(sq): o("spawn", s, X - 22, Y - 14 + 13 * i)
    o("wait", 60); o("select", hull); o.see("10_empty"); o("tips", "stock", "Upgrade")
    if kind == "stockoff":
        o("board", sq[0], hull); o("wait", 200); o.see("11_switched_off"); o("save", "x"); o("wait", 80); o("keep", "before"); return o
    for i in range(room + 1): o("rightclick" if i == 0 else "board", sq[i], hull); o("wait", 190)
    o("select", hull); o.see("12_full")
    o("save", "x"); o("wait", 80); o("load", "x"); o("wait", 200); o("look", X, Y); o("select", hull); o.see("13_loaded")
    o("ability", hull, f"abi_{pid}_unload", "self"); o("wait", 60); o("select", hull); o.see("14_out")
    for i in range(room): o("board", sq[i], hull); o("wait", 190)
    up, then = (("upg_ork_gunwagon_zzapgun", "gunwagon_zzapgun") if ork else ("upg_spm_repulsorexec_lasdestroyer", "repulsorexec_lasdestroyer")); then = u(then)
    o("upgrade", hull, up); o("swapped", then); o("wait", 60); o("select", then); o.see("15_upgraded_full")
    o("ability", then, f"abi_{pid}_unload", "self"); o("wait", 60); o("select", then); o.see("16_upgraded_out")
    hero = u("warbossuniq_default" if ork else "termcptuniq_default")
    o("spawn", hero, X - 16, Y); o("wait", 40); o("attach", hero, sq[0]); o("wait", 60); o("board", sq[0], then); o("wait", 220); o.see("17_with_commander")
    o("fell", then); o("wait", 80); o("select", sq[0]); o.see("18_thrown_out")
    o("spawn", hull, X + 14, Y); o("wait", 60)
    kinds = (["gretchin_blasta_default", "stormboy_choppa_default", "beastboy_choppa_default", "flashgitz_snazzgun_default", "mekboy_standard_default", "bombsquig_standard_default",
              "squighogboy_standard_default", "deffkopta_rokkit_default", "deffdread_bigshoota_default", "gorkanaut_megashoota_default", "bbossuniq_default", "bbosssquiguniq_default",
              "alphasquiguniq_default", "wurrboyuniq_default", "wurrboyjaw_default"] if ork else
             ["infiltrat_boltcarbine_default", "infernus_pyreblaster", "asintercessor_chainswd_default", "asintjumppack_jump", "eliminator_boltsniper_default", "eradic_meltarifle_default",
              "outrider_standard_default", "invictor_incendium_default", "dreadnoughtrdm_onsgatling_default", "gladiator_reaper_default", "phoboscptuniq_default", "chflibruniq_default",
              "chaplainuniq_default", "primarch_lion"])
    for i, k in enumerate(kinds): o("spawn", u(k), X - 30 + 10 * (i % 5), Y - 22 + 14 * (i // 5)); o("wait", 6)
    o("wait", 60); never = [u(k) for k in (["squighogboy_standard_default", "beastboy_choppa_default", "deffkopta_rokkit_default"] if ork else ["outrider_standard_default", "gladiator_reaper_default"])]
    for k in never: o("board", k, hull); o("wait", 120)
    o.see("19_never"); o("list")
    if os.environ.get("LOAD"):
        o("load", "before"); o("wait", 200); o("look", X, Y); o("wait", 60); o("slots", "x"); o("select", hull); o.see("20_old_save")
        o("board", sq[0], hull); o("wait", 200); o.see("21_old_save_nobody_in"); o("spawn", hull, X + 14, Y + 14); o("wait", 100)
    return o


def hold(repo):
    """Does a hull stay where it is while a squad walks to it? 0: a squad gets in from right beside it, on each of the four ticks between two looks of the plugin.
    1, 2: a squad boards from 30 m, half a second later one or two others are sent to the hull's own place. 3: they are sent there and nobody boards, so it
    makes way. 4: two hulls side by side, a squad for each, a third one sent between them."""
    me, o = Pack(repo), Script(300); X, Y = 10, 188
    own = [k for k, e in me.u.get("extra", {}).items() if "transport" in e]
    h = own[0] if own else me.hulls()[0][0]; a, b, c = me.squads()
    home = {a: (X - 30, Y), b: (X + 12, Y - 2), c: (X, Y - 16)}
    out = lambda: (o("ability", h, f"abi_{me.id}_unload", "self"), o("wait", 60))
    o("grant", 9000, 4000, 500, 50); o("look", X - 4, Y); o("spawn", h, X, Y); o("spawn", a, *home[a]); o("wait", 90); o("list")
    o("board", a, h); o("wait", 120); out(); o("track", h, 30)
    for r in range(4): o("phase", r, 4); o("board", a, h); o("wait", 50); out()
    if me.donor != "Ork": o("spawn", b, *home[b])                # Orks start with one
    o("move", a, *home[a]); o("move", b, *home[b]); o("wait", 160)
    for n, movers in ((1, [b]), (2, [b, c]), (3, [b, c])):
        if n == 2: o("spawn", c, *home[c]); o("wait", 60)
        o("track", h, 13); o("wait", 17); o("shot", f"{n}0_before")
        if n < 3: o("board", a, h); o("wait", 8)
        for u in movers: o("move", u, X, Y)
        o("wait", 16); o("shot", f"{n}1_on_the_way"); o("wait", 190); o("shot", f"{n}2_after"); o("reserve", 1)
        if n < 3: out()
        for u in [a] + movers: o("move", u, *home[u])
        o("wait", 110); o("move", h, X, Y); o("wait", 130)
    o("spawn", h, X, Y + 11); o("wait", 60); o("track", h + "*", 13); o("wait", 17); o("shot", "40_before")
    o("board", a, h); o("board", c, h + "#2"); o("wait", 8); o("move", b, X, Y + 5); o("wait", 206); o("shot", "42_after"); o("reserve", 1); o("list")
    return o


def holdgone():
    """The same with the game's own Orks, squads of ten, and for a squad that does not arrive. 1: it boards, others are sent to the hull's place, the hull stays.
    2: it is told to stop half way, on each of the four ticks between two looks of the plugin; after the last time others are sent there, the hull makes way.
    3: it is killed half way, then the same."""
    o = Script(300); X, Y = 118, -291; h = "unit_ork_" + ORK[0]; a, b, c = ["unit_ork_" + s for s in SQUADS["Ork"]]
    home = {a: (X - 30, Y), b: (X + 12, Y - 2), c: (X, Y + 16)}
    o("grant", 9000, 4000, 500, 50); o("look", X - 4, Y); o("spawn", h, X, Y); o("spawn", a, *home[a]); o("spawn", c, *home[c]); o("move", b, *home[b]); o("wait", 200); o("list")
    def go(name):
        for u in (b, c): o("move", u, X, Y)
        o("wait", 16); o("shot", f"{name}1_on_the_way"); o("wait", 190); o("shot", f"{name}2_after"); o("reserve", 1)
    def back(squads):
        for u in squads: o("move", u, *home[u])
        o("wait", 110); o("move", h, X, Y); o("wait", 130)
    o("track", h, 13); o("wait", 17); o("shot", "10_before"); o("board", a, h); o("wait", 8); go("1")
    o("ability", h, "abi_stockork_unload", "self"); o("wait", 60); back((a, b, c))
    for r in range(4):
        o("phase", r, 4); o("board", a, h); o("wait", 16); o("stop", a); o("wait", 40)
        if r < 3: o("move", a, *home[a]); o("wait", 60)
    o("track", h, 13); o("wait", 17); o("shot", "20_stopped"); go("2"); back((a, b, c))
    o("track", h, 15); o("phase", 0, 16); o("board", a, h); o("wait", 12); o("fell", a); o("wait", 8); o("shot", "30_killed"); go("3"); o("list")
    return o


def drive(repos):
    """One hull and two or three squads in the base of every computer player that has transports, three times: what it would buy late, early."""
    s, side = Script(2400), {3: ("spm", "SpaceMarine", ["unit_spm_repulsorexec_plasmainci_default"]), 6: ("ork", "Ork", ["unit_ork_gunwagon_kannon_default"])}
    for i, r in enumerate(repos):
        p = Pack(r); own = [k for k, e in p.u.get("extra", {}).items() if "transport" in e]
        side[1 if i == 0 else SLOT[p.donor]] = (p.id, p.donor, own + [h for h, _ in p.hulls() if h not in own])
    at = {**AT, 1: (-160, 170)}
    for k in range(3):
        for slot, (word, donor, hulls) in sorted(side.items()):
            x, y = at[slot]
            s("foes", hulls[k % len(hulls)], x, y, slot)
            for j, u in enumerate(SQUADS[donor][:2]): s("foes", f"unit_{word}_{u}", x - 12 + 24 * j, y + 14, slot)
        s.n += 3000
    return s


def read(run):
    log = open(f"{run}/factions/factions.log", errors="replace").read().replace("\r", "").splitlines()
    for l in log:
        if re.search(r"transport(s)?[ ,:]|player order FAIL|gave up|given up|FAILED", l): print(l[:260])


def trips(run):
    """What the computer players did with their transports, a line per trip, then per slot; who was still inside when the match ended."""
    log = open(f"{run}/factions/factions.log", errors="replace").read().replace("\r", "").splitlines()
    slots, inside, last, side = {}, {}, 0, {}
    for l in log:
        m = re.search(r"battle slot (\d+): (\w+),.*?(?:PACK (\w+))?;", l)
        if m: side[int(m[1])] = m[3] or "stock " + m[2]
        m = re.search(r"transport, tick (\d+): (.*)", l)
        if not m: continue
        tick, what = int(m[1]), m[2]
        if tick < last - 8:   # a saved game was loaded: what came after the save did not happen
            inside = {e: v for e, v in inside.items() if v[0] <= tick}
        last = tick
        if c := re.match(r"computer, slot (\d+)(?: \(\w+\))?: (\S+) #(\d+) (.*)", what):
            s = slots.setdefault(int(c[1]), dict(hulls=set(), leaves=0, out=[], why={}))
            s["hulls"].add(c[2])
            if c[4].startswith("leaves"): s["leaves"] += 1
            if o := re.match(r"lets (\d+) out: (.*?); at (-?\d+),(-?\d+), (-?[\d.]+) m before (.*?), health (\d+) %, (\d+) s", c[4]):
                print(f"tick {tick:6}  slot {c[1]} {side.get(int(c[1]), '?'):18} {c[2]} #{c[3]}: {o[1]} out after {o[8]} s, {o[5]} m before {o[6]}, health {o[7]} %: {o[2]}")
                s["out"].append((int(o[1]), float(o[5]))); s["why"][o[2]] = s["why"].get(o[2], 0) + 1
        elif b := re.match(r"(\S+) #(\d+) boards (\S+) #(\d+)", what): inside[int(b[2])] = (tick, b[1], f"{b[3]} #{b[4]}")
        elif b := re.match(r"\S+ #(\d+) is out at", what): inside.pop(int(b[1]), None)
        elif b := re.match(r"#(\d+) is gone from the battle", what): inside.pop(int(b[1]), None)
    print()
    for n, s in sorted(slots.items()):
        near = sorted(d for _, d in s["out"])
        print(f"slot {n} {side.get(n, '?')}: {len(s['hulls'])} kinds of carrier ({', '.join(sorted(s['hulls']))}), {s['leaves']} trips, {sum(k for k, _ in s['out'])} squads let out at {near} m; {s['why']}")
    print(f"last tick {last}; still inside at the end: {[f'{u} #{e} in {c} since tick {k}' for e, (k, u, c) in inside.items()] or 'nobody'}")


if __name__ == "__main__":
    what, a = sys.argv[1], sys.argv[2:]
    if what == "id": print(Pack(a[0]).id)
    elif what == "slot": p = Pack(a[0]); print(f"{SLOT[p.donor]}:{p.id}")
    elif what == "last": print(Pack(a[0]).hulls()[-1][0])
    elif what == "holdgone": print("|".join(holdgone().l))
    elif what == "read": read(a[0])
    elif what == "trips": trips(a[0])
    elif what == "drive": print("|".join(drive(a).l))
    else: print("|".join((hulls(a) if what == "hulls" else hold(a[0]) if what == "hold" else stock(what, a[0])).l))
