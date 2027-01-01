// Windows 10 and later: Win32 window, WGL context, text outlines from GDI, sound from WASAPI, speech from SAPI, XInput pad. A window program: no console appears.
#define UNICODE
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <windowsx.h>
#include <shellapi.h>
#include <shobjidl.h>
#include <mmdeviceapi.h>
#include <audioclient.h>
#include <sapi.h>
#include <xinput.h>
#undef near
#undef far
#include "../../core/platform.h"
#include "../../core/gl.h"
#include "../../core/canvas.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
extern "C" { __declspec(dllexport) DWORD NvOptimusEnablement = 1; __declspec(dllexport) DWORD AmdPowerXpressRequestHighPerformance = 1; } // laptops with two graphics chips: take the fast one
namespace __gnu_cxx { void __verbose_terminate_handler() { abort(); } } // replaces the one of the C++ library, which brings 50 KB for a message nobody sees
View view; static HWND win; static HDC dc; static HGLRC ctx; static bool quit = false, sizing = false; static int curKind = 0; static bool held = false; static POINT mid;
static std::wstring wide(const std::string &s) { const int n = MultiByteToWideChar(CP_UTF8, 0, s.data(), int(s.size()), nullptr, 0); std::wstring w(size_t(n), 0); MultiByteToWideChar(CP_UTF8, 0, s.data(), int(s.size()), w.data(), n); return w; }
static std::string utf(const wchar_t *w) { const int n = WideCharToMultiByte(CP_UTF8, 0, w, -1, nullptr, 0, nullptr, nullptr); if (n < 2) return {}; std::string s(size_t(n), 0); WideCharToMultiByte(CP_UTF8, 0, w, -1, s.data(), n, nullptr, nullptr); s.pop_back(); return s; }

// scan codes -> browser e.code: the place of the key counts, not the letter on it
static const char *codeOf(LPARAM l) {
  static const char *T[89] = {"", "Escape", "Digit1", "Digit2", "Digit3", "Digit4", "Digit5", "Digit6", "Digit7", "Digit8", "Digit9", "Digit0", "Minus", "Equal", "Backspace", "Tab", "KeyQ", "KeyW", "KeyE", "KeyR", "KeyT", "KeyY", "KeyU", "KeyI", "KeyO", "KeyP", "BracketLeft", "BracketRight", "Enter", "ControlLeft", "KeyA", "KeyS", "KeyD", "KeyF", "KeyG", "KeyH", "KeyJ", "KeyK", "KeyL", "Semicolon", "Quote", "Backquote", "ShiftLeft", "Backslash",
    "KeyZ", "KeyX", "KeyC", "KeyV", "KeyB", "KeyN", "KeyM", "Comma", "Period", "Slash", "ShiftRight", "NumpadMultiply", "AltLeft", "Space", "CapsLock", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "Pause", "ScrollLock", "Numpad7", "Numpad8", "Numpad9", "NumpadSubtract", "Numpad4", "Numpad5", "Numpad6", "NumpadAdd", "Numpad1", "Numpad2", "Numpad3", "Numpad0", "NumpadDecimal", "", "", "IntlBackslash", "F11", "F12"};
  const unsigned s = (l >> 16) & 255; if (!(l & (1 << 24))) return s < 89 ? T[s] : "";
  switch (s) { case 0x1C: return "NumpadEnter"; case 0x1D: return "ControlRight"; case 0x35: return "NumpadDivide"; case 0x36: return "ShiftRight"; case 0x38: return "AltRight"; case 0x45: return "NumLock"; case 0x47: return "Home"; case 0x48: return "ArrowUp"; case 0x49: return "PageUp"; case 0x4B: return "ArrowLeft"; case 0x4D: return "ArrowRight"; case 0x4F: return "End"; case 0x50: return "ArrowDown"; case 0x51: return "PageDown"; case 0x52: return "Insert"; case 0x53: return "Delete"; case 0x5B: return "MetaLeft"; case 0x5C: return "MetaRight"; } return "";
}

