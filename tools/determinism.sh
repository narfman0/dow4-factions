#!/usr/bin/env bash
# Is a battle with faction packs deterministic? Records a single-player battle with the game's per-tick checksums, plays
# the recorded command stream again in a fresh launch and compares (docs/multiplayer.md). Five launches of the sandbox:
#
#   A  record + replay   stock factions, no pack installed: the plugin touches nothing but the recorder
#   B  record + replay   packs on slots 1, 2, 3 (Ork, AdeptusMechanicus and SpaceMarine donors)
#   C  replay of B       after the packs' data was made in another order and an extra pack's before it
#   O  replay of B       the same packs, only made in another order
#   R  replay of B       twice in one launch: does the first battle leave something behind for the second
#   F  record + replay   the way out: all installed packs (EXTRA too) are always made, in one fixed order; the replay is the
#                        second battle of its launch, after B's
#   I  replay of B       an extra pack installed but not made: nobody plays it, so the plugin leaves its data alone
#   K  record + replay   no pack gets construction options ([Test] HiveSkip=construction), the extra pack's data is made in the
#                        replay only: the same means that those options are all that made C differ
#   L  record twice      one seed, the packs picked in the lobby: once offline, once through the plugin's way for online battles
#                        ([Test] PretendOnline=private; nothing goes online)
#   H  record + replay   slot 1 has a human player whose orders the plugin gives (ORDERS); the replay has no such script,
#                        the orders come from the recorded command stream only
#
#   tools/determinism.sh [out dir, absolute; default <repo>/out/runs/mp-<date>-<time>]
#
# env: STEPS="A B C"  which parts; C needs B's recording: with STEPS=C give the out dir of the earlier run
#      TICKS=3840     length of the recording, 16 ticks a second (240 s of play)
#      ALL=true       sum all systems of the battle, false = only those the game itself compares online
#      PACK1/2/3      pack ids for slots 1/2/3 (dke tau eld); the donors must be Ork, AdeptusMechanicus, SpaceMarine
#      STOCK1=1       B, H: slot 1 plays the game's own faction (PACK1 is installed, nobody plays it)
#      EXTRA=tyr      the extra pack of C              SEED=0   the battle's seed, 0 = the game picks one
#      MAXREAL=900    real seconds a launch may take   MIN=1000 ticks needed for "same"
#      ORDERS=...     H's orders, "tick verb arguments|..." (plugin/PlayerOrders.cs); the default is for PACK1=dke
#      GRANT="20 grant 3000 2000"  H: money for slot 1 at that tick, in the recording and in the replay (it is no command, so the
#                     recording alone would lack it); more orders behind a |, "100 spawn unit_gua_chimera 112 -290",
#                     "480 gift 3 400 60" for a computer player's slot; a replay that ends early need not reach the last ones
#      REC, REP       more [Test] lines for every recording / every replay, "StockMuzzles=true": the same battle with a feature off and on;
#                     "General.StockTransports=false" sets a [General] line
#      NEED, DONE     H: the commands the recording must hold, the orders that must be carried out
#      MAP, DONORS    another map and the donors of its slots 1-3 (a Mechanicus pack on slot 1:
#                     MAP=HiveCity_Manufactorum_Custom_AdmTest_6P DONORS="AdeptusMechanicus Ork SpaceMarine")
#      PICTURE        "1920x1080 medium", as in boxmatch.sh: at the usual low quality the packs' own effects are off
#      PACKS_FROM     folder with the pack repositories (default: the siblings of this checkout)
#      DOW4_BOX, DOW4_MODS  as in boxmatch.sh          DRY=1    print the plan, run nothing
#
# Every launch takes its own turn in the sandbox (tools/box_wait.sh), so other runs may come in between: each one
# installs the plugin, packs, settings and replay again, from the copies made at the start of this script.
# Exit code: 0 all same, 1 something diverged, 2 or more no answer.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PY=/usr/bin/python3; [ -x "$PY" ] || PY=python3
OUT=${1:-$ROOT/out/runs/mp-$(date +%Y%m%d-%H%M%S)}; OUT=${OUT%/}
case "$OUT" in /*) ;; *) echo "the out dir must be an absolute path" >&2; exit 2 ;; esac
STEPS=${STEPS:-A B C}; TICKS=${TICKS:-3840}; SEED=${SEED:-0}; ALL=${ALL:-true}; MAXREAL=${MAXREAL:-900}; MIN=${MIN:-1000}
PACK1=${PACK1:-dke}; PACK2=${PACK2:-tau}; PACK3=${PACK3:-eld}; EXTRA=${EXTRA:-tyr}
PACKS_FROM=${PACKS_FROM:-$ROOT/..}
BOX=${DOW4_BOX:-$HOME/dow4-test/box1}
B=$BOX/game/DawnOfWar4/BepInEx; P=$B/plugins/DoW4Factions; CFG=$B/config/narfman0.dow4.factions.cfg
MODS=${DOW4_MODS:-$ROOT/../dow4-mods}
MAP=${MAP:-HiveCity_Manufactorum_Custom_OrkTest_6P}; DONORS=${DONORS:-Ork AdeptusMechanicus SpaceMarine}
CONTROL="slots 1-3 no pack"
# x y are map positions: the building place beside the headquarters, the requisition point in front of it, the middle
ORDERS=${ORDERS:-"20 capture unit_dke_gretchin_blasta_default 96.1 -200.2|40 build con_dke_production1_s1 102.8 -354.7 180|80 produce unit_dke_choppaboy_choppa_default|360 research res_dke_choppa_toughness_1|380 move unit_dke_choppaboy_choppa_default 120 -250|900 produce unit_dke_stormboy_choppa_default|950 attackmove unit_dke_choppaboy_choppa_default -61 -320|1250 move unit_dke_stormboy_choppa_default 133 -321|1450 ability unit_dke_stormboy_choppa_default abi_dke_stormboy_rocketjump 128 -295|1600 attackmove unit_dke_stormboy_choppa_default 92 -100|1700 upgrade unit_dke_shootaboy_shoota_default upg_dke_boy_nob"}
# what the recorded stream must hold and the order log must show as carried out
NEED=${NEED:-StartConstruction StartProduction Move AttackMove CaptureConquerable StartResearch UseAbility}
DONE=${DONE:-build produce move attack-move capture research ability}
for s in $STEPS; do case "$s" in A|B|C|O|R|F|I|K|L|H) ;; *) echo "STEPS: A, B, C, O, R, F, I, K, L, H, not '$s'" >&2; exit 2 ;; esac; done

log() { local l; l="$(date '+%F %T') $*"; echo "$l"; [ "${DRY:-0}" = 1 ] || echo "$l" >> "$OUT/determinism.log"; }
die() { log "STOP: $*"; exit 3; }
field() { "$PY" -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M)).get(sys.argv[2],''))" "$1" "$2"; }
repo_of() {
  local d
  for d in "$PACKS_FROM"/dow4-*/pack/pack.json; do
    [ -f "$d" ] && [ ! -f "$(dirname "$d")/../.git" ] || continue   # no git worktrees
    [ "$(field "$d" id)" = "$1" ] && { (cd "$(dirname "$d")/.." && pwd); return 0; }
  done
  echo "no pack repository with id '$1' in $PACKS_FROM" >&2; return 1
}

