#!/usr/bin/env python3
import os
import sys

ROOT = sys.argv[1]
NL = chr(10)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as handle:
        return handle.read()


def write(rel, s):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as handle:
        handle.write(s)


def rep(s, old, new, rel, count=1):
    if old not in s:
        raise SystemExit("missing anchor in " + rel + ": " + old[:90])
    return s.replace(old, new, count)


# ---------------------------------------------------------------------------
# 1. ThemeManager: add the plain black "Classic" theme.
# ---------------------------------------------------------------------------
rel = "ShenWall/ThemeManager.swift"
s = read(rel)
s = rep(s,
        '    case astra, red, crimson = "raspberry", violet = "purple", orange, emerald, turquoise, yellow, platinum',
        '    case astra, red, crimson = "raspberry", violet = "purple", orange, emerald, turquoise, yellow, platinum, classic',
        rel)
s = rep(s,
        '    var id: String { rawValue }',
        '    var id: String { rawValue }' + NL + '    var isClassic: Bool { self == .classic }',
        rel)
s = rep(s,
        '        case .platinum: return "theme_platinum"',
        '        case .platinum: return "theme_platinum"' + NL + '        case .classic: return "theme_classic"',
        rel)
s = rep(s,
        '        case .platinum: return "AppIconPreviewPlatinum"',
        '        case .platinum: return "AppIconPreviewPlatinum"' + NL + '        case .classic: return "AppIconPreviewClassic"',
        rel)
s = rep(s,
        '        case .platinum: return 0xE8E0D0',
        '        case .platinum: return 0xE8E0D0' + NL + '        case .classic: return 0xEDEDED',
        rel)
s = rep(s,
        '        case .platinum: value = 0xFFF4DF',
        '        case .platinum: value = 0xFFF4DF' + NL + '        case .classic: value = 0xD0D0D0',
        rel)
s = rep(s,
        '        case .platinum: return Color(red: 0.40, green: 0.36, blue: 0.28)',
        '        case .platinum: return Color(red: 0.40, green: 0.36, blue: 0.28)' + NL + '        case .classic: return Color(red: 0.55, green: 0.55, blue: 0.57)',
        rel)
s = rep(s,
        '        case .platinum: value = 0xD8C9A6',
        '        case .platinum: value = 0xD8C9A6' + NL + '        case .classic: value = 0x8E8E93',
        rel)
write(rel, s)

# ---------------------------------------------------------------------------
# 2. ContentView: drop the separate Catalog tab, add the two buttons to
#    the custom wallpapers section, add the Classic theme surfaces.
# ---------------------------------------------------------------------------
rel = "ShenWall/ContentView.swift"
s = read(rel)

# 2a. HomeTab without catalog.
s = rep(s,
        '    case wallpapers, catalog, passcodes, gestalt, utilities',
        '    case wallpapers, passcodes, gestalt, utilities',
        rel)
s = rep(s,
        '        case .wallpapers: return "home_tab_wallpapers"' + NL + '        case .catalog: return "home_tab_catalog"' + NL + '        case .passcodes: return "home_tab_passcodes"',
        '        case .wallpapers: return "home_tab_wallpapers"' + NL + '        case .passcodes: return "home_tab_passcodes"',
        rel)
s = rep(s,
        '        case .wallpapers: return "photo.on.rectangle.angled"' + NL + '        case .catalog: return "wand.and.stars"' + NL + '        case .passcodes: return "circle.grid.3x3.fill"',
        '        case .wallpapers: return "photo.on.rectangle.angled"' + NL + '        case .passcodes: return "circle.grid.3x3.fill"',
        rel)

# 2b. State for the studio sheet.
s = rep(s,
        '    @State private var showWallpaperCatalog = false',
        '    @State private var showWallpaperCatalog = false' + NL + '    @State private var showWallpaperStudio = false',
        rel)

# 2c. Remove the catalog page from the home switch.
s = rep(s,
        '                            case .catalog:' + NL +
        '                                if #available(iOS 16.0, *) {' + NL +
        '                                    WallpaperStudioCatalogView(accent: accent, reduceTransparency: reduceTransparency)' + NL +
        '                                } else {' + NL +
        '                                    EmptyView()' + NL +
        '                                }' + NL,
        '',
        rel)

