#!/usr/bin/env python3
import os
import sys

root = sys.argv[1]
path = os.path.join(root, "ShenWall/MobileGestaltView.swift")
s = open(path, encoding="utf-8").read()

start = s.index("    var id: String {")
end = s.index("/// MobileGestalt editor.")
block = '''    var id: String {
        switch self {
        case .respring: return "respring"
        case .applied(let count): return "applied-\\(count)"
        case .restored: return "restored"
        case .restoreConfirm: return "restore"
        case .fullResetConfirm: return "full-reset-confirm"
        case .fullResetDone: return "full-reset-done"
        case .reloadConfirm: return "reload"
        case .caution(let preset): return "caution-\\(preset.id)"
        case .error(let message): return "error-\\(message)"
        }
    }
}

'''
s = s[:start] + block + s[end:]

marker = "        case .reloadConfirm:\n            return Alert("
if "case .fullResetConfirm:\n            return Alert(" not in s:
    idx = s.index(marker)
    extra = '''        case .fullResetConfirm:
            return Alert(
                title: Text(NSLocalizedString("mg_full_reset_confirm_title", comment: "")),
                message: Text(NSLocalizedString("mg_full_reset_confirm_message", comment: "")),
                primaryButton: .destructive(Text(NSLocalizedString("mg_full_reset", comment: ""))) { fullReset() },
                secondaryButton: .cancel(Text(NSLocalizedString("mg_cancel", comment: "")))
            )
        case .fullResetDone:
            return Alert(
                title: Text(NSLocalizedString("mg_applied_title", comment: "")),
                message: Text(NSLocalizedString("mg_full_reset_done", comment: "")),
                primaryButton: .default(Text(NSLocalizedString("mg_respring_button", comment: ""))) { triggerRespring() },
                secondaryButton: .cancel(Text(NSLocalizedString("mg_later", comment: "")))
            )
'''
    s = s[:idx] + extra + s[idx:]

open(path, "w", encoding="utf-8").write(s)
print("Fixed MobileGestalt alerts")
