// meshinfo <file.flugzeug> ... [-v] [-hot] [-obj out.obj part ...]: triangles per part and material as the game builds them; click zones, eye.
#include "plane.h"
#include "platform.h"
#include "cockpits.h"
#include <cstdio>
#include <cstring>
#include <cmath>
#include <map>
#include <set>
#include <algorithm>
extern bool appHeadless;
int main(int n, char **a) { bool v = false, hot = false; const char *obj = nullptr; std::set<std::string> want; std::vector<std::string> f; for (int i = 1; i < n; i++) { std::string s = a[i]; if (s == "-v") v = true; else if (s == "-hot") hot = true; else if (s == "-obj") { obj = a[++i]; while (++i < n) want.insert(a[i]); } else f.push_back(s); }
  initPlanes(); for (auto &s : f) { std::string t; if (FILE *q = fopen(s.c_str(), "rb")) { char b[65536]; size_t k; while ((k = fread(b, 1, sizeof b, q))) t.append(b, k); fclose(q); } int k = 0; std::string e = addPlane(t, s, &k); if (!e.empty()) { printf("%s: ERROR %s\n", s.c_str(), e.c_str()); return 1; }
    const Plane &p = *PLANES[k]; Model m = buildPlane(p, 1); if (!m.err.empty()) { printf("%s: ERROR %s\n", s.c_str(), m.err.c_str()); return 1; } size_t in = 0, out = 0; std::map<int, size_t> mi, mo; for (auto &q : m.parts) { const bool c = std::find(m.skip.begin(), m.skip.end(), q.first) != m.skip.end(); const size_t tr = q.second.v.size() / 27; (c ? in : out) += tr; for (size_t i = 0; i < q.second.v.size(); i += 27) (c ? mi : mo)[int(q.second.v[i + 8])]++; if (v) printf("  %s %-10s %7zu\n", c ? "cockpit" : "outside", q.first.c_str(), tr); }
    if (!hot) { printf("%-10s outside %7zu cockpit %7zu triangles, %zu click zones, eye %.4g %.4g %.4g\n", p.id.c_str(), out, in, m.hot.size(), m.eye.x, m.eye.y, m.eye.z); if (v) { printf("  cockpit by material:"); for (auto &q : mi) printf(" %d:%zu", q.first, q.second); printf("\n  outside by material:"); for (auto &q : mo) printf(" %d:%zu", q.first, q.second); printf("\n"); } }
    else { printf("eye %.6g %.6g %.6g\n", m.eye.x, m.eye.y, m.eye.z); for (auto &h : m.hot) printf("hot %s %.6g %.6g %.6g %.6g\n", h.id.c_str(), h.p.x, h.p.y, h.p.z, h.r); }
    if (obj) { FILE *o = fopen(obj, "w"); size_t c = 1; for (auto &q : m.parts) if (want.empty() || want.count(q.first)) { fprintf(o, "o %s\n", q.first.c_str()); const auto &w = q.second.v; for (size_t i = 0; i < w.size(); i += 27) { for (int j = 0; j < 3; j++) fprintf(o, "v %g %g %g\n", w[i + j * 9], w[i + j * 9 + 1], w[i + j * 9 + 2]); for (int j = 0; j < 3; j++) fprintf(o, "vn %g %g %g\n", w[i + j * 9 + 3], w[i + j * 9 + 4], w[i + j * 9 + 5]); fprintf(o, "usemtl m%d\nf %zu//%zu %zu//%zu %zu//%zu\n", int(w[i + 8]), c, c, c + 1, c + 1, c + 2, c + 2); c += 3; } } fclose(o); }
  } }
