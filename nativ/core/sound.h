#pragma once
// Port of audio.js: everything is synthesised. A small sound engine with the rules of WebAudio (automation, filters, compressor).
#include "physics.h"
#include <memory>
#include <vector>
struct Wreck; struct SoundIn { double rain = 0; bool inside = false; double dist = 0; bool stall = false, active = false, flap = false; V3 pos, vel, ear; double dt = 0; int who = 0; /* which plane; another one is heard at once as it is */ bool rough = false, ride = false; /* ride: the camera is attached to the aircraft */ };
struct Synth; struct GunEv; struct GunType;
struct Sound {
  double vol = .7; bool on = false; Rng rnd{0}; std::shared_ptr<Synth> s;
  void start(); void create(); // create: without the loudspeaker, for tests
  void update(Aircraft &ac, const SoundIn &o); void thump(double v); void thunder(double d); void chime(const char *type); void fx(int type, double k, double dist); void wreck(Wreck *w, double dist, bool on); void say(const char *text); void wipe(double rain); void guns(const std::vector<GunEv> &ev, double dt, int heard, const V3 &ear, bool inside); /* what happened in this picture; heard: plane whose noise is source() */ void rest(bool on); /* on: fades out, then nothing is computed any more until it is off again */ void render(float *mono, int n); double seconds() const;
private:
  struct Hist { double t; V3 p; }; std::vector<Hist> hist; double clk = 0, lastTau = NIL, cutT = 0, chirp = NIL; int tap = 0, wasIn = -1; double fxT[9] = {}; int fxI = 0; double travel(const V3 &pos, const V3 &vel, const V3 &ear, double dt, double &prev); V3 lastEar; bool hasEar = false; double lag = 0, boom = 0; void bang(double r); /* sonic boom */ double gunClk = 0, gunOff = NIL, popT = 0; void route(const SoundIn &o, bool jet); int who = 0; void change(Aircraft &a, const SoundIn &o); template <class F> void source(Synth &S, Aircraft &a, const SoundIn &o, double t, const F &T);
};
