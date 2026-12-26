// Linux: X11 window, GLX context, text outlines from FreeType, sound from ALSA (loaded when it is there), all in the user's normal rights.
#include "../../core/platform.h"
#include "../../core/gl.h"
#include "../../core/canvas.h"
#define __gl_h_ // glx.h would pull in the old gl.h, whose functions clash with the loaded ones
#include <GL/glx.h>
#include <X11/XKBlib.h>
#include <X11/Xatom.h>
#include <X11/Xresource.h>
#include <X11/Xutil.h>
#include <X11/cursorfont.h>
#include <alsa/asoundlib.h>
#include <fontconfig/fontconfig.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_OUTLINE_H
#include <algorithm>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <linux/joystick.h>
#include <pthread.h>
#include <sys/mman.h>
#include <sys/sendfile.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
View view; static Display *dpy; static Window win; static GLXContext ctx; static Atom aDel, aState, aFull; static bool quit = false; static int curKind = 0; static Cursor curs[4];

// evdev key codes (X11 adds 8) -> browser e.code: the place of the key counts, not the letter on it
static const char *codeOf(unsigned k) {
  static const char *T[128] = {"", "Escape", "Digit1", "Digit2", "Digit3", "Digit4", "Digit5", "Digit6", "Digit7", "Digit8", "Digit9", "Digit0", "Minus", "Equal", "Backspace", "Tab", "KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY", "KeyU", "KeyI", "KeyO", "KeyP", "BracketLeft", "BracketRight", "Enter", "ControlLeft", "KeyA", "KeyS", "KeyD", "KeyF", "KeyG", "KeyH", "KeyJ", "KeyK", "KeyL", "Semicolon", "Quote", "Backquote", "ShiftLeft", "Backslash",
    "KeyZ", "KeyX", "KeyC", "KeyV", "KeyB", "KeyN", "KeyM", "Comma", "Period", "Slash", "ShiftRight", "NumpadMultiply", "AltLeft", "Space", "CapsLock", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "NumLock", "ScrollLock", "Numpad7", "Numpad8", "Numpad9", "NumpadSubtract", "Numpad4", "Numpad5", "Numpad6", "NumpadAdd", "Numpad1", "Numpad2", "Numpad3", "Numpad0", "NumpadDecimal", "", "", "IntlBackslash", "F11", "F12", "", "", "", "", "", "", "",
    "NumpadEnter", "ControlRight", "NumpadDivide", "", "AltRight", "", "Home", "ArrowUp", "PageUp", "ArrowLeft", "ArrowRight", "End", "ArrowDown", "PageDown", "Insert", "Delete", "", "", "", "", "", "", "", "", "", "MetaLeft", "MetaRight", ""};
  return k >= 8 && k < 136 && T[k - 8] ? T[k - 8] : "";
}

