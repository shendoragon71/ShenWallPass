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

guard let original = context.createCGImage(base, from: base.extent) else { fatalError("cannot decode primary icon") }
writePNG(scaled(original, side: 240), assets.appendingPathComponent("AppIconPreviewClassic.imageset/AppIconPreviewClassic.png"))

let jobs: [(String, String, Double)] = [
    ("AppIconCrimson", "AppIconPreviewCrimson", -17.0),
    ("AppIconPurple", "AppIconPreviewPurple", -86.0),
    ("AppIconOrange", "AppIconPreviewOrange", 23.0),
    ("AppIconEmerald", "AppIconPreviewEmerald", 150.0),
    ("AppIconTurquoise", "AppIconPreviewTurquoise", 185.0),
    ("AppIconYellow", "AppIconPreviewYellow", 60.0),
    ("AppIconAstra", "AppIconPreviewAstra", 200.0)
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
