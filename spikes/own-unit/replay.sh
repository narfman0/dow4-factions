#!/usr/bin/env bash
# Two launches, one battle: recorded with the unit written by hand, then played again from its commands; the same checksums on every tick?
#   spikes/own-unit/replay.sh <new out dir>
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd); W=unit_dke_shootaboy_shoota_default
export DIRECT=1 STEPS=H TICKS=${TICKS:-3200} REC=OwnUnit=kabalite REP=OwnUnit=kabalite
export GRANT="10 grant 4000 2000|15 foes unit_ork_choppaboy_choppa_default 120 -225 4"
export ORDERS="20 capture unit_dke_gretchin_blasta_default 96.1 -200.2|30 attackmove $W 120 -240|40 build con_dke_production1_s1 102.8 -354.7 180|80 produce $W|90 produce unit_dke_choppaboy_choppa_default|360 research res_dke_choppa_toughness_1|700 attackmove $W* -61 -320|720 move unit_dke_choppaboy_choppa_default 120 -250|900 produce unit_dke_stormboy_choppa_default|950 attackmove unit_dke_choppaboy_choppa_default -61 -320|1250 move unit_dke_stormboy_choppa_default 133 -321|1450 ability unit_dke_stormboy_choppa_default abi_dke_stormboy_rocketjump 128 -295|1500 ability $W abi_dke_general_unit_reinforcement self|1600 attackmove $W* 92 -100"
"$ROOT/tools/determinism.sh" "$1"
# "SAME" says nothing when the unit was missing in both
for r in H-record H-replay; do
  grep -a "own data: $W" "$1/$r/factions/factions.log" | cut -c1-200
  grep -aq "own data: $W made from" "$1/$r/factions/factions.log" || { echo "VERDICT VOID: $r was played without the unit"; exit 1; }
done