# 2d. Remove catalog availability.
s = rep(s,
        '                    case .catalog:' + NL +
        '                        if #available(iOS 16.0, *) { return true } else { return false }' + NL,
        '',
        rel)

# 2e. Home tabs header: no material blur in Classic.
old = ('                            .background {' + NL +
       '                                Rectangle()' + NL +
       '                                    .fill(.ultraThinMaterial)' + NL +
       '                                    .overlay(' + NL +
       '                                        LinearGradient(' + NL +
       '                                            colors: [Color.white.opacity(0.10), accent.opacity(0.07)],' + NL +
       '                                            startPoint: .top,' + NL +
       '                                            endPoint: .bottom' + NL +
       '                                        )' + NL +
       '                                    )' + NL +
       '                                    .ignoresSafeArea(edges: .horizontal)' + NL +
       '                            }')
new = ('                            .background {' + NL +
       '                                if palette == .classic {' + NL +
       '                                    Color.black.ignoresSafeArea(edges: .horizontal)' + NL +
       '                                } else {' + NL +
       '                                    Rectangle()' + NL +
       '                                        .fill(.ultraThinMaterial)' + NL +
       '                                        .overlay(' + NL +
       '                                            LinearGradient(' + NL +
       '                                                colors: [Color.white.opacity(0.10), accent.opacity(0.07)],' + NL +
       '                                                startPoint: .top,' + NL +
       '                                                endPoint: .bottom' + NL +
       '                                            )' + NL +
       '                                        )' + NL +
       '                                        .ignoresSafeArea(edges: .horizontal)' + NL +
       '                                }' + NL +
       '                            }')
s = rep(s, old, new, rel)

# 2f. Custom wallpapers: two buttons under the import button.
old = ('                StudioActionButton(accent: accent, reduceTransparency: reduceTransparency) {' + NL +
       '                    haptic()' + NL +
       '                    showWallpaperCatalog = true' + NL +
       '                } label: {' + NL +
       '                    HStack(spacing: 12) {' + NL +
       '                        Image(systemName: "square.grid.2x2.fill")' + NL +
       '                            .font(.system(size: 17, weight: .semibold))' + NL +
       '                            .frame(width: 38, height: 38)' + NL +
       '                            .background(accent.opacity(0.14), in: RoundedRectangle(cornerRadius: 12, style: .continuous))' + NL +
       '                        VStack(alignment: .leading, spacing: 3) {' + NL +
       '                            Text("Каталог обоев")' + NL +
       '                                .font(.system(size: 14, weight: .semibold, design: .rounded))' + NL +
       '                            Text("Обои: Apple, Custom и Classic")' + NL +
       '                                .font(.system(size: 10, weight: .medium, design: .rounded))' + NL +
       '                                .foregroundStyle(.secondary)' + NL +
       '                                .lineLimit(2)' + NL +
       '                                .multilineTextAlignment(.leading)' + NL +
       '                        }' + NL +
       '                        Spacer(minLength: 0)' + NL +
       '                        Image(systemName: "chevron.right")' + NL +
       '                            .font(.system(size: 11, weight: .bold))' + NL +
       '                            .foregroundStyle(.secondary)' + NL +
       '                    }' + NL +
       '                    .foregroundStyle(.primary)' + NL +
       '                    .padding(12)' + NL +
       '                    .frame(maxWidth: .infinity, minHeight: 60, alignment: .leading)' + NL +
       '                    .contentShape(RoundedRectangle(cornerRadius: 18, style: .continuous))' + NL +
       '                }' + NL +
       '                .accessibilityIdentifier("wallpaper-catalog")')
