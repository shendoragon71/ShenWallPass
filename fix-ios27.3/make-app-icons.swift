import Foundation
import CoreImage
import CoreGraphics
import ImageIO

let args = CommandLine.arguments
guard args.count > 1 else { fatalError("assets path missing") }
let assets = URL(fileURLWithPath: args[1])
let fm = FileManager.default
let appIconURL = assets.appendingPathComponent("AppIcon.appiconset/AppIcon.png")
// The original red icon is preserved as the Classic alternate and is the hue source for the other colour icons.
let classicDir = assets.appendingPathComponent("AppIconClassic.appiconset")
if !fm.fileExists(atPath: classicDir.appendingPathComponent("Contents.json").path) {
    try? fm.createDirectory(at: classicDir, withIntermediateDirectories: true)
    let contents = "{\"images\":[{\"filename\":\"AppIcon.png\",\"idiom\":\"universal\",\"platform\":\"ios\",\"size\":\"1024x1024\"}],\"info\":{\"author\":\"xcode\",\"version\":1}}"
    try? contents.write(to: classicDir.appendingPathComponent("Contents.json"), atomically: true, encoding: .utf8)
}
let classicURL = classicDir.appendingPathComponent("AppIcon.png")
if !fm.fileExists(atPath: classicURL.path), fm.fileExists(atPath: appIconURL.path) {
    try? fm.copyItem(at: appIconURL, to: classicURL)
}
// Astra is the primary icon: when its artwork is supplied, install it into AppIcon and the AppIconAstra alternate.
var astraSource = assets.appendingPathComponent("AppIconAstraSource.png")
let repoAstra = URL(fileURLWithPath: fm.currentDirectoryPath).appendingPathComponent("../../fix-ios27.3/AppIconAstra.png")
if !fm.fileExists(atPath: astraSource.path), fm.fileExists(atPath: repoAstra.path) {
    astraSource = repoAstra
}
if !fm.fileExists(atPath: astraSource.path), let remote = URL(string: "https://pomf2.lain.la/f/mtpue5pt.png"), let data = try? Data(contentsOf: remote), data.count > 100000 {
    try? data.write(to: astraSource)
}
if fm.fileExists(atPath: astraSource.path) {
    try? fm.copyItem(at: astraSource, to: appIconURL)
    let astraDir = assets.appendingPathComponent("AppIconAstra.appiconset")
    try? fm.createDirectory(at: astraDir, withIntermediateDirectories: true)
    try? fm.copyItem(at: astraSource, to: astraDir.appendingPathComponent("AppIcon.png"))
}
guard let base = CIImage(contentsOf: classicURL) else { fatalError("source AppIconClassic.png not found") }
let primaryURL = appIconURL
guard let primary = CIImage(contentsOf: primaryURL) else { fatalError("source AppIcon.png not found") }
let context = CIContext(options: nil)

func writePNG(_ image: CGImage, _ url: URL) {
    guard let dest = CGImageDestinationCreateWithURL(url as CFURL, "public.png" as CFString, 1, nil) else {
        fatalError("cannot create PNG destination: \(url.path)")
    }
    CGImageDestinationAddImage(dest, image, nil)
    if !CGImageDestinationFinalize(dest) { fatalError("cannot write \(url.path)") }
}

