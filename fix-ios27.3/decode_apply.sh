#!/bin/bash
set -euo pipefail
ROOT="${1:?root}"
PATCHDIR="$ROOT/fix-ios27.3"
for spec in \
  "glob:chunk10-wallpaper-editor.patch.b64.*" \
  "glob:chunk11-passcode-editor.patch.b64.*" \
  "glob:chunk12-editor-access.patch.b64" \
  "file:chunk13-editor-paths.patch" \
  "file:chunk14-editor-compile.patch" \
  "glob:chunk15-passcode-log-circular.patch.b64" \
  "file:chunk16-editor-log-order.patch" \
  "file:chunk17-install-digits.patch" \
  "file:chunk18-device-lang.patch" \
  "file:chunk19-editor-preview.patch" \
  "glob:chunk20-editor-simple.patch.b64" \
  "glob:chunk21.part.*" \
  "glob:chunk22.part.*" \
  "glob:chunk23.part.*" \
  "glob:chunk24.part.*" \
  "glob:chunk25.part.*" \
  "glob:chunk26.part.*" \
  "glob:chunk27.part.*" \
  "glob:chunk28.part.*" \
  "glob:chunk29.part.*" \
  "glob:chunk30.part.*" \
  "glob:chunk31.part.*" \
  "glob:chunk32.part.*" \
  "glob:chunk37.part.*" \
  "glob:chunk38.part.*" \
  "glob:chunk39.part.*" \
  "glob:chunk40.part.*" \
  "glob:chunk41.part.*" \
  "glob:chunk42.part.*" \
  "glob:chunk43.part.*" \
  "glob:chunk44.part.*" \
  "glob:chunk45.part.*" \
  "glob:chunk46.part.*" \
  "glob:chunk47.part.*" \
  "glob:chunk48.part.*" \
  "glob:chunk49.part.*"; do
  kind="${spec%%:*}"
  pat="${spec#*:}"
  if [ "$kind" = "file" ]; then
    p="$PATCHDIR/$pat"
  else
    out="/tmp/decode_$(printf '%s' "$pat" | tr -c 'A-Za-z0-9' '_').patch"
    python3 - "$PATCHDIR" "$pat" "$out" <<'PY'
import base64, glob, gzip, os, sys
d, pat, out = sys.argv[1:4]
paths = sorted(glob.glob(os.path.join(d, pat)))
if not paths:
    raise SystemExit(f"no files for {pat}")
blob = b"".join(open(p, "rb").read() for p in paths)
if blob[:2] == b"\x1f\x8b":
    raw = gzip.decompress(blob)
else:
    data = b"".join(line.lstrip(b"#") for p in paths for line in open(p, "rb").read().splitlines())
    raw = base64.b64decode(data)
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
open(out, "wb").write(raw)
PY
    p="$out"
  fi
  echo "Applying $pat"
  patch -p1 --batch --forward < "$p"
done

ICON_SCRIPT="$ROOT/fix-ios27.3/make-ash-platinum-icons.py"
ASSETS="$PWD/ShenWall/Assets.xcassets"
if [ -f "$ICON_SCRIPT" ] && [ -d "$ASSETS" ]; then
  python3 "$ICON_SCRIPT" "$ASSETS"
  for icon in AppIconAsh AppIconPlatinum; do
    mkdir -p "$ASSETS/$icon.appiconset"
    printf '%s\n' '{"images":[{"filename":"AppIcon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}' > "$ASSETS/$icon.appiconset/Contents.json"
  done
  for preview in AppIconPreviewAsh AppIconPreviewPlatinum; do
    mkdir -p "$ASSETS/$preview.imageset"
    printf '%s\n' "{\"images\":[{\"filename\":\"$preview.png\",\"idiom\":\"universal\",\"scale\":\"1x\"}],\"info\":{\"author\":\"xcode\",\"version\":1}}" > "$ASSETS/$preview.imageset/Contents.json"
  done
  echo "Generated Ash and Platinum app icons"
fi
