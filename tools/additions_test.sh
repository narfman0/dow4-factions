#!/usr/bin/env bash
# The plugin additions of the faction passes (docs/passes/README.md) in one match: a scripted player with Daemons on slot 1, computer
# players with Tau and Death Guard beside him and one with Daemons against him, all packs with trial entries (tools/trial_packs.py). Runs in the sandbox here.
#   tools/additions_test.sh <out dir> [key=value...]          env: TRIAL=<folder of trial_packs.py>, else a fresh one beside the run
# Read: grep -aE "leaders|calls|goes without|own copy|members at|combat unit|ability log|player order" <out>/factions/factions.log
# Pictures: <out>/factions/order_*.png and <name>.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 1 ] || { sed -n '2,7p' "$0"; exit 2; }
OUT=$(realpath -m "$1"); shift
T=${TRIAL:-$OUT.packs}; [ -d "$T" ] || /usr/bin/python3 tools/trial_packs.py "$T"
export PACKS="$T/dow4-daemons $T/dow4-tau $T/dow4-death-guard"
X=104 Y=-262 N=300 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
L=unit_dae_choppaboy_choppa_default H=unit_dae_shootaboy_shoota_default G=unit_dae_gretchin_blasta_default S=unit_dae_stormboy_choppa_default
P=unit_dgu_infiltrat_boltcarbine_default R=unit_dgu_outrider_standard_default A=unit_dgu_asintercessor_chainswd_default
# 1. leaders with a figure of their own; one brings another ability too
o grant 5000 3000; o look $X $Y; o spawn $L $((X - 8)) $Y; o spawn $H $((X + 8)) $Y; o spawn $G $X $((Y - 14)); o spawn $S $((X + 18)) $((Y - 10)); o wait 60
o veteran $L; o veteran $H; o wait 20; o upgrade $L upg_dae_bloodreaper; o upgrade $H upg_dae_iridescent; o wait 260
o look $X $Y; o wait 20; o members $L figure_bloodreaper bloodreaper; o wait 60; o members $H figure_iridescent iridescent; o wait 60; o shot 01_leaders
o select $L; o wait 30; o shot 02_bloodreaper_panel; o ability $L abi_dae_hunger self
# the same squads of a computer player with the pack: he buys the leaders himself
o foes $L -150 150 4; o foes $H -140 160 4; o wait 20; o veteran 4:$L; o veteran 4:$H
# 2. which unit an ability calls
o unit unit_dae_beastboy_choppa_default; o ability $G abi_dae_hounds self; o wait 90; o unit unit_dae_beastboy_choppa_default; o shot 03_hounds_called
# 3. Stealth given, under a name of the pack's own
o members $S; o select $S; o wait 30; o shot 04_stealth_panel; o tips stealth Upgrade
# 4. a research out of the menu
o raise bdg_dae_workshop_s1 $((X + 30)) $((Y - 25)); o wait 60; o list; o select bdg_dae_workshop_s1; o wait 30; o shot 05_research_menu
# 5. melee and shooting: squads for the computer player on slot 3, enemies in front of them
for u in $P $R $A unit_dgu_champion unit_dgu_herald; do o foes $u $((X - 20 + (N % 5) * 8)) $((Y + 25)) 3; done
o foes unit_tau_sicarian_blades_default $((X + 25)) $((Y + 20)) 2; o foes unit_tau_skiranger_galvrifle_default $((X + 30)) $((Y + 25)) 2; o wait 40
for u in $P $R $A unit_dgu_champion unit_dgu_herald; do o members 3:$u; done
o members 2:unit_tau_sicarian_blades_default; o members 2:unit_tau_skiranger_galvrifle_default
for i in 1 2 3; do o foes unit_ork_shootaboy_shoota_default $((X - 30 + i * 15)) $((Y + 60)) 4; done
o look $X $((Y + 45)); o wait 60; o shot 06_fight_a; o wait 60; o shot 07_fight_b; o wait 60; o shot 08_fight_c; o wait 60; o shot 09_fight_d
for u in $P $R; do o members 3:$u; done
PICTURE="${PICTURE:-1920x1080 medium}" SPEED=${SPEED:-5} ENEMIES=${ENEMIES:-4} SECS=${SECS:-600} MAXREAL=${MAXREAL:-900} SHOT=${SHOT:-60} FOLLOW=0 \
  exec tools/box_away.sh dae "$OUT" LobbySlots=1:dae,2:tau,3:dgu,4:dae HumanPlayer=true OrderLog=true AbilityLog=true "PlayerOrders=$ORDERS" "$@"