// ---------------------------------------------------------------- glyph outlines from FreeType
static FT_Library ft; static FcConfig *fcC; static std::map<std::string, FT_Face> faces;
static FT_Face openFont(int face, int weight, uint32_t cp) { // the best installed font; with cp: one that has this character
  static const char *N[3][4] = {{"Helvetica Neue", "Helvetica", "Arial", "sans-serif"}, {"Avenir Next", "Segoe UI", "Noto Sans", "sans-serif"}, {"DIN Alternate", "Bahnschrift", "Noto Sans", "sans-serif"}}; if (!ft) { FT_Init_FreeType(&ft); fcC = FcInitLoadConfigAndFonts(); }
  FcPattern *p = FcPatternCreate(); for (const char *n : N[face]) FcPatternAddString(p, FC_FAMILY, (const FcChar8 *)n); FcPatternAddInteger(p, FC_WEIGHT, FcWeightFromOpenType(weight)); FcPatternAddBool(p, FC_SCALABLE, FcTrue); FcPatternAddBool(p, FC_COLOR, FcFalse); if (cp) { FcCharSet *cs = FcCharSetCreate(); FcCharSetAddChar(cs, cp); FcPatternAddCharSet(p, FC_CHARSET, cs); FcCharSetDestroy(cs); }
  FcConfigSubstitute(fcC, p, FcMatchPattern); FcDefaultSubstitute(p); FcResult r; FcPattern *m = FcFontMatch(fcC, p, &r); FcPatternDestroy(p); FT_Face f = nullptr; FcChar8 *file; int idx = 0; if (m && FcPatternGetString(m, FC_FILE, 0, &file) == FcResultMatch) { FcPatternGetInteger(m, FC_INDEX, 0, &idx); const std::string k = std::string((const char *)file) + "#" + std::to_string(idx); auto it = faces.find(k); if (it != faces.end()) f = it->second; else { if (FT_New_Face(ft, (const char *)file, idx, &f)) f = nullptr; faces[k] = f; } } if (m) FcPatternDestroy(m); return f;
}
static FT_Face fontFor(int face, int weight) { static std::map<int, FT_Face> F; auto it = F.find(face * 1000 + weight); if (it != F.end()) return it->second; return F[face * 1000 + weight] = openFont(face, weight, 0); }
bool platGlyph(int face, int weight, uint32_t cp, Glyph &g) {
  FT_Face f = fontFor(face, weight); if (!f) return false; unsigned i = FT_Get_Char_Index(f, cp); if (!i) { f = openFont(face, weight, cp); if (!f || !(i = FT_Get_Char_Index(f, cp))) return false; } if (FT_Load_Glyph(f, i, FT_LOAD_NO_SCALE | FT_LOAD_NO_BITMAP) || f->glyph->format != FT_GLYPH_FORMAT_OUTLINE) return false; const double em = f->units_per_EM ? f->units_per_EM : 1000; g.adv = f->glyph->metrics.horiAdvance / em; struct U { Glyph *g; double em; V2 p(const FT_Vector *v) const { return {v->x / em, v->y / em}; } } u{&g, em};
  FT_Outline_Funcs fn{}; fn.move_to = [](const FT_Vector *a, void *q) { U &u = *(U *)q; u.g->c.push_back({u.p(a)}); return 0; }; fn.line_to = [](const FT_Vector *a, void *q) { U &u = *(U *)q; u.g->c.back().push_back(u.p(a)); return 0; };
  fn.conic_to = [](const FT_Vector *b, const FT_Vector *c, void *q) { U &u = *(U *)q; auto &o = u.g->c.back(); const V2 A = o.back(), B = u.p(b), C = u.p(c); for (int i = 1; i <= 8; i++) { const double t = i / 8., v = 1 - t; o.push_back({v * v * A.x + 2 * v * t * B.x + t * t * C.x, v * v * A.y + 2 * v * t * B.y + t * t * C.y}); } return 0; };
  fn.cubic_to = [](const FT_Vector *b, const FT_Vector *c, const FT_Vector *d, void *q) { U &u = *(U *)q; auto &o = u.g->c.back(); const V2 A = o.back(), B = u.p(b), C = u.p(c), D = u.p(d); for (int i = 1; i <= 10; i++) { const double t = i / 10., v = 1 - t, a = v * v * v, e = 3 * v * v * t, h = 3 * v * t * t, k = t * t * t; o.push_back({a * A.x + e * B.x + h * C.x + k * D.x, a * A.y + e * B.y + h * C.y + k * D.y}); } return 0; };
  return !FT_Outline_Decompose(&f->glyph->outline, &fn, &u);
}
void platFontMetrics(int face, int weight, double &a, double &d) { FT_Face f = fontFor(face, weight); if (!f || !f->units_per_EM) { a = .93; d = .24; return; } a = double(f->ascender) / f->units_per_EM; d = -double(f->descender) / f->units_per_EM; }