# ---- plan and checks
declare -A REPO
if [ "$STEPS" != A ]; then
  for id in $PACK1 $PACK2 $PACK3 $EXTRA; do REPO[$id]=$(repo_of "$id") || exit 2; done
  want=($DONORS); i=0
  for id in $PACK1 $PACK2 $PACK3; do
    d=$(field "${REPO[$id]}/pack/pack.json" donor)
    [ "$d" = "${want[$i]}" ] || { echo "slot $((i + 1)) of the map is ${want[$i]}, pack $id stands on $d (the battle would crash)" >&2; exit 2; }
    i=$((i + 1))
  done
  case " $PACK1 $PACK2 $PACK3 " in *" $EXTRA "*) echo "EXTRA must be a pack that does not play" >&2; exit 2 ;; esac
fi
REC_REQ="{\"scenario\": \"$MAP\", \"mode\": \"lobby\", \"seconds\": 0, \"maxSeconds\": $MAXREAL, \"shotEvery\": 60, \"fast\": true, \"speed\": 5, \"ticksPerFrame\": 1, \"difficulty\": {\"1\": 4, \"2\": 4, \"3\": 4, \"4\": 4, \"5\": 4, \"6\": 4}}"
REP_REQ="{\"seconds\": 0, \"maxSeconds\": $MAXREAL, \"shotEvery\": 60, \"fast\": true}"
DLL=$ROOT/build/DoW4Factions
[ -f "$DLL/DoW4Factions.dll" ] && [ -f "$DLL/NVorbis.dll" ] || { echo "build the plugin first (tools/build.sh)" >&2; exit 2; }
grep -qa Determinism "$DLL/DoW4Factions.dll" || { echo "this build has no checksum recorder (tools/build.sh)" >&2; exit 2; }

