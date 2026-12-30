#!/usr/bin/env python3
"""Trial copies of three packs that use every plugin addition of the faction passes (docs/passes/README.md); no pack is changed.

    tools/trial_packs.py <new folder>       makes <folder>/dow4-{daemons,tau,death-guard}: pack/ as on origin/main plus trial
                                            entries, out/ a link to the art of the pack repo beside this checkout

For tools/additions_test.sh and `PACKS_FROM=<folder> PACK1=dae PACK2=tau PACK3=dgu EXTRA=eld STEPS=H
ORDERS=... tools/determinism.sh`. The entries are for
testing: names and numbers are not what the passes will use.
"""
import json
import os
import re
import subprocess
import sys

if len(sys.argv) != 2:
    sys.exit(__doc__)
D = os.path.abspath(sys.argv[1])
SIBLINGS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
for r in ("daemons", "tau", "death-guard"):
    os.makedirs(f"{D}/dow4-{r}")
    tar = subprocess.run(["git", "-C", f"{SIBLINGS}/dow4-{r}", "archive", "origin/main", "pack"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "x", "-C", f"{D}/dow4-{r}"], input=tar, check=True)
    os.symlink(f"{SIBLINGS}/dow4-{r}/out", f"{D}/dow4-{r}/out")
os.symlink(f"{SIBLINGS}/dow4-eldar", f"{D}/dow4-eldar")   # determinism.sh wants an EXTRA pack to exist


def load(r, f):
    return json.loads(re.sub(r"^\s*//.*$", "", open(f"{D}/dow4-{r}/pack/{f}", encoding="utf-8").read(), flags=re.M))


def save(r, f, d):
    json.dump(d, open(f"{D}/dow4-{r}/pack/{f}", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


call="abi_nec_skorpekhlduniq_spawn_skorpekh"
# Daemons (Ork)
u,n,m=load('daemons','units.json'),load('daemons','names.json'),load('daemons','mapping.json')
u['leaders']={"unit_ork_choppaboy":{"figure":"bloodreaper","hp":1.2},"unit_ork_shootaboy":{"figure":"iridescent"}}
u['dropResearch']=["res_ork_boost_waaagh_1"]
u['ownUpgrades']=["upg_spm_phoboscptuniq_stealth"]
u['stats']['unit_ork_stormboy']['stealth']=True
u['stats']['unit_ork_gretchin'].update({"style":"melee","silent":True})   # like the Poxwalkers below, but the scripted player's own
u['abilities']={
 "abi_dae_hunger":{"like":"abi_ork_gorkanaut_fire_rate_buff","give":["unit_ork_choppaboy"],"by":"upg_ork_boy_nob","without":["DamageTarget"],"cooldown":40,"duration":8,"buff":{"FiringRate":0.25}},
 "abi_dae_hounds":{"like":call,"give":["unit_ork_gretchin"],"calls":"unit_ork_beastboy_choppa_default","cooldown":120},
 "abi_ork_bbosssquiguniq_spawn_bombsquig":{"like":call,"calls":"unit_ork_beastboy_choppa_default","cooldown":120},
 "abi_dae_grind":{"like":"abi_ork_gorkanaut_charge","give":["unit_ork_deffdread"],"range":35,"cooldown":35,"damage":0.5}}
t=n['names']
for k,a,b in (("abi_dae_hunger","Hunger for Skulls","More damage for a while."),("abi_dae_hounds","Loose the Hounds","Calls a pack of Flesh Hounds."),("abi_dae_bbosssquiguniq_spawn_bombsquig","Loose the Hounds","Calls a pack of Flesh Hounds."),("abi_dae_grind","Grind","Charges.")):
    t[f"tooltip_{k}_title"]=a; t[f"tooltip_{k}_content"]=b
for k,a,b in (("upg_dae_hunger","Bloodreaper","A larger Bloodletter."),("upg_dae_bloodreaper","Bloodreaper","Adds a larger Bloodletter. Hunger for Skulls."),("upg_dae_iridescent","Iridescent Horror","Adds a larger Horror. Brimstone Bomb."),("upg_dae_phoboscptuniq_stealth","Warp Shroud","Hidden until it strikes.")):
    t[k+"_name"]=a; t[k+"_description"]=b
for new,old,h in (("bloodreaper","bloodletter",3.3),("iridescent","horror",2.6)):
    m['models'][new]={**m['models'][old],"file":old+".tyrm","height":h}; m['units']['dae_'+new]=new
save('daemons','units.json',u); save('daemons','names.json',n); save('daemons','mapping.json',m)
# Death Guard (Space Marines)
u,n=load('death-guard','units.json'),load('death-guard','names.json')
s=u['stats']
s['unit_spm_infiltrat'].update({"stealth":False,"style":"melee","silent":True,"damage":0.7})
s['unit_spm_outrider'].update({"style":"ranged"})
s['unit_spm_asintercessor'].update({"stealth":[40,20],"silent":["wpn_spm_asintercessor_hvyboltpistol"]})
s['unit_spm_phoboscptuniq']={"stealth":False}
for e in u['units']:
    if e['donor'].startswith('unit_spm_phoboscptuniq'): e['stealth']=False
u['dropResearch']=["res_spm_stealth_strength_1"]
u['abilities']={"abi_dgu_raise":{"like":call,"give":["unit_spm_chaplainuniq"],"calls":"unit_spm_infiltrat_boltcarbine_default","cooldown":120}}
n['names']["tooltip_abi_dgu_raise_title"]="Raise the Dead"; n['names']["tooltip_abi_dgu_raise_content"]="Calls a squad of Poxwalkers."
save('death-guard','units.json',u); save('death-guard','names.json',n)
# Tau (Mechanicus)
u,n=load('tau','units.json'),load('tau','names.json')
u['ownUpgrades']=["upg_spm_phoboscptuniq_stealth"]; u['stats']['unit_adm_skiranger'].update({"style":"melee"})
u['stats'].setdefault('unit_adm_kastelan',{}).update({"style":"melee"})   # the game forbids it to switch: the pack's wish lifts that
n['names']["upg_tau_phoboscptuniq_stealth_name"]="Kroot Fieldcraft"; n['names']["upg_tau_phoboscptuniq_stealth_description"]="Hidden until they strike."
save('tau','units.json',u); save('tau','names.json',n)
