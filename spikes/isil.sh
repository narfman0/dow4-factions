#!/bin/bash
# Print methods from the Cpp2IL ISIL dump (made by dow4-tyranids/tools/cpp2il_setup.sh), without the
# register-shuffling lines.   isil.sh <relative isil file or type name> <method regex> [max lines]
I=~/.hermes/cache/scratch/cpp2il/out-isil/IsilDump
f=$1; [ -f "$I/$f" ] || f=$(cd $I; find . -name "$1.txt" | head -1)
awk -v pat="$2" '/^Method: /{p=($0 ~ pat)} p' "$I/$f" | awk '/^Method: /{print; s=0} /^ISIL:/{s=1} s' | grep -vE '^\s*[0-9]+ (ShiftStack|Move (stack|rbx|rdi|rsi|rbp|r1[2-5]), (stack|rbx|rdi|rsi|rbp|r1[2-5]))' | head -${3:-200}
