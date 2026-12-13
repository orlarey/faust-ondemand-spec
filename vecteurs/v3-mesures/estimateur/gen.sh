#!/bin/sh
# Usage : ROOT=<faust-vectoriel> [XFLAGS=<more c++ flags>] ./gen.sh <out dir> [-march]   (in this directory)
# For each program of ../graphe-classes/corpus.txt : the scalar code of faust
# (-lang cpp -single -t 0 -nost : one per-sample loop, without the settled regime) in
# <out dir>/<name>.cpp, then, for clang++ and g++, the object of
# wrap.cpp compiled with -O3 -march=<march> (znver4 by default) $XFLAGS and its disassembly in
# <out dir>/<name>.<clang|gcc>.s. <name> is the path of the program with / replaced by _.
# Messages in <out dir>/<name>.log. Four at a time.
here=$(cd "$(dirname "$0")" && pwd)
out=$1; march=${2:-znver4}; mkdir -p "$out"
export F="$ROOT/build/bin/faust" ROOT out here march XFLAGS
sed "s|^|$ROOT/|" "$here/../graphe-classes/corpus.txt" | xargs -P 4 -I{} sh -c '
  d=$(echo "$1" | sed "s|^$ROOT/||; s|/|_|g; s|\.dsp$||")
  { "$F" -lang cpp -single -t 0 -nost -I "$ROOT/libraries" -I "$(dirname "$1")" "$1" -o "$out/$d.cpp" &&
    for c in clang gcc; do
      if [ $c = clang ]; then cxx=clang++; else cxx=g++; fi
      $cxx -std=c++17 -O3 -march=$march $XFLAGS -I "$ROOT/architecture" -DGEN="$out/$d.cpp" \
           -c "$here/wrap.cpp" -o "$out/$d.$c.o" &&
      objdump -d --no-show-raw-insn -C "$out/$d.$c.o" > "$out/$d.$c.s" &&
      rm "$out/$d.$c.o" || echo "$c: failed"
    done; } > "$out/$d.log" 2>&1' sh {}
