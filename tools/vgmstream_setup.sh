#!/usr/bin/env bash
# Build vgmstream-cli, the decoder tools/pack_audio.py uses for DoW1 speech (.fda, Relic's own codec).
#
#   tools/vgmstream_setup.sh [folder]      default: <scratch>/vgmstream  (where pack_audio.py looks; else set VGM)
#
# Every optional codec is OFF: the Relic codec is built in and needs none of them, and with them off nothing but a
# C compiler, cmake and git is needed (a build takes seconds). Speech files without a FileBurnInfo chunk (the
# Daemons mod's, some of Ultimate Apocalypse's) need no other build either: pack_audio.py hands vgmstream a copy
# with that chunk put in front.
# Prints the path of the built decoder. An existing checkout is built as it is (delete the folder to start over).
set -euo pipefail
DIR=${1:-${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/vgmstream}
if [ ! -f "$DIR/CMakeLists.txt" ]; then
  git clone --depth 1 https://github.com/vgmstream/vgmstream "$DIR"
fi
cmake -S "$DIR" -B "$DIR/build" -DCMAKE_BUILD_TYPE=Release \
  -DUSE_MPEG=OFF -DUSE_VORBIS=OFF -DUSE_FFMPEG=OFF -DUSE_G7221=OFF -DUSE_G719=OFF -DUSE_ATRAC9=OFF \
  -DUSE_CELT=OFF -DUSE_SPEEX=OFF -DBUILD_V123=OFF -DBUILD_AUDACIOUS=OFF > "$DIR/build-configure.log" 2>&1 \
  || { echo "cmake failed, see $DIR/build-configure.log" >&2; exit 1; }
cmake --build "$DIR/build" --target vgmstream_cli -j "$(nproc)" > "$DIR/build-make.log" 2>&1 \
  || { echo "build failed, see $DIR/build-make.log" >&2; exit 1; }
BIN="$DIR/build/cli/vgmstream-cli"
[ -x "$BIN" ] || { echo "no $BIN after the build, see $DIR/build-make.log" >&2; exit 1; }
"$BIN" -V > /dev/null 2>&1 || true
echo "$BIN"
