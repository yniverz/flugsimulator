#import <Cocoa/Cocoa.h>
#include "../../core/platform.h"
#include "../../core/gl.h"
#include "../../core/canvas.h"
#import <CoreText/CoreText.h>
#import <AudioToolbox/AudioToolbox.h>
#import <AVFAudio/AVFAudio.h>
#import <GameController/GameController.h>
#include <map>
#include <mach/mach_time.h>
#include <mach-o/getsect.h>
#include <mach-o/ldsyms.h>
#include <mach-o/loader.h>
#include <sys/mman.h>
#include <algorithm>
#include <unistd.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
View view; static NSWindow *win; static NSOpenGLContext *ctx; static bool quit = false; static int curKind = 0; static bool held = false, jump = false;

// macOS virtual key codes -> browser e.code
static const char *codeOf(unsigned short k) {
  static const char *T[128] = {"KeyA","KeyS","KeyD","KeyF","KeyH","KeyG","KeyZ","KeyX","KeyC","KeyV","IntlBackslash","KeyB","KeyQ","KeyW","KeyE","KeyR","KeyY","KeyT","Digit1","Digit2","Digit3","Digit4","Digit6","Digit5","Equal","Digit9","Digit7","Minus","Digit8","Digit0","BracketRight","KeyO","KeyU","BracketLeft","KeyI","KeyP","Enter","KeyL","KeyJ","Quote","KeyK","Semicolon","Backslash","Comma","Slash","KeyN","KeyM","Period","Tab","Space","Backquote","Backspace",nullptr,"Escape"};
  switch (k) { case 65: return "NumpadDecimal"; case 67: return "NumpadMultiply"; case 69: return "NumpadAdd"; case 75: return "NumpadDivide"; case 76: return "NumpadEnter"; case 78: return "NumpadSubtract"; case 82: return "Numpad0"; case 83: return "Numpad1"; case 84: return "Numpad2"; case 85: return "Numpad3"; case 86: return "Numpad4"; case 87: return "Numpad5"; case 88: return "Numpad6"; case 89: return "Numpad7"; case 91: return "Numpad8"; case 92: return "Numpad9";
    case 115: return "Home"; case 116: return "PageUp"; case 117: return "Delete"; case 119: return "End"; case 121: return "PageDown"; case 123: return "ArrowLeft"; case 124: return "ArrowRight"; case 125: return "ArrowDown"; case 126: return "ArrowUp"; case 56: return "ShiftLeft"; case 60: return "ShiftRight"; case 58: return "AltLeft"; case 61: return "AltRight"; case 59: return "ControlLeft"; case 62: return "ControlRight"; case 55: return "MetaLeft"; case 54: return "MetaRight"; }
  return k < 128 && T[k] ? T[k] : "";
}
static void mods(Event &e, NSEventModifierFlags f) { e.shift = f & NSEventModifierFlagShift; e.ctrl = f & NSEventModifierFlagControl; e.meta = f & NSEventModifierFlagCommand; e.alt = f & NSEventModifierFlagOption; }

static bool readPlane(NSURL *u, PlatFile &f) { NSNumber *n; [u getResourceValue:&n forKey:NSURLFileSizeKey error:nil]; if (n.unsignedLongLongValue > 4 << 20) return false; NSData *d = [NSData dataWithContentsOfURL:u]; if (!d) return false; f.name = u.lastPathComponent.precomposedStringWithCanonicalMapping.UTF8String; f.text.assign((const char *)d.bytes, d.length); return true; }
@interface GLView : NSView @end
@implementation GLView
- (BOOL)acceptsFirstResponder { return YES; }
- (BOOL)isOpaque { return YES; }
- (BOOL)acceptsFirstMouse:(NSEvent *)e { return YES; }
- (void)send:(Event::Kind)k ev:(NSEvent *)n { Event e{k}; mods(e, n.modifierFlags); NSPoint p = [self convertPoint:n.locationInWindow fromView:nil]; e.x = p.x; e.y = self.bounds.size.height - p.y; e.t = n.timestamp; static double lx, ly; // the position has fractions of a point, deltaX is rounded to whole ones; at the edge of the screen only deltaX goes on
  auto part = [](double pos, double sys) { return std::fabs(pos) < std::fabs(sys) - 1.5 ? sys : pos; }; if (k == Event::MouseMove) { if (held && jump) { jump = false; return; } /* still counts the way to the middle */ e.dx = held ? n.deltaX : part(e.x - lx, n.deltaX); e.dy = held ? n.deltaY : part(e.y - ly, n.deltaY); } lx = e.x; ly = e.y; if (k != Event::MouseMove) e.button = n.buttonNumber == 1 ? 2 : n.buttonNumber == 2 ? 1 : (int)n.buttonNumber; appEvent(e); }