// ---------------------------------------------------------------- window
double platNow() { static double t0 = -1; timespec t; clock_gettime(CLOCK_MONOTONIC, &t); const double v = double(t.tv_sec) + t.tv_nsec * 1e-9; if (t0 < 0) t0 = v; return v - t0; }
void platSleep(double s) { if (s <= 0) return; timespec t{time_t(s), long(std::fmod(s, 1) * 1e9)}; nanosleep(&t, nullptr); }
static void mods(Event &e, unsigned s) { e.shift = s & ShiftMask; e.ctrl = s & ControlMask; e.meta = s & Mod4Mask; e.alt = s & Mod1Mask; }
static void pump() {
  static double lx, ly; static bool down[256]; const double k = view.scale; while (!quit && XPending(dpy)) { XEvent x; XNextEvent(dpy, &x); switch (x.type) {
    case KeyPress: { Event e{Event::KeyDown}; mods(e, x.xkey.state); const unsigned c = x.xkey.keycode & 255; e.code = codeOf(c); e.repeat = down[c]; down[c] = true; if (!strcmp(e.code, "F11")) { if (!e.repeat) platFullscreen(!platIsFullscreen()); break; } appEvent(e); char b[16]; KeySym y = 0; XLookupString(&x.xkey, b, sizeof b, &y, nullptr); uint32_t q = (y >= 32 && y < 127) || (y >= 160 && y < 256) ? uint32_t(y) : (y >> 24) == 1 ? uint32_t(y & 0xffffff) : y == 0x20ac ? 0x20ac : y >= XK_KP_0 && y <= XK_KP_9 ? uint32_t('0' + (y - XK_KP_0)) : 0; if (e.ctrl || e.alt || e.meta) q = 0; std::string t; if (q && q < 128) t += char(q); else if (q && q < 0x800) { t += char(0xC0 | q >> 6); t += char(0x80 | (q & 63)); } else if (q && q < 0x10000) { t += char(0xE0 | q >> 12); t += char(0x80 | (q >> 6 & 63)); t += char(0x80 | (q & 63)); } if (!t.empty()) { Event k{Event::Text}; k.text = t.c_str(); appEvent(k); } break; }
    case KeyRelease: { Event e{Event::KeyUp}; mods(e, x.xkey.state); const unsigned c = x.xkey.keycode & 255; down[c] = false; e.code = codeOf(c); appEvent(e); break; }
    case ButtonPress: case ButtonRelease: { const unsigned b = x.xbutton.button; const bool dn = x.type == ButtonPress; Event e{dn ? Event::MouseDown : Event::MouseUp}; mods(e, x.xbutton.state); e.x = x.xbutton.x / k; e.y = x.xbutton.y / k; e.t = x.xbutton.time / 1000.; if (b >= 4 && b <= 7) { if (!dn) break; e.kind = Event::Wheel; e.dy = b == 4 ? -40 : b == 5 ? 40 : 0; e.dx = b == 6 ? -40 : b == 7 ? 40 : 0; e.up = -e.dy; } else if (b <= 3) e.button = int(b) - 1; else break; appEvent(e); break; }
    case MotionNotify: { Event e{Event::MouseMove}; mods(e, x.xmotion.state); e.x = x.xmotion.x / k; e.y = x.xmotion.y / k; e.t = x.xmotion.time / 1000.; e.dx = e.x - lx; e.dy = e.y - ly; lx = e.x; ly = e.y; appEvent(e); break; }
    case ConfigureNotify: if (x.xconfigure.width != view.w || x.xconfigure.height != view.h) { view.w = std::max(1, x.xconfigure.width); view.h = std::max(1, x.xconfigure.height); appEvent({Event::Resize}); } break;
    case Expose: appEvent({Event::Resize}); break; /* the menu draws only when something has changed */ case FocusIn: view.focused = true; break; case FocusOut: view.focused = false; memset(down, 0, sizeof down); appEvent({Event::Blur}); break; case UnmapNotify: appEvent({Event::Hide}); break; case MappingNotify: XRefreshKeyboardMapping(&x.xmapping); break; case ClientMessage: if (Atom(x.xclient.data.l[0]) == aDel) quit = true; break;
  } }
}
void platPresent() { if (ctx) glXSwapBuffers(dpy, win); if (!appHeadless) pump(); if (quit) exit(0); }
std::string platClipboard() {
  if (!win) return {}; const Atom sel = XInternAtom(dpy, "CLIPBOARD", False), u = XInternAtom(dpy, "UTF8_STRING", False), pr = XInternAtom(dpy, "FLUG_CLIP", False); XConvertSelection(dpy, sel, u, pr, win, CurrentTime); XFlush(dpy); XEvent e; for (int i = 0; i < 60; i++) { if (XCheckTypedWindowEvent(dpy, win, SelectionNotify, &e)) { std::string s; if (e.xselection.property) { Atom t; int f; unsigned long n = 0, r; unsigned char *d = nullptr; if (!XGetWindowProperty(dpy, win, pr, 0, 1024, True, u, &t, &f, &n, &r, &d) && d) { if (f == 8) s.assign((char *)d, n); XFree(d); } } return s; } usleep(5000); } return {};
}
void platQuit() { quit = true; }
void platLog(const char *m) { fprintf(stdout, "%s\n", m); fflush(stdout); }
void platFatal(const char *m) { platLog(m); exit(1); }
bool platIsFullscreen() { if (!win) return false; Atom t; int f; unsigned long n = 0, r; unsigned char *d = nullptr; bool on = false; if (!XGetWindowProperty(dpy, win, aState, 0, 64, False, XA_ATOM, &t, &f, &n, &r, &d) && d) { for (unsigned long i = 0; i < n; i++) on |= ((Atom *)d)[i] == aFull; XFree(d); } return on; }
void platFullscreen(bool on) { if (!win || on == platIsFullscreen()) return; XEvent e{}; e.xclient.type = ClientMessage; e.xclient.window = win; e.xclient.message_type = aState; e.xclient.format = 32; e.xclient.data.l[0] = on; e.xclient.data.l[1] = long(aFull); e.xclient.data.l[3] = 1; XSendEvent(dpy, DefaultRootWindow(dpy), False, SubstructureNotifyMask | SubstructureRedirectMask, &e); }
void platCursor(int k) { if (k == curKind || !win) return; curKind = k; if (!curs[k]) { if (k == 2) { char z = 0; XColor c{}; Pixmap p = XCreateBitmapFromData(dpy, win, &z, 1, 1); curs[k] = XCreatePixmapCursor(dpy, p, p, &c, &c, 0, 0); XFreePixmap(dpy, p); } else curs[k] = XCreateFontCursor(dpy, k == 1 ? XC_hand2 : k == 3 ? XC_fleur : XC_left_ptr); } XDefineCursor(dpy, win, curs[k]); }
void platTitle(const char *t) { if (win) { XStoreName(dpy, win, t); XChangeProperty(dpy, win, XInternAtom(dpy, "_NET_WM_NAME", False), XInternAtom(dpy, "UTF8_STRING", False), 8, PropModeReplace, (const unsigned char *)t, int(strlen(t))); } }

