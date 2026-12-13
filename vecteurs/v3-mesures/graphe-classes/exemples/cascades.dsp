import("stdfaust.lib");
// three outputs : cascades of one, two and three poles
process = _ <: par(i, 3, seq(j, i+1, fi.pole(0.5 + 0.1*i)));