- (void)mouseDown:(NSEvent *)e { [self send:Event::MouseDown ev:e]; } - (void)rightMouseDown:(NSEvent *)e { [self send:Event::MouseDown ev:e]; } - (void)otherMouseDown:(NSEvent *)e { [self send:Event::MouseDown ev:e]; }
- (void)mouseUp:(NSEvent *)e { [self send:Event::MouseUp ev:e]; } - (void)rightMouseUp:(NSEvent *)e { [self send:Event::MouseUp ev:e]; } - (void)otherMouseUp:(NSEvent *)e { [self send:Event::MouseUp ev:e]; }
- (void)mouseMoved:(NSEvent *)e { [self send:Event::MouseMove ev:e]; } - (void)mouseDragged:(NSEvent *)e { [self send:Event::MouseMove ev:e]; } - (void)rightMouseDragged:(NSEvent *)e { [self send:Event::MouseMove ev:e]; } - (void)otherMouseDragged:(NSEvent *)e { [self send:Event::MouseMove ev:e]; }
- (void)scrollWheel:(NSEvent *)n { Event e{Event::Wheel}; mods(e, n.modifierFlags); NSPoint p = [self convertPoint:n.locationInWindow fromView:nil]; e.x = p.x; e.y = self.bounds.size.height - p.y; double k = n.hasPreciseScrollingDeltas ? 1 : 40; e.dx = -n.scrollingDeltaX * k; e.dy = -n.scrollingDeltaY * k; e.up = (n.isDirectionInvertedFromDevice ? -1 : 1) * n.scrollingDeltaY; appEvent(e); }
- (void)keyDown:(NSEvent *)n { Event e{Event::KeyDown}; mods(e, n.modifierFlags); e.code = codeOf(n.keyCode); e.repeat = n.isARepeat; appEvent(e); NSString *s = n.characters; if (!s.length || (n.modifierFlags & (NSEventModifierFlagCommand | NSEventModifierFlagControl))) return; const unichar c = [s characterAtIndex:0]; if (c < 32 || c == 127 || (c >= 0xF700 && c <= 0xF8FF)) return; Event t{Event::Text}; t.text = s.UTF8String; if (t.text) appEvent(t); }
- (BOOL)performKeyEquivalent:(NSEvent *)n { if (n.type == NSEventTypeKeyDown && n.keyCode == 9 && (n.modifierFlags & NSEventModifierFlagCommand)) { [self keyDown:n]; return YES; } return [super performKeyEquivalent:n]; } // Cmd + V in a text field
- (void)keyUp:(NSEvent *)n { Event e{Event::KeyUp}; mods(e, n.modifierFlags); e.code = codeOf(n.keyCode); appEvent(e); }
- (void)flagsChanged:(NSEvent *)n { static const struct { int k; NSEventModifierFlags f; } M[] = {{56, 2}, {60, 4}, {58, 0x20}, {61, 0x40}, {59, 1}, {62, 0x2000}, {55, 8}, {54, 0x10}}; for (auto &m : M) if (m.k == n.keyCode) { Event e{n.modifierFlags & m.f ? Event::KeyDown : Event::KeyUp}; mods(e, n.modifierFlags); e.code = codeOf(n.keyCode); appEvent(e); } }
- (NSDragOperation)draggingEntered:(id<NSDraggingInfo>)s { for (NSURL *u in [s.draggingPasteboard readObjectsForClasses:@[NSURL.class] options:nil]) if ([u.pathExtension isEqualToString:@"flugzeug"]) return NSDragOperationCopy; return NSDragOperationNone; }
- (BOOL)performDragOperation:(id<NSDraggingInfo>)s { bool ok = false; for (NSURL *u in [s.draggingPasteboard readObjectsForClasses:@[NSURL.class] options:nil]) if ([u.pathExtension isEqualToString:@"flugzeug"]) { PlatFile f; if (readPlane(u, f)) { appDrop(f); ok = true; } } return ok; }
- (void)resetCursorRects { [self addCursorRect:self.bounds cursor:curKind == 1 ? NSCursor.pointingHandCursor : curKind == 3 ? NSCursor.closedHandCursor : NSCursor.arrowCursor]; }
@end