// ---------------------------------------------------------------- glyph outlines from GDI
constexpr int EM = 2048; static HDC fdc; struct Font { HFONT f = nullptr; double a = .93, d = .24; };
static bool haveFont(const wchar_t *n) { LOGFONTW l{}; l.lfCharSet = DEFAULT_CHARSET; lstrcpynW(l.lfFaceName, n, LF_FACESIZE); bool ok = false; EnumFontFamiliesExW(fdc, &l, [](const LOGFONTW *, const TEXTMETRICW *, DWORD, LPARAM p) -> int { *(bool *)p = true; return 0; }, LPARAM(&ok), 0); return ok; }
static Font &fontFor(int face, int weight) { // face 3 and up: fonts for signs the others lack
  static std::map<int, Font> F; auto it = F.find(face * 1000 + weight); if (it != F.end()) return it->second; if (!fdc) fdc = CreateCompatibleDC(nullptr); static const wchar_t *N[5][3] = {{L"Arial", L"Segoe UI", L""}, {L"Segoe UI", L"Tahoma", L"Arial"}, {L"Bahnschrift", L"Segoe UI", L"Arial"}, {L"Segoe UI Symbol", L"Arial", L""}, {L"Arial", L"DejaVu Sans", L""}};
  const wchar_t *n = L"Arial"; for (const wchar_t *q : N[face]) if (*q && haveFont(q)) { n = q; break; } int w = face == F_HELV ? (weight >= 600 ? 700 : 400) : weight; if (!lstrcmpW(n, L"Segoe UI") && weight >= 500 && weight < 700 && haveFont(L"Segoe UI Semibold")) { n = L"Segoe UI Semibold"; w = 600; }
  Font f; f.f = CreateFontW(-EM, 0, 0, 0, w, 0, 0, 0, DEFAULT_CHARSET, OUT_TT_ONLY_PRECIS, 0, ANTIALIASED_QUALITY, 0, n); SelectObject(fdc, f.f); TEXTMETRICW m; if (GetTextMetricsW(fdc, &m)) { f.a = double(m.tmAscent) / EM; f.d = double(m.tmDescent) / EM; } return F[face * 1000 + weight] = f;
}
bool platGlyph(int face, int weight, uint32_t cp, Glyph &g) {
  if (cp > 0xFFFF) return false; const wchar_t c = wchar_t(cp); WORD id = 0xFFFF; for (int k : {face, 3, 4}) { SelectObject(fdc, fontFor(k, weight).f); if (GetGlyphIndicesW(fdc, &c, 1, &id, GGI_MARK_NONEXISTING_GLYPHS) != GDI_ERROR && id != 0xFFFF) break; } if (id == 0xFFFF) return false;
  static const MAT2 I = {{0, 1}, {0, 0}, {0, 0}, {0, 1}}; GLYPHMETRICS m; const UINT fm = GGO_NATIVE | GGO_UNHINTED | GGO_GLYPH_INDEX; const DWORD n = GetGlyphOutlineW(fdc, id, fm, &m, 0, nullptr, &I); if (n == GDI_ERROR) return false; g.adv = double(m.gmCellIncX) / EM; if (!n) return true; std::vector<DWORD> buf(n / 4 + 2); char *b = (char *)buf.data(); if (GetGlyphOutlineW(fdc, id, fm, &m, n, b, &I) == GDI_ERROR) return false;
  auto P = [](const POINTFX &p) { return V2{(p.x.value + p.x.fract / 65536.) / EM, (p.y.value + p.y.fract / 65536.) / EM}; };
  for (DWORD o = 0; o + sizeof(TTPOLYGONHEADER) <= n;) { const auto *h = (const TTPOLYGONHEADER *)(b + o); if (h->cb < sizeof *h) break; std::vector<V2> v{P(h->pfxStart)};
    for (DWORD q = o + sizeof *h; q < o + h->cb;) { const auto *u = (const TTPOLYCURVE *)(b + q); const int k = u->cpfx; const POINTFX *a = u->apfx; if (u->wType == TT_PRIM_LINE) for (int i = 0; i < k; i++) v.push_back(P(a[i]));
      else if (u->wType == TT_PRIM_QSPLINE) for (int i = 0; i + 1 < k; i++) { const V2 A = v.back(), B = P(a[i]); V2 C = P(a[i + 1]); if (i + 2 < k) C = {(B.x + C.x) / 2, (B.y + C.y) / 2}; for (int j = 1; j <= 8; j++) { const double t = j / 8., s = 1 - t; v.push_back({s * s * A.x + 2 * s * t * B.x + t * t * C.x, s * s * A.y + 2 * s * t * B.y + t * t * C.y}); } }
      q += DWORD(offsetof(TTPOLYCURVE, apfx) + size_t(k) * sizeof(POINTFX)); }
    g.c.push_back(std::move(v)); o += h->cb; } return true;
}
void platFontMetrics(int face, int weight, double &a, double &d) { const Font &f = fontFor(face, weight); a = f.a; d = f.d; }

