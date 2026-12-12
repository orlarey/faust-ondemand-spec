// One class of 2dKirchhoffThinPlate in its own executable.
//   run check <file> : 48000 samples, the button pressed at 0 and at 24000, the
//                      sliders moved at 24000 ; writes the outputs (binary doubles)
//   run bench        : time per sample in ns, best of 7 rounds of 65536 samples,
//                      blocks of 256, the button pressed at the start of each round
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <xmmintrin.h>
#include <pmmintrin.h>
#include "faust/dsp/dsp.h"
#include "faust/gui/UI.h"
#include "faust/gui/meta.h"
#define S1(x) #x
#define S2(x) S1(x)
#include S2(HDR)

struct Zones : public UI {
    FAUSTFLOAT* button = nullptr;
    std::vector<std::pair<std::string, FAUSTFLOAT*>> sliders;
    void openTabBox(const char*) override {}
    void openHorizontalBox(const char*) override {}
    void openVerticalBox(const char*) override {}
    void closeBox() override {}
    void addButton(const char*, FAUSTFLOAT* z) override { button = z; }
    void addCheckButton(const char*, FAUSTFLOAT*) override {}
    void addVerticalSlider(const char* l, FAUSTFLOAT* z, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT) override { sliders.push_back({l, z}); }
    void addHorizontalSlider(const char* l, FAUSTFLOAT* z, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT) override { sliders.push_back({l, z}); }
    void addNumEntry(const char* l, FAUSTFLOAT* z, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT, FAUSTFLOAT) override { sliders.push_back({l, z}); }
    void addHorizontalBargraph(const char*, FAUSTFLOAT*, FAUSTFLOAT, FAUSTFLOAT) override {}
    void addVerticalBargraph(const char*, FAUSTFLOAT*, FAUSTFLOAT, FAUSTFLOAT) override {}
    void addSoundfile(const char*, const char*, Soundfile**) override {}
    void declare(FAUSTFLOAT*, const char*, const char*) override {}
};

static void run(CLS& d, Zones& z, std::vector<FAUSTFLOAT>& out, int n, int press) {
    FAUSTFLOAT* po[1];
    for (int i = 0; i < n; i += 256) {
        int b = std::min(256, n - i);
        *z.button = (i < press) ? 1 : 0;
        po[0] = out.data() + i;
        d.compute(b, nullptr, po);
    }
}

int main(int argc, char** argv) {
    _MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON);
    _MM_SET_DENORMALS_ZERO_MODE(_MM_DENORMALS_ZERO_ON);
    static CLS d;
    d.init(48000);
    Zones z;
    d.buildUserInterface(&z);
    if (!z.button || z.sliders.size() != 4) { fprintf(stderr, "unexpected UI\n"); return 1; }
    std::string mode = argc > 1 ? argv[1] : "bench";
    if (mode == "check") {
        std::vector<FAUSTFLOAT> a(24000), b(24000);
        run(d, z, a, 24000, 512);
        // move the input and output points between the grid points, then press again
        FAUSTFLOAT v[4] = {3.3, 7.7, 12.6, 2.2};
        for (int k = 0; k < 4; k++) *z.sliders[k].second = v[k];
        run(d, z, b, 24000, 512);
        FILE* f = fopen(argv[2], "wb");
        if (!f) return 1;
        for (FAUSTFLOAT x : a) { double y = x; fwrite(&y, sizeof y, 1, f); }
        for (FAUSTFLOAT x : b) { double y = x; fwrite(&y, sizeof y, 1, f); }
        fclose(f);
        return 0;
    }
    const int N = 65536;
    std::vector<FAUSTFLOAT> out(N);
    double best = 1e30, sink = 0;
    for (int r = 0; r < 7; r++) {
        d.instanceClear();
        auto t0 = std::chrono::steady_clock::now();
        run(d, z, out, N, 256);
        auto t1 = std::chrono::steady_clock::now();
        best = std::min(best, std::chrono::duration<double, std::nano>(t1 - t0).count() / N);
        sink += out[N / 3];
    }
    printf("%.2f\n", best);
    fprintf(stderr, "%g\n", sink);
    return 0;
}
