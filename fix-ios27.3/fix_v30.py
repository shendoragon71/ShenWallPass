#!/usr/bin/env python3
"""ShenWall 3.0: local chunk51 studio payload, old chunk51 patches and version bump."""
import base64
import glob
import importlib.util
import io
import lzma
import os
import sys
import tarfile
from pathlib import Path


def main():
    root = Path(sys.argv[1]).resolve()
    here = Path(sys.argv[2]).resolve()
    patchdir = Path(__file__).resolve().parent

    spec = importlib.util.spec_from_file_location("apply_chunk51", str(here / "apply_chunk51.py"))
    ac = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ac)
    ac.ROOT = str(root)
    ac.apply_patches()

    blob = "".join(
        Path(p).read_text().strip()
        for p in sorted(glob.glob(str(patchdir / "chunk51_v30.b64.*")))
    )
    data = lzma.decompress(base64.b64decode(blob))
    target = root / "ShenWall"
    names = []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        for member in archive.getmembers():
            if not member.isfile():
                continue
            name = os.path.basename(member.name)
            if not name.endswith(".swift") or "/" in member.name.lstrip("./"):
                continue
            (target / name).write_bytes(archive.extractfile(member).read())
            names.append(name)
    if len(names) < 14:
        raise SystemExit(f"studio payload incomplete: {len(names)} files")

    ac.update_pbxproj()

    pbx = root / "ShenWall.xcodeproj" / "project.pbxproj"
    text = pbx.read_text()
    text = text.replace(
        "MARKETING_VERSION = 2.6; CURRENT_PROJECT_VERSION = 26",
        "MARKETING_VERSION = 3.0; CURRENT_PROJECT_VERSION = 30",
    )
    text = text.replace(
        "MARKETING_VERSION = 2.7; CURRENT_PROJECT_VERSION = 27",
        "MARKETING_VERSION = 3.0; CURRENT_PROJECT_VERSION = 30",
    )
    pbx.write_text(text)
    if "MARKETING_VERSION = 3.0; CURRENT_PROJECT_VERSION = 30" not in text:
        raise SystemExit("version bump failed")

    en = root / "ShenWall" / "en.lproj" / "Localizable.strings"
    strings = en.read_text()
    if '"Cancel" = ' not in strings:
        strings = strings.replace(
            '"cancel" = "Cancel";',
            '"cancel" = "Cancel";\n"Cancel" = "Cancel";',
            1,
        )
        en.write_text(strings)

    print(f"Applied chunk51 studio ({len(names)} files) and ShenWall 3.0")


if __name__ == "__main__":
    main()
