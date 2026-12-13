#include "Keyer.hpp"

#include <cmath>
#include <cstdio>
#include <vector>

// Windows CI smoke test for the libcurl transport against a local mock worker.
// Verifies the exact float32 RGB->RGBA contract and HTTP error propagation.
int main() {
    const int w = 4, h = 2;
    std::vector<float> rgb(w * h * 3);
    for (size_t i = 0; i < rgb.size(); ++i) rgb[i] = float(int(i % 11)) / 10.0f;
    try {
        const auto out = ck::key_frame(w, h, rgb, 0.5f);
        for (size_t i = 0; i < out.size(); ++i) {
            const float expect = (i % 4 == 3) ? 1.0f : rgb[(i / 4) * 3 + (i % 4)];
            if (std::fabs(out[i] - expect) > 1e-6f) {
                std::fprintf(stderr, "pixel mismatch at %zu: %f vs %f\n", i, out[i], expect);
                return 1;
            }
        }
        bool threw = false;
        try {
            (void)ck::key_frame(w, h, rgb, 0.99f);  // mock returns HTTP 500 for despill > 0.9
        } catch (const std::exception& e) {
            threw = true;
            std::printf("expected error path: %s\n", e.what());
        }
        if (!threw) {
            std::fprintf(stderr, "HTTP 500 was not propagated\n");
            return 1;
        }
    } catch (const std::exception& e) {
        std::fprintf(stderr, "smoke failed: %s\n", e.what());
        return 1;
    }
    std::puts("WIN_TRANSPORT_SMOKE_OK");
    return 0;
}