if [ "${DRY:-0}" = 1 ]; then
  echo "DRY=1: nothing runs"; echo "out $OUT"; echo "plugin $DLL/DoW4Factions.dll $(sha256sum "$DLL/DoW4Factions.dll" | cut -c1-16)"; echo "sandbox $BOX, tools of $MODS"
  for id in "${!REPO[@]}"; do echo "pack $id: ${REPO[$id]}"; done
  for s in $STEPS; do case $s in
    A) echo "A-record: $CONTROL, $TICKS ticks; A-replay" ;;
    B) echo "B-record: 1:$PACK1 2:$PACK2 3:$PACK3, $TICKS ticks; B-replay" ;;
    O) echo "O-replay: B's recording, data made first for $PACK3,$PACK2,$PACK1" ;;
    R) echo "R-replay: B's recording twice in one launch" ;;
    F) echo "F-record: as B with $EXTRA installed, all made in fixed order; F-replay: B's recording, then F's" ;;
    C) echo "C-replay: B's recording, data made first for $EXTRA,$PACK3,$PACK2,$PACK1" ;;
    I) echo "I-replay: B's recording with $EXTRA installed, not made" ;;
    L) echo "L1-record, L2-record: 1:$PACK1 2:$PACK2 3:$PACK3 from the lobby, one seed; L2 with PretendOnline=private" ;;
    H) echo "H-record: as B with a human player on slot 1, orders: $ORDERS"; echo "H-replay: without the orders" ;;
    K) echo "K-record: as B without construction options of packs; K-replay: the same with $EXTRA made too" ;;
  esac; done
  echo "record request: $REC_REQ"; echo "replay request: $REP_REQ"
  exit 0
fi

[ -d "$B/plugins" ] || { echo "no sandbox at $BOX" >&2; exit 2; }
[ -x "$MODS/tools/boxrun.sh" ] || { echo "no dow4-mods checkout at $MODS (set DOW4_MODS)" >&2; exit 2; }
MODS=$(cd "$MODS" && pwd)
mkdir -p "$OUT"
# one build and one state of the packs for all launches, whatever other sessions do meanwhile
if [ -d "$OUT/installed" ]; then log "going on with the plugin and packs kept in $OUT/installed"
  cmp -s "$DLL/DoW4Factions.dll" "$OUT/installed/DoW4Factions.dll" || log "NOTE: the kept plugin is NOT this checkout's build ($(sha256sum "$DLL/DoW4Factions.dll" | cut -c1-16)): for that one take a new out folder"
else
  mkdir -p "$OUT/installed/packs"; cp "$DLL/DoW4Factions.dll" "$DLL/NVorbis.dll" "$OUT/installed/"
fi
for id in "${!REPO[@]}"; do
  k=$OUT/installed/packs/$id; [ -d "$k" ] && continue
  mkdir -p "$k"; rsync -aL --exclude /models --exclude /cards --exclude /audio "${REPO[$id]}/pack/" "$k/"
done
log "start: steps $STEPS, $TICKS ticks, plugin $(sha256sum "$OUT/installed/DoW4Factions.dll" | cut -c1-16), commit $(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo ?)$(git -C "$ROOT" diff --quiet HEAD -- plugin 2>/dev/null || echo ' + local changes')"

ticks() { [ -f "$1" ] && grep -cE '^[0-9]+	' "$1" || true; }

