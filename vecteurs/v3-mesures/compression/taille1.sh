#!/bin/sh
# Usage : ROOT=<faust-vectoriel> taille1.sh <file.dsp> <work dir> <tag> "<options -vsig-...>"
# The size in bytes of compute() (and of every function whose name contains "compute")
# of the scalar class (faust -scal) and of the class emitted by -vsig-cpp by tiles,
# in float, compiled by $CXX (clang++) -O3 -march=x86-64-v3.
# Prints : <file> <tag> <scal bytes> <vsigt bytes> <loops of vsigt>, or a reason in place
# of a size ; the loops are read in the vsig-cpp status line ("<n> loops").
root=${ROOT:?ROOT : la racine du dépôt faust-vectoriel}
FAUST=$root/build/bin/faust
LIB=$root/libraries
CXX=${CXX:-clang++}
f=$1; w=$2; tag=$3; opts=$4
mkdir -p "$w"; w=$(cd "$w" && pwd)
inc="-I $LIB -I $(dirname "$f")"
obj() {  # $1 header, $2 class, $3 object
    printf '#include "faust/dsp/dsp.h"\n#include "faust/gui/UI.h"\n#include "faust/gui/meta.h"\n#include "%s"\n%s* make_it() { return new %s(); }\nvoid (%s::*keep_compute)(int, FAUSTFLOAT**, FAUSTFLOAT**) = &%s::compute;\n' "$1" "$2" "$2" "$2" "$2" > "$3.cpp"
    $CXX -O3 -march=x86-64-v3 -std=c++17 -I $root/architecture -DFAUSTFLOAT=float -DVSIG_REAL=float -c "$3.cpp" -o "$3" 2> "$3.err" || return 1
    t=0
    for h in $(nm -S -C "$3" | awk '$3 ~ /^[tTwW]$/ && /compute/ {print $2}'); do t=$((t + 0x$h)); done
    echo $t
}
if [ ! -f "$w/scal.size" ]; then
    timeout 300 "$FAUST" $inc -scal -cn ScalDsp "$f" -o "$w/scal.h" > "$w/faust.out" 2> "$w/faust.err" && obj "$w/scal.h" ScalDsp "$w/scal.o" > "$w/scal.size" || echo cxx-error > "$w/scal.size"
fi
rm -f "$w/vsigt_$tag.h"
timeout 300 "$FAUST" $inc -vsig $opts -vsig-cpp "$w/vsigt_$tag.h" -vsig-cpp-class VsigTDsp "$f" -o /dev/null > "$w/vsigt_$tag.out" 2> "$w/vsigt_$tag.err"
if [ -f "$w/vsigt_$tag.h" ]; then
    v=$(obj "$w/vsigt_$tag.h" VsigTDsp "$w/vsigt_$tag.o") || v=cxx-error
else
    v=$(grep -h 'vsig' "$w/vsigt_$tag.err" | tr '\n' ' ')
fi
l=$(grep -h 'vsig-cpp:' "$w/vsigt_$tag.err" | sed -n 's/.* \([0-9][0-9]*\) loops.*/\1/p')
printf '%s\t%s\t%s\t%s\t%s\n' "$f" "$tag" "$(cat "$w/scal.size")" "$v" "${l:--}"
