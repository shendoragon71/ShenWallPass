#!/bin/bash
set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "Usage: decode_apply.sh <repo-root> <project-dir>"
  exit 1
fi

ROOT="$1"
cd "$2"
PATCHDIR="$ROOT/fix-ios27.3"

echo "Preparing patch list from $PATCHDIR"

SPECS=(
  "chunk10.patch" "chunk11.patch" "chunk12.patch" "chunk13.patch"
  "chunk14.patch" "chunk15.patch" "chunk16.patch" "chunk17.patch"
  "chunk18.patch" "chunk19.patch" "chunk20.patch" "chunk21.patch"
  "chunk22.patch" "chunk23.patch" "chunk24.patch" "chunk25.patch"
  "chunk26.patch" "chunk27.patch" "chunk28.patch" "chunk29.patch"
  "chunk30.patch" "chunk31.patch" "chunk32.patch" "chunk33.patch"
  "chunk34.patch" "chunk35.patch" "chunk36.patch" "chunk37.patch"
  "chunk38.patch" "chunk39.patch" "chunk40.patch" "chunk41.patch"
  "chunk42.patch" "chunk43.patch" "chunk44.patch" "chunk45.patch"
  "chunk46.patch" "chunk47.patch" "chunk48.patch" "chunk49.patch"
  "glob:chunk50.part.*"
)

for spec in "${SPECS[@]}"; do
  if [[ "$spec" == glob:* ]]; then
    names=($(cd "$PATCHDIR" && ls ${spec#glob:} 2>/dev/null | sort))
  else
    names=("$spec")
  fi
  for name in "${names[@]}"; do
    p="$PATCHDIR/$name"
    if [ ! -f "$p" ]; then
      echo "Missing patch $p"
      exit 1
    fi
    if head -c 2 "$p" | grep -q '#!' 2>/dev/null; then
      python3 - "$p" <<'PY'
import base64, gzip, sys
p = sys.argv[1]
blob = open(p, "rb").read()
if blob[:2] == b"\x1f\x8b":
    raw = gzip.decompress(blob)
else:
    data = b"".join(line.lstrip(b"#") for p in [p] for line in open(p, "rb").read().splitlines())
    raw = base64.b64decode(data)
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
open(p, "wb").write(raw)
PY
    fi
    if head -c 2 "$p" | grep -q '#!' 2>/dev/null; then
      python3 - "$p" <<'PY'
import base64, gzip, sys
out = sys.argv[1]
p = out
blob = open(p, "rb").read()
if blob[:2] == b"\x1f\x8b":
    raw = gzip.decompress(blob)
else:
    data = b"".join(line.lstrip(b"#") for p in paths for line in open(p, "rb").read().splitlines())
    raw = base64.b64decode(data)
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
open(out, "wb").write(raw)
PY
    fi
    echo "Applying $p"
    patch -p1 --batch --forward < "$p"
  done
done

fi
ICON_SCRIPT="$ROOT/fix-ios27.3/make-platinum-icon.py"
if [ -f "$ICON_SCRIPT" ] && [ -d "$PWD/ShenWall/Assets.xcassets" ]; then
  python3 "$ICON_SCRIPT" "$PWD/ShenWall/Assets.xcassets"
  echo "Prepared platinum icon assets"
fi