// ---------------------------------------------------------------- files: settings in ~/.config/flugsimulator, planes in Flugzeuge there and next to the program
static std::string dir() { const char *x = getenv("XDG_CONFIG_HOME"), *h = getenv("HOME"); return (x && *x ? std::string(x) : std::string(h ? h : ".") + "/.config") + "/flugsimulator"; }
static bool readFile(const std::string &p, std::string &o, size_t max) { struct stat st; if (stat(p.c_str(), &st) || !S_ISREG(st.st_mode) || size_t(st.st_size) > max) return false; FILE *f = fopen(p.c_str(), "rb"); if (!f) return false; o.clear(); char b[65536]; size_t n; while ((n = fread(b, 1, sizeof b, f))) o.append(b, n); fclose(f); return true; }
std::string platLoad(const char *n) { std::string s; readFile(dir() + "/" + n, s, 64 << 20); return s; }
void platSave(const char *n, const std::string &s) { const std::string p = dir() + "/" + n; for (size_t i = 1; (i = p.find('/', i)) != std::string::npos; i++) mkdir(p.substr(0, i).c_str(), 0755); const std::string t = p + ".new"; if (FILE *f = fopen(t.c_str(), "wb")) { const bool ok = fwrite(s.data(), 1, s.size(), f) == s.size(); if (fclose(f) == 0 && ok) rename(t.c_str(), p.c_str()); else unlink(t.c_str()); } }
static std::string appDir() { if (const char *e = getenv("FLUGSIMULATOR_DIR")) return e; char b[4096]; const ssize_t n = readlink("/proc/self/exe", b, sizeof b - 1); const std::string p = n > 0 ? std::string(b, size_t(n)) : "./"; return p.substr(0, p.rfind('/')); }
// Starts again from a copy in memory, so the stick with the program can be unmounted and pulled out while playing. Where that is forbidden, the program is locked in memory instead.
static void holdInMemory(char **argv) {
  if (getenv("FLUGSIMULATOR_DIR")) return; const std::string d = appDir(); const int in = open("/proc/self/exe", O_RDONLY | O_CLOEXEC), m = memfd_create("flugsimulator", MFD_CLOEXEC); struct stat st; bool ok = in >= 0 && m >= 0 && !fstat(in, &st); for (off_t n = 0; ok && n < st.st_size;) ok = sendfile(m, in, &n, size_t(st.st_size - n)) > 0;
  if (ok) { char b[4096]; const ssize_t n = readlink("/proc/self/exe", b, sizeof b - 1); if (n > 0) setenv("FLUGSIMULATOR_EXE", std::string(b, size_t(n)).c_str(), 1); /* for updates */ setenv("FLUGSIMULATOR_DIR", d.c_str(), 1); fexecve(m, argv, environ); unsetenv("FLUGSIMULATOR_DIR"); unsetenv("FLUGSIMULATOR_EXE"); } if (in >= 0) close(in); if (m >= 0) close(m); if (mlockall(MCL_CURRENT)) platLog("the program could not be locked in memory");
}
static bool isPlane(const std::string &n) { return n.size() > 9 && n.compare(n.size() - 9, 9, ".flugzeug") == 0; }
void platDelete(const char *n) { unlink((dir() + "/" + n).c_str()); }
std::vector<PlatFile> platPlanes() {
  std::vector<PlatFile> o; const std::string app = appDir(); for (const std::string &d : {dir() + "/Flugzeuge", app + "/Flugzeuge"}) if (DIR *q = opendir(d.c_str())) { std::vector<std::string> l; while (dirent *e = readdir(q)) if (isPlane(e->d_name)) l.push_back(e->d_name); closedir(q); std::sort(l.begin(), l.end()); for (auto &m : l) { PlatFile f; f.name = m; bool dup = false; for (auto &g : o) dup |= g.name == m; if (!dup && o.size() < 40 && readFile(d + "/" + m, f.text, 4 << 20)) o.push_back(f); } } return o;
}
static std::string ask(const char *cmd) { std::string s; if (FILE *f = popen(cmd, "r")) { char b[4096]; while (fgets(b, sizeof b, f)) s += b; pclose(f); } while (!s.empty() && (s.back() == '\n' || s.back() == '\r')) s.pop_back(); return s; } // fixed commands only, nothing from files or names goes in
bool platPick(PlatFile &f) { const std::string p = ask("if command -v zenity >/dev/null; then zenity --file-selection --title='Flugzeugdatei (.flugzeug) auswählen' --file-filter='*.flugzeug'; else kdialog --getopenfilename . '*.flugzeug'; fi 2>/dev/null"); if (p.empty() || !readFile(p, f.text, 4 << 20)) return false; f.name = p.substr(p.rfind('/') + 1); return true; }
std::string platExport(const std::vector<PlatFile> &v) { const std::string p = ask("if command -v zenity >/dev/null; then zenity --file-selection --directory --title='Ordner für die Flugzeugdateien auswählen'; else kdialog --getexistingdirectory .; fi 2>/dev/null"); if (p.empty()) return {}; int n = 0; for (auto &q : v) if (FILE *f = fopen((p + "/" + q.name).c_str(), "wx")) { n += fwrite(q.text.data(), 1, q.text.size(), f) == q.text.size(); fclose(f); } return n == int(v.size()) ? "Flugzeugdateien gesichert" : std::to_string(n) + " von " + std::to_string(v.size()) + " Dateien gesichert, vorhandene bleiben unverändert"; }