static std::vector<std::string> testKeys; static void measure() { NSView *v = win.contentView; NSRect r = [v convertRectToBacking:v.bounds]; view.w = std::max(1, (int)r.size.width); view.h = std::max(1, (int)r.size.height); view.scale = win.backingScaleFactor; }
static void frame() { if (quit) return; if (appFrame()) [ctx flushBuffer]; }
@interface Del : NSObject <NSApplicationDelegate, NSWindowDelegate> @end
@implementation Del
- (NSApplicationTerminateReply)applicationShouldTerminate:(NSApplication *)a { quit = true; return NSTerminateCancel; }
- (void)windowWillClose:(NSNotification *)n { quit = true; }
- (void)windowDidResize:(NSNotification *)n { measure(); [ctx update]; appEvent({Event::Resize}); if (win.inLiveResize) frame(); }
- (void)windowDidChangeBackingProperties:(NSNotification *)n { measure(); [ctx update]; appEvent({Event::Resize}); }
- (void)windowDidResignKey:(NSNotification *)n { view.focused = false; appEvent({Event::Blur}); }
- (void)windowDidChangeOcclusionState:(NSNotification *)n { if (!(win.occlusionState & NSWindowOcclusionStateVisible) && testKeys.empty()) appEvent({Event::Hide}); }
- (void)windowDidBecomeKey:(NSNotification *)n { view.focused = true; }
@end

