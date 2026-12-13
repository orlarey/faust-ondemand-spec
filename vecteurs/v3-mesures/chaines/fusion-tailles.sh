#!/bin/sh
# Usage : ROOT=<faust-vectoriel> fusion-tailles.sh <list of absolute .dsp paths> <out dir> <budget>...
# The size of compute() (../compression/taille1.sh) of the tile emitter for each fusion
# budget, d = 1 without regularization, four programs at a time. Writes <out dir>/tailles.tsv,
# sorted, one line per program and budget (tag b<budget>).
here=$(cd "$(dirname "$0")" && pwd)
list=$1; mkdir -p "$2"; out=$(cd "$2" && pwd); shift 2
export BUDGETS="$*" T="$here/../compression/taille1.sh" OUT="$out"
xargs -P 4 -I{} sh -c '
    d=$(echo "$1" | sed "s|^$ROOT/||; s|/|_|g; s|\.dsp$||")
    for b in $BUDGETS; do
        "$T" "$1" "$OUT/w/$d" "b$b" "-vsig-d 1 -vsig-reg none -vsig-prim-ext -vsig-cpp-fuse-budget $b"
    done' sh {} < "$list" | sort > "$out/tailles.tsv"
