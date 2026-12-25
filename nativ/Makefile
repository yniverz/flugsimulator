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
PLANES  := $(wildcard flugzeuge/c172.flugzeug flugzeuge/a320.flugzeug flugzeuge/b748.flugzeug)
OBJ     := $(CORE:core/%.cpp=build/mac/%.o) build/mac/main.o
APP     := build/Flugsimulator.app
BIN     := $(APP)/Contents/MacOS/Flugsimulator
mac: $(BIN)
build/gen/shaders_gen.h: tools/pack_shaders.js tools/patches.js tools/patches_planes.js $(wildcard ../quellcode/js/*.js)
	@mkdir -p build/gen; node tools/pack_shaders.js "$(CURDIR)/.." $@
build/gen/planes_gen.h: tools/pack_planes.js $(PLANES)
	@mkdir -p build/gen; node tools/pack_planes.js $@ $(PLANES)
build/mac/%.o: core/%.cpp $(HDR)
	@mkdir -p build/mac; $(CXX) $(CFLAGS) $(if $(filter canvas,$*),-O3 -fno-math-errno) -c $< -o $@
build/mac/main.o: platform/mac/main.mm $(HDR)
	@mkdir -p build/mac; $(CXX) $(CFLAGS) -fobjc-arc -Wno-deprecated-declarations -c $< -o $@
$(BIN): $(OBJ) platform/mac/Info.plist platform/mac/icon.icns
	@mkdir -p $(APP)/Contents/MacOS $(APP)/Contents/Resources; cp platform/mac/icon.icns $(APP)/Contents/Resources/; cp platform/mac/Info.plist $(APP)/Contents/; $(CXX) $(CFLAGS) $(OBJ) $(LIBS) -Wl,-dead_strip -Wl,-x -o $@; strip -x $@; codesign -s - -f $(APP) 2>/dev/null
	@s=$$(find $(APP) -type f -exec stat -f %z {} + | awk '{t+=$$1} END{print t}'); echo "Flugsimulator.app: $$s bytes ($$((s*100/$(LIMIT))) % of the limit)"; [ $$s -le $(LIMIT) ] || { echo "TOO LARGE"; exit 1; }
single: build/Flugsimulator
build/Flugsimulator: $(OBJ) platform/mac/Info.plist platform/icon/256.png
	@$(CXX) $(CFLAGS) $(OBJ) $(LIBS) -Wl,-dead_strip -Wl,-x -Wl,-sectcreate,__TEXT,__info_plist,platform/mac/Info.plist -Wl,-sectcreate,__TEXT,__icon,platform/icon/256.png -o $@.new; strip -x $@.new; codesign -s - -i local.flugsimulator -f $@.new 2>/dev/null; mv $@.new $@ # a running copy stays intact
	@s=$$(stat -f %z $@); echo "single file: $$s bytes ($$((s*100/$(LIMIT))) % of the limit)"; [ $$s -le $(LIMIT) ]
linux: build/linux/flugsimulator
LFLAGS  := -std=c++20 -O2 -fno-rtti -ffp-contract=off -ffunction-sections -fdata-sections -Wall -Wno-misleading-indentation -Wno-parentheses $(shell pkg-config --cflags freetype2 fontconfig 2>/dev/null)
build/linux/%.o: core/%.cpp $(HDR)
	@mkdir -p build/linux; clang++ $(LFLAGS) $(if $(filter canvas,$*),-O3 -fno-math-errno) -c $< -o $@
build/linux/main.o: platform/linux/main.cpp $(HDR)
	@mkdir -p build/linux; clang++ $(LFLAGS) -c $< -o $@
build/linux/flugsimulator: $(CORE:core/%.cpp=build/linux/%.o) build/linux/main.o
	@clang++ $^ -Wl,--gc-sections -s -lGL -lX11 -lfreetype -lfontconfig -ldl -lpthread -o $@; echo "$@: $$(stat -c %s $@) bytes"
check: mac
	@cd .. && shasum -a 256 -c nativ/original/original.sha256 --quiet && echo "original: untouched"
	@$(BIN) --check
	@otool -L $(BIN) | tail -n +2 | awk '{print $$1}' | grep -v '^/System/Library/\|^/usr/lib/' && { echo "foreign library"; exit 1; } || echo "libraries: system only"
tests: ; @tests/run.sh
clean: ; rm -rf build
.PHONY: mac linux single check tests clean
