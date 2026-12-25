#pragma once
// Looks for a newer version on the project's release page, loads it, checks it and puts it in the place of the running program. Nothing is contacted before the player presses the button.
#include <string>
struct Update {
  enum S { Idle, Check, Newest, Avail, Load, Ready, Fail } s = Idle; int ver = 0; std::string msg, file, sha; size_t size = 0; double part = 0; std::string base = "https://github.com/yniverz/flugsimulator/releases/latest/download/"; std::string text() const; static int own();
};
