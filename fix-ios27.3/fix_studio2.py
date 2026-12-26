#!/usr/bin/env python3
import os
import sys

root = sys.argv[1]

p = os.path.join(root, "ShenWall/EditorView.swift")
s = open(p, encoding="utf-8").read()
for name in ["ExportNameSheet", "InspectorView"]:
    old = "struct %s: View {" % name
    new = "@available(iOS 16.0, *)\n" + old
    if new not in s:
        if old not in s:
            raise SystemExit("missing struct " + name)
        s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(root, "ShenWall/CanvasView.swift")
s = open(p, encoding="utf-8").read()
dup = "    private var nodes: [UUID: CALayer] = [:]
    private var nodes: [UUID: CALayer] = [:]
"
if dup in s:
    s = s.replace(dup, "    private var nodes: [UUID: CALayer] = [:]\n", 1)
    open(p, "w", encoding="utf-8").write(s)

print("Fixed studio availability and CanvasView duplicate")
