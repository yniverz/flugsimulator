#include "game.h"
#include "../build/gen/version.h"
int Update::own() { return VERSION; }
static std::string mb(size_t n) { return deNum(double(n) / 1e6, 1) + " MB"; }
std::string Update::text() const {
  const std::string v = own() ? "Du hast Version " + std::to_string(own()) + "." : "Selbst gebaute Version ohne Nummer.", n = "Version " + std::to_string(ver); switch (s) { case Idle: return v; case Check: return v + " Suche nach einer neueren …"; case Newest: return v + " Das ist die neueste."; case Avail: return v + " " + n + " ist da (" + mb(size) + ")."; case Load: return n + " wird geladen: " + std::to_string(int(part * 100)) + " %"; case Ready: return n + " ist eingebaut und läuft nach dem Neustart."; default: return msg; }
}
void Game::upCheck() { if (WEB) { up.s = Update::Fail; up.msg = "Im Browser gibt es keine Aktualisierung aus dem Spiel. Die neueste Version liegt auf github.com/yniverz/flugsimulator."; return; } if (!*platAsset()) { up.s = Update::Fail; up.msg = "Für diesen Rechner gibt es keine fertige Version."; return; } up.s = Update::Check; platGet((up.base + "version.txt").c_str(), 1 << 16); }
void Game::upLoad() { up.s = Update::Load; up.part = 0; platGet((up.base + up.file).c_str(), up.size); }
void Game::upTick() {
  if (up.s != Update::Check && up.s != Update::Load) return; std::string d, e; size_t got = 0; const int st = platGetPoll(d, e, got); auto fail = [&](const std::string &m) { up.s = Update::Fail; up.msg = m; }; if (up.s == Update::Load && up.size) up.part = clamp(double(got) / double(up.size), 0, 1); if (st == 1) return; if (st != 2) return fail(e.empty() ? "Das Laden hat nicht geklappt." : e);
  if (up.s == Update::Check) { // "version 17", then one line for each file: file <name> <bytes> <sha256>
    up.ver = 0; up.file.clear(); size_t i = 0; while (i < d.size()) { size_t j = d.find('\n', i); if (j == std::string::npos) j = d.size(); const std::string l = d.substr(i, j - i); i = j + 1; char n[80], h[80]; unsigned long long z = 0; int v = 0; if (sscanf(l.c_str(), "version %d", &v) == 1) up.ver = v; else if (sscanf(l.c_str(), "file %79s %llu %79s", n, &z, h) == 3 && std::string(n) == platAsset()) { up.file = n; up.size = size_t(z); up.sha = h; } }
    if (up.ver <= 0) return fail("Die Antwort der Update-Seite ist nicht lesbar."); if (up.ver <= Update::own()) { up.s = Update::Newest; return; } if (up.file.empty() || up.size < 1000 || up.size > (64u << 20) || up.sha.size() != 64) return fail("Version " + std::to_string(up.ver) + " gibt es nicht für diesen Rechner."); up.s = Update::Avail; return; }
  if (d.size() != up.size || sha256(d) != up.sha) return fail("Die geladene Datei ist beschädigt. Es wurde nichts verändert."); if (const std::string m = platInstall(d); !m.empty()) return fail(m); up.s = Update::Ready;
}
void Game::upRestart() { save(); netStop({}); if (const std::string m = platRestart(); !m.empty()) { up.s = Update::Fail; up.msg = m; } else platQuit(); }
