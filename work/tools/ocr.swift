import Foundation
import Vision
import CoreGraphics
import ImageIO

// usage: ocr <input.png> <output.json> [tile=1800] [overlap=260] [rotations=0,90,270] [scale=1.0]
// Emits text lines + words with bounding boxes in FULL-PAGE pixel coords (origin top-left).

struct Word: Codable { let t: String; let x: Int; let y: Int; let w: Int; let h: Int }
struct Line: Codable { let t: String; let x: Int; let y: Int; let w: Int; let h: Int; let rot: Int; let conf: Float; let words: [Word] }
struct Out: Codable { let width: Int; let height: Int; let lines: [Line] }

let args = CommandLine.arguments
guard args.count >= 3 else { print("usage"); exit(1) }
let inPath = args[1], outPath = args[2]
let tile = args.count > 3 ? Int(args[3])! : 1800
let overlap = args.count > 4 ? Int(args[4])! : 260
let rots = args.count > 5 ? args[5].split(separator: ",").map { Int($0)! } : [0]
let scale = args.count > 6 ? Double(args[6])! : 1.0

guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: inPath) as CFURL, nil),
      let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("cannot load"); exit(2) }
let W = img.width, H = img.height

func render(_ tileImg: CGImage, rot: Int, scale: Double) -> CGImage {
    let tw = Double(tileImg.width) * scale, th = Double(tileImg.height) * scale
    let (cw, ch) = (rot == 0) ? (tw, th) : (th, tw)
    let ctx = CGContext(data: nil, width: Int(cw.rounded()), height: Int(ch.rounded()), bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
    ctx.setFillColor(gray: 1, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: cw, height: ch))
    ctx.interpolationQuality = .high
    // CG origin bottom-left. rot = degrees the CONTENT is rotated clockwise (as seen on screen).
    if rot == 90 { ctx.translateBy(x: 0, y: ch); ctx.rotate(by: -.pi/2) }
    else if rot == 270 { ctx.translateBy(x: cw, y: 0); ctx.rotate(by: .pi/2) }
    ctx.draw(tileImg, in: CGRect(x: 0, y: 0, width: tw, height: th))
    return ctx.makeImage()!
}

// map a normalized Vision rect (origin bottom-left, in rotated canvas) back to tile px (origin top-left, unrotated, unscaled)
func mapBack(_ r: CGRect, rot: Int, tw: Int, th: Int) -> (Int, Int, Int, Int) {
    // canvas dims (unscaled units)
    let cw = Double(rot == 0 ? tw : th), ch = Double(rot == 0 ? th : tw)
    // rect in canvas px with top-left origin
    let cx0 = Double(r.minX) * cw, cx1 = Double(r.maxX) * cw
    let cy0 = (1 - Double(r.maxY)) * ch, cy1 = (1 - Double(r.minY)) * ch
    var x0 = 0.0, y0 = 0.0, x1 = 0.0, y1 = 0.0
    if rot == 0 { x0 = cx0; x1 = cx1; y0 = cy0; y1 = cy1 }
    else if rot == 90 {
        // content rotated 90 CW: original (x,y) -> canvas (th - y, x)  => x = cy, y = th - cx
        x0 = cy0; x1 = cy1; y0 = Double(th) - cx1; y1 = Double(th) - cx0
    } else {
        // content rotated 90 CCW: original (x,y) -> canvas (y, tw - x) => x = tw - cy, y = cx
        x0 = Double(tw) - cy1; x1 = Double(tw) - cy0; y0 = cx0; y1 = cx1
    }
    return (Int(x0.rounded()), Int(y0.rounded()), Int((x1 - x0).rounded()), Int((y1 - y0).rounded()))
}

var lines: [Line] = []
let step = tile - overlap
var ys: [Int] = []; var y = 0
while true { ys.append(min(y, max(0, H - tile))); if y + tile >= H { break }; y += step }
var xs: [Int] = []; var x = 0
while true { xs.append(min(x, max(0, W - tile))); if x + tile >= W { break }; x += step }
ys = Array(Set(ys)).sorted(); xs = Array(Set(xs)).sorted()

for ty in ys { for tx in xs {
    let tw = min(tile, W - tx), th = min(tile, H - ty)
    guard let t = img.cropping(to: CGRect(x: tx, y: ty, width: tw, height: th)) else { continue }
    for rot in rots {
        let canvas = render(t, rot: rot, scale: scale)
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = false
        req.recognitionLanguages = ["en-US"]
        req.minimumTextHeight = 0.004
        let handler = VNImageRequestHandler(cgImage: canvas, options: [:])
        do { try handler.perform([req]) } catch { continue }
        for obs in (req.results ?? []) {
            guard let cand = obs.topCandidates(1).first else { continue }
            let s = cand.string
            let (lx, ly, lw, lh) = mapBack(obs.boundingBox, rot: rot, tw: tw, th: th)
            var words: [Word] = []
            var idx = s.startIndex
            while idx < s.endIndex {
                while idx < s.endIndex && s[idx] == " " { idx = s.index(after: idx) }
                if idx >= s.endIndex { break }
                var end = idx
                while end < s.endIndex && s[end] != " " { end = s.index(after: end) }
                if let box = try? cand.boundingBox(for: idx..<end) {
                    let (wx, wy, ww, wh) = mapBack(box.boundingBox, rot: rot, tw: tw, th: th)
                    words.append(Word(t: String(s[idx..<end]), x: wx + tx, y: wy + ty, w: ww, h: wh))
                }
                idx = end
            }
            lines.append(Line(t: s, x: lx + tx, y: ly + ty, w: lw, h: lh, rot: rot, conf: cand.confidence, words: words))
        }
    }
}}
let enc = JSONEncoder()
let data = try! enc.encode(Out(width: W, height: H, lines: lines))
try! data.write(to: URL(fileURLWithPath: outPath))
print("\(inPath): \(lines.count) lines")
