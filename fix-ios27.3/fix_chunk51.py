#!/usr/bin/env python3
import os
import sys

ROOT = sys.argv[1]


def edit(rel, pairs):
    path = os.path.join(ROOT, rel)
    s = open(path, encoding="utf-8").read()
    for old, new in pairs:
        if old not in s:
            raise SystemExit("missing anchor in %s: %s" % (rel, old[:60]))
        s = s.replace(old, new, 1)
    open(path, "w", encoding="utf-8").write(s)


edit("ShenWall/ContentView.swift", [
    (
        "private struct StudioActionButton<Label: View>: View {",
        "struct StudioActionButton<Label: View>: View {",
    ),
    (
        "                            case .catalog:\n"
        "                                WallpaperStudioCatalogView(accent: accent, reduceTransparency: reduceTransparency)\n",
        "                            case .catalog:\n"
        "                                if #available(iOS 16.0, *) {\n"
        "                                    WallpaperStudioCatalogView(accent: accent, reduceTransparency: reduceTransparency)\n"
        "                                } else {\n"
        "                                    EmptyView()\n"
        "                                }\n",
    ),
    (
        "                    case .catalog: return true\n",
        "                    case .catalog:\n"
        "                        if #available(iOS 16.0, *) { return true } else { return false }\n",
    ),
])

edit("ShenWall/EditorView.swift", [
    (
        "struct EditorView: View {",
        "@available(iOS 16.0, *)\nstruct EditorView: View {",
    ),
])

edit("ShenWall/WallpaperStudioCatalogView.swift", [
    (
        "struct WallpaperStudioCatalogView: View {",
        "@available(iOS 16.0, *)\nstruct WallpaperStudioCatalogView: View {",
    ),
])

edit("ShenWall/VideoFrames.swift", [
    (
        "struct PickedMovie: Transferable {",
        "@available(iOS 16.0, *)\nstruct PickedMovie: Transferable {",
    ),
    (
        "        for i in 0..<count {\n"
        "            let time = CMTime(seconds: clip * Double(i) / Double(count), preferredTimescale: 600)\n"
        "            let (image, _) = try await generator.image(at: time)\n"
        "            if i == 0 { aspect = Double(image.width) / Double(max(1, image.height)) }\n"
        "            if let data = UIImage(cgImage: image).jpegData(compressionQuality: 0.7) {\n"
        "                frames.append(data)\n"
        "            }\n"
        "        }\n",
        "        for i in 0..<count {\n"
        "            let time = CMTime(seconds: clip * Double(i) / Double(count), preferredTimescale: 600)\n"
        "            var actual = CMTime.zero\n"
        "            guard let cgImage = try? generator.copyCGImage(at: time, actualTime: &actual) else { continue }\n"
        "            if i == 0 { aspect = Double(cgImage.width) / Double(max(1, cgImage.height)) }\n"
        "            if let data = UIImage(cgImage: cgImage).jpegData(compressionQuality: 0.7) {\n"
        "                frames.append(data)\n"
        "            }\n"
        "        }\n",
    ),
])

print("Fixed chunk51 compile issues")
