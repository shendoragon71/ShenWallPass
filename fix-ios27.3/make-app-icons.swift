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

// Ash and Platinum: recolour the red artwork into greyscale metallic tones.
func recolour(_ source: CGImage, low: Double, high: Double, gamma: Double, contrast: Double, pivot: Double, tint: (Double, Double, Double), amount: Double) -> CGImage {
    let width = source.width
    let height = source.height
    var pixels = [UInt8](repeating: 0, count: width * height * 4)
    let colorSpace = CGColorSpace(name: CGColorSpace.sRGB) ?? CGColorSpaceCreateDeviceRGB()
    guard let ctx = CGContext(data: &pixels, width: width, height: height, bitsPerComponent: 8, bytesPerRow: width * 4, space: colorSpace, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else {
        fatalError("cannot create recolour context")
    }
    ctx.draw(source, in: CGRect(x: 0, y: 0, width: width, height: height))
    func clamp(_ value: Double) -> Double { min(max(value, 0), 1) }
    for index in stride(from: 0, to: pixels.count, by: 4) {
        let r = Double(pixels[index]) / 255.0
        let g = Double(pixels[index + 1]) / 255.0
        let b = Double(pixels[index + 2]) / 255.0
        var y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        y = clamp((y - low) / (high - low))
        y = pow(y, gamma)
        y = clamp((y - pivot) * contrast + pivot)
        pixels[index] = UInt8((clamp((1 - amount) * y + amount * tint.0) * 255.0).rounded())
        pixels[index + 1] = UInt8((clamp((1 - amount) * y + amount * tint.1) * 255.0).rounded())
        pixels[index + 2] = UInt8((clamp((1 - amount) * y + amount * tint.2) * 255.0).rounded())
        pixels[index + 3] = 255
    }
    guard let output = ctx.makeImage() else { fatalError("cannot render recoloured icon") }
    return output
}

let monochromeJobs: [(String, String, CGImage)] = [
    ("AppIconAsh", "AppIconPreviewAsh", recolour(classicOriginal, low: 0.04, high: 0.70, gamma: 0.70, contrast: 1.05, pivot: 0.42, tint: (1.0, 1.0, 1.0), amount: 0.0)),
    ("AppIconPlatinum", "AppIconPreviewPlatinum", recolour(classicOriginal, low: 0.05, high: 0.72, gamma: 0.85, contrast: 1.15, pivot: 0.42, tint: (1.0, 0.955, 0.83), amount: 0.14))
]
let iconSetJSON = "{\"images\":[{\"filename\":\"AppIcon.png\",\"idiom\":\"universal\",\"platform\":\"ios\",\"size\":\"1024x1024\"}],\"info\":{\"author\":\"xcode\",\"version\":1}}"
let fileManager = FileManager.default
for (iconName, previewName, image) in monochromeJobs {
    let iconDir = assets.appendingPathComponent("\(iconName).appiconset")
    try fileManager.createDirectory(at: iconDir, withIntermediateDirectories: true)
    try iconSetJSON.write(to: iconDir.appendingPathComponent("Contents.json"), atomically: true, encoding: .utf8)
    writePNG(image, iconDir.appendingPathComponent("AppIcon.png"))
    let previewDir = assets.appendingPathComponent("\(previewName).imageset")
    try fileManager.createDirectory(at: previewDir, withIntermediateDirectories: true)
    let previewJSON = "{\"images\":[{\"filename\":\"\(previewName).png\",\"idiom\":\"universal\",\"scale\":\"1x\"}],\"info\":{\"author\":\"xcode\",\"version\":1}}"
    try previewJSON.write(to: previewDir.appendingPathComponent("Contents.json"), atomically: true, encoding: .utf8)
    writePNG(scaled(image, side: 240), previewDir.appendingPathComponent("\(previewName).png"))
    print("Generated \(iconName)")
}