// ---------------------------------------------------------------- sound, speech, gamepad
static void (*audioFn)(float *, int);
void platAudio(void (*fn)(float *, int)) { // without a sound device or library the game stays silent
  audioFn = fn; pthread_t t; if (!pthread_create(&t, nullptr, [](void *) -> void * {
    void *l = dlopen("libasound.so.2", RTLD_NOW); if (!l) { platLog("no sound output"); return nullptr; }
#define A(n) auto n##_ = (decltype(&n))dlsym(l, #n); if (!n##_) return nullptr
    A(snd_pcm_open); A(snd_pcm_set_params); A(snd_pcm_writei); A(snd_pcm_recover);
#undef A
    snd_pcm_t *p; if (snd_pcm_open_(&p, "default", SND_PCM_STREAM_PLAYBACK, 0) < 0 || snd_pcm_set_params_(p, SND_PCM_FORMAT_FLOAT_LE, SND_PCM_ACCESS_RW_INTERLEAVED, 2, 48000, 1, 40000) < 0) { platLog("no sound output"); return nullptr; }
    float m[480], s[960]; for (;;) { audioFn(m, 480); for (int i = 0; i < 480; i++) s[i * 2] = s[i * 2 + 1] = m[i]; long n = snd_pcm_writei_(p, s, 480); if (n < 0 && snd_pcm_recover_(p, int(n), 1) < 0) return nullptr; }
  }, nullptr)) pthread_detach(t);
}
void platSpeak(const char *t, double vol) { if (appHeadless || vol <= 0) return; signal(SIGCHLD, SIG_DFL); if (const pid_t p = fork(); !p) { if (fork()) _exit(0); const std::string v = std::to_string(int(vol * 100)); const int n = open("/dev/null", O_WRONLY); dup2(n, 1); dup2(n, 2); execlp("espeak-ng", "espeak-ng", "-v", "en", "-s", "190", "-a", v.c_str(), "--", t, (char *)nullptr); execlp("spd-say", "spd-say", "-l", "en", "--", t, (char *)nullptr); _exit(0); } else if (p > 0) { int st; waitpid(p, &st, 0); } }
bool platGamepad(GamepadState &g) { // the kernel's joystick interface, usual layout of an Xbox pad
  static int fd = -1; static double next = 0; static GamepadState s; if (fd < 0) { if (platNow() < next) return false; next = platNow() + 2; fd = open("/dev/input/js0", O_RDONLY | O_NONBLOCK); s = {}; if (fd < 0) return false; }
  js_event e; ssize_t n; while ((n = read(fd, &e, sizeof e)) == sizeof e) { const double v = e.value / 32767., p = (v + 1) / 2; e.type &= ~JS_EVENT_INIT; if (e.type == JS_EVENT_BUTTON && e.number == 0) s.a = e.value; else if (e.type == JS_EVENT_AXIS) switch (e.number) { case 0: s.lx = v; break; case 1: s.ly = v; break; case 2: s.lt = p; break; case 3: s.rx = v; break; case 5: s.rt = p; } } if (n < 0 && errno != EAGAIN) { close(fd); fd = -1; return false; } g = s; return true;
}
void *platGL(const char *fn) { return (void *)glXGetProcAddressARB((const GLubyte *)fn); }

