// Browser: a page with one canvas, WebGL 2, compiled with Emscripten. The page (page.html) loads the stored files before the game starts; everything runs on the page's only thread.
#include "../../core/platform.h"
#include "../../core/gl.h"
#include "../../core/canvas.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <emscripten.h>
#include <emscripten/html5.h>
View view; static bool quit = false;

// ---------------------------------------------------------------- text: the browser draws a letter large, its outline is followed in the picture. So every font and every character of the system can be used.
constexpr double EM = 192; // size of the drawn letters in pixels
// Alpha values of one letter with an empty edge of two pixels. o: width, height, origin x, y (baseline), advance; the result has to be freed
EM_JS(uint8_t *, jsGlyph, (int face, int weight, uint32_t cp, double em, double *o), {
  const F = ['"Helvetica Neue",Helvetica,Arial,sans-serif', '"Avenir Next","Segoe UI","Noto Sans",sans-serif', '"DIN Alternate",Bahnschrift,"Noto Sans",sans-serif'];
  const g = Module.pen || (Module.pen = document.createElement('canvas').getContext('2d', { willReadFrequently: true })), c = g.canvas, t = String.fromCodePoint(cp), f = weight + ' ' + em + 'px ' + F[face]; g.font = f; const m = g.measureText(t);
  const l = Math.ceil(m.actualBoundingBoxLeft) + 2, u = Math.ceil(m.actualBoundingBoxAscent) + 2, w = l + Math.ceil(m.actualBoundingBoxRight) + 2, h = u + Math.ceil(m.actualBoundingBoxDescent) + 2; HEAPF64.set([w, h, l, u, m.width], o >> 3); if (!(w > 4 && h > 4 && w < 2000 && h < 2000)) return 0;
  if (c.width < w || c.height < h) { c.width = Math.max(c.width, w); c.height = Math.max(c.height, h); } g.font = f; g.clearRect(0, 0, c.width, c.height); g.fillText(t, l, u); const d = g.getImageData(0, 0, w, h).data, p = _malloc(w * h); for (let i = 0; i < w * h; i++) HEAPU8[p + i] = d[i * 4 + 3]; return p;
});
static void thin(const std::vector<V2> &v, size_t a, size_t b, std::vector<V2> &o) { // leaves out points that lie on the line between others (Douglas and Peucker); adds a, not b
  const V2 A = v[a], B = v[b % v.size()]; const double dx = B.x - A.x, dy = B.y - A.y, l = std::hypot(dx, dy); double m = .12; size_t k = 0; for (size_t i = a + 1; i < b; i++) { const double ex = v[i].x - A.x, ey = v[i].y - A.y, d = l > 1e-9 ? std::fabs(ex * dy - ey * dx) / l : std::hypot(ex, ey); if (d > m) { m = d; k = i; } }
  if (!k) { o.push_back(A); return; } thin(v, a, k, o); thin(v, k, b, o);
}
bool platGlyph(int face, int weight, uint32_t cp, Glyph &g) {
  double I[5] = {}; uint8_t *p = jsGlyph(face, weight, cp, EM, I); g.adv = I[4] / EM; if (!p) return true; const int w = int(I[0]), h = int(I[1]);
  // marching squares: every edge between two pixels on different sides of the outline leads to the next one, the letter is on the left
  static const signed char S[16][4] = {{-1}, {3, 0, -1}, {0, 1, -1}, {3, 1, -1}, {1, 2, -1}, {3, 0, 1, 2}, {0, 2, -1}, {3, 2, -1}, {2, 3, -1}, {2, 0, -1}, {0, 1, 2, 3}, {2, 1, -1}, {1, 3, -1}, {1, 0, -1}, {0, 3, -1}, {-1}}; // edges: 0 top, 1 right, 2 bottom, 3 left
  std::vector<int> next(size_t(w) * h * 2, -1); auto at = [&](int x, int y) { return int(p[y * w + x]); };
  for (int y = 0; y + 1 < h; y++) for (int x = 0; x + 1 < w; x++) { const int k = (at(x, y) > 127) | (at(x + 1, y) > 127) << 1 | (at(x + 1, y + 1) > 127) << 2 | (at(x, y + 1) > 127) << 3, i = y * w + x, E[4] = {i * 2, (i + 1) * 2 + 1, (i + w) * 2, i * 2 + 1}; const signed char *s = S[k]; for (int q = 0; q < 4 && s[q] >= 0; q += 2) next[size_t(E[s[q]])] = E[s[q + 1]]; }
  for (size_t i = 0; i < next.size(); i++) if (next[i] >= 0) {
    std::vector<V2> v; for (int e = int(i); next[size_t(e)] >= 0;) { const int x = e / 2 % w, y = e / 2 / w, a = at(x, y), b = e & 1 ? at(x, y + 1) : at(x + 1, y); const double f = (127.5 - a) / (b - a); v.push_back({x + (e & 1 ? 0 : f) + .5, y + (e & 1 ? f : 0) + .5}); const int n = next[size_t(e)]; next[size_t(e)] = -1; e = n; }
    size_t far = 0; double m = 0; for (size_t k = 1; k < v.size(); k++) if (const double d = std::hypot(v[k].x - v[0].x, v[k].y - v[0].y); d > m) { m = d; far = k; } if (!far) continue; std::vector<V2> o; thin(v, 0, far, o); thin(v, far, v.size(), o); if (o.size() < 3) continue; for (V2 &q : o) q = {(q.x - I[2]) / EM, (I[3] - q.y) / EM}; g.c.push_back(std::move(o));
  }
  free(p); return true;
}
EM_JS(void, jsMetrics, (int face, int weight, double em, double *o), { const g = Module.pen; if (!g) return; const m = g.measureText('x'); if (m.fontBoundingBoxAscent > 0) HEAPF64.set([m.fontBoundingBoxAscent / em, m.fontBoundingBoxDescent / em], o >> 3); });
void platFontMetrics(int face, int weight, double &a, double &d) { double o[2] = {.93, .24}, i[5]; free(jsGlyph(face, weight, 'x', EM, i)); /* sets the font */ jsMetrics(face, weight, EM, o); a = o[0]; d = o[1]; }

