#!/usr/bin/env python3
"""ShenWall system tweaks: install new Swift files and wire entry point."""
import os
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
HERE = Path(sys.argv[2]).resolve()

# 1. Copy new Swift files
src_dir = HERE
target = ROOT / "ShenWall"
names = []
for p in sorted(src_dir.glob("*.swift")):
    if p.name == "fix_tweaks.py":
        continue
    (target / p.name).write_bytes(p.read_bytes())
    names.append(p.name)
# Strip stray shell/heredoc tail that broke Swift compilation
for n in names:
    fp = target / n
    txt = fp.read_text(encoding="utf-8", errors="ignore")
    idx = txt.find("\nPY\n")
    if idx != -1:
        fixed = txt[:idx].rstrip() + "\n"
        fp.write_text(fixed, encoding="utf-8")
        print(f"Cleaned {n}")
print(f"Copied {len(names)} tweak files")

# 2. Update pbxproj
pbx = ROOT / "ShenWall.xcodeproj" / "project.pbxproj"
text = pbx.read_text(encoding="utf-8")
files = names
if "D00000000000000000000001" not in text:
    builds = []
    refs = []
    children = []
    sources = []
    for i, f in enumerate(files):
        bid = "D0000000000000000000%04X" % (0x001 + i)
        rid = "D0000000000000000000%04X" % (0x101 + i)
        builds.append("\t\t%s /* %s in Sources */ = {isa = PBXBuildFile; fileRef = %s /* %s */; };" % (bid, f, rid, f))
        refs.append("\t\t%s /* %s */ = {isa = PBXFileReference; lastKnownFileType = sourcecode.swift; path = %s; sourceTree = \"<group>\"; };" % (rid, f, f))
        children.append(rid)
        sources.append("%s /* %s in Sources */," % (bid, f))
    text = text.replace("/* End PBXBuildFile section */", "\n".join(builds) + "\n/* End PBXBuildFile section */", 1)
    text = text.replace("/* End PBXFileReference section */", "\n".join(refs) + "\n/* End PBXFileReference section */", 1)
    old_group = "C00000000000000000000013, );"
    if old_group not in text:
        raise SystemExit("pbxproj group anchor not found")
    text = text.replace(old_group, "C00000000000000000000013, " + ", ".join(children) + ", );", 1)
    old_src = "C00000000000000000000003 /* ShenWallRecovery.swift in Sources */, );"
    if old_src not in text:
        raise SystemExit("pbxproj sources anchor not found")
    text = text.replace(old_src, "C00000000000000000000003 /* ShenWallRecovery.swift in Sources */, " + " ".join(sources) + " );", 1)
    pbx.write_text(text, encoding="utf-8")
    print("Updated pbxproj")

# 3. Patch ContentView.swift entry point
cv = ROOT / "ShenWall" / "ContentView.swift"
s = cv.read_text(encoding="utf-8")

repls = [
    ("    case home, engine, settings, logs\n",
     "    case home, engine, settings, logs, tweaks\n"),
    ("        case .logs: return \"tab_logs\"\n",
     "        case .logs: return \"tab_logs\"\n        case .tweaks: return \"tab_tweaks\"\n"),
    ("        case .logs: return \"doc.text.fill\"\n",
     "        case .logs: return \"doc.text.fill\"\n        case .tweaks: return \"slider.horizontal.3\"\n"),
    ("                        .tag(StudioTab.logs)\n",
     "                        .tag(StudioTab.logs)\n                    SystemTweaksView()\n                        .modifier(TransparentTabPage())\n                        .tabItem {\n                            Label(StudioTab.tweaks.title, systemImage: StudioTab.tweaks.symbol)\n                                .accessibilityIdentifier(\"tab-tweaks\")\n                        }\n                        .tag(StudioTab.tweaks)\n"),
]
for old, new in repls:
    if old not in s:
        raise SystemExit("ContentView anchor not found: " + old[:50])
    s = s.replace(old, new, 1)
cv.write_text(s, encoding="utf-8")
print("Patched ContentView.swift")

# 4. Localizable strings
def set_key(text, key, value, anchor):
    line = '%s = "%s";' % ('"' + key + '"', value)
    if '"%s"' % key in text:
        out = []
        for row in text.splitlines():
            if row.strip().startswith('"%s"' % key):
                out.append(line)
            else:
                out.append(row)
        return "\n".join(out) + ("\n" if text.endswith("\n") else "")
    if anchor not in text:
        return text
    return text.replace(anchor, anchor + "\n" + line, 1)

ls_path = ROOT / "ShenWall" / "en.lproj" / "Localizable.strings"
ls = ls_path.read_text(encoding="utf-8")
new_ls = set_key(ls, "tab_tweaks", "Tweaks", '"tab_passcode" = "Passcode Themes";')
if new_ls != ls:
    ls_path.write_text(new_ls, encoding="utf-8")
    print("Patched Localizable.strings (en)")

# 4b. Same tab title in the other languages
locales = {
    "ru": ('"tab_passcode" = "Темы код-пароля";', "Твики"),
    "de": ('"tab_passcode" = "Passcode-Themen";', "Tweaks"),
    "es": ('"tab_passcode" = "Temas del código";', "Ajustes"),
    "zh-Hans": ('"tab_passcode" = "锁屏密码主题";', "调整"),
}
for loc, (anchor, title) in locales.items():
    lp = ROOT / "ShenWall" / f"{loc}.lproj" / "Localizable.strings"
    if not lp.exists():
        continue
    text = lp.read_text(encoding="utf-8")
    new_text = set_key(text, "tab_tweaks", title, anchor)
    if new_text != text:
        lp.write_text(new_text, encoding="utf-8")
        print(f"Patched Localizable.strings ({loc})")

print("fix_tweaks done")
