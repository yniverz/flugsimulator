# make mac     build/Flugsimulator.app
# make single  build/Flugsimulator, one plain executable without a bundle
# make linux   build/linux/flugsimulator (X11; needs clang and the dev packages of libGL, X11, freetype, fontconfig, alsa)
# make check   original untouched, size limit, all shaders compile, only system libraries
# make tests   number comparisons with the original (needs Node)
LIMIT   := 1474560
CXX     := clang++
CFLAGS  := -std=c++20 -Os -flto -fno-exceptions -fno-rtti -ffp-contract=off -fvisibility=hidden -ffunction-sections -fdata-sections -Wall -Wno-misleading-indentation -Wno-parentheses -mmacosx-version-min=11.0
LIBS    := -framework Cocoa -framework OpenGL -framework AudioToolbox -framework CoreText -framework AVFAudio -framework GameController
CORE    := $(wildcard core/*.cpp)
HDR     := $(wildcard core/*.h) build/gen/shaders_gen.h build/gen/planes_gen.h
PLANES  := $(wildcard flugzeuge/c172.flugzeug flugzeuge/a320.flugzeug flugzeuge/b748.flugzeug flugzeuge/bu131.flugzeug flugzeuge/me262.flugzeug flugzeuge/ef2000.flugzeug)
OBJ     := $(CORE:core/%.cpp=build/mac/%.o) build/mac/main.o build/mac/platnet.o
APP     := build/Flugsimulator.app
BIN     := $(APP)/Contents/MacOS/Flugsimulator
mac: $(BIN)
build/gen/shaders_gen.h: tools/pack.js tools/pack_shaders.js tools/patches.js tools/patches_planes.js $(wildcard ../quellcode/js/*.js)
	@mkdir -p build/gen; node tools/pack_shaders.js "$(CURDIR)/.." $@
build/gen/planes_gen.h: tools/pack.js tools/pack_planes.js $(PLANES)
	@mkdir -p build/gen; node tools/pack_planes.js $@ $(PLANES)
# the version is the number of commits, so a build of the same state has the same number everywhere
VERSION := $(shell git rev-list --count HEAD 2>/dev/null || echo 0)
build/gen/version.h: FORCE
	@mkdir -p build/gen; echo '#define VERSION $(VERSION)' | cmp -s - $@ || echo '#define VERSION $(VERSION)' > $@
FORCE:
build/mac/update.o build/linux/update.o build/win/update.o: build/gen/version.h
build/mac/%.o: core/%.cpp $(HDR)
	@mkdir -p build/mac; $(CXX) $(CFLAGS) $(if $(filter canvas unpack,$*),-O3 -fno-math-errno) -c $< -o $@
build/mac/main.o: platform/mac/main.mm $(HDR)
	@mkdir -p build/mac; $(CXX) $(CFLAGS) -fobjc-arc -Wno-deprecated-declarations -c $< -o $@
build/mac/platnet.o: platform/mac/net.mm core/platform.h
	@mkdir -p build/mac; $(CXX) $(CFLAGS) -fobjc-arc -c $< -o $@
$(BIN): $(OBJ) platform/mac/Info.plist platform/mac/icon.icns
	@set -e; a="$$(mktemp -d)/Flugsimulator.app"; b="$$a/Contents/MacOS/Flugsimulator"; mkdir -p "$$a/Contents/MacOS" "$$a/Contents/Resources"; cp platform/mac/icon.icns "$$a/Contents/Resources/"; cp platform/mac/Info.plist "$$a/Contents/"; $(CXX) $(CFLAGS) $(OBJ) $(LIBS) -Wl,-dead_strip -Wl,-x -o "$$b"; strip -x "$$b"; xattr -cr "$$a"; codesign -s - -f "$$a" || { echo "signing the app failed"; exit 1; }; for f in Info.plist Resources/icon.icns _CodeSignature/CodeResources MacOS/Flugsimulator; do mkdir -p "$$(dirname "$(APP)/Contents/$$f")"; mv -f "$$a/Contents/$$f" "$(APP)/Contents/$$f"; done # put together and signed outside the project: codesign refuses folders with the attributes that Finder and iCloud add in Documents
	@s=$$(find $(APP) -type f -exec stat -f %z {} + | awk '{t+=$$1} END{print t}'); echo "Flugsimulator.app: $$s bytes ($$((s*100/$(LIMIT))) % of the limit)"; [ $$s -le $(LIMIT) ] || echo "note: above the old limit of a floppy disk"
single: build/Flugsimulator
build/Flugsimulator: $(OBJ) platform/mac/Info.plist platform/icon/256.png
	@$(CXX) $(CFLAGS) $(OBJ) $(LIBS) -Wl,-dead_strip -Wl,-x -Wl,-sectcreate,__TEXT,__info_plist,platform/mac/Info.plist -Wl,-sectcreate,__TEXT,__icon,platform/icon/256.png -o $@.new; strip -x $@.new; xattr -c $@.new; codesign -s - -i local.flugsimulator -f $@.new || { echo "signing failed"; exit 1; }; mv $@.new $@ # a running copy stays intact
	@s=$$(stat -f %z $@); echo "single file: $$s bytes ($$((s*100/$(LIMIT))) % of the limit)"
linux: build/linux/flugsimulator
LFLAGS  := -std=c++20 -O2 -fno-rtti -ffp-contract=off -ffunction-sections -fdata-sections -Wall -Wno-misleading-indentation -Wno-parentheses $(shell pkg-config --cflags freetype2 fontconfig 2>/dev/null)
build/linux/%.o: core/%.cpp $(HDR)
	@mkdir -p build/linux; clang++ $(LFLAGS) $(if $(filter canvas unpack,$*),-O3 -fno-math-errno) -c $< -o $@
build/linux/main.o: platform/linux/main.cpp $(HDR)
	@mkdir -p build/linux; clang++ $(LFLAGS) -c $< -o $@
build/linux/platnet.o: platform/linux/net.cpp core/platform.h
	@mkdir -p build/linux; clang++ $(LFLAGS) -c $< -o $@
build/linux/flugsimulator: $(CORE:core/%.cpp=build/linux/%.o) build/linux/main.o build/linux/platnet.o
	@clang++ $^ -Wl,--gc-sections -s -lGL -lX11 -lfreetype -lfontconfig -ldl -lpthread -o $@; echo "$@: $$(stat -c %s $@) bytes"
# make server  ../server/traffic.wasm: the planes of the computer for the multiplayer server; needs clang, lld, wasi-libc and libc++ for wasm32 (Debian, Ubuntu: wasi-libc libc++-18-dev-wasm32 libc++abi-18-dev-wasm32 libclang-rt-18-dev-wasm32)
SRVSRC  := $(addprefix core/,airtraffic.cpp wire.cpp world.cpp physics.cpp plane.cpp models.cpp math.cpp unpack.cpp cockpits.cpp meshbuilder.cpp atmo.cpp program.cpp)
SRVALL  := platform/server/traffic.cpp $(SRVSRC) $(addprefix core/,airtraffic.h wire.h world.h physics.h plane.h models.h cockpits.h math.h) $(PLANES)
server: ../server/traffic.wasm
server-check:
	@node tools/server_sum.js ../server/traffic.src $(SRVALL)
../server/traffic.wasm: platform/server/traffic.cpp $(SRVSRC) $(HDR)
	@clang++ --target=wasm32-wasi -mexec-model=reactor -std=c++20 -Oz -flto -fno-exceptions -fno-rtti -ffp-contract=off -ffunction-sections -fdata-sections -Wall -Wno-misleading-indentation -Wno-parentheses platform/server/traffic.cpp $(SRVSRC) -Wl,--gc-sections -Wl,--strip-all -Wl,-z,stack-size=1048576 -o $@; node tools/server_sum.js ../server/traffic.src write $(SRVALL); echo "$@: $$(wc -c < $@ | tr -d ' ') bytes"
# make win     build/win/Flugsimulator.exe, built on Linux or macOS with clang, lld and mingw-w64
win: build/win/Flugsimulator.exe
# -Oz: with -Os the program is 1.7 MB, x86 code is longer than ARM code
WTARGET := --target=x86_64-w64-mingw32
WFLAGS  := $(WTARGET) -std=c++20 -Oz -flto -fno-exceptions -fno-rtti -ffp-contract=off -ffunction-sections -fdata-sections -D_WIN32_WINNT=0x0A00 -D__USE_MINGW_ANSI_STDIO=1 -Wall -Wno-misleading-indentation -Wno-parentheses -Wno-ignored-attributes
build/win/%.o: core/%.cpp $(HDR)
	@mkdir -p build/win; clang++ $(WFLAGS) $(if $(filter canvas unpack,$*),-O3 -fno-math-errno) -c $< -o $@
build/win/main.o: platform/win/main.cpp $(HDR)
	@mkdir -p build/win; clang++ $(WFLAGS) -c $< -o $@
build/win/platnet.o: platform/win/net.cpp core/platform.h
	@mkdir -p build/win; clang++ $(WFLAGS) -c $< -o $@
build/win/res.o: platform/win/app.rc platform/win/app.manifest platform/win/icon.ico
	@mkdir -p build/win; x86_64-w64-mingw32-windres -I platform/win $< -O coff -o $@
build/win/Flugsimulator.exe: $(CORE:core/%.cpp=build/win/%.o) build/win/main.o build/win/platnet.o build/win/res.o
	@clang++ $(WTARGET) -Os -flto -fuse-ld=lld -static -mwindows -Wl,--gc-sections -Wl,--stack,8388608 -Wl,--no-insert-timestamp -s $^ -lopengl32 -lgdi32 -lshell32 -lole32 -luuid -lwinhttp -lpthread -o $@
	@s=$$(wc -c < $@ | tr -d ' '); echo "$@: $$s bytes ($$((s*100/$(LIMIT))) % of the limit)"; [ $$s -le $(LIMIT) ] || echo "note: above the old limit of a floppy disk"
check: mac
	@cd .. && shasum -a 256 -c nativ/original/original.sha256 --quiet && echo "original: untouched"
	@$(BIN) --check
	@otool -L $(BIN) | tail -n +2 | awk '{print $$1}' | grep -v '^/System/Library/\|^/usr/lib/' && { echo "foreign library"; exit 1; } || echo "libraries: system only"
tests: ; @tests/run.sh
clean: ; rm -rf build
# make perf  build/perf: flight tests against manuals and reports, runs anywhere
comma := ,
PERFSRC := tests/perf.cpp $(filter-out core/airtraffic.cpp core/wire.cpp,$(SRVSRC))
perf: build/perf
build/perf: $(PERFSRC) $(HDR)
	@mkdir -p build; clang++ -std=c++20 -O2 -flto -ffp-contract=off -ffunction-sections -fdata-sections -w $(PERFSRC) $(if $(filter Darwin,$(shell uname)),-Wl$(comma)-dead_strip,-fuse-ld=lld -Wl$(comma)--gc-sections) -o $@
.PHONY: perf
.PHONY: server server-check FORCE mac linux win single check tests clean
