// Linux: WebSocket client (RFC 6455) on a plain socket in its own thread. Encryption comes from the system's OpenSSL, which is loaded only for wss:// addresses.
#include "../../core/platform.h"
#include <atomic>
#include <cerrno>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <dlfcn.h>
#include <fcntl.h>
#include <memory>
#include <mutex>
#include <netdb.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <sys/random.h>
#include <sys/socket.h>
#include <thread>
#include <unistd.h>
namespace {
constexpr size_t MAXM = 1 << 20;
struct Tls { // the few functions of OpenSSL 3 or 1.1 that are needed
  void *l = nullptr; const void *(*method)(); void *(*ctxNew)(const void *); int (*paths)(void *); void (*verify)(void *, int, void *); void *(*sslNew)(void *); int (*setFd)(void *, int); long (*ctrl)(void *, int, long, void *); int (*host)(void *, const char *); int (*connect)(void *); int (*read)(void *, void *, int); int (*write)(void *, const void *, int); int (*error)(const void *, int); long (*result)(const void *); void (*sslFree)(void *); void (*ctxFree)(void *);
  bool load() { for (const char *n : {"libssl.so.3", "libssl.so.1.1", "libssl.so"}) if ((l = dlopen(n, RTLD_NOW))) break; if (!l) return false; bool ok = true; auto f = [&](auto &p, const char *n) { p = (std::remove_reference_t<decltype(p)>)dlsym(l, n); ok &= p != nullptr; };
    f(method, "TLS_client_method"); f(ctxNew, "SSL_CTX_new"); f(paths, "SSL_CTX_set_default_verify_paths"); f(verify, "SSL_CTX_set_verify"); f(sslNew, "SSL_new"); f(setFd, "SSL_set_fd"); f(ctrl, "SSL_ctrl"); f(host, "SSL_set1_host"); f(connect, "SSL_connect"); f(read, "SSL_read"); f(write, "SSL_write"); f(error, "SSL_get_error"); f(result, "SSL_get_verify_result"); f(sslFree, "SSL_free"); f(ctxFree, "SSL_CTX_free"); return ok; }
};
struct Conn {
  std::mutex m; std::deque<std::string> in, out; std::atomic<int> state{1}; std::atomic<bool> stop{false}; std::string url, err; int wake[2] = {-1, -1}, fd = -1; Tls t; void *ctx = nullptr, *ssl = nullptr; bool wantW = false;
  ~Conn() { if (ssl) t.sslFree(ssl); if (ctx) t.ctxFree(ctx); for (int f : {fd, wake[0], wake[1]}) if (f >= 0) ::close(f); }
  void fail(const std::string &e) { std::lock_guard<std::mutex> g(m); if (err.empty()) err = e; }
  bool wait(short ev, int ms) { pollfd p[2] = {{fd, ev, 0}, {wake[0], POLLIN, 0}}; if (::poll(p, 2, ms) < 0 && errno != EINTR) return false; if (p[1].revents) { char b[64]; while (::read(wake[0], b, sizeof b) > 0) {} } return !stop; }
  int rd(char *b, int n) { if (ssl) { const int r = t.read(ssl, b, n); if (r > 0) return r; const int e = t.error(ssl, r); wantW = e == 3; return e == 2 || e == 3 ? 0 : -1; } const ssize_t r = ::recv(fd, b, size_t(n), 0); return r > 0 ? int(r) : r < 0 && (errno == EAGAIN || errno == EINTR) ? 0 : -1; } // 0: nothing there yet
  int wr(const char *b, int n) { if (ssl) { const int r = t.write(ssl, b, n); if (r > 0) return r; const int e = t.error(ssl, r); return e == 2 || e == 3 ? 0 : -1; } const ssize_t r = ::send(fd, b, size_t(n), MSG_NOSIGNAL); return r >= 0 ? int(r) : errno == EAGAIN || errno == EINTR ? 0 : -1; }
  bool dial(const std::string &h, const std::string &port) {
    addrinfo hint{}, *l = nullptr; hint.ai_socktype = SOCK_STREAM; if (::getaddrinfo(h.c_str(), port.c_str(), &hint, &l) || !l) { fail("Server nicht gefunden"); return false; }
    for (addrinfo *a = l; a && !stop; a = a->ai_next) { fd = ::socket(a->ai_family, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0); if (fd < 0) continue; int e = 0; socklen_t n = sizeof e; if (!::connect(fd, a->ai_addr, a->ai_addrlen) || (errno == EINPROGRESS && [&] { for (int i = 0; i < 80 && !stop; i++) { pollfd p{fd, POLLOUT, 0}; if (::poll(&p, 1, 100) > 0) return true; } return false; }() && !::getsockopt(fd, SOL_SOCKET, SO_ERROR, &e, &n) && !e)) break; ::close(fd); fd = -1; }
    ::freeaddrinfo(l); if (fd < 0) { fail("Der Server antwortet nicht"); return false; } int one = 1; ::setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one); return true;
  }
  bool secure(const std::string &h) {
    if (!t.load()) { fail("OpenSSL (libssl) fehlt auf diesem Rechner"); return false; } ctx = t.ctxNew(t.method()); if (!ctx) return false; t.paths(ctx); t.verify(ctx, 1, nullptr); ssl = t.sslNew(ctx); if (!ssl) return false; t.ctrl(ssl, 33, 3, nullptr); /* partial writes from a moving buffer */ t.ctrl(ssl, 55, 0, (void *)h.c_str()); /* server name */ t.host(ssl, h.c_str()); t.setFd(ssl, fd);
    for (int i = 0; i < 200 && !stop; i++) { const int r = t.connect(ssl); if (r == 1) return true; const int e = t.error(ssl, r); if (e != 2 && e != 3) { fail(t.result(ssl) ? "Das Zertifikat des Servers ist nicht gültig" : "Die verschlüsselte Verbindung kam nicht zustande"); return false; } if (!wait(e == 2 ? POLLIN : POLLOUT, 100)) return false; } fail("Der Server antwortet nicht"); return false;
  }
  static void frame(std::string &o, int op, const std::string &d) { unsigned char k[4]; if (getrandom(k, 4, 0) != 4) memset(k, 0x5a, 4); const size_t n = d.size(); o += char(0x80 | op); if (n < 126) o += char(0x80 | n); else if (n < 65536) { o += char(0x80 | 126); o += char(n >> 8); o += char(n); } else { o += char(0x80 | 127); for (int i = 7; i >= 0; i--) o += char(uint64_t(n) >> (8 * i)); } o.append((char *)k, 4); const size_t b = o.size(); o += d; for (size_t i = 0; i < n; i++) o[b + i] ^= char(k[i & 3]); }
  void run() {
    const bool s = url[2] == 's'; std::string h = url.substr(s ? 6 : 5), path = "/"; if (const size_t p = h.find('/'); p != std::string::npos) { path = h.substr(p); h.resize(p); } const std::string full = h; std::string port = s ? "443" : "80"; if (const size_t p = h.rfind(':'); p != std::string::npos && h.find(']', p) == std::string::npos) { port = h.substr(p + 1); h.resize(p); } if (h.size() > 2 && h[0] == '[') h = h.substr(1, h.size() - 2);
    if (!dial(h, port) || (s && !secure(h))) return; std::string o = "GET " + path + " HTTP/1.1\r\nHost: " + full + "\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: "; { static const char *A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"; unsigned char r[21]; if (getrandom(r, 21, 0) != 21) return; for (int i = 0; i < 21; i++) o += A[r[i] & 63]; o += "A==\r\n\r\n"; } // 16 random bytes in base 64
    std::string b, msg; bool open = false; int op = 0; char buf[32768]; const double t0 = platNow();
    for (;;) {
      if (open) { std::lock_guard<std::mutex> g(m); while (!out.empty() && o.size() < 256 * 1024) { frame(o, 2, out.front()); out.pop_front(); } } while (!o.empty()) { const int n = wr(o.data(), int(o.size())); if (n < 0) return fail("Verbindung unterbrochen"); if (!n) break; o.erase(0, size_t(n)); }
      int n; while ((n = rd(buf, sizeof buf)) > 0) b.append(buf, size_t(n)); const bool end = n < 0;
      if (!open) { const size_t e = b.find("\r\n\r\n"); if (e != std::string::npos) { if (b.compare(0, 12, "HTTP/1.1 101")) return fail("Unter dieser Adresse läuft kein Flugsimulator-Server"); b.erase(0, e + 4); open = true; state = 2; } else if (b.size() > 65536 || platNow() - t0 > 12) return fail("Der Server antwortet nicht"); }
      while (open && b.size() >= 2) { const auto *d = (const unsigned char *)b.data(); size_t z = d[1] & 127, a = 2; if (d[1] & 128) return fail("Der Server spricht ein anderes Protokoll"); if (z == 126) { if (b.size() < 4) break; z = size_t(d[2]) << 8 | d[3]; a = 4; } else if (z == 127) { if (b.size() < 10) break; z = 0; for (int i = 2; i < 10; i++) z = z << 8 | d[i]; a = 10; } if (z > MAXM || msg.size() + z > MAXM) return fail("Der Server spricht ein anderes Protokoll"); if (b.size() < a + z) break; const int k = d[0] & 15; const bool fin = d[0] & 128; const std::string p = b.substr(a, z); b.erase(0, a + z); if (k == 8) return fail("Vom Server beendet"); if (k == 9) { frame(o, 10, p); continue; } if (k == 10) continue; if (k) { op = k; msg.clear(); } msg += p; if (fin && op) { std::lock_guard<std::mutex> g(m); in.push_back(std::move(msg)); msg.clear(); op = 0; } }
      if (end) return fail(open ? "Verbindung unterbrochen" : "Der Server antwortet nicht"); if (!wait(short(POLLIN | (!o.empty() || wantW ? POLLOUT : 0)), 500)) return;
    }
  }
};
std::shared_ptr<Conn> cur; std::string lastErr;
}
void platNetOpen(const char *url) { platNetClose(); auto c = std::make_shared<Conn>(); c->url = url; if (pipe2(c->wake, O_NONBLOCK | O_CLOEXEC)) { lastErr = "Keine Verbindung möglich"; return; } cur = c; lastErr.clear(); std::thread([c] { c->run(); c->state = 0; }).detach(); }
void platNetSend(const std::string &m) { if (!cur || !cur->state) return; { std::lock_guard<std::mutex> g(cur->m); if (cur->out.size() < 4000) cur->out.push_back(m); } if (write(cur->wake[1], "", 1)) {} }
bool platNetPoll(std::string &m) { if (!cur) return false; std::lock_guard<std::mutex> g(cur->m); if (cur->in.empty()) return false; m = std::move(cur->in.front()); cur->in.pop_front(); return true; }
int platNetState() { return cur ? int(cur->state) : 0; }
std::string platNetError() { if (!cur) return lastErr; std::lock_guard<std::mutex> g(cur->m); return cur->err; }
void platNetClose() { if (!cur) return; cur->stop = true; if (write(cur->wake[1], "", 1)) {} cur.reset(); }
// ---------------------------------------------------------------- updates: curl loads, the new program takes the place of the old file; the running one lives on in memory
#include <climits>
#include <cstdio>
#include <sys/stat.h>
#include <sys/wait.h>
#include <spawn.h>
namespace { struct Get { std::mutex m; std::string d, err; int state = 1; }; std::shared_ptr<Get> get; }
void platGet(const char *url, size_t max) {
  auto g = get = std::make_shared<Get>(); std::thread([g, u = std::string(url), max] {
    int p[2]; const std::string lim = std::to_string(max); pid_t c = -1; if (!pipe2(p, O_CLOEXEC)) { c = fork(); if (!c) { dup2(p[1], 1); const int n = open("/dev/null", O_WRONLY); dup2(n, 2); execlp("curl", "curl", "-fsSL", "--proto-redir", "=https", "--connect-timeout", "15", "--max-time", "900", "--max-filesize", lim.c_str(), "--", u.c_str(), (char *)nullptr); _exit(127); } close(p[1]); }
    int st = -1; if (c > 0) { char b[65536]; ssize_t n; size_t all = 0; while ((n = read(p[0], b, sizeof b)) > 0 && (all += size_t(n)) <= max) { std::lock_guard<std::mutex> l(g->m); g->d.append(b, size_t(n)); } close(p[0]); while (waitpid(c, &st, 0) < 0 && errno == EINTR) {} }
    std::lock_guard<std::mutex> l(g->m); if (st == 0) g->state = 2; else { g->state = 3; const int k = c > 0 && WIFEXITED(st) ? WEXITSTATUS(st) : 0; g->err = k == 127 ? "Zum Laden fehlt das Programm curl." : k == 22 ? "Auf der Update-Seite liegt noch keine Version." : k == 6 || k == 7 ? "Die Update-Seite ist nicht erreichbar." : ""; }
  }).detach();
}
int platGetPoll(std::string &d, std::string &err, size_t &got) { if (!get) return 0; std::lock_guard<std::mutex> l(get->m); got = get->d.size(); const int s = get->state; if (s == 2) d = std::move(get->d); if (s == 3) err = get->err; if (s > 1) get->state = 0; return s; }
const char *platAsset() {
#ifdef __x86_64__
  return "Flugsimulator-Linux";
#else
  return "";
#endif
}
static std::string self() { if (const char *e = getenv("FLUGSIMULATOR_EXE")) return e; char b[PATH_MAX]; const ssize_t n = readlink("/proc/self/exe", b, sizeof b - 1); return n > 0 ? std::string(b, size_t(n)) : ""; }
std::string platInstall(const std::string &d) {
  const std::string p = self(), t = p + ".neu"; const int f = p.empty() ? -1 : open(t.c_str(), O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0755); if (f < 0) return "Das Programm lässt sich hier nicht ersetzen: " + p; size_t n = 0; while (n < d.size()) { const ssize_t k = write(f, d.data() + n, d.size() - n); if (k <= 0) break; n += size_t(k); } bool ok = n == d.size() && !fchmod(f, 0755) && !fsync(f); ok &= !close(f); if (!ok || rename(t.c_str(), p.c_str())) { unlink(t.c_str()); return "Das Programm lässt sich hier nicht ersetzen: " + p; } return {};
}
std::string platRestart() { const std::string p = self(); const pid_t c = fork(); if (c < 0) return "Der Neustart hat nicht geklappt. Bitte das Programm selbst neu starten."; if (!c) { unsetenv("FLUGSIMULATOR_EXE"); unsetenv("FLUGSIMULATOR_DIR"); setsid(); execl(p.c_str(), p.c_str(), (char *)nullptr); _exit(1); } return {}; }
// ---------------------------------------------------------------- tiles of the map: every download is one curl of its own
namespace { struct Tiles { std::mutex m; std::vector<std::pair<int, std::pair<int, std::string>>> done; int gen = 0; } tiles; }
void platFetchStop() { std::lock_guard<std::mutex> l(tiles.m); tiles.gen++; tiles.done.clear(); }
void platFetch(int id, const char *url, size_t max) {
  int gen; { std::lock_guard<std::mutex> l(tiles.m); gen = tiles.gen; } std::thread([id, gen, max, u = std::string(url)] {
    std::string d; int st = 0, p[2]; const std::string lim = std::to_string(max); if (!pipe2(p, O_CLOEXEC)) { /* not fork(): that copies the tables of the whole memory and stops the picture for a moment */ pid_t c = -1; const char *av[] = {"curl", "-sS", "--connect-timeout", "10", "--max-time", "120", "--max-filesize", lim.c_str(), "-w", "%{http_code}", "--", u.c_str(), nullptr}; posix_spawn_file_actions_t fa; posix_spawn_file_actions_init(&fa); posix_spawn_file_actions_adddup2(&fa, p[1], 1); posix_spawn_file_actions_addopen(&fa, 2, "/dev/null", O_WRONLY, 0); if (posix_spawnp(&c, "curl", &fa, nullptr, const_cast<char *const *>(av), environ)) c = -1; posix_spawn_file_actions_destroy(&fa); close(p[1]);
      if (c > 0) { char b[65536]; ssize_t n; while ((n = read(p[0], b, sizeof b)) > 0 && d.size() <= max) d.append(b, size_t(n)); close(p[0]); int w = -1; while (waitpid(c, &w, 0) < 0 && errno == EINTR) {} if (w == 0 && d.size() >= 3) { st = atoi(d.c_str() + d.size() - 3); d.resize(d.size() - 3); } } else close(p[0]); }
    if (st != 200) d.clear(); std::lock_guard<std::mutex> l(tiles.m); if (gen == tiles.gen) tiles.done.push_back({id, {st, std::move(d)}}); }).detach();
}
bool platFetched(int &id, std::string &d, int &st) { std::lock_guard<std::mutex> l(tiles.m); if (tiles.done.empty()) return false; id = tiles.done[0].first; st = tiles.done[0].second.first; d = std::move(tiles.done[0].second.second); tiles.done.erase(tiles.done.begin()); return true; }
