# Verification & static evidence (`docs/VERIFICATION.md`)

Everything below is **host-side static or offline verification** of the profile,
patched source, and prebuilt APK. None of it executes an exploit on a phone or proves
that V2333 can be rooted by this draft.

## 1. Target identity & OTA kernel provenance

| Field | Exact value |
|---|---|
| Device | vivo Y18 (`V2333`), product `PD2327PF_EX`, flavor `PD2327PF_EX` (BBK `PD2327F_EX`) |
| Region | Kazakhstan (`KZ`) |
| Android / API | Android 16 / SDK 36 (OriginOS 6) |
| OTA build | `PD2327PF_EX_A_16.2.15.0.W20.V000L1` (build display `PD2327PF_EX_A_16.2.15.0.W20`) |
| Build fingerprint (`ro.build.fingerprint`) | `vivo/V2333/V2333:16/BP2A.250605.031.A3_CS/compiler261112093403:user/release-keys` |
| Security patch | `2026-11-01` |
| Kernel release (`uname -r`) | `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918` |
| SoC / RAM / pages | MediaTek MT6768 (`MT6769V/CZ`, 8× Cortex-A53), 6 GB RAM, 4 KB pages, non-A/B |
| Verified boot (reported) | Bootloader locked, `verifiedbootstate=green`, dm-verity enforcing, `persist.sys.is_root=0` (at report time) |

Full official KZ OTA package:
- File `20261112115940cefedb44f7a084d59dc7991f0a6a2203.zip`, 6,380,804,300 B, SHA-256
  `777dddee0ee5e3c77df3345070386bdcea1b56a4b008812d3877730b1db848da`
- `boot.img` (100,663,296 B) SHA-256 `d494330a947c52627de30642d969ccd57c04f783344ca0b962aea7545298a260`
- `Image.decompressed` (46,927,700 B) SHA-256 `ed231ddc2a0bb57cae8e24b4ef7303a11cb84f05955418966d52007bc26d23d0`
  - Banner: `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918 #1 SMP PREEMPT Thu Jul 23 09:43:23 UTC 2026` (clang/LLD 12.0.5)
- `vendor_boot.img` (67,108,864 B) SHA-256 `65f9f4fe093ded15eb5595e82b59d4f797810ebf24d2697e6298631ab2357be2`
  - Unpacked: 237 files / 221 `.ko` modules; includes `vr.ko` (`4f263d7d…`, srcversion
    `24A5819AFFD6B527D72C61E`, vermagic `5.10.246-android12-9-g3efaff6e86ad-dirty`);
    **`hooks_defend` and `mem_hooks` are absent** from this `vendor_boot.img` ramdisk.

> Fingerprint note: `compiler261116112719` belongs to a different phone model (iQOO
> `I2404`), **not** V2333. V2333's build fingerprint compiler token is
> `compiler261112093403`.

## 2. Draft profile derivation

- Base: upstream retired profile added in `6a37d0c996286453ba46bfa09172515e7d0231f4` and removed in
  `c414f26a3f6398254908017a00865b81e52c680d`.
- Only functional change: added `kernel.symbols.kptr_restrict = "0x279cde8"`,
  which `c414f26a` `--vivo` validation requires for guard-neutralising profiles.
  Offset verified against exact kallsyms:
  `0x279cde8 + 0xffffffc008000000 = 0xffffffc00a79cde8` (`kptr_restrict` in kallsyms,
  raw `u32 == 0` in `Image.decompressed`).
- Static key parameters confirmed on the exact V2333 `Image.decompressed`:
  - `schema_version = 4`, `task_alloc_size = 4736`
  - `cred` `request_size = 168` / `alloc_size = 192`
  - `trace.gfp` offset `20` size `4`, `match_bits = 21`
  - `node_offset = 120`, `object_size = 264`
  - timer call site `0x27b618`, `task_alloc` `low_bits = 0x126544`
  - `selinux_blob_sizes = [24,16,40,8,4,0,0,0]` (cred blob at offset 0, `lbs_cred = 24`)
  - `pipeline_order = ["timer"]`, `requires_w1 = false`, `ghostlock = null`, `devices = null`
- Final profile SHA-256: `527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c` (3,367 bytes; byte-identical to the APK asset and
  `profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`).

## 3. Upstream Rust validator (`ghostlock-extract --verify-profile`)

Upstream `tools/extract_rs` (`ghostlock-extract`) at `c414f26a3f6398254908017a00865b81e52c680d` was built on the host
with `LZMA_API_STATIC=1` (binary SHA-256
`5638df479a863aca1b54a9f0c2392f69aedf917df3ebf2e95f2d730ca0d3e7c1`) and run as a pure
profile-document validator (`--verify-profile --format json`, no exploit execution).

Result in **all three modes**, `rc=0` (captured in `docs/profile-rust-verify.log`):