// ---------------------------------------------------------------- page
EM_JS(void, jsSize, (int *o), { const k = window.devicePixelRatio || 1, c = Module.canvas; let w = Math.max(1, Math.round(innerWidth * k)), h = Math.max(1, Math.round(innerHeight * k)); if (Module.size) [w, h] = Module.size; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } HEAP32[o >> 2] = w; HEAP32[(o >> 2) + 1] = h; });
static bool measure() { int s[2]; jsSize(s); const double k = emscripten_get_device_pixel_ratio(); const bool n = s[0] != view.w || s[1] != view.h || k != view.scale; view.w = s[0]; view.h = s[1]; view.scale = k; return n; }
double platNow() { static const double t0 = emscripten_get_now(); return (emscripten_get_now() - t0) / 1000; }
EM_ASYNC_JS(void, jsWait, (), { await new Promise(r => setTimeout(r)); });
void platSleep(double) { if (appHeadless) jsWait(); } // the game never waits (see Game::pace), only the tests with a server do
EM_JS(void, jsStarted, (), { Module.started(); });
EM_ASYNC_JS(void, jsShow, (), { Module.started(); await new Promise(r => { requestAnimationFrame(() => setTimeout(r)); setTimeout(r, 100); /* a page in the background gets no pictures */ }); });
void platPresent() { if (!appHeadless) { jsShow(); measure(); } } // only during loading, see WASYNC in the Makefile
void platQuit() { quit = true; }
void platLog(const char *m) { puts(m); }
EM_JS(void, jsFatal, (const char *m), { Module.fail(UTF8ToString(m)); });
void platFatal(const char *m) { platLog(m); jsFatal(m); emscripten_cancel_main_loop(); abort(); }
bool platIsFullscreen() { EmscriptenFullscreenChangeEvent e; return emscripten_get_fullscreen_status(&e) == EMSCRIPTEN_RESULT_SUCCESS && e.isFullscreen; }
void platFullscreen(bool on) { if (on) emscripten_request_fullscreen("html", false); else emscripten_exit_fullscreen(); }
EM_JS(void, jsCursor, (int k), { Module.canvas.style.cursor = ["", 'pointer', 'none', 'move'][k]; });
void platCursor(int k) { static int cur = 0; if (k != cur) jsCursor(cur = k); }
// The browser gives the mouse only after a click or a key, and takes it back with Esc, which the page then does not get to see
static bool held = false, escDn = false, later = false; static double escT = -9;
EM_JS(void, jsHold, (int on), { if (!on) { if (document.pointerLockElement) document.exitPointerLock(); return; } const c = Module.canvas, no = () => Module.ccall('webFreed', null, ['number'], [0]); if (!c.requestPointerLock) return void setTimeout(no); const p = c.requestPointerLock(); if (p && p.catch) p.catch(() => {}); /* pointerlockerror follows */ });
bool platHold(bool on, double, double) { if (on != held) { held = on; later = on && escDn; /* going on with Esc: letting go of the key would free the mouse again */ if (!later) jsHold(on); } return true; }
extern "C" EMSCRIPTEN_KEEPALIVE void webFreed(int taken) { // refused or taken away
  if (!held) return; held = false; appEvent({Event::Blur}); if (taken) emscripten_async_call([](void *) { if (view.focused && !escDn && platNow() - escT > .4) { Event e{Event::KeyDown}; e.code = "Escape"; appEvent(e); e.kind = Event::KeyUp; appEvent(e); } }, nullptr, 60); // another window in front: no pause
}
void platTitle(const char *t) { emscripten_set_window_title(t); }
std::string platClipboard() { return {}; } // the browser hands over the text by itself, see webText

