# Sesame V2333 Draft (`v1.0-v2333-draft`)

Experimental, **static/offline-verified only** draft `timer` profile and debug-signed
Sesame APK for **vivo Y18 (`V2333`)** on exact kernel
`5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918`
(build `PD2327PF_EX_A_16.2.15.0.W20.V000L1`, Android 16, MT6768, 4K pages).

Based on `Haoyu-UT/sesame-root` commit `c414f26a3f6398254908017a00865b81e52c680d` (Apache-2.0).
This is **not** an official upstream Sesame release.

> **Root status: user-reported success with this APK — not independently verified.**
> A user reported `"Vivo y18 worked root"` on 2026-12-31 (~15:45 UTC) and stated they ran
> this APK and obtained root. No run log, exported report `.zip`, manager info, or `su`
> proof was supplied; the author never ran this APK on a phone.

## Assets

| Asset | Size | SHA-256 |
|---|---:|---|
| `Sesame-V2333-c414f26a-draft.apk` | 24,786,206 B | `596c8575fb890b5fdf2c76179ea4ccf411482ea9f2efd0be6c41dc098dee5f31` |
| `sesame-c414f26a-v2333-draft.patch` | see below | `e3d341a45ffba29c03e1a14ecdc91d8b78ad795eb9b108e02c392610c899a82a` |
| `SHA256SUMS` | repo file manifest | — |

`sesame-c414f26a-v2333-draft.patch` is byte-identical to
`patches/sesame-c414f26a-v2333-draft.patch` in the repo, and the APK is byte-identical to
`releases/Sesame-V2333-c414f26a-draft.apk` (local archive name
`Sesame-V2333-c414f26a-private-untested.apk` — same SHA-256, renamed for public release).

Verify downloads (from a directory containing the downloaded assets):

```sh
echo "596c8575fb890b5fdf2c76179ea4ccf411482ea9f2efd0be6c41dc098dee5f31  Sesame-V2333-c414f26a-draft.apk" | sha256sum -c -
echo "e3d341a45ffba29c03e1a14ecdc91d8b78ad795eb9b108e02c392610c899a82a  sesame-c414f26a-v2333-draft.patch" | sha256sum -c -
```

## APK details

- Package `com.sesame.app`, versionCode `1`, versionName `1.2`
  (`BUILD_IDENTITY="unknown"`), label **`Sesame V2333 Draft (Untested)`**.
- `minSdk 31` / `targetSdk 37`, `arm64-v8a` only, `debuggable=true`,
  `extractNativeLibs=true`.
- **v2-only debug signature**, DN `C=US, O=Android, CN=Android Debug`, cert SHA-256
  `cb8781a92108e7926a8793431296effbd79d8ac9fe743eb88e228c9a8d1eae33`. **Not** signed with an upstream Sesame key: if a differently-signed
  `com.sesame.app` is installed, Android will refuse `pm install -r` until that package
  is uninstalled (which erases that app's data — do so only deliberately).
- Bundles draft profile `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`
  (SHA-256 `527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c`) and selects it by exact `uname -r` via `index.conf`.

## What the profile is

Retired upstream exact-kernel profile from commit `6a37d0c` (retired in `c414f26a`)
**plus only** `kernel.symbols.kptr_restrict = "0x279cde8"`, verified against official
KZ OTA `boot.img` / `Image.decompressed` / kallsyms:
- Python static validator: `PASS=46 FAIL=0 WARN=0`
- Upstream Rust `--verify-profile`: `valid: true`, `timer_supported: true`,
  `requires_w1: false` in plain, `--vivo`, and `--vivo --soc-family mtk` modes.
- **No exploit logic changes** — patch touches only `buildToolsVersion = "37.0.0"`, the
  new `.conf`, `index.conf`, and EN/ZH `app_name` label.

## Risks & prerequisites (read docs before running anything)

1. **Cross-SoC / experimental provenance:** the base profile was only tested upstream
   on **Qualcomm SM6450 vivo T3x 5G (`V2338`)** (issue #10: 1 `exit code=0`, 2 `exit code=4`
   `core_ctl` fails). V2333 is **MediaTek MT6768** and uses experimental vivo `vr.ko`.
2. **Prerequisites:** Shizuku running + granted with working uid-2000 `UserService`
   on this MTK ROM, and a KernelSU-family manager installed for `handoff` endgame.
   On the 2026-12-31 device report, V2333 had **no root manager** and the collector's
   uid-2000 deep run failed in the collector itself. Read the app status and docs first.
3. **Safety rules:**
   - Exact V2333 kernel/build only — **never** run on any other phone/kernel
     (including iQOO `I2405` / `6.6.127-android15-8-…`).
   - **Full manual reboot** before any real attempt; **one attempt per boot**;
     explicit approval immediately beforehand.
   - **Never kill parked timer/helper processes** and **never run `ksud unload`** —
     they may hold fake-credential kernel pages; reboot to clean up.
   - `timer_test` intent extra (`am start -n com.sesame.app/.ui.MainActivity --ez timer_test true`)
     is a **read-only probe**, not a root run.

## Links

- Usage guide (read this first): https://github.com/windowsclean/V2333-temproot/blob/main/docs/USAGE.md
- Build guide: https://github.com/windowsclean/V2333-temproot/blob/main/docs/BUILD.md
- Verification evidence: https://github.com/windowsclean/V2333-temproot/blob/main/docs/VERIFICATION.md
- Source & scripts: https://github.com/windowsclean/V2333-temproot