new = ('                HStack(spacing: 10) {' + NL +
       '                    Button {' + NL +
       '                        haptic()' + NL +
       '                        showWallpaperCatalog = true' + NL +
       '                    } label: {' + NL +
       '                        Label("Каталог", systemImage: "square.grid.2x2.fill")' + NL +
       '                            .font(.system(size: 12, weight: .semibold, design: .rounded))' + NL +
       '                            .frame(maxWidth: .infinity, minHeight: 44)' + NL +
       '                    }' + NL +
       '                    .buttonStyle(.bordered)' + NL +
       '                    .tint(accent)' + NL +
       '                    .accessibilityIdentifier("wallpaper-catalog")' + NL +
       NL +
       '                    Button {' + NL +
       '                        haptic()' + NL +
       '                        showWallpaperStudio = true' + NL +
       '                    } label: {' + NL +
       '                        Label("Создание", systemImage: "wand.and.stars")' + NL +
       '                            .font(.system(size: 12, weight: .semibold, design: .rounded))' + NL +
       '                            .frame(maxWidth: .infinity, minHeight: 44)' + NL +
       '                    }' + NL +
       '                    .buttonStyle(.bordered)' + NL +
       '                    .tint(accent)' + NL +
       '                    .accessibilityIdentifier("wallpaper-studio")' + NL +
       '                }')
s = rep(s, old, new, rel)

# 2g. Sheet for the creation studio.
old = ('        .sheet(isPresented: $showWallpaperCatalog) {' + NL +
       '            WallpaperCatalogView(accent: accent)' + NL +
       '                .environmentObject(library)' + NL +
       '        }')
new = old + NL + ('        .sheet(isPresented: $showWallpaperStudio) {' + NL +
       '            if #available(iOS 16.0, *) {' + NL +
       '                NavigationStack {' + NL +
       '                    ScrollView(showsIndicators: false) {' + NL +
       '                        WallpaperStudioCatalogView(accent: accent, reduceTransparency: reduceTransparency)' + NL +
       '                    }' + NL +
       '                }' + NL +
       '                .preferredColorScheme(.dark)' + NL +
       '                .environment(\\.shenWallPalette, palette)' + NL +
       '            }' + NL +
       '        }')
s = rep(s, old, new, rel)

# 2h. ThemeBackground: plain black for Classic.
old = ('            ZStack {' + NL +
       '                if palette == .astra {' + NL +
       '                    astraScene(size: size)' + NL +
       '                } else {' + NL +
       '                    neonScene(size: size)' + NL +
       '                }' + NL +
       '            }')
new = ('            ZStack {' + NL +
       '                if palette == .classic {' + NL +
       '                    Color.black' + NL +
       '                } else if palette == .astra {' + NL +
       '                    astraScene(size: size)' + NL +
       '                } else {' + NL +
       '                    neonScene(size: size)' + NL +
       '                }' + NL +
       '            }')
s = rep(s, old, new, rel)

# 2i. StudioGlassCard: flat dark card for Classic.
old = ('    var body: some View {' + NL +
       '        content' + NL +
       '            .padding(16)' + NL +
       '            .background { glassBody }' + NL +
       '            .clipShape(shape)' + NL +
       '            .overlay {' + NL +
       '                rim' + NL +
       '                    .allowsHitTesting(false)' + NL +
       '            }' + NL +
       '            .overlay(alignment: .topTrailing) {' + NL +
       '                if isPearl, !reduceTransparency, case .featured = surface {' + NL +
       '                    AstraSparkle()' + NL +
       '                        .fill(' + NL +
       '                            LinearGradient(' + NL +
       '                                colors: [Color.white.opacity(0.85), Color.pearlIce.opacity(0.45), Color.clear],' + NL +
       '                                startPoint: .top,' + NL +
       '                                endPoint: .bottom' + NL +
       '                            )' + NL +
       '                        )' + NL +
       '                        .frame(width: 46, height: 46)' + NL +
       '                        .padding(16)' + NL +
       '                        .allowsHitTesting(false)' + NL +
       '                }' + NL +
       '            }' + NL +
       '            .shadow(color: (isPearl ? Color.pearlIce : accent).opacity(reduceTransparency ? 0 : 0.42), radius: 22, x: 0, y: 10)' + NL +
       '            .shadow(color: Color.black.opacity(0.38), radius: 12, x: 0, y: 6)' + NL +
       '    }')
