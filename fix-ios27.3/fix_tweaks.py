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
# 1b. Fix symbol names left over from the bundled patch
symbol_fixes = {
    "TweakModels.swift": [
        ("private let store = PreferenceStore.shared", "private let store = TweakPreferenceStore.shared"),
    ],
    "AnimationTweaksCatalog.swift": [
        ("PreferenceCompanionWrite(", "TweakCompanionWrite("),
        ("PreferenceSliderSpec(", "TweakSliderSpec("),
    ],
    "TweakListView.swift": [
        (".fontWeight(.semibold)", ".font(.body.weight(.semibold))"),
        ("struct TweakEntrysView: View {", "struct TweakGroupResult: Identifiable {\n    let id: String\n    let group: String\n    let tweaks: [TweakEntry]\n}\n\nstruct TweakListView: View {"),
        ("TweakEntrysModel(catalog: catalog, domains: domains, mgr: mgr)", "TweakEntrysModel(catalog: catalog, domains: domains)"),
        ("private var results: [(group: String, tweaks: [TweakEntry])] {", "private var results: [TweakGroupResult] {"),
        ("return hits.isEmpty ? nil : (group, hits)", "return hits.isEmpty ? nil : TweakGroupResult(id: group, group: group, tweaks: hits)"),
    ],
    "LiquidGlassTweaksView.swift": [
        ("        NavigationStack {", "        Group {"),
        ("gpKeyBinding(\"SolariumAllowHDR\", default: true, enable: false)", "gpKeyBinding(\"SolariumAllowHDR\", defaultValue: true, enable: false)"),
        ("private func gpKeyBinding(_ key: String, default def: Any? = false, enable: Any? = true) -> Binding<Bool> {", "private func gpKeyBinding(_ key: String, defaultValue def: Any? = false, enable: Any? = true) -> Binding<Bool> {"),
    ],
    "FeatureFlagsTweaksView.swift": [
        ("        NavigationStack {", "        Group {"),
        ("struct FeatureFlagsTweaksView: View {", "struct FeatureFlagRow: Identifiable {\n    let id: String\n    let name: String\n    let enabled: Bool\n}\n\nstruct FeatureFlagDomainSection: Identifiable {\n    let id: String\n    let domain: String\n    let flags: [FeatureFlagRow]\n}\n\nstruct FeatureFlagsTweaksView: View {"),
        ("private var filteredDomains: [(domain: String, flags: [(name: String, enabled: Bool)])] {", "private var filteredDomains: [FeatureFlagDomainSection] {"),
        ("return (domain, flags.keys.sorted().map { (name: $0, enabled: flags[$0] ?? false) })", "return FeatureFlagDomainSection(id: domain, domain: domain, flags: flags.keys.sorted().map { FeatureFlagRow(id: $0, name: $0, enabled: flags[$0] ?? false) })"),
        ("return (domain, matches.map { (name: $0, enabled: flags[$0] ?? false) })", "return FeatureFlagDomainSection(id: domain, domain: domain, flags: matches.map { FeatureFlagRow(id: $0, name: $0, enabled: flags[$0] ?? false) })"),
    ],
}
for n, pairs in symbol_fixes.items():
    fp = target / n
    txt = fp.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in txt:
            raise SystemExit("fix_tweaks: symbol anchor not found in " + n + ": " + old[:40])
        txt = txt.replace(old, new)
    fp.write_text(txt, encoding="utf-8")
    print(f"Fixed symbols in {n}")

