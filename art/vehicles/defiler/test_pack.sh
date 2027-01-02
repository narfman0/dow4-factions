#!/usr/bin/env bash
# test_pack.sh <pack worktree> <work dir of the Chaos art> <copy>: a copy of the pack with the new Defiler switched on and today's as unit_csm_invictor_twinautocannon_tls beside it; both live long (25 times the
#   health of today) and hit weakly, so that a fight lasts for a film. The pack itself stays as it is: the new model only waits in its out/own.
set -euo pipefail
cd "$(dirname "$0")/../../.."; R=$(realpath "$1") W=$(realpath "$2") C=$3; PY=/usr/bin/python3
$PY tools/own_art.py "$R" take "$W" defiler; ONLY=defiler $PY art/infantry/test_pack.py "$R" "$C" defiler=spm_invictor_twinautocannon_tls
$PY - "$C/pack" <<'P'
import json, re, sys
f = sys.argv[1] + "/mapping.json"; d = json.load(open(f)); d["units"]["csm_invictor_twinautocannon_tls"] = "defiler_old"; json.dump(d, open(f, "w"), indent=1)          # the whole name: both units share one of the game's models
f = sys.argv[1] + "/units.json"; s = open(f).read(); s, n = re.subn(r'("unit_spm_invictor": \{ "hp": )[\d.]+(, "damage": )[\d.]+', r"\g<1>35\g<2>0.3", s); assert n == 1; open(f, "w").write(s)
P
