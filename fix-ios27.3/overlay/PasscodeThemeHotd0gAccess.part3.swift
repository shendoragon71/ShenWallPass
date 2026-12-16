    }

    func endAccess(_ grant: PasscodeThemeAccessGrant) {
        guard let box = grant.token as? GrantBox else { return }
        switch box.grant {
        case .kamui(let handle):
            hd_kamui_end(handle)
        }
    }

    // MARK: - hotd0g helpers

    private static func grant(_ path: String) -> [String: Any] {
        hd_fid_grant(path) as? [String: Any] ?? [:]
    }

    private static func ok(_ info: [String: Any]) -> Bool {
        (info["ok"] as? NSNumber)?.boolValue == true
    }

    private static func describe(_ info: [String: Any]) -> String {
        let path = info["resolved"] as? String ?? info["path"] as? String ?? ""
        let token = info["tokenClass"] as? String ?? "none"
        let writable = (info["writable"] as? NSNumber)?.boolValue == true
        let stage = info["stage"] as? String ?? "?"
        let detail = info["detail"] as? String ?? info["error"] as? String ?? ""
        return "ok=\(ok(info)) stage=\(stage) token=\(token) writable=\(writable) path=\(path)" +
               (detail.isEmpty ? "" : " detail=\(detail)")
    }

    /// Find the TelephonyUI-* cache directory that exists on this device.
    private static func resolveTarget(preferred: String) -> URL {
        let requested = URL(fileURLWithPath: cachesPath + "/" + preferred, isDirectory: true)
        let listing = hd_list(cachesPath) as? [String: Any] ?? [:]
        guard (listing["ok"] as? NSNumber)?.boolValue == true,
              let entries = listing["entries"] as? [[String: Any]] else {
            hd_log_line("Passcode access: cannot list Caches (errno=\(listing["errnoValue"] ?? "?")); trying \(preferred)")
            return requested
        }

        var candidates: [(name: String, version: Int)] = []
        for entry in entries {
            guard let name = entry["name"] as? String,
                  (entry["isDir"] as? NSNumber)?.boolValue == true,
                  name.hasPrefix("TelephonyUI-") else { continue }
            let suffix = String(name.dropFirst("TelephonyUI-".count))
            guard allowedTargets.contains(name), let version = Int(suffix) else { continue }
            candidates.append((name, version))
        }
        candidates.sort { $0.version > $1.version }
        hd_log_line("Passcode access: TelephonyUI dirs on device: \(candidates.map(\.name).joined(separator: ", "))")

        if let match = candidates.first(where: { $0.name == preferred }) {
            return URL(fileURLWithPath: cachesPath + "/" + match.name, isDirectory: true)
        }
        if let newest = candidates.first {
            return URL(fileURLWithPath: cachesPath + "/" + newest.name, isDirectory: true)
        }
        return requested
    }
}