// ---------------------------------------------------------------- window
double platNow() { static LARGE_INTEGER f, t0; LARGE_INTEGER t; if (!f.QuadPart) { QueryPerformanceFrequency(&f); QueryPerformanceCounter(&t0); } QueryPerformanceCounter(&t); return double(t.QuadPart - t0.QuadPart) / double(f.QuadPart); }
void platSleep(double s) { static HANDLE t = CreateWaitableTimerExW(nullptr, nullptr, 2 /* high resolution, Windows 10 1803 and later */, TIMER_ALL_ACCESS); if (s <= 0) return; LARGE_INTEGER d; d.QuadPart = -LONGLONG(s * 1e7); if (t && SetWaitableTimer(t, &d, 0, nullptr, nullptr, FALSE)) WaitForSingleObject(t, INFINITE); else if (s > .016) Sleep(DWORD((s - .016) * 1000)); }
static void frame() { static bool in = false; if (in || quit) return; in = true; if (appFrame()) SwapBuffers(dc); in = false; }
static void mods(Event &e) { auto k = [](int v) { return GetKeyState(v) < 0; }; e.shift = k(VK_SHIFT); e.ctrl = k(VK_CONTROL); e.meta = k(VK_LWIN) || k(VK_RWIN); e.alt = k(VK_MENU); }
static HCURSOR cursor() { return held || curKind == 2 ? nullptr : LoadCursorW(nullptr, curKind == 1 ? IDC_HAND : curKind == 3 ? IDC_SIZEALL : IDC_ARROW); }
static bool readFile(const std::wstring &p, std::string &o, size_t max) { HANDLE h = CreateFileW(p.c_str(), GENERIC_READ, FILE_SHARE_READ, nullptr, OPEN_EXISTING, 0, nullptr); if (h == INVALID_HANDLE_VALUE) return false; LARGE_INTEGER n; bool ok = GetFileSizeEx(h, &n) && n.QuadPart >= 0 && size_t(n.QuadPart) <= max; if (ok) { o.resize(size_t(n.QuadPart)); DWORD r = 0; ok = o.empty() || (ReadFile(h, o.data(), DWORD(o.size()), &r, nullptr) && r == o.size()); } CloseHandle(h); return ok; }
static bool writeFile(const std::wstring &p, const std::string &s, DWORD how) { HANDLE h = CreateFileW(p.c_str(), GENERIC_WRITE, 0, nullptr, how, FILE_ATTRIBUTE_NORMAL, nullptr); if (h == INVALID_HANDLE_VALUE) return false; DWORD n = 0; const bool ok = WriteFile(h, s.data(), DWORD(s.size()), &n, nullptr) && n == s.size(); return CloseHandle(h) && ok; }
static bool readPlane(const std::wstring &p, PlatFile &f) { if (!readFile(p, f.text, 4 << 20)) return false; f.name = utf(p.substr(p.find_last_of(L"\\/") + 1).c_str()); return true; }
static bool isPlane(const std::wstring &n) { return n.size() > 9 && !lstrcmpiW(n.c_str() + n.size() - 9, L".flugzeug"); }
static void middle() { RECT r; GetClientRect(win, &r); MapWindowPoints(win, nullptr, (POINT *)&r, 2); ClipCursor(nullptr); SetCursorPos((r.left + r.right) / 2, (r.top + r.bottom) / 2); GetCursorPos(&mid); ClipCursor(&r); /* last: from outside it would push the pointer to the edge, which then counted as a movement */ } // the pointer waits in the middle; mid is where it really is, the window can stick out of the screen
static LRESULT CALLBACK proc(HWND w, UINT msg, WPARAM wp, LPARAM lp) {
  static int lx = 0, ly = 0, btn = 0; const double k = view.scale; auto now = [] { return GetMessageTime() / 1000.; };
  auto mouse = [&](Event::Kind kind, int b) { Event e{kind}; mods(e); e.x = GET_X_LPARAM(lp) / k; e.y = GET_Y_LPARAM(lp) / k; e.t = now(); e.button = b; const int bit = 1 << b; if (kind == Event::MouseDown) { if (!btn) SetCapture(w); btn |= bit; } else { btn &= ~bit; if (!btn) ReleaseCapture(); } appEvent(e); };
  switch (msg) {
    case WM_CLOSE: quit = true; return 0; case WM_ERASEBKGND: return 1; case WM_PAINT: ValidateRect(w, nullptr); return 0;
    case WM_SIZE: if (wp == SIZE_MINIMIZED) { appEvent({Event::Hide}); return 0; } view.w = std::max<int>(1, LOWORD(lp)); view.h = std::max<int>(1, HIWORD(lp)); if (held) middle(); appEvent({Event::Resize}); if (sizing) frame(); return 0; case WM_MOVE: if (held) middle(); return 0;
    case WM_DPICHANGED: { view.scale = LOWORD(wp) / 96.; const RECT &r = *(const RECT *)lp; SetWindowPos(w, nullptr, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_NOZORDER | SWP_NOACTIVATE); appEvent({Event::Resize}); return 0; }
    case WM_GETMINMAXINFO: ((MINMAXINFO *)lp)->ptMinTrackSize = {LONG(640 * k), LONG(400 * k)}; return 0;
    case WM_ENTERSIZEMOVE: sizing = true; SetTimer(w, 1, 15, nullptr); return 0; case WM_EXITSIZEMOVE: sizing = false; KillTimer(w, 1); return 0; case WM_TIMER: if (sizing && ctx) frame(); return 0; // Windows keeps the program busy while the window is moved
    case WM_SETFOCUS: view.focused = true; return 0; case WM_KILLFOCUS: view.focused = false; appEvent({Event::Blur}); return 0; case WM_CAPTURECHANGED: if (HWND(lp) != w) btn = 0; return 0;
    case WM_SETCURSOR: if (LOWORD(lp) == HTCLIENT) { SetCursor(cursor()); return 1; } break;
    case WM_SYSKEYDOWN: case WM_KEYDOWN: { if (msg == WM_SYSKEYDOWN && wp == VK_F4) break; const bool rep = lp & (1 << 30); if (wp == VK_F11 || (wp == VK_RETURN && msg == WM_SYSKEYDOWN)) { if (!rep) platFullscreen(!platIsFullscreen()); return 0; } Event e{Event::KeyDown}; mods(e); e.code = codeOf(lp); e.repeat = rep; appEvent(e); return 0; }
    case WM_SYSKEYUP: case WM_KEYUP: { Event e{Event::KeyUp}; mods(e); e.code = codeOf(lp); appEvent(e); return 0; } case WM_SYSCHAR: return 0; case WM_CHAR: { static wchar_t hi = 0; const wchar_t c = wchar_t(wp); if (IS_HIGH_SURROGATE(c)) { hi = c; return 0; } const std::wstring w = IS_LOW_SURROGATE(c) ? std::wstring{hi, c} : std::wstring(1, c); if (c >= 32 && c != 127) { const std::string t = utf(w.c_str()); Event e{Event::Text}; e.text = t.c_str(); appEvent(e); } return 0; } case WM_SYSCOMMAND: if ((wp & 0xFFF0) == SC_KEYMENU) return 0; break; // the Alt key must not open the window menu
    case WM_LBUTTONDOWN: mouse(Event::MouseDown, 0); return 0; case WM_LBUTTONUP: mouse(Event::MouseUp, 0); return 0; case WM_MBUTTONDOWN: mouse(Event::MouseDown, 1); return 0; case WM_MBUTTONUP: mouse(Event::MouseUp, 1); return 0; case WM_RBUTTONDOWN: mouse(Event::MouseDown, 2); return 0; case WM_RBUTTONUP: mouse(Event::MouseUp, 2); return 0;
    case WM_MOUSEMOVE: { if (held) { /* the place in the message can be older than the last SetCursorPos */ POINT p; GetCursorPos(&p); if (p.x == mid.x && p.y == mid.y) return 0; SetCursorPos(mid.x, mid.y); Event e{Event::MouseMove}; mods(e); e.dx = (p.x - mid.x) / k; e.dy = (p.y - mid.y) / k; e.t = now(); appEvent(e); return 0; } const int x = GET_X_LPARAM(lp), y = GET_Y_LPARAM(lp); if (x == lx && y == ly) return 0; Event e{Event::MouseMove}; mods(e); e.x = x / k; e.y = y / k; e.dx = (x - lx) / k; e.dy = (y - ly) / k; e.t = now(); lx = x; ly = y; appEvent(e); return 0; }
    case WM_INPUT: { // turning the camera goes on when the pointer has reached the edge of the screen
      RAWINPUT r; UINT n = sizeof r; if (btn && !held && GetRawInputData(HRAWINPUT(lp), RID_INPUT, &r, &n, sizeof(RAWINPUTHEADER)) != UINT(-1) && r.header.dwType == RIM_TYPEMOUSE && !(r.data.mouse.usFlags & MOUSE_MOVE_ABSOLUTE)) { POINT p; GetCursorPos(&p); const int x0 = GetSystemMetrics(SM_XVIRTUALSCREEN), y0 = GetSystemMetrics(SM_YVIRTUALSCREEN), x1 = x0 + GetSystemMetrics(SM_CXVIRTUALSCREEN) - 1, y1 = y0 + GetSystemMetrics(SM_CYVIRTUALSCREEN) - 1; const long X = r.data.mouse.lLastX, Y = r.data.mouse.lLastY;
        Event e{Event::MouseMove}; if ((X < 0 && p.x <= x0) || (X > 0 && p.x >= x1)) e.dx = X / k; if ((Y < 0 && p.y <= y0) || (Y > 0 && p.y >= y1)) e.dy = Y / k; if (e.dx || e.dy) { mods(e); e.x = lx / k; e.y = ly / k; e.t = now(); appEvent(e); } } break; }
    case WM_MOUSEWHEEL: case WM_MOUSEHWHEEL: { Event e{Event::Wheel}; mods(e); POINT p{GET_X_LPARAM(lp), GET_Y_LPARAM(lp)}; ScreenToClient(w, &p); e.x = p.x / k; e.y = p.y / k; const double d = GET_WHEEL_DELTA_WPARAM(wp) / 120. * 40; if (msg == WM_MOUSEWHEEL) { e.dy = -d; e.up = d; } else e.dx = d; appEvent(e); return 0; }
    case WM_DROPFILES: { HDROP h = HDROP(wp); const UINT n = DragQueryFileW(h, UINT(-1), nullptr, 0); for (UINT i = 0; i < n; i++) { std::wstring s(DragQueryFileW(h, i, nullptr, 0) + 1, 0); DragQueryFileW(h, i, s.data(), UINT(s.size())); s.pop_back(); PlatFile f; if (isPlane(s) && readPlane(s, f)) appDrop(f); } DragFinish(h); return 0; }
  }
  return DefWindowProcW(w, msg, wp, lp);
}
static void pump() { MSG m; while (PeekMessageW(&m, nullptr, 0, 0, PM_REMOVE)) { if (m.message == WM_QUIT) quit = true; TranslateMessage(&m); DispatchMessageW(&m); } }
void platPresent() { if (ctx) SwapBuffers(dc); if (!appHeadless) pump(); if (quit) exit(0); }
void platQuit() { quit = true; }
void platLog(const char *m) { fprintf(stdout, "%s\n", m); fflush(stdout); }
void platFatal(const char *m) { platLog(m); if (!appHeadless) MessageBoxW(win, wide(m).c_str(), L"Flugsimulator kann nicht starten", MB_ICONERROR); exit(1); }
static WINDOWPLACEMENT place = {sizeof place}; static bool full = false; bool platIsFullscreen() { return full; }
void platFullscreen(bool on) {
  if (on == full || !win || appHeadless) return; const DWORD st = DWORD(GetWindowLongPtrW(win, GWL_STYLE)); full = on;
  if (on) { MONITORINFO m{}; m.cbSize = sizeof m; GetWindowPlacement(win, &place); GetMonitorInfoW(MonitorFromWindow(win, MONITOR_DEFAULTTONEAREST), &m); const RECT &r = m.rcMonitor; SetWindowLongPtrW(win, GWL_STYLE, LONG_PTR(st & ~DWORD(WS_OVERLAPPEDWINDOW))); SetWindowPos(win, HWND_TOP, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_NOOWNERZORDER | SWP_FRAMECHANGED); }
  else { SetWindowLongPtrW(win, GWL_STYLE, LONG_PTR(st | WS_OVERLAPPEDWINDOW)); SetWindowPlacement(win, &place); SetWindowPos(win, nullptr, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOOWNERZORDER | SWP_FRAMECHANGED); }
}
void platCursor(int k) { if (k == curKind || !win) return; curKind = k; POINT p; RECT r; GetCursorPos(&p); GetClientRect(win, &r); ScreenToClient(win, &p); if (GetCapture() == win || PtInRect(&r, p)) SetCursor(cursor()); }
bool platHold(bool on, double x, double y) {
  if (!win || on == held) return win; if (on && GetForegroundWindow() != win) return false; held = on; if (on) middle(); else { ClipCursor(nullptr); POINT p{LONG(x * view.scale), LONG(y * view.scale)}; ClientToScreen(win, &p); SetCursorPos(p.x, p.y); } SetCursor(cursor()); return true;
}
std::string platClipboard() { std::string s; if (!OpenClipboard(win)) return s; if (HANDLE h = GetClipboardData(CF_UNICODETEXT)) if (auto *p = (const wchar_t *)GlobalLock(h)) { s = utf(p); GlobalUnlock(h); } CloseClipboard(); return s; }
void platTitle(const char *t) { if (win) SetWindowTextW(win, wide(t).c_str()); }