// ---------------------------------------------------------------- files: kept by the browser for this page (Module.files, stored in IndexedDB by page.html)
static std::string take(char *p) { if (!p) return {}; std::string s = p; free(p); return s; }
EM_JS(char *, jsLoad, (const char *n), { const s = Module.files.get(UTF8ToString(n)); return s === undefined ? 0 : stringToNewUTF8(s); });
EM_JS(void, jsSave, (const char *n, const char *s), { Module.store(UTF8ToString(n), UTF8ToString(s)); });
EM_JS(char *, jsPlanes, (), { return stringToNewUTF8([...Module.files.keys()].filter(n => n.startsWith('Flugzeuge/') && n.endsWith('.flugzeug')).sort().map(n => n.slice(10) + String.fromCharCode(10)).join("")); });
EM_JS(void, jsPick, (), { const i = document.createElement('input'); i.type = 'file'; i.accept = '.flugzeug'; i.onchange = () => Module.drop(i.files); i.click(); });
EM_JS(void, jsDownload, (const char *n, const char *s), { const a = document.createElement('a'), u = URL.createObjectURL(new Blob([UTF8ToString(s)], { type: 'application/octet-stream' })); a.href = u; a.download = UTF8ToString(n); a.click(); setTimeout(() => URL.revokeObjectURL(u), 60000); });
std::string platLoad(const char *n) { return take(jsLoad(n)); }
void platSave(const char *n, const std::string &s) { jsSave(n, s.c_str()); }
EM_JS(void, jsDelete, (const char *n), { Module.remove(UTF8ToString(n)); });
void platDelete(const char *n) { jsDelete(n); }
std::vector<PlatFile> platPlanes() { std::vector<PlatFile> o; const std::string l = take(jsPlanes()); for (size_t i = 0, e; o.size() < 40 && (e = l.find('\n', i)) != std::string::npos; i = e + 1) { PlatFile f; f.name = l.substr(i, e - i); f.text = platLoad(("Flugzeuge/" + f.name).c_str()); o.push_back(std::move(f)); } return o; }
bool platPick(PlatFile &) { jsPick(); return false; } // the chosen file arrives later like one that was dropped on the page
std::string platExport(const std::vector<PlatFile> &v) { for (auto &f : v) jsDownload(f.name.c_str(), f.text.c_str()); return "Flugzeugdateien werden heruntergeladen"; }
EM_JS(char *, jsDropped, (int i), { return stringToNewUTF8(Module.dropped[i]); });
extern "C" EMSCRIPTEN_KEEPALIVE void webDrop() { PlatFile f; f.name = take(jsDropped(0)); f.text = take(jsDropped(1)); appDrop(f); }

