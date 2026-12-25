#pragma once
#include "gfx.h"
#include <vector>
// First part of the renderer's init: noise fields, terrain, erosion, rivers and vegetation, all computed by the graphics card.
struct MapGen { int N = 4096; static constexpr int MN = 2048; Tex noise, height, surf, mat, tsh; GLuint n3 = 0; std::vector<float> nz, H, rawH; std::vector<uint8_t> matPx; void run(int n, bool keepRaw, void (*progress)(const char *, double)); };
