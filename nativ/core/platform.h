#pragma once
// The thin layer between the shared game core and the operating system.
#include <cstdint>
#include <string>
#include <vector>

#ifdef __EMSCRIPTEN__
constexpr bool WEB = true; // the version for the browser: the page calls the game, so nothing may wait
#else
constexpr bool WEB = false;
#endif
// ---- implemented by platform/mac, win, linux and web
struct View { int w = 1280, h = 720; double scale = 1; bool focused = true; }; // w,h in real pixels
extern View view;
double platNow();                       // seconds, monotonic
void platSleep(double s);               // waits at least about this long, accurate to a millisecond
void platPresent();                     // show the picture and handle waiting events (used during loading)
void platQuit();
[[noreturn]] void platFatal(const char *msg);
void platLog(const char *msg);
void platFullscreen(bool on); bool platIsFullscreen();
void platCursor(int kind);              // 0 arrow, 1 hand, 2 hidden, 3 grab
bool platHold(bool on, double x, double y); // true: the pointer is hidden and cannot leave the window, MouseMove then only counts with dx and dy. false: it is free again, where the system allows it at this place of the window. Returns false if the system refuses; takes it away later: Blur
void platTitle(const char *t);
std::string platLoad(const char *name); void platSave(const char *name, const std::string &data); void platDelete(const char *name); /* a file of its own in the folder of the settings */
struct PlatFile { std::string name, text; }; std::vector<PlatFile> platPlanes(); /* plane files in the folder of the settings and next to the program */ bool platPick(PlatFile &f); /* asks for a plane file */ std::string platExport(const std::vector<PlatFile> &f); /* asks for a folder, returns what happened */
struct GamepadState { double lx = 0, ly = 0, rx = 0, lt = 0, rt = 0; bool a = false; }; bool platGamepad(GamepadState &g);
void platAudio(void (*render)(float *mono, int frames)); // starts the loudspeaker, 48000 Hz, called from the sound thread
void platSpeak(const char *text, double vol); // English voice of the system
void *platGL(const char *fn);           // GL function pointer (Windows)

// ---- implemented by the core
// Key names are the browser's e.code strings ("KeyA", "ArrowUp"), so the original key handling carries over unchanged.
// one WebSocket connection (ws:// or wss://) in the background; whole binary messages
void platNetOpen(const char *url); void platNetSend(const std::string &m); bool platNetPoll(std::string &m); /* next message received */ int platNetState(); /* 0 closed, 1 connecting, 2 open */ std::string platNetError(); void platNetClose();
std::string platClipboard(); // text for pasting
// updates: one download at a time in the background, putting the new program in the place of this one, starting it
void platGet(const char *url, size_t max); int platGetPoll(std::string &data, std::string &err, size_t &got); /* 0 nothing, 1 running, 2 done (gives the data once), 3 failed */ const char *platAsset(); /* name of the file for this system on the release page */ std::string platInstall(const std::string &data); std::string platRestart(); /* both: empty or what went wrong */
// tiles of the map: several downloads at a time in the background, in any order
void platFetch(int id, const char *url, size_t max); bool platFetched(int &id, std::string &data, int &status); /* the next one that has ended; status 200, another number from the server, or 0: no answer */ void platFetchStop(); /* forgets everything that is still on its way */
struct Event { enum Kind { KeyDown, KeyUp, MouseDown, MouseUp, MouseMove, Wheel, Blur, Resize, Hide, Text } kind; const char *code = ""; bool repeat = false, shift = false, ctrl = false, meta = false, alt = false; int button = 0; const char *text = ""; /* Text: typed characters */ double x = 0, y = 0, dx = 0, dy = 0, t = 0, up = 0; /* wheel: fingers or wheel pushed up, whatever the system's scroll direction */ };
bool appArgs(int argc, char **argv);    // false: finish at once (command-line checks need no window)
void appInit(); void appJoin();         // appJoin: connects to the server in the settings, like the button in the menu
bool appFrame();                        // false: nothing was drawn, the old picture stays. In the menu that is the rule, and the function has rested a little
bool appLoads(); void appLoad();        // the first flight needs the world: appFrame() builds it by itself, only the browser calls appLoad() from a function that can be interrupted
void appEvent(const Event &e); void appDrop(const PlatFile &f); // file dropped on the window
extern bool appHeadless;                // context without a visible window, for tests
extern int appExit;
bool appFlying();                       // a flight would be lost by closing the program
