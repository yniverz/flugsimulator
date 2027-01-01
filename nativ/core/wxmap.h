#pragma once
// Real weather of a server (server/live.js): a piece of the weather map, 128 x 128 cells of about 2 km around the player. It says what the weather is like at a place; how single clouds look is still up to the noise.
#include "physics.h"
#include <string>
#include <vector>
struct WxCell { double cover = 0, base = 1000, top = 2000, cover2 = 0, base2 = 4000, top2 = 5000, cirrus = 0, rain = 0, storm = 0, haze = 5e-6, wet = 0; }; // cover: value for the noise, not the share of the sky; heights above the sea; haze: per metre, at the ground; rain, storm, wet: 0 to 1
struct WxMap {
  static constexpr int N = 128, NC = 11, NW = 16, NL = 6;
  bool on = false; int n = 0; /* counts the maps that arrived */ double x0 = 0, z0 = 0, cell = 2000, lat = 47.5, dec = 16, noon = 13.2; /* place and day for the sun */ Weather drift; /* moves the noise of the clouds, the same for all players */ std::string info; double fade = 1; bool fresh = false; /* the picture has to be loaded into the graphics card again */
  bool read(const std::string &msg); /* message V, without its first byte; false: damaged, nothing is changed */ void off() { *this = {}; } void tick(double dt);
  WxCell at(double x, double z) const; void wind(double x, double z, double ground, Weather &w) const; // sets speed, direction, turbulence and the winds higher up
  void picture(std::vector<float> &o) const; void regions(std::vector<float> &o, std::vector<float> &b) const; /* what the clouds are like around a place, see wxmap.cpp: 2 N x N x 4 numbers for the shapes of the clouds (cloudmap.cpp), N x N x 4 bounds of their heights */ /* two times N x N x 4, side by side, above them the bounds of the clouds, see tools/patches_weather.js */ void range(double x, double z, double r, double &lo, double &hi, bool &any) const; /* lowest base and highest top within r */ V3 cellOf(double x, double z, double r, double pick, int &count) const; // one of the thunderstorms within r, pick 0 to 1
private:
  std::vector<float> now, from, to; std::vector<float> w10; double lh[NL] = {}; int nl = 0; float v(int k, int i, int j) const { return now[size_t(k * N * N + j * N + i)]; } double bil(const std::vector<float> &d, int k, int n, double u, double w) const;
};