// ---------------------------------------------------------------- glyph outlines from Core Text
static CTFontRef fontFor(int face, int weight) {
  static std::map<int, CTFontRef> F; CTFontRef &f = F[face * 1000 + weight]; if (f) return f; static const char *N[3][2] = {{"Helvetica Neue", "Arial"}, {"Avenir Next", "Helvetica Neue"}, {"DIN Alternate", "Helvetica Neue"}};
  for (const char *n : N[face]) { const double w = weight >= 700 || (weight >= 600 && face == F_HELV) ? .4 : weight >= 600 ? .3 : weight >= 500 ? .23 : 0; NSDictionary *a = @{(id)kCTFontFamilyNameAttribute: @(n), (id)kCTFontTraitsAttribute: @{(id)kCTFontWeightTrait: @(w)}}; CTFontDescriptorRef d = CTFontDescriptorCreateWithAttributes((__bridge CFDictionaryRef)a); f = CTFontCreateWithFontDescriptor(d, 1000, nullptr); CFRelease(d); NSString *got = (__bridge_transfer NSString *)CTFontCopyFamilyName(f); if ([got isEqualToString:@(n)]) break; }
  return f;
}
bool platGlyph(int face, int weight, uint32_t cp, Glyph &g) {
  CTFontRef f = fontFor(face, weight); UniChar u[2]; int n = 1; if (cp > 0xFFFF) { u[0] = UniChar(0xD800 + ((cp - 0x10000) >> 10)); u[1] = UniChar(0xDC00 + (cp & 1023)); n = 2; } else u[0] = UniChar(cp); CGGlyph q[2] = {}; CTFontRef use = f, sub = nullptr; if (!CTFontGetGlyphsForCharacters(f, u, q, n)) { CFStringRef s = CFStringCreateWithCharacters(nullptr, u, n); sub = CTFontCreateForString(f, s, CFRangeMake(0, n)); CFRelease(s); if (!CTFontGetGlyphsForCharacters(sub, u, q, n)) { CFRelease(sub); return false; } use = sub; }
  g.adv = CTFontGetAdvancesForGlyphs(use, kCTFontOrientationHorizontal, q, nullptr, 1) / 1000; CGPathRef p = CTFontCreatePathForGlyph(use, q[0], nullptr); if (p) { CGPathApplyWithBlock(p, ^(const CGPathElement *e) { const CGPoint *a = e->points; auto P = [](CGPoint c) { return V2{c.x / 1000, c.y / 1000}; }; switch (e->type) { case kCGPathElementMoveToPoint: g.c.push_back({P(a[0])}); break; case kCGPathElementAddLineToPoint: g.c.back().push_back(P(a[0])); break; case kCGPathElementAddQuadCurveToPoint: { const V2 A = g.c.back().back(), B = P(a[0]), C = P(a[1]); for (int i = 1; i <= 8; i++) { double t = i / 8., v = 1 - t; g.c.back().push_back({v * v * A.x + 2 * v * t * B.x + t * t * C.x, v * v * A.y + 2 * v * t * B.y + t * t * C.y}); } break; } case kCGPathElementAddCurveToPoint: { const V2 A = g.c.back().back(), B = P(a[0]), C = P(a[1]), D = P(a[2]); for (int i = 1; i <= 10; i++) { double t = i / 10., v = 1 - t; g.c.back().push_back({v * v * v * A.x + 3 * v * v * t * B.x + 3 * v * t * t * C.x + t * t * t * D.x, v * v * v * A.y + 3 * v * v * t * B.y + 3 * v * t * t * C.y + t * t * t * D.y}); } break; } default: break; } }); CGPathRelease(p); } if (sub) CFRelease(sub); return true;
}
void platFontMetrics(int face, int weight, double &a, double &d) { CTFontRef f = fontFor(face, weight); a = CTFontGetAscent(f) / 1000; d = CTFontGetDescent(f) / 1000; }

