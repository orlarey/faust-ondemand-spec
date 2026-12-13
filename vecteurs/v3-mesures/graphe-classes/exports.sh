#!/bin/sh
# Usage : ROOT=<faust-vectoriel> ./exports.sh   (in this directory)
# For each example and each setting, the graph of the vector normal form (-vsig-export) and
# its measures (-vsig-tsv), in exports/<example>-<setting>.txt and exports/measures.tsv ; and,
# for the fusion budgets 0 and 8 of the tile emitter, the loops of the emitted code
# (-vsig-cpp-loops), in exports/<example>-<setting>-b<budget>.loops.
here=$(cd "$(dirname "$0")" && pwd)
F=$ROOT/build/bin/faust
mkdir -p "$here/exports"
rm -f "$here/exports/measures.tsv"
"$F" --version | grep 'Source commit' > "$here/exports/compiler.txt"
for p in "$here/exemples/banc.dsp" "$here/exemples/cascades.dsp" "$ROOT/examples/analysis/dbmeter.dsp" \
         "$ROOT/examples/filtering/DNN.dsp" "$ROOT/examples/phasing/phaser.dsp"; do
    b=$(basename "$p" .dsp)
    for s in "d0:-vsig-d 0 -vsig-reg none" "d1:-vsig-d 1 -vsig-reg none" "d1reg:-vsig-d 1 -vsig-reg full,j,d" \
             "d2:-vsig-d 2 -vsig-reg none" "dinf:-vsig-d inf -vsig-reg none"; do
        tag=${s%%:*}; opts=${s#*:}
        "$F" -I "$ROOT/libraries" -I "$(dirname "$p")" -vsig $opts -vsig-prim-ext -vsig-export "$here/exports/$b-$tag.txt" \
            -vsig-tsv "$here/exports/measures.tsv" "$p" -o /dev/null 2> "$here/exports/$b-$tag.err" \
            || echo "faust failed : $b $tag" >&2
        printf '%s\t%s\t%s\n' "$b" "$tag" "$(cat "$here/exports/$b-$tag.err")" >> "$here/exports/status.tsv.tmp"
        for bud in 0 8; do
            "$F" -I "$ROOT/libraries" -I "$(dirname "$p")" -vsig $opts -vsig-prim-ext -vsig-cpp "$here/exports/tmp.cpp" \
                -vsig-cpp-fuse-budget $bud -vsig-cpp-loops "$here/exports/$b-$tag-b$bud.loops" "$p" -o /dev/null \
                2> "$here/exports/$b-$tag.err" || echo "faust failed : $b $tag b$bud" >&2
            printf '%s\t%s-b%s\t%s\n' "$b" "$tag" "$bud" "$(tr '\n' ' ' < "$here/exports/$b-$tag.err")" >> "$here/exports/status.tsv.tmp"
        done
    done
done
mv "$here/exports/status.tsv.tmp" "$here/exports/status.tsv"
rm -f "$here/exports/"*.err "$here/exports/tmp.cpp"
