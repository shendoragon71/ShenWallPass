#!/usr/bin/env python3
import os
import sys

root = sys.argv[1]
nl = chr(10)

p = os.path.join(root, "ShenWall/EditorView.swift")
s = open(p, encoding="utf-8").read()
for name in ["ExportNameSheet", "InspectorView"]:
    old = "struct %s: View {" % name
    new = "@available(iOS 16.0, *)" + nl + old
    if new not in s:
        if old not in s:
            raise SystemExit("missing struct " + name)
        s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(root, "ShenWall/CanvasView.swift")
s = open(p, encoding="utf-8").read()
old = "struct CanvasStage: View {"
new = "@available(iOS 16.0, *)" + nl + old
if new not in s:
    if old not in s:
        raise SystemExit("missing CanvasStage")
    s = s.replace(old, new, 1)
line = "    private var nodes: [UUID: CALayer] = [:]"
dup = nl.join([line, line, ""])
if dup in s:
    s = s.replace(dup, line + nl, 1)
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(root, "ShenWall/Drawing.swift")
s = open(p, encoding="utf-8").read()
old = "struct DrawingToolbar: View {"
new = "@available(iOS 16.0, *)" + nl + old
if new not in s:
    if old not in s:
        raise SystemExit("missing DrawingToolbar")
    s = s.replace(old, new, 1)
s = s.replace('Image(systemName: "checkmark").fontWeight(.semibold).frame(width: 40, height: 32)',
              'Image(systemName: "checkmark").font(.system(size: 17, weight: .semibold)).frame(width: 40, height: 32)')
open(p, "w", encoding="utf-8").write(s)

print("Fixed studio availability and CanvasView duplicate")
