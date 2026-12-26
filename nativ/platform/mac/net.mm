// macOS: WebSocket connection of the system (NSURLSessionWebSocketTask). Its answers arrive on another thread.
#import <Foundation/Foundation.h>
#include "../../core/platform.h"
#include <deque>
#include <mutex>
API_AVAILABLE(macos(10.15)) @interface Conn : NSObject <NSURLSessionWebSocketDelegate> {
@public std::mutex m; std::deque<std::string> in; std::string err; int state; NSURLSession *ses; NSURLSessionWebSocketTask *task; }
- (void)receive; - (void)fail:(const char *)e;
@end
@implementation Conn
- (void)fail:(const char *)e { std::lock_guard<std::mutex> g(m); if (state && err.empty()) err = e; state = 0; }
- (void)receive { __weak Conn *w = self; [task receiveMessageWithCompletionHandler:^(NSURLSessionWebSocketMessage *q, NSError *e) { Conn *s = w; if (!s) return; if (e || !q) return; /* the reason comes in didCompleteWithError */ NSData *d = q.type == NSURLSessionWebSocketMessageTypeData ? q.data : [q.string dataUsingEncoding:NSUTF8StringEncoding]; if (d) { std::lock_guard<std::mutex> g(s->m); s->in.emplace_back((const char *)d.bytes, d.length); } [s receive]; }]; }
- (void)URLSession:(NSURLSession *)s webSocketTask:(NSURLSessionWebSocketTask *)t didOpenWithProtocol:(NSString *)p { std::lock_guard<std::mutex> g(m); if (state) state = 2; }
- (void)URLSession:(NSURLSession *)s webSocketTask:(NSURLSessionWebSocketTask *)t didCloseWithCode:(NSURLSessionWebSocketCloseCode)c reason:(NSData *)r { [self fail:"Vom Server beendet"]; }
- (void)URLSession:(NSURLSession *)s task:(NSURLSessionTask *)t didCompleteWithError:(NSError *)e {
  const char *q = "Verbindung unterbrochen"; if (e && [e.domain isEqualToString:NSURLErrorDomain]) switch (e.code) { case NSURLErrorCannotFindHost: case NSURLErrorDNSLookupFailed: q = "Server nicht gefunden"; break; case NSURLErrorCannotConnectToHost: case NSURLErrorTimedOut: q = "Der Server antwortet nicht"; break; case NSURLErrorBadServerResponse: q = "Unter dieser Adresse läuft kein Flugsimulator-Server"; break; case NSURLErrorNotConnectedToInternet: q = "Keine Internetverbindung"; break; case NSURLErrorSecureConnectionFailed: case NSURLErrorServerCertificateUntrusted: case NSURLErrorServerCertificateHasBadDate: case NSURLErrorServerCertificateNotYetValid: case NSURLErrorServerCertificateHasUnknownRoot: q = "Das Zertifikat des Servers ist nicht gültig"; break; default: break; } [self fail:q];
}
@end
API_AVAILABLE(macos(10.15)) static Conn *cur;
void platNetOpen(const char *url) { @autoreleasepool { platNetClose(); Conn *c = [Conn new]; c->state = 1; cur = c; NSURL *u = [NSURL URLWithString:@(url)]; if (!u) { [c fail:"Die Adresse sieht nicht richtig aus"]; return; } NSURLSessionConfiguration *f = NSURLSessionConfiguration.ephemeralSessionConfiguration; f.timeoutIntervalForRequest = 15; c->ses = [NSURLSession sessionWithConfiguration:f delegate:c delegateQueue:nil]; c->task = [c->ses webSocketTaskWithURL:u]; [c->task resume]; [c receive]; } }
void platNetSend(const std::string &m) { @autoreleasepool { if (!platNetState()) return; [cur->task sendMessage:[[NSURLSessionWebSocketMessage alloc] initWithData:[NSData dataWithBytes:m.data() length:m.size()]] completionHandler:^(NSError *) {}]; } }
bool platNetPoll(std::string &m) { if (!cur) return false; std::lock_guard<std::mutex> g(cur->m); if (cur->in.empty()) return false; m = std::move(cur->in.front()); cur->in.pop_front(); return true; }
int platNetState() { if (!cur) return 0; std::lock_guard<std::mutex> g(cur->m); return cur->state; }
std::string platNetError() { if (!cur) return {}; std::lock_guard<std::mutex> g(cur->m); return cur->err; }
void platNetClose() { @autoreleasepool { if (!cur) return; Conn *c = cur; cur = nil; [c->task cancelWithCloseCode:NSURLSessionWebSocketCloseCodeNormalClosure reason:nil]; [c->ses finishTasksAndInvalidate]; } }
// ---------------------------------------------------------------- updates: the app is exchanged as a whole, the single file by renaming; the running program keeps the old file until it ends
#include <sys/stat.h>
#include <unistd.h>
namespace { std::mutex gm; std::string gd, ge; int gs = 0, gn = 0; size_t gmax = 0; NSURLSessionDataTask *gt; }
static bool isApp() { return [NSBundle.mainBundle.bundlePath.pathExtension isEqualToString:@"app"]; }
void platGet(const char *url, size_t max) { @autoreleasepool {
  int id; { std::lock_guard<std::mutex> g(gm); gs = 1; gd.clear(); ge.clear(); gmax = max; id = ++gn; } NSURLRequest *q = [NSURLRequest requestWithURL:[NSURL URLWithString:@(url)] cachePolicy:NSURLRequestReloadIgnoringLocalCacheData timeoutInterval:30];
  gt = [NSURLSession.sharedSession dataTaskWithRequest:q completionHandler:^(NSData *d, NSURLResponse *r, NSError *e) { std::lock_guard<std::mutex> g(gm); if (id != gn) return; const NSInteger c = [r isKindOfClass:NSHTTPURLResponse.class] ? ((NSHTTPURLResponse *)r).statusCode : 0; if (!e && c == 200 && d.length <= gmax) { gd.assign((const char *)d.bytes, d.length); gs = 2; } else { gs = 3; ge = e ? "Die Update-Seite ist nicht erreichbar." : c == 404 ? "Auf der Update-Seite liegt noch keine Version." : "Das Laden hat nicht geklappt."; } }]; [gt resume];
} }
int platGetPoll(std::string &d, std::string &err, size_t &got) { std::lock_guard<std::mutex> g(gm); got = gs == 1 ? size_t(gt.countOfBytesReceived) : gd.size(); const int s = gs; if (s == 2) d = std::move(gd); if (s == 3) err = ge; if (s > 1) gs = 0; return s; }
const char *platAsset() {
#ifdef __arm64__
  return isApp() ? "Flugsimulator-Mac.zip" : "Flugsimulator-Mac";
#else
  return "";
#endif
}
std::string platInstall(const std::string &d) { @autoreleasepool {
  NSString *p = isApp() ? NSBundle.mainBundle.bundlePath : NSBundle.mainBundle.executablePath; NSFileManager *fm = NSFileManager.defaultManager; const std::string no = "Das Programm lässt sich hier nicht ersetzen: "; NSError *e = nil;
  if (!isApp()) { NSString *t = [p stringByAppendingString:@".neu"]; if (![[NSData dataWithBytes:d.data() length:d.size()] writeToFile:t options:0 error:&e]) return no + e.localizedDescription.UTF8String; if (chmod(t.fileSystemRepresentation, 0755) || rename(t.fileSystemRepresentation, p.fileSystemRepresentation)) { unlink(t.fileSystemRepresentation); return no + p.UTF8String; } return {}; }
  NSURL *u = [NSURL fileURLWithPath:p], *dir = [fm URLForDirectory:NSItemReplacementDirectory inDomain:NSUserDomainMask appropriateForURL:u create:YES error:&e]; if (!dir) return no + e.localizedDescription.UTF8String; NSURL *z = [dir URLByAppendingPathComponent:@"neu.zip"]; if (![[NSData dataWithBytes:d.data() length:d.size()] writeToURL:z options:0 error:&e]) return no + e.localizedDescription.UTF8String;
  NSTask *t = [NSTask new]; t.executableURL = [NSURL fileURLWithPath:@"/usr/bin/ditto"]; t.arguments = @[@"-x", @"-k", z.path, dir.path]; if (![t launchAndReturnError:&e]) return no + e.localizedDescription.UTF8String; [t waitUntilExit]; NSURL *n = [dir URLByAppendingPathComponent:@"Flugsimulator.app"]; if (t.terminationStatus || ![fm isExecutableFileAtPath:[n.path stringByAppendingPathComponent:@"Contents/MacOS/Flugsimulator"]]) return "Die geladene Datei lässt sich nicht auspacken. Es wurde nichts verändert.";
  NSURL *o = nil; if (![fm replaceItemAtURL:u withItemAtURL:n backupItemName:nil options:0 resultingItemURL:&o error:&e]) return no + e.localizedDescription.UTF8String; return {};
} }
std::string platRestart() { @autoreleasepool { NSTask *t = [NSTask new]; NSError *e = nil; if (isApp()) { t.executableURL = [NSURL fileURLWithPath:@"/usr/bin/open"]; t.arguments = @[@"-n", NSBundle.mainBundle.bundlePath]; } else t.executableURL = [NSURL fileURLWithPath:NSBundle.mainBundle.executablePath]; if (![t launchAndReturnError:&e]) return "Der Neustart hat nicht geklappt. Bitte das Programm selbst neu starten."; return {}; } }
// ---------------------------------------------------------------- tiles of the map
namespace { struct Tiles { std::mutex m; std::deque<std::pair<int, std::pair<int, std::string>>> done; int gen = 0; } tiles; NSURLSession *tileSes; }
void platFetchStop() { @autoreleasepool { { std::lock_guard<std::mutex> g(tiles.m); tiles.gen++; tiles.done.clear(); } [tileSes invalidateAndCancel]; tileSes = nil; } }
void platFetch(int id, const char *url, size_t max) { @autoreleasepool {
  if (!tileSes) { NSURLSessionConfiguration *f = NSURLSessionConfiguration.ephemeralSessionConfiguration; /* writes nothing to the disk */ f.timeoutIntervalForRequest = 30; f.HTTPMaximumConnectionsPerHost = 6; f.URLCache = nil; tileSes = [NSURLSession sessionWithConfiguration:f]; } int gen; { std::lock_guard<std::mutex> g(tiles.m); gen = tiles.gen; } NSURL *u = [NSURL URLWithString:@(url)]; if (!u) { std::lock_guard<std::mutex> g(tiles.m); tiles.done.push_back({id, {0, {}}}); return; }
  [[tileSes dataTaskWithURL:u completionHandler:^(NSData *d, NSURLResponse *r, NSError *e) { const NSInteger c = !e && [r isKindOfClass:NSHTTPURLResponse.class] ? ((NSHTTPURLResponse *)r).statusCode : 0; std::string s; if (c == 200 && d.length <= max) s.assign((const char *)d.bytes, d.length); std::lock_guard<std::mutex> g(tiles.m); if (gen == tiles.gen) tiles.done.push_back({id, {c == 200 && d.length > max ? 0 : int(c), std::move(s)}}); }] resume];
} }
bool platFetched(int &id, std::string &d, int &st) { std::lock_guard<std::mutex> g(tiles.m); if (tiles.done.empty()) return false; id = tiles.done.front().first; st = tiles.done.front().second.first; d = std::move(tiles.done.front().second.second); tiles.done.pop_front(); return true; }
