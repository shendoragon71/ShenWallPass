#!/usr/bin/env python3
"""Point the ShenWall app and UI test targets at app.shenwall.com."""
import re
import sys
from pathlib import Path

BUNDLE_ID = "app.shenwall.com"
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
pbx = root / "ShenWall.xcodeproj" / "project.pbxproj"
if not pbx.is_file():
    raise SystemExit(f"project.pbxproj not found: {pbx}")
text = pbx.read_text()
updated, app_count = re.subn(
    r"PRODUCT_BUNDLE_IDENTIFIER = com\.shenwall\.app;",
    f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};",
    text,
)
updated, test_count = re.subn(
    r"PRODUCT_BUNDLE_IDENTIFIER = com\.shenwall\.app\.uitests;",
    f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID}.uitests;",
    updated,
)
if app_count == 0:
    raise SystemExit("ShenWall PRODUCT_BUNDLE_IDENTIFIER was not found")
if BUNDLE_ID not in updated:
    raise SystemExit("Bundle ID update did not take effect")
pbx.write_text(updated)
print(f"Bundle ID set to {BUNDLE_ID} ({app_count} app configs, {test_count} UI test configs)")
