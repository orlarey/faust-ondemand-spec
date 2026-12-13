#!/bin/sh
# Usage : ROOT=<faust-vectoriel> ./exports-corpus.sh <out dir>   (in this directory)
# For each program of corpus.txt, d = 1 without regularization : the graph (-vsig-export) in
# <out dir>/<name>.txt and the loops of the tile emitter at the fusion budgets 0 and 8
# (-vsig-cpp-loops) in <out dir>/<name>-b0.loops and -b8.loops, <name> being the path of the
# program with / replaced by _ ; faust's messages in <out dir>/<name>.log. Four at a time.
here=$(cd "$(dirname "$0")" && pwd)
out=$1; mkdir -p "$out"
export F="$ROOT/build/bin/faust" ROOT out
sed "s|^|$ROOT/|" "$here/corpus.txt" | xargs -P 4 -I{} sh -c '
  d=$(echo "$1" | sed "s|^$ROOT/||; s|/|_|g; s|\.dsp$||")
  "$F" -I "$ROOT/libraries" -I "$(dirname "$1")" -vsig -vsig-d 1 -vsig-reg none -vsig-prim-ext \
       -vsig-export "$out/$d.txt" "$1" -o /dev/null > "$out/$d.log" 2>&1
  for b in 0 8; do
    "$F" -I "$ROOT/libraries" -I "$(dirname "$1")" -vsig -vsig-d 1 -vsig-reg none -vsig-prim-ext \
         -vsig-cpp "$out/$d-b$b.cpp" -vsig-cpp-fuse-budget $b -vsig-cpp-loops "$out/$d-b$b.loops" "$1" \
         -o /dev/null >> "$out/$d.log" 2>&1
  done' sh {}