func scaled(_ image: CGImage, side: Int) -> CGImage {
    guard let ctx = CGContext(data: nil, width: side, height: side, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else {
        fatalError("cannot create preview context")
    }
    ctx.interpolationQuality = .high
    ctx.draw(image, in: CGRect(x: 0, y: 0, width: side, height: side))
    guard let result = ctx.makeImage() else { fatalError("cannot render preview") }
    return result
}

guard let original = context.createCGImage(base, from: base.extent) else { fatalError("cannot decode classic icon") }
writePNG(scaled(original, side: 240), assets.appendingPathComponent("AppIconPreviewClassic.imageset/AppIconPreviewClassic.png"))

guard let primaryCG = context.createCGImage(primary, from: primary.extent) else { fatalError("cannot decode primary icon") }
writePNG(scaled(primaryCG, side: 240), assets.appendingPathComponent("AppIconPreviewAstra.imageset/AppIconPreviewAstra.png"))

let jobs: [(String, String, Double)] = [
    ("AppIconCrimson", "AppIconPreviewCrimson", -17.0),
    ("AppIconPurple", "AppIconPreviewPurple", -86.0),
    ("AppIconOrange", "AppIconPreviewOrange", 23.0),
    ("AppIconEmerald", "AppIconPreviewEmerald", 150.0),
    ("AppIconTurquoise", "AppIconPreviewTurquoise", 185.0),
    ("AppIconYellow", "AppIconPreviewYellow", 60.0)
]
let clamped = base.clampedToExtent().cropped(to: base.extent)
for (iconName, previewName, degrees) in jobs {
    let filter = CIFilter(name: "CIHueAdjust")!
    filter.setValue(clamped, forKey: kCIInputImageKey)
    filter.setValue(CGFloat(degrees) * .pi / 180.0, forKey: kCIInputAngleKey)
    guard let output = filter.outputImage?.cropped(to: base.extent),
          let cg = context.createCGImage(output, from: base.extent) else { fatalError("hue adjust failed for \(iconName)") }
    writePNG(cg, assets.appendingPathComponent("\(iconName).appiconset/AppIcon.png"))
    writePNG(scaled(cg, side: 240), assets.appendingPathComponent("\(previewName).imageset/\(previewName).png"))
    print("Generated \(iconName)")
}

// Generates the milky, iridescent moonstone texture used behind Astra surfaces.
func generateMoonstone(_ output: URL) {
    let side = 640
    let rect = CGRect(x: 0, y: 0, width: side, height: side)
    let space = CGColorSpaceCreateDeviceRGB()
    guard let ctx = CGContext(data: nil, width: side, height: side, bitsPerComponent: 8, bytesPerRow: 0, space: space, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else {
        fatalError("cannot create moonstone context")
    }
    ctx.setFillColor(CGColor(red: 0.925, green: 0.935, blue: 0.965, alpha: 1))
    ctx.fill(rect)
    var state: UInt64 = 0x9E3779B97F4A7C15
    func rnd() -> CGFloat {
        state = state &* 6364136223846793005 &+ 1442695040888963407
        return CGFloat((state >> 33) & 0xFFFFFF) / CGFloat(0xFFFFFF)
    }
    func blob(_ x: CGFloat, _ y: CGFloat, _ radius: CGFloat, _ r: CGFloat, _ g: CGFloat, _ b: CGFloat, _ alpha: CGFloat) {
        let colors = [CGColor(red: r, green: g, blue: b, alpha: alpha), CGColor(red: r, green: g, blue: b, alpha: 0)] as CFArray
        guard let gradient = CGGradient(colorsSpace: space, colors: colors, locations: [CGFloat(0), CGFloat(1)]) else { return }
        let center = CGPoint(x: x, y: y)
        ctx.drawRadialGradient(gradient, startCenter: center, startRadius: 0, endCenter: center, endRadius: radius, options: [])
    }
    let tints: [(CGFloat, CGFloat, CGFloat)] = [
        (0.55, 0.78, 1.00), (0.62, 0.95, 0.92), (0.86, 0.74, 1.00),
        (1.00, 0.82, 0.96), (0.50, 0.86, 1.00), (0.78, 0.90, 0.98)
    ]
    // Soft adularescent clouds.
    for i in 0..<78 {
        let tint = tints[i % tints.count]
        let angle = rnd() * 6.2832
        let distance = rnd() * 330
        let x = 320 + cos(angle) * distance
        let y = 320 + sin(angle) * distance * 0.85
        let radius = 55 + rnd() * 185
        blob(x, y, radius, tint.0, tint.1, tint.2, 0.16 + rnd() * 0.16)
    }
    // Milky white body.
    for _ in 0..<40 {
        let x = rnd() * 640
        let y = rnd() * 640
        blob(x, y, 45 + rnd() * 130, 1, 1, 1, 0.16 + rnd() * 0.18)
    }
    // Cool mineral shadows.
    for _ in 0..<20 {
        let x = rnd() * 640
        let y = rnd() * 640
        blob(x, y, 30 + rnd() * 90, 0.50, 0.56, 0.70, 0.06 + rnd() * 0.08)
    }
    // Delicate fracture veins.
    for i in 0..<46 {
        let sx = rnd() * 640
        let sy = rnd() * 640
        let long = 90 + rnd() * 300
        let angle = rnd() * 6.2832
        let ex = sx + cos(angle) * long
        let ey = sy + sin(angle) * long
        let cx1 = sx + (rnd() - 0.5) * 220
        let cy1 = sy + (rnd() - 0.5) * 220
        let cx2 = ex + (rnd() - 0.5) * 220
        let cy2 = ey + (rnd() - 0.5) * 220
        ctx.setLineCap(.round)
        ctx.setStrokeColor(CGColor(red: 0.68, green: 0.72, blue: 0.82, alpha: 0.10 + rnd() * 0.10))
        ctx.setLineWidth(0.5 + rnd() * 1.3)
        ctx.move(to: CGPoint(x: sx, y: sy))
        ctx.addCurve(to: CGPoint(x: ex, y: ey), control1: CGPoint(x: cx1, y: cy1), control2: CGPoint(x: cx2, y: cy2))
        ctx.strokePath()
        if i % 2 == 0 {
            ctx.setStrokeColor(CGColor(red: 1, green: 1, blue: 1, alpha: 0.28))
            ctx.setLineWidth(0.4 + rnd() * 0.7)
            ctx.move(to: CGPoint(x: sx + 1.4, y: sy + 1.2))
            ctx.addCurve(to: CGPoint(x: ex + 1.4, y: ey + 1.2), control1: CGPoint(x: cx1 + 1.4, y: cy1 + 1.2), control2: CGPoint(x: cx2 + 1.4, y: cy2 + 1.2))
            ctx.strokePath()
        }
    }
    // Fine crystalline sparkle.
    for i in 0..<620 {
        let x = rnd() * 640
        let y = rnd() * 640
        let d = 0.7 + rnd() * 2.2
        let alpha = 0.18 + rnd() * 0.45
        let bright = i % 3 == 0
        ctx.setFillColor(CGColor(red: bright ? 1 : 0.72, green: bright ? 1 : 0.78, blue: 1, alpha: alpha))
        ctx.fillEllipse(in: CGRect(x: x, y: y, width: d, height: d))
    }
    // Pearl sheen from the top-left.
    blob(120, 520, 300, 1, 1, 1, 0.34)
    guard let image = ctx.makeImage() else { fatalError("cannot render moonstone image") }
    guard let dest = CGImageDestinationCreateWithURL(output as CFURL, "public.jpeg" as CFString, 1, nil) else {
        fatalError("cannot create moonstone destination")
    }
    let options = [kCGImageDestinationLossyCompressionQuality: 0.82] as CFDictionary
    CGImageDestinationAddImage(dest, image, options)
    if !CGImageDestinationFinalize(dest) { fatalError("cannot write moonstone texture") }
}

let moonstoneOutput = assets.appendingPathComponent("MoonstoneTexture.imageset/MoonstoneTexture.jpg")
if let remote = URL(string: "https://pomf2.lain.la/f/bk933m7o.jpg"), let data = try? Data(contentsOf: remote), data.count > 5000 {
    try? data.write(to: moonstoneOutput)
} else {
    generateMoonstone(moonstoneOutput)
}
