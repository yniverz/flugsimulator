#pragma once
#include <cstddef>
// Raw DEFLATE. Returns the number of bytes written, 0 on error.
size_t inflateRaw(const unsigned char *in, size_t n, unsigned char *out, size_t cap);
