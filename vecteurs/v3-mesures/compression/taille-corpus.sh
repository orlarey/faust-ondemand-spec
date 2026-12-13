#!/bin/sh
# Usage : ROOT=<faust-vectoriel> taille-corpus.sh <list of absolute .dsp paths> <out dir>
# taille1.sh for each program, for d = 1, 2, 3, 4, inf without regularization, four
# programs at a time. Writes <out dir>/tailles.tsv (in the order the programs finish).
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$2"; out=$(cd "$2" && pwd)
xargs -P 4 -I{} sh -c '
    d=$(echo "$1" | sed "s|^$ROOT/||; s|/|_|g; s|\.dsp$||")
    for t in 1 2 3 4 inf; do
        "$2/taille1.sh" "$1" "$3/w/$d" "d$t" "-vsig-d $t -vsig-reg none -vsig-prim-ext"
    done' sh {} "$here" "$out" < "$1" > "$out/tailles.tsv"
