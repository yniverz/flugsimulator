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
