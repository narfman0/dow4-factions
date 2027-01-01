#!/usr/bin/env bash
# A model with another level (plugin/Levels.cs, tools/dow2_level.py) in one unattended run through box_away.sh: 90 Hormagaunts, filmed with today's mesh and with
# the dense one by turns (standing beside a Choppa Boy, running, fighting, dying, in two more colour schemes), from the game's own camera while it zooms in and out,
# and the time of a frame with the switch on and off, zoomed in and at the normal camera.
#   tools/levels_test.sh <pack repo> <out dir> [key=value ...]      DRY=1 prints the call, TIMES=0 leaves the frame times out, General.CloseUpModels=false = the switch off. Films: tools/levels_film.py <out>; times: the log's "frames" lines
#   UNIT=termagant another unit of the pack; NTH=2 the films follow the second such squad (the player starts with one); FIGHT=x,y where the fight is filmed (shooters stop further away)
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,7p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
G=unit_tyr_${UNIT:-hormagaunt} FIGHT=${FIGHT:--18,-198} N=${NTH:+#$NTH} C=unit_ork_choppaboy_choppa_default T=; O=
o() { O="$O${O:+|}$*"; }
times() { [ "${TIMES:-1}" = 1 ] || return 0   # off, on, on, off: a slow drift of the battle falls on both
  n=0; for how in own size size own; do n=$((n + 1)); o "$1 levels $how"; o "$1 wait 8"; o "$1 frames $2-$how-$n 4"; o "$1 wait 12"; o "$1 measured"; done; }
o 100 look -30 -198
o 101 spawn $G -36 -198; o 102 wait 40; o 103 foes $C -28 -199 2
o 104 wait 6; o 105 film duo-stand 5 -29.5,-199 9 3 20 0.9; o 105 wait 90; o 106 film duo-close 4 $G$N 4.2 1.6 30 0.7; o 106 wait 74
o 107 move $G$N -36 -224; o 108 film duo-run 5 $G$N 9 3.5 130 0.8; o 109 wait 100; o 109 film duo-death 6 $G$N 8 4 130 0.5; o 109 wait 12; o 109 fell $G$N; o 109 wait 110
i=0; for p in "-44 -190" "-44 -200" "-36 -190" "-28 -208" "-36 -208" "-44 -210"; do o 1$((10 + i)) spawn $G $p; i=$((i + 1)); done
o 120 look -34 -200; o 121 wait 60; o 122 levels size
o 123 screen 1 zoom-in 9; o 124 wait 26; o 125 zoom 0.05 7; o 126 wait 20; o 127 measured
o 128 screen 2 zoom-out 9; o 129 wait 26; o 130 zoom home 7; o 131 wait 20; o 132 measured
o 133 wait 20; times 134 idle-normal
o 135 zoom 0.35; o 136 wait 20; times 137 idle-near; o 138 shot near
for p in "-16 -190" "-16 -200" "-16 -208"; do o 139 foes unit_ork_deffdread_bigshoota_default $p 4; done; o 140 foes $C -18 -196 4
o 141 attackmove "$G*" -18 -200; o 142 wait 50; o 143 film duo-fight 9 $FIGHT 13 6 200 0.8; o 144 wait 150; for p in "-30 -192" "-30 -200" "-30 -208"; do o 144 spawn $G $p; done; o 144 foes unit_ork_deffdread_bigshoota_default -14 -200 4; o 144 attackmove "$G*" -16 -200; o 144 wait 20
times 145 fight-near; for p in "-30 -192" "-30 -200" "-30 -208" "-38 -200"; do o 146 spawn $G $p; done; o 146 foes unit_ork_deffdread_bigshoota_default -14 -200 4; o 146 attackmove "$G*" -16 -200; o 146 zoom home; o 147 wait 20; times 148 fight-normal; o 149 levels own
o 150 colours behemoth; o 151 spawn $G -70 -198; o 152 wait 50; o 153 film duo-behemoth 3 -70,-198 7 3 20 0.8; o 154 wait 60
o 155 colours kraken; o 156 spawn $G -70 -213; o 157 wait 50; o 158 film duo-kraken 3 -70,-213 7 3 20 0.8; o 159 wait 60; o 160 slots x
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-800} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA='{"untilFinished": false}' OVERRIDE=1 \
  exec tools/box_away.sh tyr "$OUT" HumanPlayer=true OrderLog=true "PlayerOrders=$O" "$@"
