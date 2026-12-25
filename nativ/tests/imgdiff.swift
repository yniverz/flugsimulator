// imgdiff <dir with ref/ and nat/> <views.txt> [names...]: difference per view (0..255), writes sheets (original | native | difference x6)
import Foundation
import CoreGraphics
import ImageIO
let d = CommandLine.arguments[1], names = try! String(contentsOfFile: CommandLine.arguments[2], encoding: .utf8).split(separator: "\n").map { String($0.split(separator: " ")[0]) }, only = Set(CommandLine.arguments.dropFirst(3)), sp = CGColorSpaceCreateDeviceRGB(), fmt = CGImageAlphaInfo.noneSkipLast.rawValue
func load(_ p: String) -> (Int, Int, [UInt8])? { guard let s = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil), let i = CGImageSourceCreateImageAtIndex(s, 0, nil) else { return nil }; let w = i.width, h = i.height; var b = [UInt8](repeating: 0, count: w * h * 4); let c = CGContext(data: &b, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: i.colorSpace ?? sp, bitmapInfo: fmt)!; c.draw(i, in: CGRect(x: 0, y: 0, width: w, height: h)); return (w, h, b) }
func img(_ b: [UInt8], _ w: Int, _ h: Int) -> CGImage { CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: w * 4, space: sp, bitmapInfo: CGBitmapInfo(rawValue: fmt), provider: CGDataProvider(data: Data(b) as CFData)!, decode: nil, shouldInterpolate: true, intent: .defaultIntent)! }
var rows: [[CGImage]] = []
for n in names where only.isEmpty || only.contains(n) {
  guard let (w, h, a) = load("\(d)/ref/\(n).png"), let (w2, h2, b) = load("\(d)/nat/\(n).png") else { print(n, "missing"); continue }; if w != w2 || h != h2 { print(n, "size differs"); continue }
  var hist = [Int](repeating: 0, count: 256), x = [UInt8](repeating: 255, count: a.count), sum = 0; for i in stride(from: 0, to: a.count, by: 4) { var m = 0; for k in 0..<3 { let e = abs(Int(a[i + k]) - Int(b[i + k])); m = max(m, e); x[i + k] = UInt8(min(255, e * 6)) }; hist[m] += 1; sum += m }
  let t = w * h; var acc = 0, p99 = 0; for i in 0..<256 { acc += hist[i]; if acc >= t * 99 / 100 { p99 = i; break } }; let big = hist[9...].reduce(0, +)
  print(n.padding(toLength: 10, withPad: " ", startingAt: 0), String(format: "mean %5.2f  p99 %3d  over 8: %5.2f %%", Double(sum) / Double(t), p99, 100 * Double(big) / Double(t))); rows.append([img(a, w, h), img(b, w, h), img(x, w, h)])
}
let W = 560, H = 354; for (p, s) in stride(from: 0, to: rows.count, by: 4).enumerated() { let r = Array(rows[s..<min(s + 4, rows.count)]), c = CGContext(data: nil, width: W * 3, height: H * r.count, bitsPerComponent: 8, bytesPerRow: 0, space: sp, bitmapInfo: fmt)!; c.interpolationQuality = .high; for (i, q) in r.enumerated() { for (k, m) in q.enumerated() { c.draw(m, in: CGRect(x: k * W, y: H * (r.count - 1 - i), width: W, height: H)) } }; let o = CGImageDestinationCreateWithURL(URL(fileURLWithPath: "\(d)/sheet\(p + 1).png") as CFURL, "public.png" as CFString, 1, nil)!; CGImageDestinationAddImage(o, c.makeImage()!, nil); CGImageDestinationFinalize(o) }