double platNow() { static mach_timebase_info_data_t tb; if (!tb.denom) mach_timebase_info(&tb); static uint64_t t0 = mach_absolute_time(); return double(mach_absolute_time() - t0) * tb.numer / tb.denom * 1e-9; }
void platSleep(double s) { if (s > 0) usleep(useconds_t(s * 1e6)); }
// Test option --keys 125,m400:300,p : sends real events to the own window, one per step, then quits. Number = key, m click, r right click, h hover, d drag, w wheel, p picture (bild<n>.bmp in the folder of --out)
static std::string testOut = "."; void appShot(const char *path);
static void testStep() {
  static size_t i = 0; static double next = 2; static int pic = 0; if (testKeys.empty() || platNow() < next) return; next = platNow() + .6; if (i >= testKeys.size()) { quit = true; return; } const std::string &t = testKeys[i++]; double a[4] = {}; const double H = win.contentView.bounds.size.height;
  if (t[0] == 'v') { platSpeak("ten", 0); platLog("voice test"); return; } if (t[0] == 'p') { appShot((testOut + "/bild" + std::to_string(++pic) + ".bmp").c_str()); return; } const bool mouse = t[0] > '9'; if (mouse) sscanf(t.c_str() + 1, "%lf:%lf:%lf:%lf", a, a + 1, a + 2, a + 3);
  auto M = [&](NSEventType ty, double x, double y) { [NSApp postEvent:[NSEvent mouseEventWithType:ty location:NSMakePoint(x, H - y) modifierFlags:0 timestamp:platNow() windowNumber:win.windowNumber context:nil eventNumber:0 clickCount:1 pressure:1] atStart:NO]; };
  if (!mouse) { for (NSEventType ty : {NSEventTypeKeyDown, NSEventTypeKeyUp}) [NSApp postEvent:[NSEvent keyEventWithType:ty location:NSZeroPoint modifierFlags:0 timestamp:platNow() windowNumber:win.windowNumber context:nil characters:@"" charactersIgnoringModifiers:@"" isARepeat:NO keyCode:(unsigned short)atoi(t.c_str())] atStart:NO]; return; }
  if (t[0] == 'w') { Event e{Event::Wheel}; e.x = a[0]; e.y = a[1]; e.dy = a[2]; appEvent(e); return; } M(NSEventTypeMouseMoved, a[0], a[1]); if (t[0] == 'h') return; const bool r = t[0] == 'r'; M(r ? NSEventTypeRightMouseDown : NSEventTypeLeftMouseDown, a[0], a[1]); if (t[0] == 'd') { for (int k = 1; k <= 8; k++) M(NSEventTypeLeftMouseDragged, a[0] + (a[2] - a[0]) * k / 8, a[1] + (a[3] - a[1]) * k / 8); a[0] = a[2]; a[1] = a[3]; } M(r ? NSEventTypeRightMouseUp : NSEventTypeLeftMouseUp, a[0], a[1]);
}
static void pump() { for (;;) @autoreleasepool { NSEvent *e = [NSApp nextEventMatchingMask:NSEventMaskAny untilDate:nil inMode:NSDefaultRunLoopMode dequeue:YES]; if (!e) break; if (e.type == NSEventTypeKeyDown && !(e.modifierFlags & NSEventModifierFlagCommand)) [win.contentView keyDown:e]; else [NSApp sendEvent:e]; } }
void platPresent() { if (ctx) [ctx flushBuffer]; if (win) pump(); if (quit) exit(0); }
std::string platClipboard() { NSString *s = [NSPasteboard.generalPasteboard stringForType:NSPasteboardTypeString]; return s ? std::string(s.UTF8String ?: "") : std::string(); }
void platQuit() { quit = true; }
void platLog(const char *m) { fprintf(stdout, "%s\n", m); fflush(stdout); }
void platFatal(const char *m) { platLog(m); if (!appHeadless) @autoreleasepool { NSAlert *a = [NSAlert new]; a.messageText = @"Flugsimulator kann nicht starten"; a.informativeText = @(m); [a runModal]; } exit(1); }
bool platIsFullscreen() { return win.styleMask & NSWindowStyleMaskFullScreen; }
void platFullscreen(bool on) { if (on != platIsFullscreen()) [win toggleFullScreen:nil]; }
void platCursor(int k) { if (k == curKind || !win) return; if (curKind == 2) [NSCursor unhide]; if (k == 2) [NSCursor hide]; curKind = k; [win invalidateCursorRectsForView:win.contentView]; }
static void pointerTo(double x, double y) { NSView *v = win.contentView; const NSPoint p = [win convertPointToScreen:[v convertPoint:NSMakePoint(x, v.bounds.size.height - y) toView:nil]]; CGWarpMouseCursorPosition(CGPointMake(p.x, NSScreen.screens[0].frame.size.height - p.y)); }
bool platHold(bool on, double x, double y) { // the pointer stands still in the middle of the window, only its deltaX and deltaY go on
  if (!win || on == held) return win != nil; if (on && !win.isKeyWindow) return false; held = on; if (on) { const NSSize s = win.contentView.bounds.size; pointerTo(s.width / 2, s.height / 2); jump = true; [NSCursor hide]; } else { pointerTo(x, y); [NSCursor unhide]; } CGAssociateMouseAndMouseCursorPosition(!on); return true;
}
void platTitle(const char *t) { win.title = @(t); }
static NSString *dir() { return [NSSearchPathForDirectoriesInDomains(NSApplicationSupportDirectory, NSUserDomainMask, YES)[0] stringByAppendingPathComponent:@"Flugsimulator"]; }
std::string platLoad(const char *n) { @autoreleasepool { NSData *d = [NSData dataWithContentsOfFile:[dir() stringByAppendingPathComponent:@(n)]]; return d ? std::string((const char *)d.bytes, d.length) : std::string(); } }
void platSave(const char *n, const std::string &s) { if (testKeys.empty()) @autoreleasepool { [NSFileManager.defaultManager createDirectoryAtPath:[dir() stringByAppendingPathComponent:@(n)].stringByDeletingLastPathComponent withIntermediateDirectories:YES attributes:nil error:nil]; [[NSData dataWithBytes:s.data() length:s.size()] writeToFile:[dir() stringByAppendingPathComponent:@(n)] atomically:YES]; } }
// ---------------------------------------------------------------- plane files
void platDelete(const char *n) { @autoreleasepool { unlink([dir() stringByAppendingPathComponent:@(n)].fileSystemRepresentation); } }
std::vector<PlatFile> platPlanes() { std::vector<PlatFile> o; @autoreleasepool { NSString *app = NSBundle.mainBundle.bundlePath; if ([app.pathExtension isEqualToString:@"app"]) app = app.stringByDeletingLastPathComponent; for (NSString *p in @[[dir() stringByAppendingPathComponent:@"Flugzeuge"], [app stringByAppendingPathComponent:@"Flugzeuge"]]) for (NSString *n in [[NSFileManager.defaultManager contentsOfDirectoryAtPath:p error:nil] sortedArrayUsingSelector:@selector(localizedStandardCompare:)]) if ([n.pathExtension isEqualToString:@"flugzeug"] && o.size() < 40) { PlatFile f; if (readPlane([NSURL fileURLWithPath:[p stringByAppendingPathComponent:n]], f)) { bool dup = false; for (auto &q : o) dup |= q.name == f.name; if (!dup) o.push_back(f); } } } return o; }
bool platPick(PlatFile &f) { @autoreleasepool { NSOpenPanel *p = [NSOpenPanel openPanel]; p.message = @"Flugzeugdatei (.flugzeug) auswählen"; p.prompt = @"Laden"; const bool ok = [p runModal] == NSModalResponseOK && p.URL && readPlane(p.URL, f); [win makeKeyAndOrderFront:nil]; return ok; } }
std::string platExport(const std::vector<PlatFile> &f) { @autoreleasepool { NSOpenPanel *p = [NSOpenPanel openPanel]; p.message = @"Ordner für die Flugzeugdateien auswählen"; p.prompt = @"Hier sichern"; p.canChooseDirectories = YES; p.canChooseFiles = NO; p.canCreateDirectories = YES; const bool ok = [p runModal] == NSModalResponseOK && p.URL; [win makeKeyAndOrderFront:nil]; if (!ok) return {}; NSMutableArray *out = [NSMutableArray new]; for (auto &q : f) { NSURL *u = [p.URL URLByAppendingPathComponent:@(q.name.c_str())]; if ([[NSData dataWithBytes:q.text.data() length:q.text.size()] writeToURL:u options:NSDataWritingWithoutOverwriting error:nil]) [out addObject:u]; } if (out.count) [NSWorkspace.sharedWorkspace activateFileViewerSelectingURLs:out]; return out.count == f.size() ? std::to_string(out.count) + " Flugzeugdateien gesichert" : out.count ? "Einige Dateien gab es dort schon, sie wurden nicht überschrieben" : "Nichts gesichert: Die Dateien gibt es dort schon"; } }
// ---------------------------------------------------------------- sound, speech, gamepad
static void (*audioFn)(float *, int);
static OSStatus audioCb(void *, AudioUnitRenderActionFlags *, const AudioTimeStamp *, UInt32, UInt32 n, AudioBufferList *b) { audioFn((float *)b->mBuffers[0].mData, (int)n); for (UInt32 i = 1; i < b->mNumberBuffers; i++) memcpy(b->mBuffers[i].mData, b->mBuffers[0].mData, n * 4); return noErr; }
void platAudio(void (*fn)(float *, int)) { // without a sound device the game simply stays silent
  audioFn = fn; AudioComponentDescription d = {kAudioUnitType_Output, kAudioUnitSubType_DefaultOutput, kAudioUnitManufacturer_Apple, 0, 0}; AudioComponent c = AudioComponentFindNext(nullptr, &d); AudioUnit u; if (!c || AudioComponentInstanceNew(c, &u)) return; AudioStreamBasicDescription f = {48000, kAudioFormatLinearPCM, UInt32(kAudioFormatFlagsNativeFloatPacked) | UInt32(kAudioFormatFlagIsNonInterleaved), 4, 1, 4, 2, 32, 0};
  AURenderCallbackStruct r = {audioCb, nullptr}; if (AudioUnitSetProperty(u, kAudioUnitProperty_StreamFormat, kAudioUnitScope_Input, 0, &f, sizeof f) || AudioUnitSetProperty(u, kAudioUnitProperty_SetRenderCallback, kAudioUnitScope_Input, 0, &r, sizeof r) || AudioUnitInitialize(u) || AudioOutputUnitStart(u)) platLog("no sound output");
}
void platSpeak(const char *t, double vol) { @autoreleasepool { static AVSpeechSynthesizer *s; static AVSpeechSynthesisVoice *v; if (!s) { s = [AVSpeechSynthesizer new]; for (AVSpeechSynthesisVoice *q in AVSpeechSynthesisVoice.speechVoices) if ([q.language hasPrefix:@"en"]) { if (!v) v = q; for (NSString *n in @[@"Daniel", @"Alex", @"David", @"George"]) if ([q.name hasPrefix:n]) { v = q; goto found; } } found:; } if (!testKeys.empty()) platLog(v ? v.name.UTF8String : "no English voice"); if (!v) return; AVSpeechUtterance *u = [AVSpeechUtterance speechUtteranceWithString:@(t)]; u.voice = v; u.rate = .56; u.pitchMultiplier = .8; u.volume = (float)vol; [s speakUtterance:u]; } }
bool platGamepad(GamepadState &g) { GCExtendedGamepad *p = nil; for (GCController *c in GCController.controllers) if (c.extendedGamepad) { p = c.extendedGamepad; break; } if (!p) return false; g.lx = p.leftThumbstick.xAxis.value; g.ly = -p.leftThumbstick.yAxis.value; g.rx = p.rightThumbstick.xAxis.value; g.lt = p.leftTrigger.value; g.rt = p.rightTrigger.value; g.a = p.buttonA.isPressed; return true; }
void *platGL(const char *) { return nullptr; }