// ---------------------------------------------------------------- sound: small pieces are computed a little ahead and lined up without a gap. Without a second thread, but it works on every page, also on a file opened from the disk.
static void (*audioFn)(float *, int); constexpr int PIECE = 480;
EM_JS(void, jsAudio, (), { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; try { Module.snd = { c: new C({ sampleRate: 48000, latencyHint: 'interactive' }), at: 0, lead: .06 }; } catch (e) { console.log('no sound output', e); } });
EM_JS(int, jsWants, (int n), { // how many pieces are missing; after a gap the lead grows, so slow computers hear a little later but without crackling
  const s = Module.snd; if (!s || s.c.state !== 'running') return 0; const t = s.c.currentTime; if (s.at < t + .003) { if (s.at) s.lead = Math.min(s.lead + .02, .25); s.at = Math.ceil((t + .02) * 48000) / 48000; } return Math.max(0, Math.ceil((t + s.lead - s.at) * 48000 / n)); });
EM_JS(void, jsPiece, (const float *p, int n), { const s = Module.snd, b = s.c.createBuffer(1, n, 48000), q = s.c.createBufferSource(); b.copyToChannel(HEAPF32.subarray(p >> 2, (p >> 2) + n), 0); q.buffer = b; q.connect(s.c.destination); q.start(s.at); s.at = Math.round(s.at * 48000 + n) / 48000; });
EM_JS(void, jsWake, (), { const s = Module.snd; if (s && s.c.state === 'suspended' && !document.hidden) s.c.resume(); });
EM_JS(void, jsMute, (), { const s = Module.snd; if (s) { s.c.suspend(); s.at = 0; } });
static void pump(void * = nullptr) { if (!audioFn) return; float m[PIECE]; for (int n = jsWants(PIECE); n > 0; n--) { audioFn(m, PIECE); jsPiece(m, PIECE); } }
void platAudio(void (*fn)(float *, int)) { if (audioFn) return; audioFn = fn; jsAudio(); emscripten_set_interval(pump, 15, nullptr); }
EM_JS(void, jsSpeak, (const char *t, double v), { if (!window.speechSynthesis) return; const u = new SpeechSynthesisUtterance(UTF8ToString(t)); u.lang = 'en-US'; u.rate = 1.1; u.volume = v; speechSynthesis.speak(u); });
void platSpeak(const char *t, double v) { if (!appHeadless && v > 0) jsSpeak(t, std::min(v, 1.)); }
bool platGamepad(GamepadState &g) {
  if (emscripten_sample_gamepad_data() != EMSCRIPTEN_RESULT_SUCCESS) return false; const int n = emscripten_get_num_gamepads();
  for (int i = 0; i < n; i++) { EmscriptenGamepadEvent e; if (emscripten_get_gamepad_status(i, &e) != EMSCRIPTEN_RESULT_SUCCESS || !e.connected || e.numAxes < 4 || e.numButtons < 8) continue; g.lx = e.axis[0]; g.ly = e.axis[1]; g.rx = e.axis[2]; g.lt = e.analogButton[6]; g.rt = e.analogButton[7]; g.a = e.digitalButton[0]; return true; } return false;
}

