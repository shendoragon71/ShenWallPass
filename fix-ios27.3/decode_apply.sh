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
  "glob:chunk49.part.*" \
  "glob:chunk50.part.*"; do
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

if ls "$PATCHDIR"/chunk51.b64.* >/dev/null 2>&1; then
  python3 - "$PATCHDIR" <<'PY'
import base64,glob,os,subprocess,sys,tarfile,tempfile
d=sys.argv[1]
blob="".join(open(p).read().strip() for p in sorted(glob.glob(os.path.join(d,"chunk51.b64.*"))))
t=tempfile.mkdtemp(); a=os.path.join(t,"c.tgz"); open(a,"wb").write(base64.b64decode(blob))
s=os.path.join(t,"s"); os.makedirs(s)
with tarfile.open(a,"r:gz") as f: f.extractall(s)
subprocess.run([sys.executable,os.path.join(d,"fix_v30.py"),os.getcwd(),s],check=True)
PY
fi
python3 "$PATCHDIR/fix_chunk51.py" "$PWD"
python3 "$PATCHDIR/fix_mg.py" "$PWD"
python3 "$PATCHDIR/fix_studio2.py" "$PWD"
python3 "$PATCHDIR/fix_v26.py" "$PWD"
python3 "$PATCHDIR/set_bundle_id.py" "$PWD"
python3 - "$PATCHDIR" <<'PY2'
import base64, glob, gzip, os, subprocess, sys, tempfile
d = sys.argv[1]
paths = sorted(glob.glob(os.path.join(d, "fix_v27.py.gz.b64.*")))
if paths:
    blob = "".join(open(p).read().strip().lstrip("#") for p in paths)
    out = os.path.join(tempfile.mkdtemp(), "fix_v27.py")
    open(out, "wb").write(gzip.decompress(base64.b64decode(blob)))
    subprocess.run([sys.executable, out, os.getcwd()], check=True)
PY2
python3 - "$PATCHDIR" "$PWD" <<'PY3'
import base64, glob, gzip, io, os, subprocess, sys, tarfile, tempfile
d, root = sys.argv[1:3]
paths = sorted(glob.glob(os.path.join(d, "v28_payload.tar.gz.b64.*")))
if paths:
    blob = "".join(c for p in paths for c in open(p).read() if c != "#" and not c.isspace())
    t = tempfile.mkdtemp()
    s = os.path.join(t, "payload")
    os.makedirs(s)
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(base64.b64decode(blob))), mode="r:") as f:
        f.extractall(s)
    subprocess.run([sys.executable, os.path.join(s, "apply_v28.py"), root, s], check=True)
PY3
ASSETS="$PWD/ShenWall/Assets.xcassets"
if [ -d "$ASSETS" ]; then
  mkdir -p "$ASSETS/AppIconPlatinum.appiconset"
  printf '%s\n' '{"images":[{"filename":"AppIcon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}' > "$ASSETS/AppIconPlatinum.appiconset/Contents.json"
  mkdir -p "$ASSETS/AppIconPreviewPlatinum.imageset"
  printf '%s\n' '{"images":[{"filename":"AppIconPreviewPlatinum.png","idiom":"universal","scale":"1x"}],"info":{"author":"xcode","version":1}}' > "$ASSETS/AppIconPreviewPlatinum.imageset/Contents.json"
fi
if ls "$PATCHDIR"/chunk52.b64.* >/dev/null 2>&1; then
  python3 - "$PATCHDIR" "$PWD" <<'PY'
import base64,glob,os,subprocess,sys,tarfile,tempfile
d, root = sys.argv[1:3]
blob = "".join(open(p).read().strip() for p in sorted(glob.glob(os.path.join(d, "chunk52.b64.*"))))
t = tempfile.mkdtemp(); a = os.path.join(t, "c.tgz"); open(a, "wb").write(base64.b64decode(blob))
s = os.path.join(t, "s"); os.makedirs(s)
with tarfile.open(a, "r:gz") as f: f.extractall(s)
subprocess.run([sys.executable, os.path.join(d, "fix_tweaks.py"), root, s], check=True)
PY
fi