// ---------------------------------------------------------------- files: settings in %APPDATA%\Flugsimulator, planes in Flugzeuge there and next to the program
static std::wstring dir() { wchar_t b[MAX_PATH + 1]; const DWORD n = GetEnvironmentVariableW(L"APPDATA", b, MAX_PATH); return (n && n < MAX_PATH ? std::wstring(b) : L".") + L"\\Flugsimulator"; }
static std::wstring pathOf(const char *n) { std::wstring p = dir() + L"\\" + wide(n); std::replace(p.begin(), p.end(), L'/', L'\\'); return p; }
std::string platLoad(const char *n) { std::string s; return readFile(pathOf(n), s, 64 << 20) ? s : std::string(); }
void platSave(const char *n, const std::string &s) { const std::wstring p = pathOf(n), t = p + L".new"; for (size_t i = dir().size(); (i = p.find(L'\\', i)) != std::wstring::npos; i++) CreateDirectoryW(p.substr(0, i).c_str(), nullptr); if (writeFile(t, s, CREATE_ALWAYS)) MoveFileExW(t.c_str(), p.c_str(), MOVEFILE_REPLACE_EXISTING); else DeleteFileW(t.c_str()); }
void platDelete(const char *n) { DeleteFileW(pathOf(n).c_str()); }
std::vector<PlatFile> platPlanes() {
  std::vector<PlatFile> o; std::wstring app(32768, 0); app.resize(GetModuleFileNameW(nullptr, app.data(), DWORD(app.size()))); app = app.substr(0, app.find_last_of(L"\\/")); for (const std::wstring &d : {dir() + L"\\Flugzeuge\\", app + L"\\Flugzeuge\\"}) { std::vector<std::wstring> l; WIN32_FIND_DATAW f; HANDLE h = FindFirstFileW((d + L"*.flugzeug").c_str(), &f); if (h != INVALID_HANDLE_VALUE) { do if (!(f.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) && isPlane(f.cFileName)) l.push_back(f.cFileName); while (FindNextFileW(h, &f)); FindClose(h); } std::sort(l.begin(), l.end(), [](auto &a, auto &b) { return lstrcmpiW(a.c_str(), b.c_str()) < 0; });
    for (auto &m : l) { PlatFile q; if (o.size() >= 40 || !readPlane(d + m, q)) continue; bool dup = false; for (auto &g : o) dup |= g.name == q.name; if (!dup) o.push_back(std::move(q)); } } return o;
}
static std::wstring ask(bool folder) { // the system's own dialog for files and folders
  static const GUID C = {0xDC1C5A9C, 0xE88A, 0x4DDE, {0xA5, 0xA1, 0x60, 0xF8, 0x2A, 0x20, 0xAE, 0xF7}}, I = {0xD57C7288, 0xD4AD, 0x4768, {0xBE, 0x02, 0x9D, 0x96, 0x95, 0x32, 0xD9, 0x60}}; IFileOpenDialog *d = nullptr; std::wstring r; if (FAILED(CoCreateInstance(C, nullptr, CLSCTX_INPROC_SERVER, I, (void **)&d))) return r; DWORD o = 0; d->GetOptions(&o); d->SetOptions(o | FOS_FORCEFILESYSTEM | (folder ? FOS_PICKFOLDERS : FOS_FILEMUSTEXIST)); d->SetTitle(folder ? L"Ordner für die Flugzeugdateien auswählen" : L"Flugzeugdatei (.flugzeug) auswählen"); static const COMDLG_FILTERSPEC F[] = {{L"Flugzeugdateien", L"*.flugzeug"}}; if (!folder) d->SetFileTypes(1, F);
  IShellItem *i = nullptr; PWSTR p = nullptr; if (SUCCEEDED(d->Show(win)) && SUCCEEDED(d->GetResult(&i))) { if (SUCCEEDED(i->GetDisplayName(SIGDN_FILESYSPATH, &p))) { r = p; CoTaskMemFree(p); } i->Release(); } d->Release(); return r;
}
bool platPick(PlatFile &f) { const std::wstring p = ask(false); return !p.empty() && readPlane(p, f); }
std::string platExport(const std::vector<PlatFile> &v) { const std::wstring p = ask(true); if (p.empty()) return {}; int n = 0; for (auto &q : v) n += writeFile(p + L"\\" + wide(q.name), q.text, CREATE_NEW); return n == int(v.size()) ? "Flugzeugdateien gesichert" : std::to_string(n) + " von " + std::to_string(v.size()) + " Dateien gesichert, vorhandene bleiben unverändert"; }