new = ('    var body: some View {' + NL +
       '        if palette == .classic {' + NL +
       '            content' + NL +
       '                .padding(16)' + NL +
       '                .background(shape.fill(Color(red: 0.09, green: 0.09, blue: 0.10)))' + NL +
       '                .clipShape(shape)' + NL +
       '                .overlay {' + NL +
       '                    shape.strokeBorder(Color.white.opacity(0.08), lineWidth: 0.7)' + NL +
       '                }' + NL +
       '        } else {' + NL +
       '            content' + NL +
       '                .padding(16)' + NL +
       '                .background { glassBody }' + NL +
       '                .clipShape(shape)' + NL +
       '                .overlay {' + NL +
       '                    rim' + NL +
       '                        .allowsHitTesting(false)' + NL +
       '                }' + NL +
       '                .overlay(alignment: .topTrailing) {' + NL +
       '                    if isPearl, !reduceTransparency, case .featured = surface {' + NL +
       '                        AstraSparkle()' + NL +
       '                            .fill(' + NL +
       '                                LinearGradient(' + NL +
       '                                    colors: [Color.white.opacity(0.85), Color.pearlIce.opacity(0.45), Color.clear],' + NL +
       '                                    startPoint: .top,' + NL +
       '                                    endPoint: .bottom' + NL +
       '                                )' + NL +
       '                            )' + NL +
       '                            .frame(width: 46, height: 46)' + NL +
       '                            .padding(16)' + NL +
       '                            .allowsHitTesting(false)' + NL +
       '                    }' + NL +
       '                }' + NL +
       '                .shadow(color: (isPearl ? Color.pearlIce : accent).opacity(reduceTransparency ? 0 : 0.42), radius: 22, x: 0, y: 10)' + NL +
       '                .shadow(color: Color.black.opacity(0.38), radius: 12, x: 0, y: 6)' + NL +
       '        }' + NL +
       '    }')
s = rep(s, old, new, rel)

# 2j. StudioGlassSurface: flat pill for Classic.
old = ('        let capsule = Capsule()' + NL +
       '        ZStack {' + NL +
       '            if reduceTransparency {' + NL +
       '                capsule.fill(ShenTheme.panel)' + NL +
       '            } else {' + NL +
       '                materialLayer(capsule)' + NL +
       '                capsule.fill(' + NL +
       '                    LinearGradient(' + NL +
       '                        colors: fillColors,' + NL +
       '                        startPoint: .topLeading,' + NL +
       '                        endPoint: .bottomTrailing' + NL +
       '                    )' + NL +
       '                )' + NL +
       '                AstraIceTexture(strength: iceStrength, seed: iceSeed)' + NL +
       '                    .clipShape(capsule)' + NL +
       '            }' + NL +
       '        }' + NL +
       '        .overlay {' + NL +
       '            capsule.strokeBorder(' + NL +
       '                LinearGradient(' + NL +
       '                    colors: rimColors,' + NL +
       '                    startPoint: .topLeading,' + NL +
       '                    endPoint: .bottomTrailing' + NL +
       '                ),' + NL +
       '                lineWidth: 0.9' + NL +
       '            )' + NL +
       '            .allowsHitTesting(false)' + NL +
       '        }')
new = ('        let capsule = Capsule()' + NL +
       '        ZStack {' + NL +
       '            if palette == .classic {' + NL +
       '                capsule.fill(Color(red: 0.11, green: 0.11, blue: 0.12))' + NL +
       '            } else if reduceTransparency {' + NL +
       '                capsule.fill(ShenTheme.panel)' + NL +
       '            } else {' + NL +
       '                materialLayer(capsule)' + NL +
       '                capsule.fill(' + NL +
       '                    LinearGradient(' + NL +
       '                        colors: fillColors,' + NL +
       '                        startPoint: .topLeading,' + NL +
       '                        endPoint: .bottomTrailing' + NL +
       '                    )' + NL +
       '                )' + NL +
       '                AstraIceTexture(strength: iceStrength, seed: iceSeed)' + NL +
       '                    .clipShape(capsule)' + NL +
       '            }' + NL +
       '        }' + NL +
       '        .overlay {' + NL +
       '            if palette == .classic {' + NL +
       '                capsule.strokeBorder(Color.white.opacity(0.09), lineWidth: 0.8)' + NL +
       '            } else {' + NL +
       '                capsule.strokeBorder(' + NL +
       '                    LinearGradient(' + NL +
       '                        colors: rimColors,' + NL +
       '                        startPoint: .topLeading,' + NL +
       '                        endPoint: .bottomTrailing' + NL +
       '                    ),' + NL +
       '                    lineWidth: 0.9' + NL +
       '                )' + NL +
       '                .allowsHitTesting(false)' + NL +
       '            }' + NL +
       '        }')
