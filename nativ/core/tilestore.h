#pragma once
#include <list>
#include <map>
#include <string>
// Tiles of the map kept on the disk, only when the player asks for it in the menu. What has not been used for the longest time goes first.
struct TileStore {
  size_t limit = 0, used = 0; void set(size_t bytes); /* 0: keeps nothing and deletes what is there */ bool get(const std::string &key, std::string &data); void put(const std::string &key, const std::string &data); void clear(); void save(); // writes the list of the files
private:
  struct File { size_t n; std::list<std::string>::iterator at; }; std::map<std::string, File> f; std::list<std::string> order; bool read = false, changed = false; void load(); void drop(const std::string &key);
};
extern TileStore tileStore; constexpr size_t STORE[4] = {0, size_t(500) << 20, size_t(1) << 30, size_t(2) << 30}; // the choices in the menu
