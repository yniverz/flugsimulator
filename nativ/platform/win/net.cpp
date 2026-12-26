// Windows: WebSocket connection of the system (WinHTTP), one thread receives, one sends.
#include <windows.h>
#include <winhttp.h>
#include "../../core/platform.h"
#include <deque>
#include <memory>
namespace {
struct Lock { SRWLOCK &l; explicit Lock(SRWLOCK &x) : l(x) { AcquireSRWLockExclusive(&l); } ~Lock() { ReleaseSRWLockExclusive(&l); } };
struct Conn {
  SRWLOCK m = SRWLOCK_INIT; CONDITION_VARIABLE cv = CONDITION_VARIABLE_INIT; std::deque<std::string> in, out; volatile LONG state = 1, stop = 0; std::string url, err; HINTERNET ses = nullptr, con = nullptr, req = nullptr, ws = nullptr;
  ~Conn() { shut(); } void shut() { HINTERNET h[4]; { Lock g(m); h[0] = ws; h[1] = req; h[2] = con; h[3] = ses; ws = req = con = ses = nullptr; } for (HINTERNET x : h) if (x) WinHttpCloseHandle(x); }
  bool keep(HINTERNET &slot, HINTERNET h) { if (!h) return false; { Lock g(m); if (!stop) { slot = h; return true; } } WinHttpCloseHandle(h); return false; }
  void fail(const char *e) { Lock g(m); if (err.empty()) err = e; }
  void why() { const DWORD e = GetLastError(); fail(e == ERROR_WINHTTP_NAME_NOT_RESOLVED ? "Server nicht gefunden" : e == ERROR_WINHTTP_SECURE_FAILURE ? "Das Zertifikat des Servers ist nicht gültig" : "Der Server antwortet nicht"); }
  void send() { for (;;) { std::string d; HINTERNET h; { Lock g(m); while (out.empty() && !stop && state == 2) SleepConditionVariableSRW(&cv, &m, 1000, 0); if (stop || state != 2) return; d = std::move(out.front()); out.pop_front(); h = ws; } if (!h || WinHttpWebSocketSend(h, WINHTTP_WEB_SOCKET_BINARY_MESSAGE_BUFFER_TYPE, (void *)d.data(), DWORD(d.size()))) return; } }
  void run(const std::shared_ptr<Conn> &self) {
    std::wstring u(url.size(), 0); for (size_t i = 0; i < url.size(); i++) u[i] = (unsigned char)url[i]; const bool s = url[2] == 's'; u = (s ? L"https" : L"http") + u.substr(s ? 3 : 2); URL_COMPONENTS c{}; c.dwStructSize = sizeof c; c.dwHostNameLength = c.dwUrlPathLength = c.dwExtraInfoLength = DWORD(-1); if (!WinHttpCrackUrl(u.c_str(), 0, 0, &c)) return fail("Die Adresse sieht nicht richtig aus"); const std::wstring h(c.lpszHostName, c.dwHostNameLength), p(c.lpszUrlPath, c.dwUrlPathLength + c.dwExtraInfoLength);
    HINTERNET S = WinHttpOpen(L"Flugsimulator", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, nullptr, nullptr, 0); if (!S) S = WinHttpOpen(L"Flugsimulator", WINHTTP_ACCESS_TYPE_DEFAULT_PROXY, nullptr, nullptr, 0); if (!keep(ses, S)) return why(); WinHttpSetTimeouts(S, 10000, 10000, 10000, 30000);
    HINTERNET C = WinHttpConnect(S, h.c_str(), c.nPort, 0); if (!keep(con, C)) return why(); HINTERNET Q = WinHttpOpenRequest(C, L"GET", p.empty() ? L"/" : p.c_str(), nullptr, nullptr, nullptr, s ? WINHTTP_FLAG_SECURE : 0); if (!keep(req, Q)) return why();
    if (!WinHttpSetOption(Q, WINHTTP_OPTION_UPGRADE_TO_WEB_SOCKET, nullptr, 0) || !WinHttpSendRequest(Q, nullptr, 0, nullptr, 0, 0, 0) || !WinHttpReceiveResponse(Q, nullptr)) return why(); DWORD code = 0, n = sizeof code; WinHttpQueryHeaders(Q, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, nullptr, &code, &n, nullptr); if (code != 101) return fail("Unter dieser Adresse läuft kein Flugsimulator-Server");
    HINTERNET w = WinHttpWebSocketCompleteUpgrade(Q, 0); if (!keep(ws, w)) return why(); InterlockedExchange(&state, 2); auto *a = new std::shared_ptr<Conn>(self); if (HANDLE t = CreateThread(nullptr, 0, [](void *x) -> DWORD { std::shared_ptr<Conn> c = *(std::shared_ptr<Conn> *)x; delete (std::shared_ptr<Conn> *)x; c->send(); return 0; }, a, 0, nullptr)) CloseHandle(t); else delete a;
    std::string msg, buf(32768, 0); char *b = buf.data(); for (;;) { DWORD got = 0; WINHTTP_WEB_SOCKET_BUFFER_TYPE t; if (WinHttpWebSocketReceive(w, b, DWORD(buf.size()), &got, &t)) return fail("Verbindung unterbrochen"); if (t == WINHTTP_WEB_SOCKET_CLOSE_BUFFER_TYPE) return fail("Vom Server beendet"); msg.append(b, got); if (msg.size() > 1 << 20) return fail("Der Server spricht ein anderes Protokoll"); if (t == WINHTTP_WEB_SOCKET_BINARY_MESSAGE_BUFFER_TYPE || t == WINHTTP_WEB_SOCKET_UTF8_MESSAGE_BUFFER_TYPE) { Lock g(m); in.push_back(std::move(msg)); msg.clear(); } }
  }
};
std::shared_ptr<Conn> cur;
}
void platNetOpen(const char *url) { platNetClose(); auto c = std::make_shared<Conn>(); c->url = url; cur = c; auto *a = new std::shared_ptr<Conn>(c); if (HANDLE t = CreateThread(nullptr, 0, [](void *x) -> DWORD { std::shared_ptr<Conn> c = *(std::shared_ptr<Conn> *)x; delete (std::shared_ptr<Conn> *)x; c->run(c); InterlockedExchange(&c->state, 0); WakeAllConditionVariable(&c->cv); c->shut(); return 0; }, a, 0, nullptr)) CloseHandle(t); else { delete a; c->state = 0; } }
void platNetSend(const std::string &m) { if (!cur || !cur->state) return; { Lock g(cur->m); if (cur->out.size() < 4000) cur->out.push_back(m); } WakeConditionVariable(&cur->cv); }
bool platNetPoll(std::string &m) { if (!cur) return false; Lock g(cur->m); if (cur->in.empty()) return false; m = std::move(cur->in.front()); cur->in.pop_front(); return true; }
int platNetState() { return cur ? int(cur->state) : 0; }
std::string platNetError() { if (!cur) return {}; Lock g(cur->m); return cur->err; }
void platNetClose() { if (!cur) return; InterlockedExchange(&cur->stop, 1); WakeAllConditionVariable(&cur->cv); auto c = std::move(cur); cur.reset(); c->shut(); } // closing the handles ends the waiting calls of both threads
// ---------------------------------------------------------------- updates: a running program cannot be overwritten on Windows, but renamed; the old file is deleted at the next start
namespace {
struct Get { SRWLOCK m = SRWLOCK_INIT; std::string d, err, url; size_t max = 0; int state = 1; }; std::shared_ptr<Get> gt;
std::string load(Get &g) {
  std::wstring u(g.url.size(), 0); for (size_t i = 0; i < u.size(); i++) u[i] = (unsigned char)g.url[i]; URL_COMPONENTS c{}; c.dwStructSize = sizeof c; c.dwHostNameLength = c.dwUrlPathLength = c.dwExtraInfoLength = DWORD(-1); if (!WinHttpCrackUrl(u.c_str(), 0, 0, &c)) return "Die Adresse ist ungültig."; const std::wstring h(c.lpszHostName, c.dwHostNameLength), p(c.lpszUrlPath, c.dwUrlPathLength + c.dwExtraInfoLength); struct H { HINTERNET h = nullptr; ~H() { if (h) WinHttpCloseHandle(h); } } S, C, Q; const char *off = "Die Update-Seite ist nicht erreichbar.";
  S.h = WinHttpOpen(L"Flugsimulator", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, nullptr, nullptr, 0); if (!S.h) S.h = WinHttpOpen(L"Flugsimulator", WINHTTP_ACCESS_TYPE_DEFAULT_PROXY, nullptr, nullptr, 0); if (!S.h) return off; WinHttpSetTimeouts(S.h, 15000, 15000, 15000, 30000); C.h = WinHttpConnect(S.h, h.c_str(), c.nPort, 0); if (!C.h) return off; Q.h = WinHttpOpenRequest(C.h, L"GET", p.c_str(), nullptr, nullptr, nullptr, c.nScheme == INTERNET_SCHEME_HTTPS ? WINHTTP_FLAG_SECURE : 0); if (!Q.h || !WinHttpSendRequest(Q.h, nullptr, 0, nullptr, 0, 0, 0) || !WinHttpReceiveResponse(Q.h, nullptr)) return off;
  DWORD code = 0, n = sizeof code; WinHttpQueryHeaders(Q.h, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, nullptr, &code, &n, nullptr); if (code == 404) return "Auf der Update-Seite liegt noch keine Version."; if (code != 200) return off; std::string b(65536, 0); for (;;) { DWORD k = 0; if (!WinHttpReadData(Q.h, b.data(), DWORD(b.size()), &k)) return "Das Laden wurde unterbrochen."; if (!k) return {}; Lock l(g.m); g.d.append(b, 0, k); if (g.d.size() > g.max) return "Die Datei ist größer als angekündigt."; }
}
std::wstring self() { std::wstring p(32768, 0); p.resize(GetModuleFileNameW(nullptr, p.data(), DWORD(p.size()))); return p; }
}
void platGet(const char *url, size_t max) { gt = std::make_shared<Get>(); gt->url = url; gt->max = max; auto *a = new std::shared_ptr<Get>(gt); if (HANDLE t = CreateThread(nullptr, 0, [](void *x) -> DWORD { std::shared_ptr<Get> g = *(std::shared_ptr<Get> *)x; delete (std::shared_ptr<Get> *)x; const std::string e = load(*g); Lock l(g->m); g->err = e; g->state = e.empty() ? 2 : 3; return 0; }, a, 0, nullptr)) CloseHandle(t); else { delete a; gt->state = 3; } }
int platGetPoll(std::string &d, std::string &err, size_t &got) { if (!gt) return 0; Lock l(gt->m); got = gt->d.size(); const int s = gt->state; if (s == 2) d = std::move(gt->d); if (s == 3) err = gt->err; if (s > 1) gt->state = 0; return s; }
const char *platAsset() { return "Flugsimulator.exe"; }
std::string platInstall(const std::string &d) {
  const std::wstring p = self(), t = p + L".neu", o = p + L".alt"; const char *no = "Das Programm lässt sich hier nicht ersetzen. Liegt es in einem geschützten Ordner oder ist der Stick abgezogen?"; const HANDLE f = CreateFileW(t.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr); if (f == INVALID_HANDLE_VALUE) return no; DWORD n = 0; const bool ok = WriteFile(f, d.data(), DWORD(d.size()), &n, nullptr) && n == d.size() && FlushFileBuffers(f); CloseHandle(f);
  if (!ok || !MoveFileExW(p.c_str(), o.c_str(), MOVEFILE_REPLACE_EXISTING)) { DeleteFileW(t.c_str()); return no; } if (!MoveFileExW(t.c_str(), p.c_str(), 0)) { MoveFileExW(o.c_str(), p.c_str(), 0); DeleteFileW(t.c_str()); return no; } return {};
}
std::string platRestart() { std::wstring p = self(); /* after the renaming this may be the name of the old file */ if (p.size() > 4 && p.compare(p.size() - 4, 4, L".alt") == 0) p.resize(p.size() - 4); std::wstring c = L"\"" + p + L"\""; STARTUPINFOW s{}; s.cb = sizeof s; PROCESS_INFORMATION i{}; if (!CreateProcessW(p.c_str(), c.data(), nullptr, nullptr, FALSE, 0, nullptr, nullptr, &s, &i)) return "Der Neustart hat nicht geklappt. Bitte das Programm selbst neu starten."; CloseHandle(i.hThread); CloseHandle(i.hProcess); return {}; }
void tidyUpdate() { const std::wstring o = self() + L".alt"; if (GetFileAttributesW(o.c_str()) != INVALID_FILE_ATTRIBUTES) for (int i = 0; i < 20 && !DeleteFileW(o.c_str()); i++) Sleep(100); } // the old program may still be closing
// ---------------------------------------------------------------- tiles of the map: at most six threads, each with one download at a time over the connections of one session
namespace {
struct Tiles { SRWLOCK m = SRWLOCK_INIT; std::deque<std::pair<int, std::pair<int, std::string>>> done; int gen = 0; HINTERNET ses = nullptr; } tiles; struct TileJob { int id, gen; size_t max; std::string url; };
int loadTile(const TileJob &j, std::string &d) {
  std::wstring u(j.url.size(), 0); for (size_t i = 0; i < u.size(); i++) u[i] = (unsigned char)j.url[i]; URL_COMPONENTS c{}; c.dwStructSize = sizeof c; c.dwHostNameLength = c.dwUrlPathLength = c.dwExtraInfoLength = DWORD(-1); if (!WinHttpCrackUrl(u.c_str(), 0, 0, &c)) return 0; const std::wstring h(c.lpszHostName, c.dwHostNameLength), p(c.lpszUrlPath, c.dwUrlPathLength + c.dwExtraInfoLength); struct H { HINTERNET h = nullptr; ~H() { if (h) WinHttpCloseHandle(h); } } C, Q;
  { Lock l(tiles.m); if (!tiles.ses) { tiles.ses = WinHttpOpen(L"Flugsimulator", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, nullptr, nullptr, 0); if (!tiles.ses) tiles.ses = WinHttpOpen(L"Flugsimulator", WINHTTP_ACCESS_TYPE_DEFAULT_PROXY, nullptr, nullptr, 0); if (!tiles.ses) return 0; WinHttpSetTimeouts(tiles.ses, 10000, 10000, 15000, 30000); } } C.h = WinHttpConnect(tiles.ses, h.c_str(), c.nPort, 0); if (!C.h) return 0;
  Q.h = WinHttpOpenRequest(C.h, L"GET", p.c_str(), nullptr, nullptr, nullptr, c.nScheme == INTERNET_SCHEME_HTTPS ? WINHTTP_FLAG_SECURE : 0); if (!Q.h || !WinHttpSendRequest(Q.h, nullptr, 0, nullptr, 0, 0, 0) || !WinHttpReceiveResponse(Q.h, nullptr)) return 0; DWORD code = 0, n = sizeof code; WinHttpQueryHeaders(Q.h, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, nullptr, &code, &n, nullptr);
  std::string b(65536, 0); for (;;) { DWORD k = 0; if (!WinHttpReadData(Q.h, b.data(), DWORD(b.size()), &k)) return 0; if (!k) return int(code); d.append(b, 0, k); if (d.size() > j.max) return 0; }
}
}
void platFetchStop() { Lock l(tiles.m); tiles.gen++; tiles.done.clear(); }
void platFetch(int id, const char *url, size_t max) {
  auto *j = new TileJob{id, 0, max, url}; { Lock l(tiles.m); j->gen = tiles.gen; } if (HANDLE t = CreateThread(nullptr, 0, [](void *x) -> DWORD { std::unique_ptr<TileJob> j((TileJob *)x); std::string d; const int st = loadTile(*j, d); if (st != 200) d.clear(); Lock l(tiles.m); if (j->gen == tiles.gen) tiles.done.push_back({j->id, {st, std::move(d)}}); return 0; }, j, 0, nullptr)) CloseHandle(t); else { Lock l(tiles.m); tiles.done.push_back({id, {0, {}}}); delete j; }
}
bool platFetched(int &id, std::string &d, int &st) { Lock l(tiles.m); if (tiles.done.empty()) return false; id = tiles.done.front().first; st = tiles.done.front().second.first; d = std::move(tiles.done.front().second.second); tiles.done.pop_front(); return true; }