s = rep(s, old, new, rel)

# 2k. StudioButtonStyle: flat buttons for Classic.
s = rep(s,
        '    private func rimColors() -> [Color] {' + NL +
        '        if prominent {',
        '    private func rimColors() -> [Color] {' + NL +
        '        if palette == .classic {' + NL +
        '            return [Color.white.opacity(prominent ? 0.0 : 0.12)]' + NL +
        '        }' + NL +
        '        if prominent {',
        rel)
s = rep(s,
        '        let shape = RoundedRectangle(cornerRadius: prominent ? 24 : 20, style: .continuous)' + NL +
        '        if prominent {' + NL +
        '            ZStack {' + NL +
        '                shape.fill(prominentFill)',
        '        let shape = RoundedRectangle(cornerRadius: prominent ? 24 : 20, style: .continuous)' + NL +
        '        if palette == .classic {' + NL +
        '            shape.fill(prominent ? accent : Color(red: 0.12, green: 0.12, blue: 0.13))' + NL +
        '        } else if prominent {' + NL +
        '            ZStack {' + NL +
        '                shape.fill(prominentFill)',
        rel)
s = rep(s,
        '                    reduceTransparency || !isEnabled' + NL +
        '                        ? 0',
        '                    reduceTransparency || !isEnabled || palette == .classic' + NL +
        '                        ? 0',
        rel)
s = rep(s,
        '.scaleEffect(configuration.isPressed && !reduceMotion ? 0.985 : 1)',
        '.scaleEffect(configuration.isPressed && !reduceMotion && palette != .classic ? 0.985 : 1)',
        rel)
s = rep(s,
        '.animation(reduceMotion ? nil : .easeOut(duration: 0.17), value: configuration.isPressed)',
        '.animation((reduceMotion || palette == .classic) ? nil : .easeOut(duration: 0.17), value: configuration.isPressed)',
        rel)

# 2l. Selected home tab: flat accent fill for Classic.
old = ('        if selected {' + NL +
       '            ZStack {' + NL +
       '                LinearGradient(colors: [accent, accent.opacity(0.84), accent.opacity(0.68)], startPoint: .topLeading, endPoint: .bottomTrailing)' + NL +
       '                LinearGradient(colors: [Color.white.opacity(0.40), Color.white.opacity(0.02), Color.clear], startPoint: .topLeading, endPoint: UnitPoint(x: 0.6, y: 0.6))' + NL +
       '                AstraIceTexture(strength: homeTabIceStrength, seed: AstraIceTexture.seed("home-tab-" + item.rawValue))' + NL +
       '                    .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))' + NL +
       '            }' + NL +
       '        } else {')
new = ('        if selected {' + NL +
       '            if palette == .classic {' + NL +
       '                RoundedRectangle(cornerRadius: 22, style: .continuous).fill(accent)' + NL +
       '            } else {' + NL +
       '                ZStack {' + NL +
       '                    LinearGradient(colors: [accent, accent.opacity(0.84), accent.opacity(0.68)], startPoint: .topLeading, endPoint: .bottomTrailing)' + NL +
       '                    LinearGradient(colors: [Color.white.opacity(0.40), Color.white.opacity(0.02), Color.clear], startPoint: .topLeading, endPoint: UnitPoint(x: 0.6, y: 0.6))' + NL +
       '                    AstraIceTexture(strength: homeTabIceStrength, seed: AstraIceTexture.seed("home-tab-" + item.rawValue))' + NL +
       '                        .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))' + NL +
       '                }' + NL +
       '            }' + NL +
       '        } else {')
s = rep(s, old, new, rel)

