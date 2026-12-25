#pragma once
#include <string>
#include "../build/gen/shaders_gen.h"
// Complete source text of a shader (without the #version line). The unpacked text is freed by shadersDone().
std::string shaderText(int id);
void shadersDone();
