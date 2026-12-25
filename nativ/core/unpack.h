#pragma once
#include <cstddef>
void unpack(const unsigned char *in, unsigned char *out, size_t len); // counterpart of tools/pack.js, for the data inside the program only; len: size of the unpacked text
