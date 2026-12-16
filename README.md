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
```

What the patch changes:

- Class-7: Apple patched the Class-7 App Group path in iOS 27.3. The app now detects this and shows a clear message. It also reuses the inode sweep and writes grant diagnostics to the log.
- hotd0g: a refused XPC connection (4097) is no longer treated as connected. The app retries with a fresh connection, closes dead connections, stops waiting when the connection drops, and logs the signing identity and a hint about the Shortcuts app, device restart, and bundle ID match.