// ---------------------------------------------------------------- network
EM_JS(void, jsOpen, (const char *url), {
  const N = Module.net = { state: 1, in: [], err: "" }, u = UTF8ToString(url); try { N.s = new WebSocket(u); } catch (e) { N.state = 0; N.err = location.protocol === 'https:' && /^ws:/.test(u) ? 'Diese Seite ist verschlüsselt, deshalb erlaubt der Browser nur verschlüsselte Server (wss://)' : 'Keine Verbindung möglich'; return; }
  N.s.binaryType = 'arraybuffer'; N.s.onopen = () => { N.state = 2; }; N.s.onmessage = e => N.in.push(typeof e.data === 'string' ? new TextEncoder().encode(e.data) : new Uint8Array(e.data)); N.s.onclose = () => { if (N.state === 1) N.err = 'Keine Verbindung möglich'; N.state = 0; }; });
EM_JS(void, jsSend, (const char *p, int n), { const N = Module.net; if (N && N.state === 2) N.s.send(HEAPU8.slice(p, p + n)); });
EM_JS(int, jsNext, (), { const N = Module.net; return N && N.in.length ? N.in[0].length : -1; });
EM_JS(void, jsTake, (char *p), { HEAPU8.set(Module.net.in.shift(), p); });
EM_JS(int, jsState, (), { return Module.net ? Module.net.state : 0; });
EM_JS(char *, jsError, (), { return stringToNewUTF8(Module.net ? Module.net.err : ""); });
EM_JS(void, jsClose, (), { const N = Module.net; if (N && N.s) { N.s.onclose = N.s.onmessage = N.s.onopen = null; N.s.close(); } Module.net = null; });
void platNetOpen(const char *u) { jsClose(); jsOpen(u); } void platNetSend(const std::string &m) { jsSend(m.data(), int(m.size())); }
bool platNetPoll(std::string &m) { const int n = jsNext(); if (n < 0) return false; m.resize(size_t(n)); jsTake(m.data()); return true; }
int platNetState() { return jsState(); } std::string platNetError() { return take(jsError()); } void platNetClose() { jsClose(); }
// Tiles of the map. no-store: the browser would keep them on the disk otherwise, and that is only allowed when the player asks for it. More than max bytes are not even loaded to the end
EM_JS(void, jsFetch, (int id, const char *url, double max), {
  const T = Module.tiles || (Module.tiles = { done: [], stop: new AbortController() }), stop = T.stop, one = new AbortController(), end = () => one.abort(), late = setTimeout(end, 120000); stop.signal.addEventListener('abort', end);
  (async () => { let st = 0, n = 0; const p = []; try { const r = await fetch(UTF8ToString(url), { cache: 'no-store', signal: one.signal }); if (r.status !== 200) st = r.status; else { const q = r.body.getReader(); for (let c; !(c = await q.read()).done;) { if ((n += c.value.length) > max) throw 0; p.push(c.value); } st = 200; } } catch (e) { p.length = n = 0; } clearTimeout(late); stop.signal.removeEventListener('abort', end); if (!stop.signal.aborted) T.done.push({ id, st, n, p }); one.abort(); })(); });
EM_JS(int, jsFetched, (int *o), { const T = Module.tiles, t = T && T.done[0]; if (!t) return 0; HEAP32[o >> 2] = t.id; HEAP32[(o >> 2) + 1] = t.st; HEAP32[(o >> 2) + 2] = t.st === 200 ? t.n : 0; return 1; });
EM_JS(void, jsTile, (char *d), { const t = Module.tiles.done.shift(); if (t.st === 200) for (const c of t.p) { HEAPU8.set(c, d); d += c.length; } });
EM_JS(void, jsFetchStop, (), { const T = Module.tiles; if (T) { T.stop.abort(); Module.tiles = null; } });
void platFetch(int id, const char *u, size_t max) { jsFetch(id, u, double(max)); } void platFetchStop() { jsFetchStop(); }
bool platFetched(int &id, std::string &d, int &st) { int o[3]; if (!jsFetched(o)) return false; id = o[0]; st = o[1]; d.resize(size_t(o[2])); jsTile(d.data()); return true; }
// a page cannot replace itself (see Game::upCheck)
void platGet(const char *, size_t) {} int platGetPoll(std::string &, std::string &, size_t &) { return 0; } const char *platAsset() { return ""; } std::string platInstall(const std::string &) { return {}; } std::string platRestart() { return {}; }

