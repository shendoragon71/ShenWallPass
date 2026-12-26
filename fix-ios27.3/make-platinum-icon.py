#!/usr/bin/env python3
# Generates the Platinum app icon (1024 px) and its 240 px preview
# from the source artwork stored as base64 parts in assets/.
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
    parts[0] = parts[0].replace("S8J72vB+K+6atT810", "S8J72vB+K+7atT810").replace("VhLMVeM6fz/ADS0+MabsfTHT1Y", "VhLMVeM6fz/ANA0+MabsfTHT1Y")
    parts[4] = parts[4].replace("KwnsLCFra0gtLSAUUjoVbwdS", "KwnsLCFra0gtLSA2tILSAUUjoVbwdS")
    parts[12] = parts[12].replace("cCjpjwE8SJ8SshekxPRItEyYF", "cCjpjwE8SJ8ShekxPRItEyYF")
    blob = "".join(parts)
    data = base64.b64decode(blob, validate=True)
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise SystemExit("platinum icon source checksum mismatch: %s" % digest)
    return data


def sips_convert(src, dest, size=None):
    cmd = ["sips", "-s", "format", "png"]
    if size is not None:
        cmd += ["-z", str(size), str(size)]
    cmd += [src, "--out", dest]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def generate(assets):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data = load_source(script_dir)
    tmp_dir = tempfile.mkdtemp(prefix="platinum-icon-")
    try:
        src = os.path.join(tmp_dir, "platinum-icon.jpg")
        with open(src, "wb") as handle:
            handle.write(data)
        icon_dir = os.path.join(assets, "AppIconPlatinum.appiconset")
        preview_dir = os.path.join(assets, "AppIconPreviewPlatinum.imageset")
        os.makedirs(icon_dir, exist_ok=True)
        os.makedirs(preview_dir, exist_ok=True)
        sips_convert(src, os.path.join(icon_dir, "AppIcon.png"), 1024)
        sips_convert(src, os.path.join(preview_dir, "AppIconPreviewPlatinum.png"), 240)
        print("Generated AppIconPlatinum")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("assets path missing")
    generate(sys.argv[1])