# 2m. Header shadow off for Classic.
s = rep(s,
        '.shadow(color: accent.opacity(reduceTransparency ? 0 : 0.32), radius: 18, x: 0, y: 7)',
        '.shadow(color: accent.opacity((reduceTransparency || palette == .classic) ? 0 : 0.32), radius: 18, x: 0, y: 7)',
        rel)

write(rel, s)

# ---------------------------------------------------------------------------
# 3. PasscodeThemesView: plain import button for Classic.
# ---------------------------------------------------------------------------
rel = "ShenWall/PasscodeThemesView.swift"
s = read(rel)
old = ('    private var importButtonBackground: some View {' + NL +
       '        ZStack {' + NL +
       '            LinearGradient(' + NL +
       '                colors: [accent, accent.opacity(0.84), accent.opacity(0.66)],' + NL +
       '                startPoint: .topLeading,' + NL +
       '                endPoint: .bottomTrailing' + NL +
       '            )' + NL +
       '            LinearGradient(' + NL +
       '                colors: [Color.white.opacity(0.38), Color.white.opacity(0.02), Color.clear],' + NL +
       '                startPoint: .topLeading,' + NL +
       '                endPoint: UnitPoint(x: 0.6, y: 0.6)' + NL +
       '            )' + NL +
       '            AstraIceTexture(strength: importIceStrength, seed: 0x1A57_0000_0000_0001)' + NL +
       '                .clipShape(RoundedRectangle(cornerRadius: 21, style: .continuous))' + NL +
       '        }' + NL +
       '        .clipShape(RoundedRectangle(cornerRadius: 21, style: .continuous))' + NL +
       '    }')
new = ('    private var importButtonBackground: some View {' + NL +
       '        ZStack {' + NL +
       '            if palette == .classic {' + NL +
       '                accent' + NL +
       '            } else {' + NL +
       '                LinearGradient(' + NL +
       '                    colors: [accent, accent.opacity(0.84), accent.opacity(0.66)],' + NL +
       '                    startPoint: .topLeading,' + NL +
       '                    endPoint: .bottomTrailing' + NL +
       '                )' + NL +
       '                LinearGradient(' + NL +
       '                    colors: [Color.white.opacity(0.38), Color.white.opacity(0.02), Color.clear],' + NL +
       '                    startPoint: .topLeading,' + NL +
       '                    endPoint: UnitPoint(x: 0.6, y: 0.6)' + NL +
       '                )' + NL +
       '                AstraIceTexture(strength: importIceStrength, seed: 0x1A57_0000_0000_0001)' + NL +
       '                    .clipShape(RoundedRectangle(cornerRadius: 21, style: .continuous))' + NL +
       '            }' + NL +
       '        }' + NL +
       '        .clipShape(RoundedRectangle(cornerRadius: 21, style: .continuous))' + NL +
       '    }')
s = rep(s, old, new, rel)
write(rel, s)

# ---------------------------------------------------------------------------
# 4. Creation studio header name.
# ---------------------------------------------------------------------------
rel = "ShenWall/WallpaperStudioCatalogView.swift"
s = read(rel)
s = rep(s, '            Text("Каталог обоев")', '            Text("Создание обоев")', rel)
write(rel, s)

# ---------------------------------------------------------------------------
# 5. Localization for the new theme name.
# ---------------------------------------------------------------------------
loc = {
    "ru": "Классик",
    "en": "Classic",
    "de": "Klassisch",
    "es": "Clásico",
    "zh-Hans": "经典",
}
platinum = {
    "ru": '"theme_platinum" = "Платина";',
    "en": '"theme_platinum" = "Platinum";',
    "de": '"theme_platinum" = "Platin";',
    "es": '"theme_platinum" = "Platino";',
    "zh-Hans": '"theme_platinum" = "铂金";',
}
for code, value in loc.items():
    rel = "ShenWall/" + code + ".lproj/Localizable.strings"
    s = read(rel)
    anchor = platinum[code]
    line = '"theme_classic" = "' + value + '";'
    if '"theme_classic"' not in s:
        s = rep(s, anchor, anchor + NL + line, rel)
        write(rel, s)

print("Applied v2.6 icon, tabs and Classic theme fixes")
