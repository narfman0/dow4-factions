#!/bin/bash
# Staged melee of a pack against melee elites, for the paired moves (docs/sync-kills.md): its infantry, a commander where
# the pack has one to spawn, and a walker, on the slot that plays the pack. Films land in the run's factions/film_*.jpg.
#   tools/sync_fight.sh <run name> <pack id> [k=v ...]     OVERRIDE=1: with the local stand-in models; DRY=1: only show it
# Then: tools/sync_film.py <picture.png> <run name> 03:2,12,40 05:10,20   (film:frames, cropped to the unit)
cd "$(dirname "$0")/.."
N=$1; ID=$2; shift 2
export PICTURE="1920x1080 medium" SPEED=1 SECS=${SECS:-170} MAXREAL=700 SHOT=30
B=unit_spm_bladeguard_default; K=unit_nec_destroyerskorpekh_blades_default; A=unit_spm_asintercessor_chainswd_default; E=$B,$K,$A,$B,$K,$A
u() { local o=; for x in "$@"; do o=$o,unit_${ID}_$x; done; echo "${o#,}"; }
case $ID in
 csm|wea|dgu|tso|emc) S=3; U=$(u bladeguard_default lord bladeguard_default dreadnoughtrdm_onsgatling_default asintercessor_chainswd_default terminator_stormbolter_default);;
 sob) S=3; U=$(u asintercessor_chainswd_default canoness bladeguard_default asintercessor_chainswd_default dreadnoughtrdm_onsgatling_default bladeguard_default);;
 eld|inq) S=3; U=$(u asintercessor_chainswd_default bladeguard_default dreadnoughtrdm_onsgatling_default asintercessor_chainswd_default bladeguard_default terminator_stormbolter_default);;
 tau) S=2; U=$(u sicarian_blades_default sicarian_blades_default electropriest_gauntlets_default commander sicarian_blades_default skiranger_galvrifle_default);;
 tyr) S=1; U=$(u hormagaunt genestealer termagant carnifex broodlord warrior);;
 dae) S=1; U=$(u beastboy_choppa_default choppaboy_choppa_default squighogboy_standard_default deffdread_bigshoota_default choppaboy_choppa_default flashgitz_snazzgun_default);;
 dke) S=1; U=$(u choppaboy_choppa_default beastboy_choppa_default meganob_kustomshoota_default deffdread_bigshoota_default gretchin_blasta_default choppaboy_choppa_default);;
 *) echo "no units listed for pack $ID" >&2; exit 1;;
esac
tools/boxmatch.sh $ID "${RUNS:-$HOME/workspace/dow4-factions/out/runs}/$N" Census=true SpawnAt=6 EnemySlot=4 EnemyAt=25 "EnemyPos=110;-284" FollowEvery=12 "UnitPositions=110;-300|98;-300|122;-300|110;-312|98;-312|122;-312" SyncFilm=14 SpawnSlot=$S SpawnUnits=$U EnemyUnits=$E "$@"