// The whole program stays in memory, so the stick it was started from can be pulled out while playing. Otherwise macOS fetches parts of the code from the file when they are first used.
static void holdInMemory() {
  const auto *h = &_mh_execute_header; intptr_t slide = 0; bool ok = true; for (int pass = 0; pass < 2; pass++) { const char *p = (const char *)(h + 1); for (uint32_t i = 0; i < h->ncmds; i++) { const auto *c = (const load_command *)p; p += c->cmdsize; if (c->cmd != LC_SEGMENT_64) continue; const auto *s = (const segment_command_64 *)c; if (!pass) { if (!strcmp(s->segname, SEG_TEXT)) slide = (intptr_t)h - (intptr_t)s->vmaddr; } else if (s->initprot && s->vmsize) ok &= !mlock((const void *)((intptr_t)s->vmaddr + slide), s->vmsize); } }
  if (!ok) platLog("the program could not be locked in memory"); chdir(NSHomeDirectory().fileSystemRepresentation);
}
int main(int argc, char **argv) {
  @autoreleasepool {
    platNow(); if (!appArgs(argc, argv)) return appExit; for (int i = 1; i + 1 < argc; i++) if (!strcmp(argv[i], "--out")) testOut = argv[i + 1]; else if (!strcmp(argv[i], "--keys")) { std::string k; for (const char *q = argv[i + 1];; q++) if (!*q || *q == ',') { if (!k.empty()) testKeys.push_back(k); k.clear(); if (!*q) break; } else k += *q; }
    NSOpenGLPixelFormatAttribute at[] = {NSOpenGLPFAOpenGLProfile, NSOpenGLProfileVersion4_1Core, NSOpenGLPFAAccelerated, NSOpenGLPFAColorSize, 24, NSOpenGLPFAAlphaSize, 8, NSOpenGLPFADoubleBuffer, 0};
    NSOpenGLPixelFormat *pf = [[NSOpenGLPixelFormat alloc] initWithAttributes:at]; ctx = pf ? [[NSOpenGLContext alloc] initWithFormat:pf shareContext:nil] : nil; if (!ctx) platFatal("Die Grafikkarte unterstützt OpenGL 4.1 nicht.");
    if (appHeadless) { [ctx makeCurrentContext]; appInit(); while (!quit) @autoreleasepool { appFrame(); glFinish(); } return appExit; }
    if (testKeys.empty()) holdInMemory(); [NSApplication sharedApplication]; NSApp.activationPolicy = NSApplicationActivationPolicyRegular; Del *del = [Del new]; NSApp.delegate = del;
    { unsigned long n = 0; const uint8_t *d = getsectiondata(&_mh_execute_header, "__TEXT", "__icon", &n); if (d) NSApp.applicationIconImage = [[NSImage alloc] initWithData:[NSData dataWithBytes:d length:n]]; } // single-file version: the icon is inside the program
    NSMenu *bar = [NSMenu new], *m = [NSMenu new]; NSMenuItem *it = [NSMenuItem new]; [bar addItem:it]; it.submenu = m;
    [[m addItemWithTitle:@"Vollbild" action:@selector(toggleFullScreen:) keyEquivalent:@"f"] setKeyEquivalentModifierMask:NSEventModifierFlagCommand | NSEventModifierFlagControl]; [m addItem:NSMenuItem.separatorItem];
    [m addItemWithTitle:@"Flugsimulator ausblenden" action:@selector(hide:) keyEquivalent:@"h"]; [m addItemWithTitle:@"Flugsimulator beenden" action:@selector(terminate:) keyEquivalent:@"q"]; NSApp.mainMenu = bar;
    NSRect sc = NSScreen.mainScreen.visibleFrame; double w = std::min(1440., sc.size.width * .9), h = std::min(w * .5625 + 40, sc.size.height * .9); if (!testKeys.empty()) { w = 1200; h = 760; }
    win = [[NSWindow alloc] initWithContentRect:NSMakeRect(0, 0, w, h) styleMask:NSWindowStyleMaskTitled | NSWindowStyleMaskClosable | NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable backing:NSBackingStoreBuffered defer:NO];
    win.releasedWhenClosed = NO; win.title = @"Flugsimulator"; win.delegate = del; win.acceptsMouseMovedEvents = YES; win.collectionBehavior = NSWindowCollectionBehaviorFullScreenPrimary; win.colorSpace = NSColorSpace.sRGBColorSpace; win.minSize = NSMakeSize(640, 400); win.backgroundColor = NSColor.blackColor;
    GLView *v = [GLView new]; v.wantsBestResolutionOpenGLSurface = YES; win.contentView = v; [win center]; [win makeKeyAndOrderFront:nil]; [win makeFirstResponder:v];
    [v registerForDraggedTypes:@[NSPasteboardTypeFileURL]]; ctx.view = v; [ctx makeCurrentContext]; GLint one = 1; [ctx setValues:&one forParameter:NSOpenGLContextParameterSwapInterval]; measure(); [ctx update];
    [NSApp finishLaunching]; [NSApp activateIgnoringOtherApps:YES]; pump(); appInit();
    while (!quit) @autoreleasepool { double t = platNow(); testStep(); pump(); if (quit) break; bool vis = win.occlusionState & NSWindowOcclusionStateVisible; frame(); double d = platNow() - t; if (!vis && d < .03) usleep(useconds_t((.03 - d) * 1e6)); else if (d < .003) usleep(useconds_t((.003 - d) * 1e6)); }
  }
  return appExit;
}
