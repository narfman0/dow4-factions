#!/usr/bin/env bash
# Runs a list of arena fights (tools/arena_run.py makes one from a plan) in the sandbox on this machine and fetches the results:
#   tools/arena.sh <arena.tsv> <out dir> [key=value ...]        -> <out dir>/factions/{arena.jsonl,unitcards.json,factions.log}
# No AI, no lobby pick, packs without art; every pack repo beside this one is loaded. Waits for the sandbox like boxmatch.sh.
# env: SPEED (default 5), MAXREAL (default 780 s of battle), PACKS (default all of ../dow4-*/pack)
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 2 ] || { sed -n '2,6p' "$0"; exit 2; }
if [ -z "${PACKS:-}" ]; then
  PACKS=; for d in "$ROOT"/../dow4-*/pack/pack.json; do r=$(cd "$(dirname "$d")/.." && pwd); [ -f "$r/.git" ] || PACKS="$PACKS $r"; done
fi
first=$(/usr/bin/python3 -c 'import json,re,sys;print(json.loads(re.sub(r"^\s*//.*$","",open(sys.argv[1]).read(),flags=re.M))["id"])' "$(set -- $PACKS; echo "$1")/pack/pack.json")
export PACKS ARENA=$(readlink -f "$1") NOART=1 FOLLOW=0 SPEED=${SPEED:-5} SECS=100000 MAXREAL=${MAXREAL:-780} SHOT=${SHOT:-120}
export EXTRA='{"untilFinished": false, "tickStats": true}'
"$ROOT/tools/boxmatch.sh" "$first" "$2" LobbySlots= Arena=true Census=false "${@:3}" || true
f=$2/factions/arena.jsonl
echo "fights done: $(wc -l < "$f") of $(grep -c '^fight' "$ARENA")"; grep -E 'arena:|unit cards' "$2/factions/factions.log" | tail -5
