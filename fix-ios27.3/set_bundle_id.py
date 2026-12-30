#!/usr/bin/env python3
"""Point the ShenWall app and UI test targets at app.eggplant8720.plum1769."""
import re
import sys
from pathlib import Path

BUNDLE_ID = "app.eggplant8720.plum1769"
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
pbx = root / "ShenWall.xcodeproj" / "project.pbxproj"
if not pbx.is_file():
    raise SystemExit(f"project.pbxproj not found: {pbx}")
text = pbx.read_text()
count = 0

def repl(match):
    global count
    count += 1
    old = match.group(1)
    new = BUNDLE_ID + ".uitests" if old.endswith(".uitests") else BUNDLE_ID
    return f"PRODUCT_BUNDLE_IDENTIFIER = {new};"

updated = re.sub(r"PRODUCT_BUNDLE_IDENTIFIER = ([^;\n]+);", repl, text)
if count == 0:
    raise SystemExit("No PRODUCT_BUNDLE_IDENTIFIER was found")
if f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};" not in updated:
    raise SystemExit("Bundle ID update did not take effect")
pbx.write_text(updated)
print(f"Bundle ID set to {BUNDLE_ID} ({count} configs)")
