# Third-Party Notices and Provenance

## 1. Upstream project: `sesame-root`

- **Project:** Sesame (`Haoyu-UT/sesame-root`)
- **URL:** https://github.com/Haoyu-UT/sesame-root
- **Base commit:** `c414f26a3f6398254908017a00865b81e52c680d`
- **License:** Apache License, Version 2.0 (full text in [`LICENSE`](LICENSE), copied
  byte-identically from the upstream repository's `LICENSE`)
- **Source tarball:** `https://codeload.github.com/Haoyu-UT/sesame-root/tar.gz/c414f26a3f6398254908017a00865b81e52c680d`
  - SHA-256: `63832ee34ed453aac27dece3e92fbbdca19ef1f3a0aecc5cd9e9927d9fc9f105`

### Modifications made in this repository's patch

`patches/sesame-c414f26a-v2333-draft.patch` applies cleanly with `git apply -p1` or
`patch -p1` to the unmodified tarball above and changes **only 5 files**
(138 insertions, 2 deletions):

1. `app/src/main/assets/kernel_profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf` — **new file** (133 lines).
2. `app/src/main/assets/kernel_profiles/index.conf` — adds a 2-line comment + exact
   kernel `release` mapping entry so `index.conf` resolves this kernel release to the
   new `.conf` file (95 bundled `.conf` files total, up from 94).
3. `app/build.gradle.kts` — adds `buildToolsVersion = "37.0.0"` inside `android { }`
   (so a locally installed native ARM64 build-tools directory is used instead of
   Maven's x86_64 build-tools).
4. `app/src/main/res/values/strings.xml` — changes `app_name` to
   `Sesame V2333 Draft (Untested)`.
5. `app/src/main/res/values-zh/strings.xml` — changes `app_name` to
   `Sesame V2333 Draft (Untested)`.

No Kotlin/Java UI or exploit-flow logic, Rust `profile-core` / `tools/extract_rs` code,
C/C++ native code, `assets/cli/` scripts, or native binary sources were modified.

Host-specific build-only overrides used locally (and **excluded** from the patch):
`gradle.properties` `android.aapt2FromMavenOverride` (points at a host-specific native
`aapt2` path), `local.properties` (`sdk.dir`/`ndk.dir`), and prebuilt
`app/src/main/jniLibs/arm64-v8a/*.so` build outputs.

## 2. Kernel profile provenance

- **Original upstream commit adding this exact-kernel profile:**
  `6a37d0c996286453ba46bfa09172515e7d0231f4`
  ("feat(profiles): bundle the issue #10 vivo T3x 5.10.246 timer profile (hand-finished)",
  2026-12-21; Apache-2.0, same repository).
  - File at that commit: 127 lines, SHA-256
    `33fb3ad980896fb7df672bba50b33af5aebb878d8b1443d6a1887818bb23afa1`.
  - Upstream retirement commit: `c414f26a3f6398254908017a00865b81e52c680d` (removed from bundled golden profiles).
- **Upstream device-test report:** `Haoyu-UT/sesame-root` issue #10
  (https://github.com/Haoyu-UT/sesame-root/issues/10) — reported on **vivo T3x 5G (`V2338`)**,
  Qualcomm SM6450, kernel `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918`:
  1 `exit code=0` success and 2 `exit code=4` `core_ctl` failures.
- **Change made here:** all constants/offsets of the retired profile were verified
  against the official **vivo Y18 V2333 KZ OTA** kernel, and exactly one key was added:
  `kernel.symbols.kptr_restrict = "0x279cde8"` (plus explanatory header comments
  recording derivation and verification). Result: 133 lines / 3,367 bytes, SHA-256
  `527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c`.

## 3. Official firmware used for static verification (not redistributed)

Only hashes and derived symbol offsets are published here; raw firmware partitions and
kernel images are **not** included in this repository.

- **OTA build:** `PD2327F_EX_A_16.2.15.0.W20.V000L1` (KZ region, full OTA package
  `20261112115940cefedb44f7a084d59dc7991f0a6a2203.zip`, 6,380,804,300 bytes, SHA-256
  `777dddee0ee5e3c77df3345070386bdcea1b56a4b008812d3877730b1db848da`)
- **`boot.img`:** 100,663,296 bytes, SHA-256
  `d494330a947c52627de30642d969ccd57c04f783344ca0b962aea7545298a260`
- **`Image.decompressed`:** 46,927,700 bytes, SHA-256
  `ed231ddc2a0bb57cae8e24b4ef7303a11cb84f05955418966d52007bc26d23d0`
  (banner `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918 #1 SMP PREEMPT Thu Jul 23 09:43:23 UTC 2026`)
- **`vendor_boot.img`:** 67,108,864 bytes, SHA-256
  `65f9f4fe093ded15eb5595e82b59d4f797810ebf24d2697e6298631ab2357be2`
- **Extracted `kallsyms.txt`:** 143,274 symbols, 6,775,688 bytes, SHA-256
  `862c76fc4b5d83a184cadfbcf64529e374deafa6ea66da8e76717cb95479a9b7`

## 4. Third-party components bundled by upstream `sesame-root`

The prebuilt APK bundles native executables and scripts produced from upstream
`sesame-root`'s own build scripts (including `ghostlock` C code and Rust
`ghostlock-extract` / profile loader, plus upstream bundled assets/scripts such as
`ksud` integration references and KernelSU-family manager package checks). Their
respective upstream licenses and copyright notices apply; no license headers or
notices in upstream source files were removed or altered by this patch.

The prebuilt APK is signed with an auto-generated **local Android debug key**
(`CN=Android Debug`), not any upstream release signing key.
