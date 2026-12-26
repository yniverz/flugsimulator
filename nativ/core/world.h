#pragma once
// Port of world.js: towns, roads, airports, obstacles, navigation.
#include "physics.h"
#include <unordered_map>
constexpr double W_SIZE = 81920, W_HALF = 40960;
struct Airport { const char *id, *name; double x, z, hdg, hl, elev, hw, flat[3], tw, to, ap, as[2]; bool ils; };
constexpr int NAIR = 3, NTOWN = 8, NROAD = 9, NCHAIN = 7, NRIVER = 8;
extern const Airport AIRPORTS[NAIR]; extern const double TOWNS[NTOWN][8], ROADS[NROAD][4], RIVER[NRIVER][2], ISLES[4][3], FJORD[3][2];
extern const std::vector<int> CHAINS[NCHAIN]; // roads that continue into each other
constexpr double STW[] = {0, 3.7, 5.2, 7.6}, LSP[] = {0, 50, 38, 30}; // half street width and lamp spacing per class
V2 roadWarp(double x, double z); double roadDist(double x, double z);
V2 townW(double x, double y, int t); V2 townQ(int t, double x, double z); V2 townP(int t, double X, double Y); double townF(int t, double X, double Y); V2 pcg2(uint32_t x, uint32_t y);
struct RoadPt { double x, z; int ri; double s; }; std::vector<RoadPt> roadLine(int ri), chainLine(int chain);
void gradeRoads(float *H, int N);
struct Runway { const Airport *ap; int i; double hdg, x, z, elev, len; std::string name; };
struct Obs { double x, z, c, s, hx, hz, y0, y1; };
struct BData { std::vector<float> data; int n = 0; };
struct BGroup { double x, z, r; BData gable, flat; };
struct Prop { enum Kind { Tower, Jet, Plane, Sock, Bridge } kind; double x, z, y, rot; V3 col; double r = 0; unsigned mesh = 0; int meshN = 0; };
struct Light { double v[8]; }; // x,y,z,w (direction kind), r,g,b, intensity
struct Papi { Light l[4]; double x, z; V2 dir; int o = 0; };
struct Cross { bool on = false; int t, i, j; bool vx; double u; V2 p; int pi = 0, sr = 0; double s = 0; };
struct Entry { bool on = false; std::vector<RoadPt> P; Cross A, B; };
struct Traffic;
struct TowerPos { V3 p; double s = 1; std::string name; }; // foot and size: 1 is 35 m high
struct World : Env {
  bool real = false; /* RealWorld, see realworld.h */ V2 org; /* what the picture counts from, only there not 0 */ std::vector<Airport> ports; std::vector<TowerPos> towers;
  std::vector<float> h; int N; double cell; std::vector<uint8_t> mat; int MN; std::unordered_map<int, std::vector<Obs>> obs; std::vector<BGroup> buildings; std::vector<Light> lights; std::vector<Papi> papi; std::vector<Prop> props; std::vector<float> lamps; std::vector<Runway> runways;
  struct Pyr { int n; std::vector<float> mi, ma; }; std::vector<Pyr> pyr; double maxH = 0; std::vector<uint8_t> tt, blk, exA, eyA, city; double range[NROAD][2]; Entry entry[NCHAIN]; const float *nz = nullptr; Traffic *traffic = nullptr;
  World(std::vector<float> &&heights, int N, std::vector<uint8_t> &&mat, int MN); explicit World(int); void addRunways();
  double height(double x, double z) const override; V2 slope(double x, double z) const override; virtual double matAt(double x, double z, int c) const; V2 bounds(int lvl, double x, double z) const; /* x, z from org */
  bool nearObstacle(double x, double z) const override; bool obstacle(double x, double y, double z) const override; virtual bool obstacleAt(double x, double y, double z, V3 &n) const; double canopy(double x, double z) const override; double nzR(double u, double v) const;
  int eX(int t, int i, int j) const { return std::abs(i) < 48 && std::abs(j) < 48 ? exA[K(t, i, j)] : 0; } int eY(int t, int i, int j) const { return std::abs(i) < 48 && std::abs(j) < 48 ? eyA[K(t, i, j)] : 0; }
  bool inBlk(int t, int i, int j) const { return i > -48 && i < 48 && j > -48 && j < 48 && blk[K(t, i, j)] > 0; } bool blockAt(double x, double z) const;
  double roadNear(double x, double z) const; double meshH(double x, double z) const; V2 apPos(const Airport &a, double u, double v) const; bool onPavement(double x, double z) const override; NavFix nav(const Aircraft &ac, bool ils) const override; static NavFix navTo(const Runway &r, const Aircraft &ac);
  static int K(int t, int i, int j) { return (t * 96 + j + 48) * 96 + i + 48; }
  void addObs(double x, double z, double rot, double hx, double hz, double y0, double y1);
  virtual V2 picture(double, double) const { return {-W_HALF, -W_HALF}; } /* corner of the 82 km that the maps in the cockpit show */ virtual int ready() const { return 0; } /* counts up when better data for them is there */
protected:
  World() : N(0), cell(1), MN(0) {}
private:
  void minmax(); void treeTiles(); double addB(BData &g, double x, double z, double rot, double sx, double sy, double sz, int type, double seed);
  void initBlocks(); void initTown(int t); void buildTowns(); void buildFarms(); void buildAirports(); Cross crossStreet(const RoadPt &a, const RoadPt &b) const;
};