// ---------------------------------------------------------------- input
static double lx, ly; static bool pressed = false; // a button that went down on the picture
static bool shortcut(const EmscriptenKeyboardEvent *k) { return k->metaKey || (k->ctrlKey && !k->altKey); } // Ctrl + Alt is AltGr on Windows
static EM_BOOL onKey(int type, const EmscriptenKeyboardEvent *k, void *) {
  jsWake(); const bool dn = type == EMSCRIPTEN_EVENT_KEYDOWN; Event e{dn ? Event::KeyDown : Event::KeyUp}; e.code = k->code; if (!strcmp(k->code, "Escape")) { escDn = dn; if (dn) escT = platNow(); else if (later) { later = false; if (held) jsHold(1); } } e.repeat = k->repeat; e.shift = k->shiftKey; e.ctrl = k->ctrlKey; e.alt = k->altKey; e.meta = k->metaKey; appEvent(e);
  if (shortcut(k) || (k->code[0] == 'F' && k->code[1] >= '1' && k->code[1] <= '9')) return false; // reload, full screen, copy and paste stay with the browser
  if (dn) { const char *q = k->key; if (*q) { utf8(q); if (!*q) { Event t{Event::Text}; t.text = k->key; appEvent(t); } } } return true;
}
static EM_BOOL onMouse(int type, const EmscriptenMouseEvent *m, void *) {
  const bool dn = type == EMSCRIPTEN_EVENT_MOUSEDOWN; if (type != EMSCRIPTEN_EVENT_MOUSEMOVE) { if (dn) pressed = true; else if (!pressed) return false; else pressed = false; jsWake(); }
  Event e{dn ? Event::MouseDown : type == EMSCRIPTEN_EVENT_MOUSEUP ? Event::MouseUp : Event::MouseMove}; e.shift = m->shiftKey; e.ctrl = m->ctrlKey; e.alt = m->altKey; e.meta = m->metaKey; e.button = m->button; if (m->button > 2) return false; e.x = m->clientX; e.y = m->clientY; e.t = platNow(); if (e.kind == Event::MouseMove) { e.dx = held ? m->movementX : e.x - lx; e.dy = held ? m->movementY : e.y - ly; } lx = e.x; ly = e.y; appEvent(e); return true;
}
static EM_BOOL onWheel(int, const EmscriptenWheelEvent *w, void *) { const double k = w->deltaMode == DOM_DELTA_PIXEL ? 1 : w->deltaMode == DOM_DELTA_LINE ? 33 : 400; Event e{Event::Wheel}; const auto &m = w->mouse; e.shift = m.shiftKey; e.ctrl = m.ctrlKey; e.x = m.clientX; e.y = m.clientY; e.dx = w->deltaX * k; e.dy = w->deltaY * k; e.up = -e.dy; appEvent(e); return true; }
extern "C" EMSCRIPTEN_KEEPALIVE void webText(const char *s) { Event t{Event::Text}; t.text = s; appEvent(t); }
// Building the world shows pictures in between, so it has to be a call from the page that can be interrupted, not one of the main loop
EM_JS(void, jsBuild, (), { setTimeout(() => Module.ccall('webLoad', null, [], [], { async: true })); });
extern "C" EMSCRIPTEN_KEEPALIVE void webLoad() { appLoad(); }
static void frame() { if (measure()) appEvent({Event::Resize}); pump(); static bool asked = false; if (!appLoads()) asked = false; else if (!asked) { asked = true; jsBuild(); } appFrame(); if (quit) emscripten_cancel_main_loop(); }

