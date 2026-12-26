import AppKit

let args = CommandLine.arguments
guard args.count >= 3, let image = NSImage(contentsOfFile: args[1]) else {
    exit(1)
}
let canvas: CGFloat = 1024
let side: CGFloat = 760
let radius: CGFloat = 170
guard let rep = NSBitmapImageRep(
    bitmapDataPlanes: nil,
    pixelsWide: Int(canvas),
    pixelsHigh: Int(canvas),
    bitsPerSample: 8,
    samplesPerPixel: 4,
    hasAlpha: true,
    isPlanar: false,
    colorSpaceName: .deviceRGB,
    bytesPerRow: 0,
    bitsPerPixel: 0
) else {
    exit(1)
}
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
NSColor(calibratedRed: 15.0 / 255.0, green: 16.0 / 255.0, blue: 20.0 / 255.0, alpha: 1).setFill()
NSRect(x: 0, y: 0, width: canvas, height: canvas).fill()
let rect = NSRect(x: (canvas - side) / 2, y: (canvas - side) / 2, width: side, height: side)
NSBezierPath(roundedRect: rect, xRadius: radius, yRadius: radius).addClip()
image.draw(in: rect, from: NSRect(origin: .zero, size: image.size), operation: .copy, fraction: 1.0)
NSGraphicsContext.restoreGraphicsState()
guard let data = rep.representation(using: .png, properties: [:]) else {
    exit(1)
}
try? data.write(to: URL(fileURLWithPath: args[2]))
