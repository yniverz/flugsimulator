#include "mapgen.h"
#include "platform.h"
#include "world.h"
void MapGen::run(int n, bool keepRaw, void (*tick)(const char *, double)) {
  N = n; const double cell = W_SIZE / N; glDisable(GL_DEPTH_TEST); glPixelStorei(GL_PACK_ALIGNMENT, 1); tick("Rauschfelder …", .12);
  noise = mkTex(512, 512, GL_RGBA16F, {.mip = true, .wrap = GL_REPEAT}); useProg(P_n2); fullPass(mkFbo({noise.id}), 512, 512); nz.resize(512 * 512 * 4); glReadPixels(0, 0, 512, 512, GL_RGBA, GL_FLOAT, nz.data()); genMip(noise); bindTex(1, noise.id);
  { const int S = 96; glGenTextures(1, &n3); bindTex(10, n3, GL_TEXTURE_3D); glTexImage3D(GL_TEXTURE_3D, 0, GL_RGBA8, S, S, S, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MAX_LEVEL, 0); for (GLenum k : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_3D, k, GL_LINEAR); for (GLenum k : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, k, GL_REPEAT);
    const Program &u = useProg(P_n3); GLuint f; glGenFramebuffers(1, &f); for (int z = 0; z < S; z++) { glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, n3, 0, z); glUniform1f(u["uZ"], float((z + .5) / S)); fullPass(f, S, S); if (!(z & 1)) { static uint8_t px[96 * 96 * 4]; glReadPixels(0, 0, S, S, GL_RGBA, GL_UNSIGNED_BYTE, px); for (int y = 0; y < S; y += 2) for (int x = 0; x < S; x += 2) n3r.push_back(px[(y * S + x) * 4]); } if (z % 24 == 23) tick("Rauschfelder …", .12 + double(z) / S * .1); } glDeleteFramebuffers(1, &f); }
  tick("Gelände wird geformt …", .25); Tex tB = mkTex(N, N, GL_R32F, {.filt = GL_NEAREST}); { const Program &u = useProg(P_base); glUniform1f(u["uCell"], float(cell)); glUniform1i(u["uN"], N); fullPass(mkFbo({tB.id}), N, N); }
  tick("Erosion …", .35); height = mkTex(N, N, GL_R32F, {.filt = GL_NEAREST}); GLuint f1; { const Program &u = useProg(P_ero); glUniform1f(u["uCell"], float(cell)); glUniform1i(u["uN"], N); bindTex(14, tB.id); f1 = mkFbo({height.id}); }
  // in tiles, so that the graphics driver does not give up
  glEnable(GL_SCISSOR_TEST); for (int k = 0; k < 16; k++) { glScissor((k % 4) * N / 4, (k >> 2) * N / 4, N / 4, N / 4); fullPass(f1, N, N); if (k % 4 == 3) { glFinish(); tick("Erosion …", .35 + k / 16. * .12); } } glDisable(GL_SCISSOR_TEST);
  H.resize(size_t(N) * N); glBindFramebuffer(GL_FRAMEBUFFER, f1); glReadPixels(0, 0, N, N, GL_RED, GL_FLOAT, H.data()); if (WEB && glGetError()) { std::vector<float> t(H.size() * 4); glReadPixels(0, 0, N, N, GL_RGBA, GL_FLOAT, t.data()); for (size_t i = 0; i < H.size(); i++) H[i] = t[i * 4]; } /* not every browser gives a single channel */ if (keepRaw) rawH = H;
  gradeRoads(H.data(), N); bindTex(16, height.id); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, N, N, GL_RED, GL_FLOAT, H.data());
  tick("Vegetation, Flüsse, Felder …", .55); surf = mkTex(N, N, GL_RGBA16F, {.mip = true}); { const Program &u = useProg(P_surf); glUniform1f(u["uCell"], float(cell)); glUniform1i(u["uN"], N); bindTex(14, height.id); fullPass(mkFbo({surf.id}), N, N); genMip(surf); delTex(tB); }
  mat = mkTex(MN, MN, GL_RGBA8, {.mip = true}); useProg(P_mat); bindTex(13, surf.id); fullPass(mkFbo({mat.id}), MN, MN); matPx.resize(size_t(MN) * MN * 4); glReadPixels(0, 0, MN, MN, GL_RGBA, GL_UNSIGNED_BYTE, matPx.data()); genMip(mat);
}