# 1c. iOS 15 compatibility for SystemTweaksView (NavigationLink(title) is iOS 16+)
st_path = target / "SystemTweaksView.swift"
st = st_path.read_text(encoding="utf-8")
st_links = [
    ("System Tweaks", """TweakListView(
                            catalog: SystemTweaksCatalog.tweaks,
                            domains: SystemTweaksCatalog.domains,
                            groupOrder: SystemTweaksCatalog.groups,
                            navigationTitle: "System Tweaks",
                            intro: "Curated SpringBoard and system preference switches. Keys may not work on every iOS build; the app reports honestly what stuck.",
                            respringOnApply: true
                        )"""),
    ("Camera Tweaks", """TweakListView(
                            catalog: CameraTweaksCatalog.tweaks,
                            domains: CameraTweaksCatalog.domains,
                            groupOrder: CameraTweaksCatalog.groups,
                            navigationTitle: "Camera Tweaks",
                            intro: "Camera preference switches.",
                            respringOnApply: false
                        )"""),
    ("Animation Tweaks", """TweakListView(
                            catalog: AnimationTweaksCatalog.tweaks,
                            domains: AnimationTweaksCatalog.domains,
                            groupOrder: AnimationTweaksCatalog.groups,
                            navigationTitle: "Animation Tweaks",
                            intro: "Animation and UI speed preferences, including UIAnimationDragCoefficient.",
                            respringOnApply: true
                        )"""),
    ("Liquid Glass / Safe Solarium", "LiquidGlassTweaksView()"),
    ("Feature Flags / CornerPocket", "FeatureFlagsTweaksView()"),
]
for title, dest in st_links:
    old = 'NavigationLink("%s") {\n                        %s\n                    }' % (title, dest)
    new = 'NavigationLink(destination: %s) {\n                        Text("%s")\n                    }' % (dest, title)
    if old not in st:
        raise SystemExit("fix_tweaks: SystemTweaksView link anchor not found: " + title)
    st = st.replace(old, new, 1)
st_path.write_text(st, encoding="utf-8")
print("Fixed iOS 15 links in SystemTweaksView.swift")

# 1d. PasscodeThemesCore: resolve() is called from a background queue; remove MainActor isolation
pt_path = target / "PasscodeThemesCore.swift"
if pt_path.exists():
    pt = pt_path.read_text(encoding="utf-8")
    old = "    private static func resolve(_ value: String, base: URL) -> URL? {"
    new = "    nonisolated private static func resolve(_ value: String, base: URL) -> URL? {"
    if old in pt:
        pt = pt.replace(old, new, 1)
        pt_path.write_text(pt, encoding="utf-8")
        print("Fixed actor isolation in PasscodeThemesCore.swift")

# 1e. TweakPreferenceStore: SBFileIO.readOptional throws; add try? where missing
tp_path = target / "TweakPreferenceStore.swift"
tp = tp_path.read_text(encoding="utf-8")
tp_reps = [
    ("guard let data = SBFileIO.readOptional(path) else { return [:] }",
     "guard let data = try? SBFileIO.readOptional(path) else { return [:] }"),
    ("let originalData = exists ? (try? SBFileIO.readOptional(path)) : nil",
     "let originalData: Data?\n        if exists { originalData = try? SBFileIO.readOptional(path) } else { originalData = nil }"),
]
for old, new in tp_reps:
    if old not in tp:
        raise SystemExit("fix_tweaks: TweakPreferenceStore anchor not found: " + old[:40])
    tp = tp.replace(old, new)
tp_path.write_text(tp, encoding="utf-8")
print("Fixed throwing SBFileIO calls in TweakPreferenceStore.swift")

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
    old_src = "C00000000000000000000003 /* ShenWallRecovery.swift in Sources */, );";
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
ls_path = ROOT / "ShenWall" / "en.lproj" / "Localizable.strings"
ls = ls_path.read_text(encoding="utf-8")
if '"tab_tweaks"' not in ls:
    ls = ls.replace('"tab_passcode" = "Passcode Themes";',
                    '"tab_passcode" = "Passcode Themes";\n"tab_tweaks" = "System Tweaks";', 1)
    ls_path.write_text(ls, encoding="utf-8")
    print("Patched Localizable.strings")

# 4b. Same tab title in the other languages
locales = {
    "ru": ('"tab_passcode" = "Темы код-пароля";', "Твики системы"),
    "de": ('"tab_passcode" = "Passcode-Themen";', "System-Tweaks"),
    "es": ('"tab_passcode" = "Temas del código";', "Ajustes del sistema"),
    "zh-Hans": ('"tab_passcode" = "锁屏密码主题";', "系统调整"),
}
for loc, (anchor, title) in locales.items():
    lp = ROOT / "ShenWall" / f"{loc}.lproj" / "Localizable.strings"
    if not lp.exists():
        continue
    text = lp.read_text(encoding="utf-8")
    if '"tab_tweaks"' in text or anchor not in text:
        continue
    text = text.replace(anchor, anchor + f'\n"tab_tweaks" = "{title}";', 1)
    lp.write_text(text, encoding="utf-8")
    print(f"Patched Localizable.strings ({loc})")

print("fix_tweaks done")
