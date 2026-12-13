#!/bin/sh
# Usage : ROOT=<faust-vectoriel> fusion-temps.sh <list of absolute .dsp paths> <cpu> <out.tsv> <budget>...
# For each program, tests/vectorize/codegen/bench1.sh once per budget, one after the other on
# the same core, d = 1 without regularization. Appends <program> <budget> <bench1.sh line>.
list=$1; cpu=$2; out=$3; shift 3
w=$(dirname "$out")/w
while read -r f; do
    d=$(echo "$f" | sed "s|^$ROOT/||; s|/|_|g; s|\.dsp$||")
    for b in "$@"; do
        l=$(BENCH_CPU=$cpu "$ROOT/tests/vectorize/codegen/bench1.sh" "$f" "$w/b$b/$d" "-vsig-d 1 -vsig-reg none -vsig-prim-ext -vsig-cpp-fuse-budget $b")
        printf '%s\t%s\t%s\n' "$f" "$b" "$l" >> "$out"
    done
done < "$list"
