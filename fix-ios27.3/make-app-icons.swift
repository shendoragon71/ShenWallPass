import Foundation
import CoreImage
import CoreGraphics
import ImageIO

let args = CommandLine.arguments
guard args.count > 1 else { fatalError("assets path missing") }
let assets = URL(fileURLWithPath: args[1])
let sourceURL = assets.appendingPathComponent("AppIcon.appiconset/AppIcon.png")
guard let base = CIImage(contentsOf: sourceURL) else { fatalError("source AppIcon.png not found") }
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


func astroIcon(side: Int) -> CGImage {
    let s = CGFloat(side)
    let space = CGColorSpaceCreateDeviceRGB()
    guard let ctx = CGContext(data: nil, width: side, height: side, bitsPerComponent: 8, bytesPerRow: 0, space: space, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else {
        fatalError("cannot create astro context")
    }
    let bg = CGGradient(colorsSpace: space, colors: [
        CGColor(red: 0.06, green: 0.11, blue: 0.34, alpha: 1),
        CGColor(red: 0.01, green: 0.01, blue: 0.06, alpha: 1)
    ] as CFArray, locations: [0, 1])!
    ctx.drawRadialGradient(bg, startCenter: CGPoint(x: s * 0.3, y: s * 0.8), startRadius: 0, endCenter: CGPoint(x: s * 0.5, y: s * 0.5), endRadius: s * 0.95, options: [.drawsAfterEndLocation])
    let unit = s / 1024.0
    for i in 0..<130 {
        let fx = CGFloat((i * 73 + 17) % 1000) / 1000.0
        let fy = CGFloat((i * 37 + 11) % 1000) / 1000.0
        var r = CGFloat(1 + (i % 3)) * unit * 0.9
        if i % 11 == 0 { r += unit * 1.3 }
        ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: i % 4 == 0 ? 0.85 : 0.4))
        ctx.fillEllipse(in: CGRect(x: fx * s - r, y: fy * s - r, width: r * 2, height: r * 2))
    }
    let moonC = CGPoint(x: s * 0.5, y: s * 0.5)
    let mr = s * 0.27
    let glow = CGGradient(colorsSpace: space, colors: [
        CGColor(red: 0.45, green: 0.85, blue: 1, alpha: 0.6),
        CGColor(red: 0.75, green: 0.65, blue: 1, alpha: 0.22),
        CGColor(red: 0.2, green: 0.3, blue: 0.8, alpha: 0)
    ] as CFArray, locations: [0, 0.55, 1])!
    ctx.drawRadialGradient(glow, startCenter: moonC, startRadius: mr * 0.6, endCenter: moonC, endRadius: mr * 1.95, options: [])
    ctx.saveGState()
    ctx.setStrokeColor(CGColor(red: 0.6, green: 0.92, blue: 1, alpha: 0.6))
    ctx.setLineWidth(s * 0.012)
    ctx.translateBy(x: moonC.x, y: moonC.y)
    ctx.rotate(by: -0.45)
    ctx.strokeEllipse(in: CGRect(x: -mr * 1.8, y: -mr * 0.42, width: mr * 3.6, height: mr * 0.84))
    ctx.restoreGState()
    ctx.saveGState()
    ctx.addEllipse(in: CGRect(x: moonC.x - mr, y: moonC.y - mr, width: mr * 2, height: mr * 2))
    ctx.clip()
    let pearl = CGGradient(colorsSpace: space, colors: [
        CGColor(red: 1, green: 1, blue: 1, alpha: 1),
        CGColor(red: 0.94, green: 0.97, blue: 1, alpha: 1),
        CGColor(red: 0.76, green: 0.86, blue: 1, alpha: 1),
        CGColor(red: 0.40, green: 0.52, blue: 0.92, alpha: 1)
    ] as CFArray, locations: [0, 0.35, 0.74, 1])!
    ctx.drawRadialGradient(pearl, startCenter: CGPoint(x: moonC.x - mr * 0.35, y: moonC.y + mr * 0.38), startRadius: mr * 0.05, endCenter: moonC, endRadius: mr * 1.3, options: [.drawsAfterEndLocation])
    ctx.restoreGState()
    ctx.setStrokeColor(CGColor(red: 0.88, green: 0.97, blue: 1, alpha: 0.9))
    ctx.setLineWidth(s * 0.009)
    ctx.strokeEllipse(in: CGRect(x: moonC.x - mr, y: moonC.y - mr, width: mr * 2, height: mr * 2))
    guard let image = ctx.makeImage() else { fatalError("cannot render astro icon") }
    return image
}

guard let original = context.createCGImage(base, from: base.extent) else { fatalError("cannot decode primary icon") }
writePNG(scaled(original, side: 240), assets.appendingPathComponent("AppIconPreviewClassic.imageset/AppIconPreviewClassic.png"))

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

let astro = astroIcon(side: 1024)
writePNG(astro, assets.appendingPathComponent("AppIconAstro.appiconset/AppIcon.png"))
writePNG(scaled(astro, side: 240), assets.appendingPathComponent("AppIconPreviewAstro.imageset/AppIconPreviewAstro.png"))
print("Generated AppIconAstro")
