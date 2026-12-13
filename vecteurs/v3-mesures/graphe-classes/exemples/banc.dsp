import("stdfaust.lib");
// four resonators in parallel, each with its own pole and gain, summed
process = _ <: par(i, 4, fi.pole(0.9 - 0.1*i) * (i+1)) :> _;
