import Foundation

/// hotd0g (VoiceShortcuts + FileProvider `fid=<inode>`) access to the
/// TelephonyUI cache. Class-7 is only a last resort: it is patched on
/// iOS 27.3 and returns no sandbox token there.
struct Hotd0gPasscodeThemeAccess: PasscodeThemeSystemAccess {
    private enum ActiveGrant {
        case kamui(Int64)
    }

    private final class GrantBox {
        let grant: ActiveGrant
        init(_ grant: ActiveGrant) { self.grant = grant }
    }

    private static let allowedTargets: Set<String> = [
        "TelephonyUI-8", "TelephonyUI-9", "TelephonyUI-10", "TelephonyUI-11"
    ]
    private static let libraryPath = "/private/var/mobile/Library"
    private static let cachesPath = "/private/var/mobile/Library/Caches"

    func beginAccess(to directory: URL) throws -> PasscodeThemeAccessGrant {
        let standardized = directory.standardizedFileURL
        let targetName = standardized.lastPathComponent
        let parentCaches = standardized.deletingLastPathComponent()

        guard Self.allowedTargets.contains(targetName),
              parentCaches.path == URL(fileURLWithPath: Self.cachesPath, isDirectory: true).standardizedFileURL.path else {
            throw PasscodeThemeInstallerError.unexpectedTarget
        }

        let conn = hd_connect() as? [String: Any] ?? [:]
        guard (conn["ok"] as? NSNumber)?.boolValue == true else {
            throw PasscodeThemeInstallerError.accessDenied(
                "hotd0g XPC: \(conn["error"] as? String ?? "connect failed")"
            )
        }

        // 1. hotd0g LocalStorage route: grant Library, then Caches, then the
        // TelephonyUI directory itself. This is the same route that installs
        // wallpapers on iOS 27.3.
        var libraryGrant = Self.grant(Self.libraryPath)
        var cachesGrant = Self.grant(Self.cachesPath)
        if !Self.ok(libraryGrant) || !Self.ok(cachesGrant) {
            // Some iOS builds refuse LocalStorage fid for Library, but the
            // PhotosFileProvider traversal route still opens it (Swiss Knife
            // uses the same relative path on iOS 27.3).
            let libraryTraversal = hd_photos_grant(Self.libraryPath) as? [String: Any] ?? [:]
            let cachesTraversal = hd_photos_grant(Self.cachesPath) as? [String: Any] ?? [:]
            hd_log_line("Passcode access: photos traversal Library ok=\(Self.ok(libraryTraversal)) Caches ok=\(Self.ok(cachesTraversal))")
            libraryGrant = Self.grant(Self.libraryPath)
            cachesGrant = Self.grant(Self.cachesPath)
        }
        let parentInfo = "hotd0g Library=\(Self.describe(libraryGrant)) Caches=\(Self.describe(cachesGrant))"

        // Pick the directory that exists on this device. An archive usually
        // targets TelephonyUI-10; newer builds may use TelephonyUI-11.
        let targetURL = Self.resolveTarget(preferred: targetName)
        var targetGrant = Self.grant(targetURL.path)
        if !Self.ok(targetGrant) {
            // The bookmark bug in hotd0g can add write access on some builds.
            _ = hd_grant(targetURL.path)
            targetGrant = Self.grant(targetURL.path)
        }
        var status = hd_status(targetURL.path) as? [String: Any] ?? [:]
        var exists = (status["exists"] as? NSNumber)?.boolValue == true
        var isDir = (status["isDir"] as? NSNumber)?.boolValue == true
        var writable = (status["writable"] as? NSNumber)?.boolValue == true

        if !Self.ok(targetGrant) || !writable {
            let targetTraversal = hd_photos_grant(targetURL.path) as? [String: Any] ?? [:]
            hd_log_line("Passcode access: photos traversal target=\(targetURL.lastPathComponent) ok=\(Self.ok(targetTraversal)) state=\(targetTraversal["state"] as? String ?? "?")")
            targetGrant = Self.grant(targetURL.path)
            status = hd_status(targetURL.path) as? [String: Any] ?? [:]
            exists = (status["exists"] as? NSNumber)?.boolValue == true
            isDir = (status["isDir"] as? NSNumber)?.boolValue == true
            writable = (status["writable"] as? NSNumber)?.boolValue == true
        }

        // If no TelephonyUI-* directory exists at all, create the requested one.
        if !exists, Self.ok(cachesGrant) {
            try? FileManager.default.createDirectory(at: targetURL, withIntermediateDirectories: false)
            targetGrant = Self.grant(targetURL.path)
            status = hd_status(targetURL.path) as? [String: Any] ?? [:]
            exists = (status["exists"] as? NSNumber)?.boolValue == true
