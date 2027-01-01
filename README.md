# Flugsimulator

A realistic flight simulator, as a program and in the browser:

- **Native** ([`nativ/`](nativ/)): C++20 and OpenGL 4.1, a single program of about 2 MB (1.6 to 2.7 MB depending on the system) without any libraries beyond the system's own. macOS on Apple Silicon, Windows 10 and 11 (64 bit), and Linux (X11).
- **Browser**: the same C++ code compiled to WebAssembly and WebGL 2, one HTML file (`Flugsimulator-Browser.html` on the [release page](https://github.com/yniverz/flugsimulator/releases/latest)). Download it and open it, no server needed.
- **The original** ([`Flugsimulator.html`](Flugsimulator.html)): the first version, written in JavaScript. It stays as it was.

The game's interface is in German.

![Boeing 747-8 in flight and its cockpit](nativ/bilder/747-8.png)

![Bücker Bü 131 and Messerschmitt Me 262, from outside and from the cockpit](nativ/bilder/bu131-me262.jpg)

![Eurofighter Typhoon with reheat and its cockpit with the head-up display](nativ/bilder/ef2000.jpg)

![Concorde taking off with reheat, in flight, and its cockpit](nativ/bilder/concorde.jpg)

## What is in it

- **Seven planes:** Cessna 172 and Airbus A320, and in the native version also the Boeing 747-8, the Bücker Bü 131 Jungmann (a biplane of 1936 with two open cockpits), the Messerschmitt Me 262 (the first jet fighter in service), the Eurofighter Typhoon (as built today: Mach 2, reheat, head-up display) and the Concorde (Mach 2 at 60,000 ft, drooping nose, round gauges and a flight engineer's station), each with its own flight model, 3D cockpit, clickable controls and working displays
- **Planning a flight** on a map before anything is loaded: start on a runway, a stand, the final approach or anywhere in the air with height, speed and course; a route over radio beacons, named points or any place, with destination, heights that have to be kept and a height profile, which can be stored; for the A320 and the 747-8 also a cost index and the speed of the descent
- **Flight computer** in the A320 and the 747-8: the autopilot flies the planned route by itself, course, height and speed, from the first turn after take-off to the ILS (NAV, CLB, DES; LNAV, VNAV), with the pages of the computer in the cockpit. In the Cessna, the Eurofighter and the Concorde the autopilot follows the course, height and power stay with the pilot. The two planes of the 1930s and 40s have none, as in reality
- **Map in flight** with runway numbers, approach lines, names, heights and speeds of the other planes, radio beacons and the route; it can be moved around, turned into the direction of flight, or switched to a black navigation display with compass, route, traffic, ILS and the state of the autopilot
- **Autopilot** with ILS approach and automatic landing in the jets; Airbus fly-by-wire or a conventional yoke
- **Air traffic:** planes of the computer park, taxi, take off, fly and land at all three airports, airliners pass high above, flying schools practise circuits; everybody leaves again after a while. Click one in an outside view (or press Tab) and the cameras follow it; the tower shows the planned order and gives you your own slot
- **Multiplayer:** everybody on a server flies in the same world, with shared weather, time and air traffic; own plane files are passed on automatically, and so are flight plans. The server also hands out the game for the browser: one click on its flight radar and you can join. See [server/README.md](server/README.md)
- **Watching without a plane:** *Zuschauen* in the menu puts you into the world as an invisible spectator. A list shows the other players and the planes of the computer, with a filter for one or the other; choose somebody there or on the map of the menu before you start, and change at any time in flight with the list, Tab or a click
- **Real weather and time**, on servers that switch it on: clouds, rain, thunderstorms and wind of this moment where they really are; also only one of the two, for example real weather at a time you choose. See [server/README.md](server/README.md#real-weather)
- **The real world**, on servers that have a map: terrain, forests, roads with their markings, bridges and tunnels, 21 kinds of buildings and airfields of Germany at their true places, streamed while flying. Around the camera grow grass, flowers and crops. See [server/README.md](server/README.md#the-real-world)
- **World** with towns, moving traffic, bridges, airports, mountains and sea, by day and night and in different weather
- **Pilots** in the seats, seen from outside
- **Air:** clouds shake the plane and bend its wings, wakes curl clouds and contrails
- **Guns** in the Eurofighter (Mauser BK 27) and the Me 262 (four MK 108): every shell flies its own path with drag and drop, with recoil, muzzle flash, powder smoke, tracers, spent cases, dust and water where it hits, sound with delay and echo, a computing gunsight and a reflector sight. How many shells are tracers is a setting (*Optionen → Leuchtspur der Bordkanone*): the usual mix, every shot, for example at night, or none. Planes of the computer can be shot down, and other players if both have agreed to it (*Luftkampf mit anderen Spielern* in the menu under *Online*)
- **Sound** at real levels up to 100 dB (or 110 or 120, a choice under *Optionen*), what is louder is cut off as in a recording, without a compressor, only planes far away are raised a little so that loudspeakers can play them: all planes nearby are heard, whichever one the camera looks at, front and rear of a plane sound different, the cockpit rattles and creaks in rough air and on touchdown, the gear thumps. *Realistische Lautstärke* under *Optionen* switches back to a balanced volume
- **Crashes** with break-up, fire and debris, contrails, exhaust shimmer, Doppler sound. *Nach einem Absturz sofort neu starten* in the menu under *Optionen* puts you back at your start by itself, without a key
- **Cameras:** cockpit, chase, orbit, a spectator with a telephoto lens and a free camera

The original does not have everything: the 747, the Bü 131, the Me 262, the Eurofighter, the Concorde, planes as files, multiplayer, better clouds and edges and more came later.

## Download

Ready-made versions are on the [release page](https://github.com/yniverz/flugsimulator/releases/latest): `Flugsimulator.exe` for Windows, `Flugsimulator-Mac.zip` (or the plain executable `Flugsimulator-Mac`) for Macs with Apple Silicon, `Flugsimulator-Linux` for x86-64 and `Flugsimulator-Browser.html` for any computer with a current browser. Inside the game, *Version* in the menu under *Optionen* looks for a newer one and installs it.

They are not signed by Apple or Microsoft, so the system warns about a file downloaded with a browser. On a Mac this removes the block:

```bash
xattr -dr com.apple.quarantine Flugsimulator.app
```

## Building the native version

You need a Mac with Apple Silicon, the Xcode command line tools and [Node.js](https://nodejs.org) (only for building and testing).

```bash
cd nativ
make mac      # build/Flugsimulator.app
make single   # build/Flugsimulator, one plain executable
make check    # original untouched, shaders compile, size limit, system libraries only
make tests    # compares the numbers with the original
```

For playing, use `build/Flugsimulator.app`. macOS opens the plain executable from `make single` in a Terminal window when you double-click it; the app opens only the game window.

The program is signed locally only.

On Linux (needs `clang`, [Node.js](https://nodejs.org) and, on Debian or Ubuntu, `libgl-dev libx11-dev libfreetype-dev libfontconfig-dev libasound2-dev`):

```bash
cd nativ
make linux    # build/linux/flugsimulator
```

It needs OpenGL 4.1. The Linux version is new and has only been tested with a software renderer so far, not on a real graphics card, and without sound or gamepad. F11 switches to full screen.

The Windows program is built on Linux with `clang`, `lld` and, on Debian or Ubuntu, `g++-mingw-w64-x86-64-posix` and `binutils-mingw-w64-x86-64`:

```bash
cd nativ
make win      # build/win/Flugsimulator.exe, one file, nothing to install
```

It is not signed, so Windows shows a warning at the first start ("More info", then "Run anyway"). F11 or Alt+Enter switches to full screen.

The browser version needs [Emscripten](https://emscripten.org) 3.1.6 or later (Debian, Ubuntu: `emscripten`) and Node.js:

```bash
cd nativ
make web      # build/web/Flugsimulator-Browser.html, one file with everything in it
```

What is different in the browser:

- It needs WebGL 2 and a computer with keyboard and mouse; there is no control by touch.
- Settings and your own planes are kept by the browser. Deleting the data of the page deletes them too.
- Sound starts with the first click or key. Keys such as Ctrl + W still belong to the browser; it asks before a flight gets lost.
- Multiplayer: a page loaded with `https://` can only reach servers with encryption (`wss://`).
- The real world of a server is loaded again each time you connect: the browser version does not keep tiles on the disk.
- Edges against very bright surfaces are a little rougher, because WebGL does not give access to the single samples of a pixel.
- It does not update itself: load the new file.

**From a USB stick:** the game loads itself into memory completely at the start, so the stick can be pulled out while playing. Settings are stored on the computer, not on the stick.

## Your own planes

Every plane is a readable text file, see [`nativ/flugzeuge/`](nativ/flugzeuge/) and the [description of the format](nativ/flugzeuge/FORMAT.md). Drop a `.flugzeug` file on the game window or use *Laden …* in the menu under *Optionen*.

## Main keys

| Key | |
|---|---|
| Arrow keys | pitch and roll |
| A / D | rudder |
| W / S | thrust, S on the ground in the jets: reverse, in the Eurofighter the brake parachute. In Eurofighter and Concorde the lever stops in front of the reheat, W once more lights it |
| F / V | flaps out / in; in the Concorde visor and nose down / up |
| G | landing gear (jets) |
| Q / E | trim (Cessna), spoilers (jets) |
| Space, B | brakes |
| Shift + Space, Space in the air | Eurofighter and Me 262: guns ready or safe; fire as long as it is held. Only with the gear up. Loaded again on the ground with the parking brake set |
| K, 6 | autopilot, ILS approach with autoland (jets) |
| Shift + N | the autopilot follows the planned route, or no longer. Changing it on the way: Esc, *Flugplan*, or the computer in the cockpit |
| C, 1 to 4, 0 | cameras, free camera |
| Shift + 4 | camera on the closest tower |
| Click, Tab, X | from outside: look at another plane, next plane, back to your own |
| L, Tab, C, 0 | while watching without a plane: list on and off, next plane, cameras, free camera |
| Enter, Shift + Enter | tower: who lands and starts when; ask for your own slot or give it back. On servers with the real world also at every airfield there, see [server/README.md](server/README.md#the-tower) |
| Y, Shift + Y | name tags; way of the computer's plane you are watching |
| N | map: small, large, off. Wheel: scale; drag it to look around, a button brings it back to the plane. The cogwheel on it chooses between a land map and a navigation display as in an airliner, north or the direction of flight on top, and what is named |
| P, R, Esc | parking brake, restart, pause with settings (weather, time, traffic, graphics) and the way back to the menu |

The full list is in the game's help.

## Folders

| Folder | |
|---|---|
| `quellcode/` | source of the original, `python3 build.py` packs it into `Flugsimulator.html` |
| `nativ/core/` | shared game code, no system headers |
| `nativ/platform/` | window, input, sound output and text for each system and the browser (`web/`) |
| `nativ/flugzeuge/` | the planes |
| `nativ/tools/`, `nativ/tests/` | shader export, plane tools, comparisons |
| `server/`, `server/map/` | multiplayer server; builder for maps of the real world |
| `nativ/PLAN.md` | working notes: architecture, decisions, test commands |

The original stays frozen: the native build reads its shaders and `make check` verifies its fingerprints.

## Accuracy

This is a game, not training software. Main dimensions, weights and engine data follow published sources; fine handling values are estimates. The outline of the 747-8 is measured from the drawings in Boeing's airport planning document D6-58326-3 (rev. E). The airline is fictional. The project is not connected to Cessna, Airbus or Boeing. Bü 131 and Me 262: main dimensions, weights, engine power and speeds follow published figures, their outline is drawn by eye. The Me 262 wears the plain Balkenkreuz and, on purpose, no emblem on the fin. Eurofighter: length, span, areas, weights, thrust, fuel consumption and top speeds follow published figures; its outline is drawn by eye, and how it handles, brakes and turns is an estimate, because the real numbers are not public. The missiles are dummies. The project is not connected to Eurofighter GmbH or the Bundeswehr. Concorde: main dimensions, weights, thrust, fuel, lift over drag and limits follow published figures; the outline between them and the arrangement of the cockpit are drawn by eye, the controls are simplified. The airline is fictional here too. The project is not connected to its makers or former operators.