int main(int argc, char **argv) {
  platNow(); if (argc == 1) { holdInMemory(argv); if (const char *h = getenv("HOME")) if (chdir(h)) {} } if (!appArgs(argc, argv)) return appExit; dpy = XOpenDisplay(nullptr); if (!dpy) platFatal("Kein X11-Bildschirm gefunden (Variable DISPLAY)."); const int sc = DefaultScreen(dpy);
  const int at[] = {GLX_X_RENDERABLE, True, GLX_DRAWABLE_TYPE, GLX_WINDOW_BIT, GLX_RENDER_TYPE, GLX_RGBA_BIT, GLX_X_VISUAL_TYPE, GLX_TRUE_COLOR, GLX_RED_SIZE, 8, GLX_GREEN_SIZE, 8, GLX_BLUE_SIZE, 8, GLX_DOUBLEBUFFER, True, None}; int n = 0; GLXFBConfig *fb = glXChooseFBConfig(dpy, sc, at, &n); if (!fb || !n) platFatal("Die Grafikkarte unterstützt OpenGL 4.1 nicht."); const GLXFBConfig cfg = fb[0]; XFree(fb);
  if (const char *d = XGetDefault(dpy, "Xft", "dpi")) view.scale = std::clamp(atof(d) / 96, 1., 4.); const int dw = DisplayWidth(dpy, sc), dh = DisplayHeight(dpy, sc); view.w = int(std::min(1440 * view.scale, dw * .9)); view.h = int(std::min(view.w * .5625 + 40, dh * .9)); XVisualInfo *vi = glXGetVisualFromFBConfig(dpy, cfg); if (!vi) platFatal("Kein passender Bildschirmmodus.");
  XSetWindowAttributes wa{}; wa.colormap = XCreateColormap(dpy, RootWindow(dpy, sc), vi->visual, AllocNone); wa.event_mask = KeyPressMask | KeyReleaseMask | ButtonPressMask | ButtonReleaseMask | PointerMotionMask | StructureNotifyMask | FocusChangeMask | ExposureMask; win = XCreateWindow(dpy, RootWindow(dpy, sc), (dw - view.w) / 2, (dh - view.h) / 2, unsigned(view.w), unsigned(view.h), 0, vi->depth, InputOutput, vi->visual, CWColormap | CWEventMask, &wa);
  XSetErrorHandler([](Display *, XErrorEvent *) { return 0; }); auto mk = (PFNGLXCREATECONTEXTATTRIBSARBPROC)platGL("glXCreateContextAttribsARB"); const int ca[] = {GLX_CONTEXT_MAJOR_VERSION_ARB, 4, GLX_CONTEXT_MINOR_VERSION_ARB, 1, GLX_CONTEXT_PROFILE_MASK_ARB, GLX_CONTEXT_CORE_PROFILE_BIT_ARB, None}; if (mk) ctx = mk(dpy, cfg, nullptr, True, ca); XSync(dpy, False); if (!ctx || !glXMakeCurrent(dpy, win, ctx) || !glLoad()) platFatal("Die Grafikkarte unterstützt OpenGL 4.1 nicht.");
  if (appHeadless) { appInit(); while (!quit) { appFrame(); glFinish(); } return appExit; }
  aDel = XInternAtom(dpy, "WM_DELETE_WINDOW", False); aState = XInternAtom(dpy, "_NET_WM_STATE", False); aFull = XInternAtom(dpy, "_NET_WM_STATE_FULLSCREEN", False); XSetWMProtocols(dpy, win, &aDel, 1); XSizeHints sh{}; sh.flags = PMinSize; sh.min_width = 640; sh.min_height = 400; XSetWMNormalHints(dpy, win, &sh); XClassHint ch{(char *)"flugsimulator", (char *)"Flugsimulator"}; XSetClassHint(dpy, win, &ch); platTitle("Flugsimulator"); XkbSetDetectableAutoRepeat(dpy, True, nullptr); XMapWindow(dpy, win); if (auto si = (PFNGLXSWAPINTERVALEXTPROC)platGL("glXSwapIntervalEXT")) si(dpy, win, 1);
  pump(); appInit(); while (!quit) { const double t = platNow(); pump(); if (quit) break; if (appFrame()) glXSwapBuffers(dpy, win); const double d = platNow() - t; if (d < .003) usleep(useconds_t((.003 - d) * 1e6)); } return appExit;
}