// ---------------------------------------------------------------- sound, speech, gamepad
static void (*audioFn)(float *, int);
static bool play(IMMDeviceEnumerator *en) { // until the device disappears or another one becomes the standard; false: no device
  static const GUID IC = {0x1CB9AD4C, 0xDBFA, 0x4C32, {0xB1, 0x78, 0xC2, 0xF5, 0x68, 0xA7, 0x03, 0xB2}}, IR = {0xF294ACFC, 0x3146, 0x4483, {0xA7, 0xBF, 0xAD, 0xDC, 0xA7, 0xC2, 0x60, 0xE2}}; IMMDevice *d = nullptr; IAudioClient *c = nullptr; IAudioRenderClient *r = nullptr; LPWSTR id = nullptr; bool ok = false; HANDLE ev = CreateEventW(nullptr, FALSE, FALSE, nullptr); UINT32 n = 0;
  WAVEFORMATEX f{}; f.wFormatTag = WAVE_FORMAT_IEEE_FLOAT; f.nChannels = 2; f.nSamplesPerSec = 48000; f.wBitsPerSample = 32; f.nBlockAlign = 8; f.nAvgBytesPerSec = 384000; const DWORD fl = AUDCLNT_STREAMFLAGS_EVENTCALLBACK | 0x80000000 /* convert */ | 0x08000000 /* good quality */;
  if (SUCCEEDED(en->GetDefaultAudioEndpoint(eRender, eConsole, &d)) && SUCCEEDED(d->GetId(&id)) && SUCCEEDED(d->Activate(IC, CLSCTX_ALL, nullptr, (void **)&c)) && SUCCEEDED(c->Initialize(AUDCLNT_SHAREMODE_SHARED, fl, 400000, 0, &f, nullptr)) && SUCCEEDED(c->SetEventHandle(ev)) && SUCCEEDED(c->GetBufferSize(&n)) && SUCCEEDED(c->GetService(IR, (void **)&r)) && SUCCEEDED(c->Start())) {
    ok = true; std::vector<float> m(n); double check = platNow() + 2; for (;;) { WaitForSingleObject(ev, 200); UINT32 pad = 0; if (FAILED(c->GetCurrentPadding(&pad))) break; const UINT32 k = n - pad; BYTE *b = nullptr; if (k) { if (FAILED(r->GetBuffer(k, &b))) break; audioFn(m.data(), int(k)); for (UINT32 i = 0; i < k; i++) ((float *)b)[i * 2] = ((float *)b)[i * 2 + 1] = m[i]; if (FAILED(r->ReleaseBuffer(k, 0))) break; }
      if (platNow() > check) { check = platNow() + 2; IMMDevice *q = nullptr; LPWSTR s = nullptr; bool same = true; if (SUCCEEDED(en->GetDefaultAudioEndpoint(eRender, eConsole, &q))) { if (SUCCEEDED(q->GetId(&s))) { same = !lstrcmpW(s, id); CoTaskMemFree(s); } q->Release(); } if (!same) break; } } c->Stop(); }
  if (r) r->Release(); if (c) c->Release(); if (d) d->Release(); if (id) CoTaskMemFree(id); CloseHandle(ev); return ok;
}
void platAudio(void (*fn)(float *, int)) { // without a sound device the game stays silent and looks again now and then
  audioFn = fn; if (HANDLE t = CreateThread(nullptr, 0, [](void *) -> DWORD { static const GUID C = {0xBCDE0395, 0xE52F, 0x467C, {0x8E, 0x3D, 0xC4, 0x57, 0x92, 0x91, 0x69, 0x2E}}, I = {0xA95664D2, 0x9614, 0x4F35, {0xA7, 0x46, 0xDE, 0x8D, 0xB6, 0x36, 0x17, 0xE6}}; CoInitializeEx(nullptr, COINIT_MULTITHREADED); IMMDeviceEnumerator *en = nullptr; if (FAILED(CoCreateInstance(C, nullptr, CLSCTX_ALL, I, (void **)&en))) { platLog("no sound output"); return 0; } bool said = false; for (;;) { if (!play(en) && !said) { said = true; platLog("no sound output"); } Sleep(500); } }, nullptr, 0, nullptr)) { SetThreadPriority(t, THREAD_PRIORITY_TIME_CRITICAL); CloseHandle(t); }
}
static SRWLOCK spL = SRWLOCK_INIT; static HANDLE spE; static std::wstring spT; static int spV = 100;
void platSpeak(const char *t, double vol) { // own thread: loading the voice takes a moment
  if (appHeadless) return; std::wstring x; for (wchar_t c : wide(t)) if (c != L'<' && c != L'&') x += c; AcquireSRWLockExclusive(&spL); spT = x; spV = std::clamp(int(vol * 100), 0, 100); ReleaseSRWLockExclusive(&spL);
  if (!spE) { spE = CreateEventW(nullptr, FALSE, FALSE, nullptr); if (HANDLE h = CreateThread(nullptr, 0, [](void *) -> DWORD { static const GUID C = {0x96749377, 0x3391, 0x11D2, {0x9E, 0xE3, 0x00, 0xC0, 0x4F, 0x79, 0x73, 0x96}}, I = {0x6C44DF74, 0x72B9, 0x4992, {0xA1, 0xEC, 0xEF, 0x99, 0x6E, 0x04, 0x22, 0xD4}}; CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED); ISpVoice *v = nullptr; if (FAILED(CoCreateInstance(C, nullptr, CLSCTX_ALL, I, (void **)&v))) return 0; v->SetRate(3);
      for (;;) { WaitForSingleObject(spE, INFINITE); AcquireSRWLockExclusive(&spL); const std::wstring s = L"<voice optional=\"Language=409;Gender=Male\">" + spT + L"</voice>"; const int q = spV; ReleaseSRWLockExclusive(&spL); v->SetVolume(USHORT(q)); v->Speak(s.c_str(), SPF_IS_XML, nullptr); } }, nullptr, 0, nullptr)) CloseHandle(h); } SetEvent(spE);
}
bool platGamepad(GamepadState &g) {
  using Get = DWORD(WINAPI *)(DWORD, XINPUT_STATE *); static Get get = [] { for (const wchar_t *n : {L"xinput1_4.dll", L"xinput9_1_0.dll"}) if (HMODULE m = LoadLibraryExW(n, nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32)) if (auto f = (Get)(void *)GetProcAddress(m, "XInputGetState")) return f; return Get(nullptr); }(); static double next = 0; static DWORD id = 0; if (!get || platNow() < next) return false;
  XINPUT_STATE s{}; if (get(id, &s)) { bool f = false; for (DWORD i = 0; i < 4 && !f; i++) if (!get(i, &s)) { id = i; f = true; } if (!f) { next = platNow() + 2; return false; } } // asking for a missing pad is slow
  auto a = [](SHORT v) { return std::max(v / 32767., -1.); }; const XINPUT_GAMEPAD &p = s.Gamepad; g.lx = a(p.sThumbLX); g.ly = -a(p.sThumbLY); g.rx = a(p.sThumbRX); g.lt = p.bLeftTrigger / 255.; g.rt = p.bRightTrigger / 255.; g.a = p.wButtons & XINPUT_GAMEPAD_A; return true;
}
void *platGL(const char *fn) { void *p = (void *)wglGetProcAddress(fn); if (intptr_t(p) >= -1 && intptr_t(p) <= 3) { static HMODULE m = GetModuleHandleW(L"opengl32.dll"); p = (void *)GetProcAddress(m, fn); } return p; }

