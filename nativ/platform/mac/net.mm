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
