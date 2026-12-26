#pragma once
#include <string>
std::string inflate(const std::string &in, size_t max); // unpacks zlib data (RFC 1950); empty when it is damaged or larger than max
