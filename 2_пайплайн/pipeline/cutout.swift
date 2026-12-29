// Foreground cutout of a real frame via Apple Vision (macOS 14+). No API, no credits.
// usage: cutout <in.png|jpg> <out.png> [instance-index]
// Picks the largest foreground instance (the main person) unless an index is given.
import CoreImage
import CoreImage.CIFilterBuiltins
import Foundation
import Vision

let args = CommandLine.arguments
guard args.count >= 3 else {
    fputs("usage: cutout <in> <out.png> [instance-index]\n", stderr)
    exit(2)
}
guard let source = CIImage(contentsOf: URL(fileURLWithPath: args[1])) else {
    fputs("cannot read \(args[1])\n", stderr)
    exit(1)
}

let handler = VNImageRequestHandler(ciImage: source, options: [:])
let request = VNGenerateForegroundInstanceMaskRequest()
try handler.perform([request])
guard let observation = request.results?.first else {
    fputs("no foreground found\n", stderr)
    exit(1)
}

let labels = observation.instanceMask
CVPixelBufferLockBaseAddress(labels, .readOnly)
let width = CVPixelBufferGetWidth(labels)
let height = CVPixelBufferGetHeight(labels)
let rowBytes = CVPixelBufferGetBytesPerRow(labels)
let base = CVPixelBufferGetBaseAddress(labels)!.assumingMemoryBound(to: UInt8.self)
var areas = [Int: Int]()
for y in 0..<height {
    for x in 0..<width {
        let label = Int(base[y * rowBytes + x])
        if label != 0 { areas[label, default: 0] += 1 }
    }
}
CVPixelBufferUnlockBaseAddress(labels, .readOnly)
fputs("instances (label: pixels) \(areas.sorted { $0.key < $1.key })\n", stderr)

let chosen = args.count > 3 ? Int(args[3]) : areas.max { $0.value < $1.value }?.key
guard let instance = chosen else {
    fputs("no instance to cut\n", stderr)
    exit(1)
}

let scaledMask = try observation.generateScaledMaskForImage(forInstances: IndexSet(integer: instance), from: handler)
let blend = CIFilter.blendWithMask()
blend.inputImage = source
blend.backgroundImage = CIImage.empty()
blend.maskImage = CIImage(cvPixelBuffer: scaledMask)
guard let result = blend.outputImage?.cropped(to: source.extent) else {
    fputs("blend failed\n", stderr)
    exit(1)
}
try CIContext().writePNGRepresentation(
    of: result,
    to: URL(fileURLWithPath: args[2]),
    format: .RGBA8,
    colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!
)
