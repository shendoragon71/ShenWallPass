#!/usr/bin/env python3
# Builds the Platinum app icon (1024 px) and preview (240 px) from the source artwork.
import base64
import glob
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

SOURCE_SHA256 = "7c90a6712c5c2123353b864bf3641d8373a0f7a0edb466d14c0d728abc0b692a"


def load_source(script_dir):
    assets = os.path.join(script_dir, "assets")
    parts = []
    for path in sorted(glob.glob(os.path.join(assets, "platinum-icon.b64.*"))):
        if path.endswith(".06b"):
            continue
        parts.append(open(path, "r", encoding="utf-8").read().strip())
    if len(parts) != 29:
        raise SystemExit("platinum icon source parts missing: %d" % len(parts))
    suffix06 = open(os.path.join(assets, "platinum-icon.b64.06b"), "r", encoding="utf-8").read().strip()
    parts[6] = parts[6][:1221] + suffix06
    parts[0] = parts[0].replace("72vB+K+6atT810", "72vB+K+7atT810").replace("VhLMVeM6fz/ADS0+MabsfTHT1Y", "VhLMVeM6fz/ANA0+MabsfTHT1Y")
    parts[4] = parts[4].replace("KwnsLCFra0gtLSAUUjoVbwdS", "KwnsLCFra0gtLSA2tILSAUUjoVbwdS")
    parts[12] = parts[12].replace("cCjpjwE8SJ8SshekxPRItEyYF", "cCjpjwE8SJ8ShekxPRItEyYF")
    blob = "".join(parts)
    data = base64.b64decode(blob, validate=True)
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise SystemExit("platinum icon source checksum mismatch: %s" % digest)
    return data


def generate(assets):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data = load_source(script_dir)
    tmp = tempfile.mkdtemp(prefix="platinum-icon-")
    try:
        src = os.path.join(tmp, "platinum-icon.jpg")
        with open(src, "wb") as handle:
            handle.write(data)
        icon_dir = os.path.join(assets, "AppIconPlatinum.appiconset")
        preview_dir = os.path.join(assets, "AppIconPreviewPlatinum.imageset")
        os.makedirs(icon_dir, exist_ok=True)
        os.makedirs(preview_dir, exist_ok=True)
        icon = os.path.join(icon_dir, "AppIcon.png")
        pad = os.path.join(script_dir, "pad-icon.swift")
        subprocess.run(["swift", pad, src, icon], check=True)
        subprocess.run(["sips", "-z", "240", "240", icon, "--out",
                        os.path.join(preview_dir, "AppIconPreviewPlatinum.png")],
                       check=True, stdout=subprocess.DEVNULL)
        print("Generated AppIconPlatinum")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("assets path missing")
    generate(sys.argv[1])
