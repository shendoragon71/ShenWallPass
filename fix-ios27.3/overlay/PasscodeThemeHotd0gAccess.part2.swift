            try? FileManager.default.createDirectory(at: targetURL, withIntermediateDirectories: false)
            targetGrant = Self.grant(targetURL.path)
            status = hd_status(targetURL.path) as? [String: Any] ?? [:]
            exists = (status["exists"] as? NSNumber)?.boolValue == true
            isDir = (status["isDir"] as? NSNumber)?.boolValue == true
            writable = (status["writable"] as? NSNumber)?.boolValue == true
        }

        hd_log_line("Passcode access: target=\(targetURL.lastPathComponent) " +
                    "hotd0g=\(Self.describe(targetGrant)) exists=\(exists) isDir=\(isDir) writable=\(writable)")

        if isDir && (Self.ok(targetGrant) || writable) {
            if !writable {
                hd_log_line("Passcode access: directory is not writable yet; per-file grants will be used.")
            }
            return PasscodeThemeAccessGrant(directoryURL: targetURL, token: nil)
        }

        // 2. Last resort: Kamui / Class-7 App Group. Works on iOS 27.0-27.2,
        // but not on builds where Apple closed worse_query.
        if hd_kamui_has_app_group() {
            var pathOut: NSString?
            var handleOut: Int64 = -1
            var detailOut: NSString?

            if hd_kamui_grant(targetURL.path, &pathOut, &handleOut, &detailOut),
               handleOut >= 0,
               let grantedPath = pathOut as String?, !grantedPath.isEmpty {
                return PasscodeThemeAccessGrant(
                    directoryURL: URL(fileURLWithPath: grantedPath, isDirectory: true),
                    token: GrantBox(.kamui(handleOut))
                )
            }
            let directDetail = (detailOut as String?) ?? "unknown"

            pathOut = nil
            handleOut = -1
            detailOut = nil
            if hd_kamui_grant(parentCaches.path, &pathOut, &handleOut, &detailOut),
               handleOut >= 0,
               let grantedCachesPath = pathOut as String?, !grantedCachesPath.isEmpty {
                let cachesURL = URL(fileURLWithPath: grantedCachesPath, isDirectory: true)
                let subURL = cachesURL.appendingPathComponent(targetURL.lastPathComponent, isDirectory: true)
                var dirFlag: ObjCBool = false
                if FileManager.default.fileExists(atPath: subURL.path, isDirectory: &dirFlag), dirFlag.boolValue {
                    return PasscodeThemeAccessGrant(
                        directoryURL: subURL,
                        token: GrantBox(.kamui(handleOut))
                    )
                }
                hd_kamui_end(handleOut)
            }
            let parentDetail = (detailOut as String?) ?? "unknown"
            throw PasscodeThemeInstallerError.accessDenied(
                "\(parentInfo) | target=\(targetURL.lastPathComponent) \(Self.describe(targetGrant)) exists=\(exists) isDir=\(isDir) writable=\(writable) | class7: [\(targetURL.lastPathComponent): \(directDetail)] [Caches: \(parentDetail)]"
            )
        }

        throw PasscodeThemeInstallerError.accessDenied(
            "\(parentInfo) | target=\(targetURL.lastPathComponent) \(Self.describe(targetGrant)) exists=\(exists) isDir=\(isDir) writable=\(writable)"
        )
