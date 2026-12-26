#pragma once
// The interface of index.html (menu, display, map, help, panels), drawn with Ctx2D into small textures over the finished picture.
#include "canvas.h"
#include "game.h"
#include <functional>
struct Painter;
struct UiHit { std::string id; double x, y, w, h; };
struct UiLayer { Canvas cv; GLuint tex = 0; std::string key; int X = 0, Y = 0, W = 0, H = 0; double alpha = 1, ox = 0, oy = 0; bool shown = false; std::vector<UiHit> hits; };
struct Ui {
  enum Id { FPS, HUD, WARN, CTL, MAP, ARROW, FC, SMK, TIP, TOAST, CARD, END, MENU, HELP, POP, LOAD, FOC, ASK, ATC, TAG, N = TAG + 24 }; UiLayer L[N]; Game *g = nullptr; GLuint target = 0;
  void loading(const char *text, double p); void draw(double now); bool event(const Event &e); // true: the interface has used the event
private:
  GLuint prog = 0, vao = 0; GLint uR = -1, uC = -1, uM = -1, uS = -1; Tex b1, b2; GLuint f1 = 0, f2 = 0; std::string hover, focus, grab, cap, edit; int own = 0; double fpsT = 0; int fpsN = 0; std::string fps; double grabOff = 0, menuY = 0, menuMax = 0, helpY = 0, helpMax = 0, sbK = 0, mx = -1, my = -1, last = 0, hudT = 0, toastA = 0; bool sel = false; std::string toastV, hud[7], warn, apl; std::vector<Place> plc;
  void begin(); void end(); void setup(); void quad(double x0, double y0, double x1, double y1, const float *col, int mode); void put(Id id); void blurBehind(const UiLayer &l); bool layer(Id id, double x, double y, double w, double h, const std::string &key, const std::function<void(Painter &)> &f); public: void act(const std::string &id); private: void slide(const std::string &id, double x); void setSlider(const std::string &id, double v); double slider(const std::string &id, double &a, double &b, double &st) const; const UiHit *at(double x, double y, int *lay = nullptr) const; const UiHit *find(const std::string &id) const; void hudText(); std::vector<int> open() const;
  void dMenu(Painter &p, double H); void dField(Painter &p, double x, double &y, double w, const std::function<void(const char *, const char *, const std::string &, const char *, bool)> &field); void dHelp(Painter &p, double x, double y, double w, double h); void dCtl(Painter &p); void dFoc(double W, double H); void dAtc(); void dTags(); void dFc(Painter &p, double x, double y); void stopEdit();
};
