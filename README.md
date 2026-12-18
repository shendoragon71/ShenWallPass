# ShenWallPass

## Hotfix for iOS 27.3 (build 24C65)

Patch files are in `fix-ios27.3/`.

1. Extract `ShenWall-project.zip`.
2. Go to the `ShenWall-project` folder.
3. Apply the parts in this order:

```sh
patch -p1 < ../fix-ios27.3/chunk1.patch
patch -p1 < ../fix-ios27.3/chunk1b.patch
patch -p1 < ../fix-ios27.3/chunk2.patch
patch -p1 < ../fix-ios27.3/chunk3.patch
patch -p1 < ../fix-ios27.3/chunk4.patch
```

What the patch changes:

- Class-7: the route is attempted on every iOS build, including iOS 27.3. It reuses the inode sweep and writes grant diagnostics to the log.
- hotd0g: a refused XPC connection (4097) is no longer treated as connected. The app retries with a fresh connection, closes dead connections, stops waiting when the connection drops, and logs the signing identity and a hint about the Shortcuts app, device restart, and bundle ID match.

## Important: bundle ID must match the signature

The Siri Shortcuts service accepts an app only when the bundle ID in its signature (the `application-identifier` entitlement) matches the installed bundle ID. Otherwise it closes the connection with error 4097.

The app uses `com.shenwall.app` everywhere. The Xcode project sets `PRODUCT_BUNDLE_IDENTIFIER = com.shenwall.app`, `codemagic.yaml` sets `BUNDLE_ID` to `com.shenwall.app`, and the build passes that value to `xcodebuild` and checks the finished IPA. Sign the app with a profile whose app ID is `com.shenwall.app`. If the log line `hotd0g identity: service sees "..."` shows another ID, the signing profile uses a different app ID.

## Passcode themes (.passthm) on iOS 27.3

Chunk 5 makes passcode theme install use the hotd0g FileProvider `fid` route (`/private/var/mobile/Library`, `Caches`, then the `TelephonyUI-*` cache) and only falls back to Class-7. It also picks the `TelephonyUI-*` directory that exists on the device, writes every localized asset variant (including files that do not exist yet), and removes theme-created files on Restore. If Apply still fails, the log now shows which hotd0g grant failed and which `TelephonyUI-*` directories were found.

In `codemagic.yaml` chunk 5 is applied as `fix-ios27.3/chunk5-installer.patch` plus the three overlay parts in `fix-ios27.3/overlay/` that rebuild `ShenWall/PasscodeThemeHotd0gAccess.swift`.
