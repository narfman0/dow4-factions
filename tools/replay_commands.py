#!/usr/bin/env python3
"""List the player's commands in a recorded battle (debug/mp_replay.json of [Test] Checksums=record).

    replay_commands.py <mp_replay.json> [--orders <orders.tsv>] [--need Move,StartProduction,...]
    replay_commands.py <mp_replay.json> --orders <recording's orders.tsv> --replayed <replay's orders.tsv>
    replay_commands.py --selftest

Reads the command stream itself, not a log. A command in it is: type (1 byte), operator, request, sequence (4 bytes each),
length (1 byte), payload. Tick commands and camera positions are left out of the list.
--orders    the plugin's order log ([Test] OrderLog) of a run: its "command" lines must be the stream's commands, in order and
            at the same ticks (the log names the last tick computed before the command, so one less).
--replayed  the order log of the replay: every line, commands and what became of them, must be the recording's.
Both compare up to the last tick of the stream; the recorded battle itself plays on for a moment.
--need      kinds that must be there at least once.
Exit code 0 = readable and all asked for is there, 1 = something is missing or differs, 2 = not readable.
"""
import argparse
import base64
import collections
import json
import re
import struct
import sys

TICK, CAMERA = 1, 27
NAMES = {
    2: "Move", 3: "SpawnUnit", 4: "DeployReservist", 5: "SpawnStructure", 6: "Select", 7: "Attack", 8: "Halt", 9: "ChangeCombatStyle", 11: "UseAbility",
    12: "StartResearch", 13: "CancelResearch", 14: "StartUpgrade", 15: "CancelUpgrade", 16: "StartConstruction",
    17: "ContinueConstruction", 18: "SetRallyPoint", 20: "CancelConstruction", 21: "AttackMove", 22: "CancelAbility",
    23: "StartProduction", 24: "CancelProduction", 32: "InteractWithStructure", 34: "TriggerStratagem", 39: "CaptureConquerable", 40: "SkipTimeline", 53: "TriggerNotificationReceived", 100: "Debug",
}


class Bad(Exception):
    pass


def commands(data):
    """-> (ticks, list of (number of the tick it is executed in, operator, request, name, payload))"""
    at, ticks, out, waiting = 0, 0, [], []
    while at < len(data):
        if at + 14 > len(data):
            raise Bad(f"cut short at byte {at}")
        kind, operator, request, _, length = struct.unpack_from("<BiiiB", data, at)
        body = data[at + 14:at + 14 + length]
        if len(body) != length:
            raise Bad(f"cut short at byte {at}")
        at += 14 + length
        if kind == TICK:
            if length != 10:
                raise Bad(f"a tick command of {length} bytes at byte {at}")
            tick = struct.unpack_from("<i", body)[0]
            if tick != ticks:
                raise Bad(f"tick {tick} where {ticks} should be")
            ticks += 1
            out += [(tick, *c) for c in waiting]
            waiting = []
        elif kind != CAMERA:
            waiting.append((operator, request, NAMES.get(kind, f"type {kind}"), body))
    out += [(ticks, *c) for c in waiting]
    return ticks, out


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return base64.b64decode(json.load(f)["Replays"]["local"])
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Bad(f"{path}: {e}")


def lines(path, ticks):
    """An order log's (tick, kind, text), as far as the stream goes."""
    with open(path, encoding="utf-8") as f:
        rows = [line.rstrip("\n").split("\t", 2) for line in f]
    return [(int(t), kind, text) for t, kind, text in rows if int(t) < ticks - 1]


def logged(rows):
    out = []
    for tick, kind, text in rows:
        m = kind == "command" and re.match(r"operator (-?\d+) request (-?\d+) (\w+)", text)
        if m:
            out.append((tick + 1, int(m[1]), int(m[2]), re.sub("Command$", "", m[3])))
    return out


def selftest():
    def cmd(kind, body, request=-1):
        return struct.pack("<BiiiB", kind, 0, request, -1, len(body)) + body

    def tick(n):
        return cmd(TICK, struct.pack("<iiH", n, n, 7))

    good = tick(0) + cmd(6, b"abc", 1) + cmd(2, b"12345678", 2) + tick(1) + cmd(CAMERA, b"x") + tick(2) + cmd(23, b"", 3)
    t, c = commands(good)
    ok = t == 3 and [(x[0], x[2], x[3]) for x in c] == [(1, 1, "Select"), (1, 2, "Move"), (3, 3, "StartProduction")]
    for broken in (good[:-1], tick(1), tick(0) + b"\x02"):
        try:
            commands(broken)
            ok = False
        except Bad:
            pass
    print("replay_commands selftest:", "ok" if ok else "FAILED")
    return 0 if ok else 1


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("replay")
    p.add_argument("--orders")
    p.add_argument("--replayed")
    p.add_argument("--need", default="")
    o = p.parse_args()
    try:
        ticks, found = commands(load(o.replay))
    except Bad as e:
        print(f"command stream not readable: {e}")
        return 2
    kinds = collections.Counter(c[3] for c in found)
    print(f"command stream: {ticks} ticks, {len(found)} commands: " + (", ".join(f"{n} {k}" for k, n in sorted(kinds.items())) or "none"))
    for tick, operator, request, name, body in found:
        print(f"  tick {tick}: operator {operator} request {request} {name} {body.hex()}")
    bad = [k for k in o.need.split(",") if k and not kinds[k]]
    if bad:
        print("MISSING in the stream: " + ", ".join(bad))
    if o.orders:
        rows = lines(o.orders, ticks)
        a, b = [c[:4] for c in found if c[0] < ticks], logged(rows)
        same = a == b
        print(f"the order log has {'the same commands at the same ticks' if same else f'OTHER commands: {len(b)}, stream {len(a)}'}")
        if not same:
            bad.append("log")
        if o.replayed:
            again = lines(o.replayed, ticks)
            differ = next((i for i in range(max(len(rows), len(again))) if rows[i:i + 1] != again[i:i + 1]), None)
            if differ is None:
                n = collections.Counter(r[1] for r in rows)
                print(f"the replay's order log is the same: {n['command']} commands, {n['carried out']} orders carried out")
            else:
                bad.append("replay")
                print(f"the replay's order log DIFFERS from line {differ + 1}: recorded {rows[differ:differ + 1]}, replayed {again[differ:differ + 1]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
