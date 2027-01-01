#pragma once
// Port of audio.js: everything is synthesised. A small sound engine with the rules of WebAudio (automation, filters), on one scale of real levels: full scale is 100, 110 or 120 dB (full).
#include "physics.h"
#include "platform.h"
#include <map>
#include <memory>
#include <vector>
struct Wreck; struct SoundIn { double rain = 0; bool inside = false; double dist = 0; bool stall = false, active = false, flap = false; V3 pos, vel, ear, nose{0, 0, -1}; /* where the plane points */ double dt = 0; int who = 0; /* which plane; another one is heard at once as it is */ bool rough = false, ride = false; /* ride: the camera is attached to the aircraft */ V3 carry; /* only for the other planes: how fast the plane moves on which the camera rides */ };
struct Beside { Aircraft *a = nullptr; int who = 0; bool flap = false, rough = false; }; // another plane that can be heard, see Sound::others
struct Synth; struct GunEv; struct GunType;
struct Heard { // what belongs to the plane that is heard, together with Source in sound.cpp: both can change places with those of another plane
  double angle = 90, outside = 100 /* dBA at the distance of reference */, power = 1, sharp = 0, gMean = NIL, yMean = 0, shake = 0, lastGear = 1, way = 0, joint = 15, wheelT[5] = {}; bool gearRun = false; double wall = 30; struct Hist { double t; V3 p, n; }; std::vector<Hist> hist; double clk = 0, lastTau = NIL, cutT = 0, chirp = NIL; int tap = 0, wasIn = -1; V3 lastEar; bool hasEar = false; double lag = 0, boom = 0; /* sonic boom */ int who = 0;
};
struct Sound : private Heard {
  static constexpr double FULL = 110; double full = FULL; /* dB SPL at full scale with real levels, what is louder is cut off. Lower: everything else is louder, but more is distorted */
  double vol = .7; bool on = false, real = true /* real levels; false: the balance of the browser version with its compressor */, flat = false, bare = false; /* only for tests: the same in all directions, no noises of the airframe */ Rng rnd{0}; std::shared_ptr<Synth> s;
  void start(); void create(); // create: without the loudspeaker, for tests
  void update(Aircraft &ac, const SoundIn &o); void others(const std::vector<Beside> &l, const SoundIn &o); /* after update: all planes but that one; the loudest are heard too. o: what update got */ int beside() const; /* how many are heard at the moment */ static constexpr int MOST = WEB ? 2 : 4; /* other planes at once, each takes 21 MB; the browser computes sound and picture in one thread */ void thump(double v); void thunder(double d); void chime(const char *type); void fx(int type, double k, double dist, bool inside = false); /* inside: heard through the wall of the cockpit */ void wreck(Wreck *w, double dist, bool on); void burn(double heat, double scrape, double dist, bool on); void say(const char *text); void wipe(double rain); void guns(const std::vector<GunEv> &ev, double dt, int heard, const V3 &ear, bool inside); /* what happened in this picture; heard: plane whose noise is source() */ void rest(bool on); /* on: fades out, then nothing is computed any more until it is off again */ void render(float *mono, int n); double seconds() const; void uncut(); static void measure(const float *x, int n, double &dba, double &db, double &pk); /* levels in dB SPL, for the usual full scale */
  bool within() const { return wasIn == 1; } struct Cal { double in = 0, fan = 0, jet = 0, wind = 0, wOut = 1, wall = 30, extra = 1; /* extra: for noises that the browser version did not have */ }; /* factors from the raw noise to the levels of the plane file */
private:
  std::map<std::pair<const Plane *, int>, Cal> cals; void blow(Synth &S, double at, double hi, double lo, double x); const Cal &level(const Aircraft &a); double fxT[9] = {}; int fxI = 0; double travel(const V3 &pos, const V3 &vel, const V3 &ear, const V3 &nose, double dt, double &prev, const V3 &back = {}); void bang(double r); double gunClk = 0, gunOff = NIL, popT = 0; void route(const SoundIn &o, bool jet); double strength(double r, bool jet) const; /* of the plane at distance r */ template <class F> void source(Synth &S, Aircraft &a, const SoundIn &o, double t, const F &T);
  void change(Aircraft &a, const SoundIn &o, Sound *keep); void setup(Synth &N, Aircraft &a, const SoundIn &o, double real); void arm(Synth &N, const SoundIn &o, bool jet, double real);
  // other planes: each is a Sound of its own without a loudspeaker, mixed into that of its host
  std::vector<std::unique_ptr<Sound>> more; Sound *host = nullptr; enum { Idle, Warm, Live, Fade } st = Idle; double todo = 0, run = 0, gone = 0, db = 0; bool armed = false; double muff = 0; /* dB through the wall of the cockpit in which the listener sits */ Sound *spare(); bool warm(Aircraft &a, const SoundIn &o); void attach(Sound &x, double g); double guess(const Aircraft &a, double r) const;
};
