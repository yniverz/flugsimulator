// swift tools/icon.swift <outdir> : draws the icon in all sizes (PNG). The finished files are kept in platform/, the build does not need this tool.
import AppKit
func C(_ h: Int, _ a: CGFloat = 1) -> CGColor { CGColor(srgbRed: CGFloat(h >> 16 & 255) / 255, green: CGFloat(h >> 8 & 255) / 255, blue: CGFloat(h & 255) / 255, alpha: a) }
func draw(_ px: Int) -> Data {
    let cs = CGColorSpace(name: CGColorSpace.sRGB)!, g = CGContext(data: nil, width: px, height: px, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!; let k = CGFloat(px) / 1024; g.scaleBy(x: k, y: k)
    func grad(_ c: [CGColor], _ l: [CGFloat], _ a: CGPoint, _ b: CGPoint) { g.drawLinearGradient(CGGradient(colorsSpace: cs, colors: c as CFArray, locations: l)!, start: a, end: b, options: [.drawsBeforeStartLocation, .drawsAfterEndLocation]) }
    let box = CGPath(roundedRect: CGRect(x: 100, y: 100, width: 824, height: 824), cornerWidth: 186, cornerHeight: 186, transform: nil)
    g.saveGState(); g.addPath(box); g.clip()
    grad([C(0x12304f), C(0x2f6ea5), C(0xf2b26b), C(0xff8a3c)], [0, 0.45, 0.86, 1], CGPoint(x: 512, y: 924), CGPoint(x: 512, y: 300))
    g.saveGState(); g.addEllipse(in: CGRect(x: -500, y: -1200, width: 2024, height: 1540)); g.clip(); grad([C(0x1d4a56), C(0x0c2230)], [0, 1], CGPoint(x: 512, y: 340), CGPoint(x: 512, y: 90)); g.restoreGState()
    g.saveGState(); g.translateBy(x: 530, y: 535); g.rotate(by: -.pi / 4)
    for x: CGFloat in [-104, 104] { g.saveGState(); g.addRect(CGRect(x: x - 13, y: -900, width: 26, height: 850)); g.clip(); grad([C(0xffffff, 0.75), C(0xffffff, 0)], [0, 1], CGPoint(x: 0, y: -90), CGPoint(x: 0, y: -640)); g.restoreGState() }
    g.setShadow(offset: CGSize(width: 0, height: -14 * k), blur: 34 * k, color: C(0x04101c, 0.55)); g.beginTransparencyLayer(auxiliaryInfo: nil)
    func half(_ p: [(CGFloat, CGFloat)]) { for s: CGFloat in [-1, 1] { g.beginPath(); for (i, q) in p.enumerated() { let P = CGPoint(x: q.0 * s, y: q.1); if i == 0 { g.move(to: P) } else { g.addLine(to: P) } }; g.closePath(); g.fillPath() } }
    g.setFillColor(C(0xdfe8ee)); half([(20, 96), (330, -96), (340, -128), (322, -134), (120, -62), (20, -52)]); half([(8, -226), (120, -300), (120, -326), (8, -296)])
    g.setFillColor(C(0xff9d2e)); half([(318, -88), (336, -99), (344, -140), (330, -138)]); g.setFillColor(C(0xb9c7d2)); for s: CGFloat in [-1, 1] { g.addPath(CGPath(roundedRect: CGRect(x: s * 112 - 21, y: -22, width: 42, height: 92), cornerWidth: 18, cornerHeight: 18, transform: nil)) }; g.fillPath()
    let f = CGMutablePath(); f.move(to: CGPoint(x: 0, y: 336)); f.addCurve(to: CGPoint(x: 40, y: 236), control1: CGPoint(x: 24, y: 332), control2: CGPoint(x: 40, y: 286)); f.addLine(to: CGPoint(x: 40, y: -150)); f.addCurve(to: CGPoint(x: 0, y: -346), control1: CGPoint(x: 40, y: -230), control2: CGPoint(x: 14, y: -318)); f.addCurve(to: CGPoint(x: -40, y: -150), control1: CGPoint(x: -14, y: -318), control2: CGPoint(x: -40, y: -230)); f.addLine(to: CGPoint(x: -40, y: 236)); f.addCurve(to: CGPoint(x: 0, y: 336), control1: CGPoint(x: -40, y: 286), control2: CGPoint(x: -24, y: 332))
    g.saveGState(); g.addPath(f); g.clip(); grad([C(0xffffff), C(0xffffff), C(0xc3d0da)], [0, 0.55, 1], CGPoint(x: -40, y: 0), CGPoint(x: 40, y: 0)); g.setFillColor(C(0x17395f)); g.fill(CGRect(x: -60, y: -400, width: 120, height: 190)); g.setFillColor(C(0xff9d2e)); g.fill(CGRect(x: -60, y: -224, width: 120, height: 20)); g.setFillColor(C(0x17395f)); g.addPath(CGPath(roundedRect: CGRect(x: -23, y: 262, width: 46, height: 24), cornerWidth: 10, cornerHeight: 10, transform: nil)); g.fillPath(); g.restoreGState()
    g.setFillColor(C(0xff9d2e)); g.addPath(CGPath(roundedRect: CGRect(x: -6, y: -350, width: 12, height: 130), cornerWidth: 6, cornerHeight: 6, transform: nil)); g.fillPath(); g.endTransparencyLayer(); g.restoreGState(); g.restoreGState()
    return NSBitmapImageRep(cgImage: g.makeImage()!).representation(using: .png, properties: [:])!
}
let o = CommandLine.arguments[1]; for n in [16, 32, 48, 64, 128, 256, 512, 1024] { try! draw(n).write(to: URL(fileURLWithPath: "\(o)/\(n).png")) }
