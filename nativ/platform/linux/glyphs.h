#pragma once
// Outlines of letters from FreeType and fontconfig. Also used by tests/panels.cpp
#include "../../core/canvas.h"
#include <fontconfig/fontconfig.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_OUTLINE_H
#include <map>
#include <string>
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