# launch <name> <record|replay> <replay file or -> <AutoPlay request> "<pack ids>" [key=value of [Test]...]
# A subshell: its EXIT trap (box_wait.sh) gives the sandbox back when the launch is over.
launch() (
  name=$1 mode=$2 replay=$3 req=$4 packs=$5; shift 5
  o=$OUT/$name
  log "$name: waiting for the sandbox"
  # shellcheck source=box_wait.sh
  . "$ROOT/tools/box_wait.sh"; box_wait || die "$name: the sandbox did not come free"
  # DIRECT=1: no Steam (dow4-mods tools/boxrun.sh)
  S=; [ -n "${DIRECT:-}" ] || S=$(pgrep -u "$USER" -x steam | tail -1 || true)
  if [ -n "${DIRECT:-}" ]; then :
  elif [ -z "$S" ]; then "$MODS/tools/steam-isolated.sh" start
  elif [ "$(readlink "/proc/$S/ns/net")" = "$(readlink /proc/self/ns/net)" ]; then die "a Steam with a network runs on this machine: close it, then run again"; fi

  log "$name: installing (packs: ${packs:-none})"
  clear_factions "$B/plugins"; rm -rf "$P/debug" "$P/mp" "$P/arena.tsv" "$B"/autoplay/cmd/*.txt; mkdir -p "$P/packs" "$P/debug" "$P/mp" "$B/config"
  cp "$OUT/installed/DoW4Factions.dll" "$OUT/installed/NVorbis.dll" "$P/"
  for d in "$P"/packs/*/; do [ -d "$d" ] || continue; case " $packs " in *" $(basename "$d") "*) ;; *) rm -rf "$d" ;; esac; done
  for id in $packs; do
    mkdir -p "$P/packs/$id"
    rsync -a --delete --exclude /models --exclude /cards --exclude /audio "$OUT/installed/packs/$id/" "$P/packs/$id/"
    # Tyranids: only the Retribution conversion, as in boxmatch.sh
    for k in models cards audio; do
      if [ "$id" = tyr ] && [ -d "${REPO[$id]}/out/override/$k" ]; then rm -rf "$P/packs/$id/$k"; mkdir -p "$P/packs/$id/$k/override"; rsync -aL "${REPO[$id]}/out/override/$k/" "$P/packs/$id/$k/override/"
      elif [ -d "${REPO[$id]}/out/$k" ]; then rsync -aL --delete "${REPO[$id]}/out/$k/" "$P/packs/$id/$k/"; else rm -rf "$P/packs/$id/$k"; mkdir -p "$P/packs/$id/$k"; fi
    done
  done
  if [ "$replay" != - ]; then cp "${replay%%|*}" "$P/mp/replay.json"; case "$replay" in *"|"*) cp "${replay#*|}" "$P/mp/replay2.json" ;; esac; fi
  [ "$mode" != replay ] || set -- "$@" ${REP:-}
  { echo "[General]"; echo "Enabled = true"; for kv in "$@"; do case "$kv" in General.*) k=${kv%%=*}; echo "${k#General.} = ${kv#*=}" ;; esac; done
    echo "[Test]"; echo "Checksums = $mode"; echo "ChecksumAll = $ALL"; for kv in "$@"; do case "$kv" in General.*) ;; *) echo "${kv%%=*} = ${kv#*=}" ;; esac; done; } > "$CFG"

  log "$name: launch"
  rm -rf "$o" "$HOME/dow4-test/runs/fx-mp-$name"; mkdir -p "$o"; cp "$CFG" "$o/config.cfg"
  if [ -n "${PICTURE:-}" ]; then printf 'RES=%s\nQUALITY=%s\n' $PICTURE > "$BOX/picture"; fi
  rc=0; "$MODS/tools/boxrun.sh" "fx-mp-$name" "$req" > "$o/boxrun.log" 2>&1 || rc=$?
  rsync -a "$HOME/dow4-test/runs/fx-mp-$name/" "$o/" || true
  rsync -a "$P/debug/" "$o/factions/" || true
  # nothing of the experiment stays behind: a later launch of anyone must not start a replay
  rm -rf "$CFG" "$P/mp" "$B"/autoplay/cmd/*.txt
  t=$o/factions/checksums.tsv; n=$(ticks "$t")
  log "$name: boxrun exit $rc, ${n:-0} ticks, $(grep -m1 '^# end' "$t" 2>/dev/null || echo 'no end line: the game stopped by itself or was closed')"
  [ -s "$o/autoplay.log" ] || die "$name: the game never started (see $o/boxrun.log)"
  [ -s "$o/factions/factions.log" ] || die "$name: the plugin did not load (see $o/LogOutput.log)"
  [ "${n:-0}" -gt 0 ] || die "$name: no checksums (see $o/factions/factions.log and $o/Player.log)"
)

record() { # <letter> "<packs>" [key=value...]
  local l=$1 packs=$2; shift 2
  launch "$l-record" record - "$REC_REQ" "$packs" "ChecksumTicks=$TICKS" "ChecksumSeed=$SEED" ${REC:-} "$@"
  [ -s "$OUT/$l-record/factions/mp_replay.json" ] || die "$l-record: checksums, but no replay was saved (see factions/factions.log)"
  log "$l-record: replay $(stat -c %s "$OUT/$l-record/factions/mp_replay.json") bytes"
}
WORST=0
compare() { # <label> <recorded> <replayed> [the replay's file name]
  local rc=0
  "$PY" "$ROOT/tools/checksum_compare.py" --label "$1" --min-ticks "$MIN" "$OUT/$2/factions/checksums.tsv" "$OUT/$3/factions/${4:-checksums.tsv}" > "$OUT/$1.compare.txt" || rc=$?
  cat "$OUT/$1.compare.txt"; log "$(grep '^VERDICT' "$OUT/$1.compare.txt" || echo "VERDICT $1: NO ANSWER, the compare tool failed")"
  [ $rc -le $WORST ] || WORST=$rc
}

BREC=$OUT/B-record/factions/mp_replay.json; SLOTS="1:$PACK1,2:$PACK2,3:$PACK3"
[ "${STOCK1:-0}" = 0 ] || SLOTS="2:$PACK2,3:$PACK3"
for s in $STEPS; do
  case $s in
    A)
      record A ""
      grep -q 'no packs: nothing hooked' "$OUT/A-record/factions/factions.log" || die "A-record: the plugin was active, this is no control"
      launch A-replay replay "$OUT/A-record/factions/mp_replay.json" "$REP_REQ" "" "ChecksumTicks=$TICKS"
      compare A A-record A-replay ;;
    B)
      record B "$PACK1 $PACK2 $PACK3" "Slots=$SLOTS"
      for x in $([ "${STOCK1:-0}" != 0 ] || echo "1.*pack.$PACK1") "2 .* pack $PACK2" "3 .* pack $PACK3"; do
        grep -qE "^# slot $x\$" "$OUT/B-record/factions/checksums.tsv" || die "B-record: a slot does not play its pack (wanted: slot $x; see the '# slot' lines)"
      done
      launch B-replay replay "$OUT/B-record/factions/mp_replay.json" "$REP_REQ" "$PACK1 $PACK2 $PACK3" "Slots=$SLOTS" "ChecksumTicks=$TICKS"
      compare B B-record B-replay ;;
    C)
      [ -s "$OUT/B-record/factions/mp_replay.json" ] || die "C needs the recording of step B in $OUT"
      launch C-replay replay "$OUT/B-record/factions/mp_replay.json" "$REP_REQ" "$PACK1 $PACK2 $PACK3 $EXTRA" "Slots=1:$PACK1,2:$PACK2,3:$PACK3" "ChecksumPrepareFirst=$EXTRA,$PACK3,$PACK2,$PACK1"
      compare C B-record C-replay ;;
    O)
      [ -s "$BREC" ] || die "O needs the recording of step B in $OUT"
      launch O-replay replay "$BREC" "$REP_REQ" "$PACK1 $PACK2 $PACK3" "Slots=$SLOTS" "ChecksumTicks=$TICKS" "ChecksumPrepareFirst=$PACK3,$PACK2,$PACK1"
      compare O B-record O-replay ;;
    R)
      [ -s "$BREC" ] || die "R needs the recording of step B in $OUT"
      launch R-replay replay "$BREC|$BREC" "$REP_REQ" "$PACK1 $PACK2 $PACK3" "Slots=$SLOTS" "ChecksumTicks=$TICKS"
      compare R1 B-record R-replay
      compare R2 B-record R-replay checksums_2.tsv ;;
    F)
      [ -s "$BREC" ] || die "F needs the recording of step B in $OUT"
      fixed=$(printf '%s\n' $PACK1 $PACK2 $PACK3 $EXTRA | LC_ALL=C sort | paste -sd,)
      record F "$PACK1 $PACK2 $PACK3 $EXTRA" "Slots=$SLOTS" "ChecksumPrepareFirst=$fixed"
      launch F-replay replay "$BREC|$OUT/F-record/factions/mp_replay.json" "$REP_REQ" "$PACK1 $PACK2 $PACK3 $EXTRA" "Slots=$SLOTS" "ChecksumTicks=$TICKS" "ChecksumPrepareFirst=$fixed"
      compare F F-record F-replay checksums_2.tsv ;;
    I)
      [ -s "$BREC" ] || die "I needs the recording of step B in $OUT"
      launch I-replay replay "$BREC" "$REP_REQ" "$PACK1 $PACK2 $PACK3 $EXTRA" "Slots=$SLOTS" "ChecksumTicks=$TICKS"
      grep -q "pack $EXTRA: lobby faction value" "$OUT/I-replay/factions/factions.log" || die "I-replay: $EXTRA was not installed"
      ! grep -q "^# twins $EXTRA " "$OUT/I-replay/factions/checksums.tsv" || die "I-replay: the data of $EXTRA was made, this is step C"
      compare I B-record I-replay ;;
    K)
      record K "$PACK1 $PACK2 $PACK3" "Slots=$SLOTS" "HiveSkip=construction"
      launch K-replay replay "$OUT/K-record/factions/mp_replay.json" "$REP_REQ" "$PACK1 $PACK2 $PACK3 $EXTRA" "Slots=$SLOTS" "HiveSkip=construction" "ChecksumTicks=$TICKS" "ChecksumPrepareFirst=$EXTRA"
      grep -q "^# twins $EXTRA unit " "$OUT/K-replay/factions/checksums.tsv" || die "K-replay: the data of $EXTRA was not made"
      ! grep -qE "^# twins [a-z]+ con " "$OUT/K-replay/factions/checksums.tsv" || die "K-replay: packs have construction options, HiveSkip did not work"
      compare K K-record K-replay ;;
    L)
      [ "$SEED" != 0 ] || SEED=20261229
      record L1 "$PACK1 $PACK2 $PACK3" "LobbySlots=$SLOTS"
      record L2 "$PACK1 $PACK2 $PACK3" "LobbySlots=$SLOTS" "PretendOnline=private"
      for x in L1 L2; do for y in "1 .* pack $PACK1" "2 .* pack $PACK2" "3 .* pack $PACK3"; do
        grep -qE "^# slot $y\$" "$OUT/$x-record/factions/checksums.tsv" || die "$x-record: a slot does not play its pack (wanted: slot $y)"
      done; done
      grep -q "^[0-9:.]* online battle: " "$OUT/L2-record/factions/factions.log" || die "L2-record: the battle did not take the online way"
      compare L L1-record L2-record ;;
    H)
      record H "$PACK1 $PACK2 $PACK3" "Slots=$SLOTS" "HumanPlayer=true" "OrderLog=true" "PlayerOrders=${GRANT:+$GRANT|}$ORDERS"
      hr=$OUT/H-record/factions; hp=$OUT/H-replay/factions
      grep -q '^# operators 1 human' "$hr/checksums.tsv" || die "H-record: no human player on slot 1 (see '# operators')"
      for k in $DONE; do grep -qP "\tcarried out\t$k " "$hr/orders.tsv" || { WORST=2; log "H-record: NOT CARRIED OUT: $k (see factions/orders.tsv)"; }; done
      "$PY" "$ROOT/tools/replay_commands.py" "$hr/mp_replay.json" --orders "$hr/orders.tsv" --need "${NEED// /,}" > "$OUT/H.commands.txt" || { WORST=2; log "H-record: the recorded stream lacks something, see H.commands.txt"; }
      log "H-record: $(grep -v '^ ' "$OUT/H.commands.txt" | paste -sd';')"
      launch H-replay replay "$hr/mp_replay.json" "$REP_REQ" "$PACK1 $PACK2 $PACK3" "Slots=$SLOTS" "OrderLog=true" "ChecksumTicks=$TICKS" ${GRANT:+"PlayerOrders=$GRANT"}
      if [ -n "${GRANT:-}" ]; then
        [ "$(grep -c "player order sent" "$hp/factions.log")" -le "$(tr '|' '\n' <<< "$GRANT" | grep -c .)" ] || die "H-replay: more than GRANT was given"
      else
        ! grep -qi "player order" "$hp/factions.log" || die "H-replay: the script was on"
        grep -q '^PlayerOrders\|^HumanPlayer' "$OUT/H-replay/config.cfg" && die "H-replay: the script was on"
      fi
      "$PY" "$ROOT/tools/replay_commands.py" "$hr/mp_replay.json" --orders "$hr/orders.tsv" --replayed "$hp/orders.tsv" | grep -v '^ ' > "$OUT/H.orders.txt" || WORST=1
      log "H: $(tail -1 "$OUT/H.orders.txt")"
      compare H H-record H-replay ;;
  esac
done
log "done: $OUT"
grep -h '^VERDICT' "$OUT"/*.compare.txt
exit $WORST