| Mode | `valid` | `pipeline_order` | `requires_w1` | `timer_supported` | `errors` |
|---|---|---|---|---|---|
| `--verify-profile` | `true` | `["timer"]` | `false` | `true` | `[]` |
| `--verify-profile --vivo` | `true` | `["timer"]` | `false` | `true` | `[]` |
| `--verify-profile --vivo --soc-family mtk` | `true` | `["timer"]` | `false` | `true` | `[]` |

## 4. Independent Python static validator

Script: `scripts/validate_sesame_profile_static.py` (runs offline; never touches a device).
Against exact V2333 `kallsyms.txt` (143,274 symbols, SHA-256
`862c76fc4b5d83a184cadfbcf64529e374deafa6ea66da8e76717cb95479a9b7`) and
`Image.decompressed` (`ed231ddc…`):

```
SUMMARY PASS=46 FAIL=0 WARN=0
```

Full output: `docs/profile-static-verify.log`.
Without `--image`, it runs all HOCON/schema/range/kallsyms/`KIMAGE_TEXT_BASE` checks and
skips only the 4 raw-`Image` u32 checks with a `WARN` (`SUMMARY PASS=42 FAIL=0 WARN=1`).

## 5. Prebuilt APK offline verification

APK SHA-256 `596c8575fb890b5fdf2c76179ea4ccf411482ea9f2efd0be6c41dc098dee5f31` (24,786,206 B). Verified with `aapt2 dump badging`,
`aapt2 dump xmltree AndroidManifest.xml`, `apksigner verify -v --print-certs`, DEX string
inspection, and `cmp` / SHA-256 of extracted assets and `lib/` entries:

- `package: name='com.sesame.app' versionCode='1' versionName='1.2'`
- `minSdkVersion:'31'`, `targetSdkVersion:'37'`, `native-code: 'arm64-v8a'`
- `application-label:'Sesame V2333 Draft (Untested)'`
- `application-debuggable`, `android:extractNativeLibs = true`
- Launchable activity: `com.sesame.app.ui.MainActivity`
- Signatures: **v2 = true, v1 = false, v3 = false**; 1 signer, RSA-2048,
  DN `C=US, O=Android, CN=Android Debug`, cert SHA-256
  `cb8781a92108e7926a8793431296effbd79d8ac9fe743eb88e228c9a8d1eae33`
- Bundled `assets/kernel_profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf` extracted and compared byte-for-byte
  (`cmp` OK) with `profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`; `index.conf` contains the exact release entry.
- Bundled `.conf` count in `assets/kernel_profiles/`: **95** (94 upstream + 1 draft).
- DEX contains `BUILD_IDENTITY` value `"unknown"` (tarball build, no `.git`).
- All 5 `lib/arm64-v8a/*.so` entries match the stripped `jniLibs` binaries byte-for-byte
  (hashes in `docs/BUILD.md`); `libextract.so` has no `liblzma` dependency.
- Compressed `.so` ZIP entries are expected and correct given `extractNativeLibs=true`
  (AGP `9.1.0` `NativeLibrariesPackagingMode` bytecode check confirmed `COMPRESSED`).

## 6. Patch & source tree verification

- `git apply --check -p1 patches/sesame-c414f26a-v2333-draft.patch` on a fresh extract of
  upstream tarball `63832ee34ed453aac27dece3e92fbbdca19ef1f3a0aecc5cd9e9927d9fc9f105`: **PASS**.
- `patch -p1` application on a fresh extract: **PASS**, producing the exact 5-file
  source diff (no `jniLibs/`, no `gradle.properties` host override, no `local.properties`).

## 7. Target device state & user-reported root (important caveats)

- The 2026-12-31 16:58:45 read-only collector report on V2333 showed:
  - App-level UID only (`CapEff=0`, `Seccomp=2`); `/proc/kallsyms`, `kptr_restrict`,
    `/sys/fs/selinux/enforce`, tracefs (`gid=3012`), and BTF unreadable at app UID;
    `perf_event_paranoid=-1`; summary label said "Enforcing" but `getenforce` exited 1
    (unverified at app UID).
  - Shizuku **13.6.0** installed and granted, but the **collector's own** uid-2000 deep
    collection crashed in `ShizukuRemoteProcess.exitValue()` ("process hasn't exited"),
    so uid-2000 SELinux/tracefs/slab state was not captured by that report. (Sesame
    talks to Shizuku binder directly and does not use that collector's script path.)
  - **No KernelSU-family manager installed**, no root (`persist.sys.is_root=0`).
  - AEE crash history present: `persist.vendor.aeev.last.boot.reason=shutdown,userrequested`,
    `db.count=4`, `fatal_db.count=4`.
- Later on 2026-12-31 (~15:45 UTC), the user reported **`Vivo y18 worked root`** and
  stated they ran this APK and obtained root. **Recorded as a user-reported success,
  not independently verified:** no Sesame `Export report` zip, `work/execute.log`,
  root-manager details, or `su -c 'id; getenforce; uname -r'` output has been provided,
  and current SELinux/module state is unmeasured. Treat this as a user report, not
  independently confirmed root evidence.
