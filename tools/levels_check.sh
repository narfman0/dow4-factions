#!/usr/bin/env bash
# Which mesh of a model with "levels" is shown (plugin/LevelRules.cs): zooming in, out and trembling at a border, without the game. Exit code 1 when a check fails.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
for s in ${DOW4_SCRATCH:-} "$HOME/.cache/dow4-dump" "$HOME/.hermes/cache/scratch"; do [ -x "$s/dotnet9/dotnet" ] && { export DOTNET_ROOT=$s/dotnet9 PATH=$s/dotnet9:$PATH; break; }; done
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
dotnet build "$ROOT/tools/levels_check" -c Release -o "$T/bin" -v q -nologo -p:BaseIntermediateOutputPath="$T/obj/" >"$T/log" 2>&1 || { cat "$T/log"; exit 2; }
"$T/bin/levels_check"