// The whole program stays in memory, so the stick it was started from can be pulled out while playing. Otherwise Windows fetches parts of the code from the file when they are first used.
static void holdInMemory() {
  const char *b = (const char *)GetModuleHandleW(nullptr); const size_t n = ((const IMAGE_NT_HEADERS *)(b + ((const IMAGE_DOS_HEADER *)b)->e_lfanew))->OptionalHeader.SizeOfImage; SIZE_T lo = 0, hi = 0; const HANDLE me = GetCurrentProcess(); if (GetProcessWorkingSetSize(me, &lo, &hi)) SetProcessWorkingSetSize(me, lo + n + (1 << 20), hi + n + (16 << 20)); bool ok = true;
  for (size_t o = 0; o < n;) { MEMORY_BASIC_INFORMATION m; if (!VirtualQuery(b + o, &m, sizeof m) || !m.RegionSize) break; const size_t z = std::min(size_t((const char *)m.BaseAddress - b) + m.RegionSize, n) - o; if (m.State == MEM_COMMIT && !(m.Protect & (PAGE_NOACCESS | PAGE_GUARD))) { for (size_t i = 0; i < z; i += 4096) (void)*(volatile const char *)(b + o + i); ok &= VirtualLock((void *)(b + o), z) != 0; } o += z; }
  if (!ok) platLog("the program could not be locked in memory"); wchar_t d[MAX_PATH + 1]; if (GetEnvironmentVariableW(L"USERPROFILE", d, MAX_PATH)) SetCurrentDirectoryW(d); // not in a folder of the stick any more
}
void tidyUpdate(); // net.cpp
static int run(int argc, char **argv) {
  platNow(); if (argc < 2) tidyUpdate(); if (!appArgs(argc, argv)) return appExit; CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED); HINSTANCE in = GetModuleHandleW(nullptr); WNDCLASSEXW wc{}; wc.cbSize = sizeof wc; wc.style = CS_OWNDC; wc.lpfnWndProc = proc; wc.hInstance = in; wc.lpszClassName = L"Flugsimulator"; wc.hCursor = LoadCursorW(nullptr, IDC_ARROW); wc.hIcon = LoadIconW(in, MAKEINTRESOURCEW(1)); wc.hbrBackground = HBRUSH(GetStockObject(BLACK_BRUSH)); RegisterClassExW(&wc);
  const DWORD st = WS_OVERLAPPEDWINDOW | WS_CLIPCHILDREN | WS_CLIPSIBLINGS; win = CreateWindowExW(0, wc.lpszClassName, L"Flugsimulator", st, CW_USEDEFAULT, CW_USEDEFAULT, 800, 600, nullptr, nullptr, in, nullptr); if (!win) platFatal("Das Fenster lässt sich nicht öffnen."); dc = GetDC(win); view.scale = GetDpiForWindow(win) / 96.;
  { MONITORINFO m{}; m.cbSize = sizeof m; GetMonitorInfoW(MonitorFromWindow(win, MONITOR_DEFAULTTOPRIMARY), &m); const RECT &a = m.rcWork; const double W = a.right - a.left, H = a.bottom - a.top, w = std::min(1440 * view.scale, W * .9), h = std::min(w * .5625 + 40, H * .9); RECT r{0, 0, LONG(w), LONG(h)}; AdjustWindowRectExForDpi(&r, st, FALSE, 0, UINT(view.scale * 96)); const LONG rw = r.right - r.left, rh = r.bottom - r.top; SetWindowPos(win, nullptr, a.left + (LONG(W) - rw) / 2, a.top + std::max(0L, (LONG(H) - rh) / 2), rw, rh, SWP_NOZORDER | SWP_NOACTIVATE); RECT c; GetClientRect(win, &c); view.w = std::max<int>(1, c.right); view.h = std::max<int>(1, c.bottom); }
  const char *old = "Die Grafikkarte oder ihr Treiber unterstützt OpenGL 4.1 nicht. Ein aktueller Treiber vom Hersteller der Grafikkarte hilft oft."; PIXELFORMATDESCRIPTOR pf{}; pf.nSize = sizeof pf; pf.nVersion = 1; pf.dwFlags = PFD_DRAW_TO_WINDOW | PFD_SUPPORT_OPENGL | PFD_DOUBLEBUFFER; pf.iPixelType = PFD_TYPE_RGBA; pf.cColorBits = 24; pf.cAlphaBits = 8; const int fi = ChoosePixelFormat(dc, &pf); if (!fi || !SetPixelFormat(dc, fi, &pf)) platFatal(old);
  HGLRC t = wglCreateContext(dc); if (!t || !wglMakeCurrent(dc, t)) platFatal(old); using Mk = HGLRC(WINAPI *)(HDC, HGLRC, const int *); auto mk = (Mk)platGL("wglCreateContextAttribsARB"); const int ca[] = {0x2091, 4, 0x2092, 1, 0x9126, 1, 0}; /* version 4.1, core profile */ if (mk) ctx = mk(dc, nullptr, ca); wglMakeCurrent(nullptr, nullptr); wglDeleteContext(t); if (!ctx || !wglMakeCurrent(dc, ctx) || !glLoad()) platFatal(old);
  if (appHeadless) { appInit(); while (!quit) { appFrame(); glFinish(); } return appExit; }
  holdInMemory(); RAWINPUTDEVICE ri{1, 2, 0, win}; RegisterRawInputDevices(&ri, 1, sizeof ri); DragAcceptFiles(win, TRUE); using Si = BOOL(WINAPI *)(int); if (auto si = (Si)platGL("wglSwapIntervalEXT")) si(1); ShowWindow(win, SW_SHOWNORMAL); SetForegroundWindow(win); pump(); appInit();
  while (!quit) { const double a = platNow(); pump(); if (quit) break; frame(); const double d = platNow() - a; if (IsIconic(win)) Sleep(30); else if (d < .003) Sleep(2); } return appExit;
}
int WINAPI WinMain(HINSTANCE, HINSTANCE, LPSTR, int) {
  int n = 0; LPWSTR *w = CommandLineToArgvW(GetCommandLineW(), &n); std::vector<std::string> a; for (int i = 0; i < n; i++) a.push_back(utf(w[i])); LocalFree(w); std::vector<char *> v; for (auto &s : a) v.push_back(s.data()); v.push_back(nullptr);
  UINT cp = 0; if (n > 1) { const HANDLE h = GetStdHandle(STD_OUTPUT_HANDLE); if ((!h || h == INVALID_HANDLE_VALUE || GetFileType(h) == FILE_TYPE_UNKNOWN) && AttachConsole(ATTACH_PARENT_PROCESS)) { cp = GetConsoleOutputCP(); SetConsoleOutputCP(CP_UTF8); if (!freopen("CONOUT$", "w", stdout) || !freopen("CONOUT$", "w", stderr)) cp = 0; } } // test options answer in the console the program was started from
  const int r = run(n, v.data()); fflush(stdout); if (cp) SetConsoleOutputCP(cp); ExitProcess(UINT(r)); // the sound thread is still running
}
