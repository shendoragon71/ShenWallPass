import Foundation
import CoreImage
import CoreGraphics
import ImageIO

let args = CommandLine.arguments
guard args.count > 1 else { fatalError("assets path missing") }
let assets = URL(fileURLWithPath: args[1])
let astraURL = assets.appendingPathComponent("AppIcon.appiconset/AppIcon.png")
let classicURL = assets.appendingPathComponent("AppIconClassic.appiconset/AppIcon.png")
guard let astraBase = CIImage(contentsOf: astraURL) else { fatalError("source AppIcon.png not found") }
guard let classicBase = CIImage(contentsOf: classicURL) else { fatalError("source AppIconClassic.png not found") }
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

// Default icon: Astra (the white pearl moonstone icon).
guard let astraOriginal = context.createCGImage(astraBase, from: astraBase.extent) else { fatalError("cannot decode primary icon") }
writePNG(scaled(astraOriginal, side: 240), assets.appendingPathComponent("AppIconPreviewAstra.imageset/AppIconPreviewAstra.png"))
if args.count > 2 {
    writePNG(scaled(astraOriginal, side: 4096), URL(fileURLWithPath: args[2]))
    print("Generated 4K Astra icon")
}

// Alternate classic icon and the hue-shifted colour icons keep the old artwork.
guard let classicOriginal = context.createCGImage(classicBase, from: classicBase.extent) else { fatalError("cannot decode classic icon") }
writePNG(scaled(classicOriginal, side: 240), assets.appendingPathComponent("AppIconPreviewClassic.imageset/AppIconPreviewClassic.png"))

let jobs: [(String, String, Double)] = [
    ("AppIconCrimson", "AppIconPreviewCrimson", -17.0),
    ("AppIconPurple", "AppIconPreviewPurple", -86.0),
    ("AppIconOrange", "AppIconPreviewOrange", 23.0),
    ("AppIconEmerald", "AppIconPreviewEmerald", 150.0),
    ("AppIconTurquoise", "AppIconPreviewTurquoise", 185.0),
    ("AppIconYellow", "AppIconPreviewYellow", 60.0)
]
let clamped = classicBase.clampedToExtent().cropped(to: classicBase.extent)
for (iconName, previewName, degrees) in jobs {
    let filter = CIFilter(name: "CIHueAdjust")!
    filter.setValue(clamped, forKey: kCIInputImageKey)
    filter.setValue(CGFloat(degrees) * .pi / 180.0, forKey: kCIInputAngleKey)
    guard let output = filter.outputImage?.cropped(to: classicBase.extent),
          let cg = context.createCGImage(output, from: classicBase.extent) else { fatalError("hue adjust failed for \(iconName)") }
    writePNG(cg, assets.appendingPathComponent("\(iconName).appiconset/AppIcon.png"))
    writePNG(scaled(cg, side: 240), assets.appendingPathComponent("\(previewName).imageset/\(previewName).png"))
    print("Generated \(iconName)")
}

// Warm platinum: the classic red artwork desaturated and tinted a natural warm metal tone.
let classicClamped = classicBase.clampedToExtent().cropped(to: classicBase.extent)
let platinumDesat = CIFilter(name: "CIColorControls")!
platinumDesat.setValue(classicClamped, forKey: kCIInputImageKey)
platinumDesat.setValue(0.0, forKey: kCIInputSaturationKey)
let platinumGamma = CIFilter(name: "CIGammaAdjust")!
platinumGamma.setValue(platinumDesat.outputImage!, forKey: kCIInputImageKey)
platinumGamma.setValue(1.0 / 1.55, forKey: "inputPower")
let platinumTint = CIFilter(name: "CIColorMatrix")!
platinumTint.setValue(platinumGamma.outputImage!, forKey: kCIInputImageKey)
platinumTint.setValue(CIVector(x: 1.06, y: 0, z: 0, w: 0), forKey: "inputRVector")
platinumTint.setValue(CIVector(x: 0, y: 1.01, z: 0, w: 0), forKey: "inputGVector")
platinumTint.setValue(CIVector(x: 0, y: 0, z: 0.88, w: 0), forKey: "inputBVector")
platinumTint.setValue(CIVector(x: 0, y: 0, z: 0, w: 1), forKey: "inputAVector")
guard let platinumOutput = platinumTint.outputImage?.cropped(to: classicBase.extent),
      let platinumCG = context.createCGImage(platinumOutput, from: classicBase.extent) else { fatalError("platinum tint failed") }
writePNG(platinumCG, assets.appendingPathComponent("AppIconPlatinum.appiconset/AppIcon.png"))
writePNG(scaled(platinumCG, side: 240), assets.appendingPathComponent("AppIconPreviewPlatinum.imageset/AppIconPreviewPlatinum.png"))
print("Generated AppIconPlatinum")