EM_JS(int, jsJoin, (), { return Module.join ? 1 : 0; }); // the server that handed out the page wants the game to connect at once
// Called by the page as soon as the stored files are there; args: options of the command line for tests, one in each line
extern "C" EMSCRIPTEN_KEEPALIVE int webMain(const char *args) {
  platNow(); static std::vector<std::string> l{"flugsimulator"}; for (const char *p = args; *p;) { const char *e = strchr(p, '\n'); if (!e) e = p + strlen(p); l.emplace_back(p, size_t(e - p)); p = *e ? e + 1 : e; } static std::vector<char *> v; for (auto &s : l) v.push_back(s.data()); if (!appArgs(int(v.size()), v.data())) return appExit;
  EmscriptenWebGLContextAttributes a; emscripten_webgl_init_context_attributes(&a); a.majorVersion = 2; a.alpha = a.depth = a.stencil = a.antialias = false; a.powerPreference = EM_WEBGL_POWER_PREFERENCE_HIGH_PERFORMANCE; const auto c = emscripten_webgl_create_context("#canvas", &a);
  if (c <= 0 || emscripten_webgl_make_context_current(c) != EMSCRIPTEN_RESULT_SUCCESS) platFatal("Dieser Browser bietet kein WebGL 2, oder die Grafikbeschleunigung ist ausgeschaltet."); if (!emscripten_webgl_enable_extension(c, "EXT_color_buffer_float")) platFatal("Die Grafikkarte kann in diesem Browser nicht in Texturen mit Kommazahlen zeichnen (EXT_color_buffer_float).");
  if (!emscripten_webgl_enable_extension(c, "OES_texture_float_linear")) glFloatLinear = GL_R16F; emscripten_webgl_enable_extension(c, "EXT_float_blend"); emscripten_webgl_enable_extension(c, "EXT_texture_filter_anisotropic"); emscripten_webgl_enable_extension(c, "KHR_parallel_shader_compile"); measure();
  if (appHeadless) { appInit(); return appExit; }
  auto *W = EMSCRIPTEN_EVENT_TARGET_WINDOW; emscripten_set_keydown_callback(W, nullptr, true, onKey); emscripten_set_keyup_callback(W, nullptr, true, onKey); emscripten_set_mousedown_callback("#canvas", nullptr, true, onMouse); emscripten_set_mouseup_callback(W, nullptr, true, onMouse); emscripten_set_mousemove_callback(W, nullptr, true, onMouse); emscripten_set_wheel_callback("#canvas", nullptr, true, onWheel);
  emscripten_set_blur_callback(W, nullptr, true, [](int, const EmscriptenFocusEvent *, void *) -> EM_BOOL { view.focused = escDn = later = false; appEvent({Event::Blur}); return false; }); emscripten_set_focus_callback(W, nullptr, true, [](int, const EmscriptenFocusEvent *, void *) -> EM_BOOL { view.focused = true; return false; });
  emscripten_set_pointerlockchange_callback(EMSCRIPTEN_EVENT_TARGET_DOCUMENT, nullptr, true, [](int, const EmscriptenPointerlockChangeEvent *p, void *) -> EM_BOOL { if (!p->isActive) webFreed(1); else if (!held) jsHold(0); return false; }); emscripten_set_pointerlockerror_callback(EMSCRIPTEN_EVENT_TARGET_DOCUMENT, nullptr, true, [](int, const void *, void *) -> EM_BOOL { webFreed(0); return false; });
  emscripten_set_visibilitychange_callback(nullptr, true, [](int, const EmscriptenVisibilityChangeEvent *v, void *) -> EM_BOOL { if (v->hidden) { appEvent({Event::Hide}); jsMute(); } else jsWake(); return false; });
  emscripten_set_beforeunload_callback(nullptr, [](int, const void *, void *) -> const char * { return appFlying() ? "Der Flug geht verloren." : nullptr; }); // W is thrust, and Ctrl + W closes the page
  emscripten_set_webglcontextlost_callback("#canvas", nullptr, true, [](int, const void *, void *) -> EM_BOOL { emscripten_cancel_main_loop(); jsFatal("Die Grafikkarte wurde zurückgesetzt. Bitte die Seite neu laden."); return true; });
  appInit(); jsStarted(); if (jsJoin()) appJoin(); emscripten_set_main_loop(frame, 0, false); return 0;
}
