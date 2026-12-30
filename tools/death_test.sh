#!/usr/bin/env bash
# death_test.sh <out dir> [deaths spec] [key=value...]: how pack vehicles, soldiers and commanders of all three donors die (plugin/DeathTest.cs).
# One launch at normal speed: every unit with foes is filmed while they shoot it dead; the rest is killed by order, for the times in the log.
# Then: tools/death_sheet.py <out dir>. env PACKS, PACK (the pack named to box_away.sh), LOBBY (slot:pack pairs)
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 1 ] || { sed -n '2,5p' "$0"; exit 2; }
OUT=$1; shift
W=$(cd .. && pwd)
S=unit_ork_shootaboy_shoota_default; S=$S+$S+$S+$S; D=dreadnoughtrdm_onsgatling_default
DEF="!3>unit_csm_$D>$S|3>unit_csm_$D>$S|3>unit_eld_$D>$S|1>unit_dae_deffdread_bigshoota_default>$S|2>unit_tau_kastelan_incencomb_default>$S|2>unit_gua_dunecrawler_eradicbeamer_default>$S|3>unit_csm_gladiator_reaper_default>$S|1>unit_tyr_carnifex>$S|2>unit_tau_knightcastellan_standard_default>$S|3>unit_inq_outrider_standard_default>$S|3>unit_csm_intercessor_boltrifle_default>$S|3>unit_csm_lord>$S|3>unit_csm_$D>unit_ork_warbossuniq_default+unit_ork_deffdread_melee|1>unit_dae_deffkopta_rokkit_default>$S|1>unit_dae_choppaboy_choppa_default>$S"
# stock vehicles beside one of a pack: their wrecks have to stay
DEF="$DEF|3>unit_csm_$D|4>unit_ork_deffdread_melee|4>unit_ork_gunwagon_kannon_default|4>unit_ork_deffkopta_rokkit_default"
for u in deffdread_melee gorkanaut_megashoota_default gunwagon_kannon_default gunwagon_killkannon gunwagon_zzapgun deffkopta_rokkit_default squighogboy_standard_default warbossuniq_default; do DEF="$DEF|1>unit_ork_$u"; done
for u in dunecrawler_neutronlaser dunecrawler_daedalus ironstrider_cognisauto_default kastelan_hvyphosphor knightcastellan_standard_default skorpius_belleroscannon_default skorpius_ferrumitecannon skimarshaluniq_default; do DEF="$DEF|2>unit_adm_$u"; done
for u in dreadnoughtrdm_plasmainci invictor_twinautocannon gladiator_valiant repulsorexec_plasmainci_default repulsorexec_lasdestroyer outrider_standard_default invictor_incendium_default termcptuniq_default; do DEF="$DEF|3>unit_spm_$u"; done
case "${1:-}" in *'>'*) DEF=$1; shift ;; esac
export PACKS=${PACKS:-"$W/dow4-chaos $W/dow4-eldar $W/dow4-inquisition $W/dow4-daemons $W/dow4-tyranids $W/dow4-tau $W/dow4-guard"}
PICTURE="1920x1080 medium" SPEED=1 FOLLOW=0 SECS=${SECS:-1000} MAXREAL=${MAXREAL:-1200} SHOT=20 EXTRA='{"untilFinished": false}' \
  exec tools/box_away.sh "${PACK:-csm}" "$OUT" "LobbySlots=${LOBBY:-1:dae,2:tau,3:csm}" "Deaths=$DEF" "$@"
