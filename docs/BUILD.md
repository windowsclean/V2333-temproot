# Build guide (`docs/BUILD.md`)

This document explains how to reproduce the patched `sesame-root` source tree and
build your own debug APK, and documents the exact (non-default, Android-host) toolchain
used to produce the prebuilt release APK.

## 1. Get the patched source tree

From this repository root:

```sh
sh scripts/fetch-upstream.sh                 # writes ./upstream-src/
# or: sh scripts/fetch-upstream.sh /path/to/dir
```

What it does:
1. Downloads `https://codeload.github.com/Haoyu-UT/sesame-root/tar.gz/c414f26a3f6398254908017a00865b81e52c680d`
   with `curl` or `wget`.
2. Verifies tarball SHA-256 `63832ee34ed453aac27dece3e92fbbdca19ef1f3a0aecc5cd9e9927d9fc9f105` (fails closed on mismatch).
3. Extracts and applies `patches/sesame-c414f26a-v2333-draft.patch` using
   `git apply -p1` (if `git` is available) or `patch -p1 --no-backup-if-mismatch`.
4. Moves the tree to the destination and verifies the bundled profile's SHA-256 is
   `527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c`.

You can also do it manually:

```sh
curl -fL -o upstream.tar.gz \
  https://codeload.github.com/Haoyu-UT/sesame-root/tar.gz/c414f26a3f6398254908017a00865b81e52c680d
echo "63832ee34ed453aac27dece3e92fbbdca19ef1f3a0aecc5cd9e9927d9fc9f105  upstream.tar.gz" | sha256sum -c -
tar -xzf upstream.tar.gz
cd sesame-root-c414f26a3f6398254908017a00865b81e52c680d
git apply -p1 /path/to/patches/sesame-c414f26a-v2333-draft.patch
```

## 2. Expected patched files

Only these 5 files differ from pristine upstream `c414f26a3f6398254908017a00865b81e52c680d`:
- `app/build.gradle.kts`: `buildToolsVersion = "37.0.0"` added under `android {`.
- `app/src/main/assets/kernel_profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`: new draft profile.
- `app/src/main/assets/kernel_profiles/index.conf`: 2-line comment + release entry.
- `app/src/main/res/values/strings.xml`: `app_name` = `Sesame V2333 Draft (Untested)`.
- `app/src/main/res/values-zh/strings.xml`: `app_name` = `Sesame V2333 Draft (Untested)`.

Not included in the patch (intentionally host-local):
- `gradle.properties` `android.aapt2FromMavenOverride=...` (we pointed this to a native
  ARM64 `aapt2` binary on our Android build host; on a normal Linux/macOS x86_64 desktop
  Gradle's default Maven `aapt2` works and you should **not** set this).
- `local.properties` (`sdk.dir`, `ndk.dir`) — create your own, never commit it.
- `app/src/main/jniLibs/arm64-v8a/*.so` — produced by upstream's native build tasks.

## 3. Toolchain used for the published prebuilt APK

The prebuilt APK was compiled **natively on an Android ARM64 device** (Bionic userspace,
no PRoot, no x86_64 emulation), which is why a few host-specific shims were needed:

| Component | Exact version / configuration used |
|---|---|
| Gradle | `9.7.1` (`$PREFIX/opt/gradle-9.7.1/bin/gradle`) |
| Android Gradle Plugin (AGP) | `9.1.0` |
| Gradle JVM | JDK `25` (`java-25-openjdk`) |
| Kotlin/Java compile toolchain | `jvmToolchain(21)` (JDK `21`, upstream default unchanged) |
| Android SDK platform | `platforms/android-37.2` (`compileSdk 37`, extension/codename `17`) |
| Build tools | `build-tools/37.0.0` (pinned via `buildToolsVersion = "37.0.0"`) |
| `aapt2` | native ARM64 `aapt2` via `android.aapt2FromMavenOverride` (Gradle experimental option notice is expected) |
| NDK | local NDK wrapper shim reporting `27.2.12479018` vs upstream requested `28.2.13676358` → AGP emitted non-fatal `[CXX1104]` warning |
| C/C++ compiler | Termux/native `clang` & `clang++` `21` via the NDK wrapper clangs (`ONDK_HOME` unset) |
| Rust | `rustc` / `cargo` `1.100.1`, target `aarch64-linux-android`, built with `LZMA_API_STATIC=1` |

### Android-host native build shims required
Because our host was Bionic ARM64 rather than a standard glibc NDK installation:
- `local.properties` set `ndk.dir` to the NDK shim directory and `sdk.dir` to a local SDK
  containing `platforms/android-37.2` and `build-tools/37.0.0`.
- The shim's 32-bit ARM static `libc.a` needed a `pthread_atfork` stub shim to link
  upstream's 32-bit ARM static helper (`libghostlock32.so`, ELF32 `EXEC`).
- Rust `ghostlock-extract` was built with `LZMA_API_STATIC=1` so liblzma is linked
  statically (the resulting `libextract.so` has no `liblzma` `DT_NEEDED`).
- On a standard desktop Linux machine with real Android NDK `28.2.13676358` and standard
  SDK build-tools, **none of these Bionic-specific shims are needed** — use upstream's
  normal NDK/Gradle configuration (`ndk.dir` pointing to NDK `28.2.13676358`, standard
  `aapt2`, Rust target `aarch64-linux-android` installed via `rustup target add`).

## 4. Running the Gradle build

From the patched source root (with `local.properties` configured or `ANDROID_HOME` /
`ANDROID_NDK_HOME` exported):

```sh
LZMA_API_STATIC=1 ./gradlew :app:assembleDebug \
  --no-daemon --no-configuration-cache --max-workers=2 -Xmx3072m
```

(Or use your installed Gradle 9.7.1 binary directly instead of `./gradlew`.)

Observed result on our Android ARM64 host: **`BUILD SUCCESSFUL in 4m 36s`**, `rc=0`.
Gradle output path:
`build/app/outputs/apk/debug/Sesame-v1.2(1)-arm64-v8a-debug.apk`
(upstream redirects module build outputs under the repository-root `build/app/` directory).

Non-fatal warnings seen during our build:
- AGP `compileSdk 37.2` support notice
- `r8.gradual` and `android.aapt2FromMavenOverride` experimental-option notices
- `[CXX1104]` NDK version mismatch (`27.2.12479018` vs requested `28.2.13676358`)
- `stripDebugDebugSymbols` "packaging them as they are" (binaries were already stripped
  with `llvm-strip` before packaging into `jniLibs`)
- 2 Kotlin compiler warnings

## 5. Why your APK hash will differ from the prebuilt APK

1. **Wall-clock timestamp in DEX:** upstream `app/build.gradle.kts` registers
   `generateBuildInfo` with `outputs.upToDateWhen { false }`, writing
   `BuildInfo.kt` with `BUILD_TIME_EPOCH_MILLIS = System.currentTimeMillis()` and a
   formatted `BUILD_TIME_LABEL` on **every** build. Two builds of identical source
   therefore never have identical DEX/APK bytes.
2. **`versionCode` / `BUILD_IDENTITY` depend on `.git`:**
   - Extracted codeload tarball (no `.git`): `git rev-list --count HEAD` fails →
     `versionCode = 1`, `BUILD_IDENTITY = "unknown"` (this is what produced the
     prebuilt APK's `1` / `1.2` / `"unknown"`).
   - Inside a git clone/checkout with commits: `versionCode` = commit count and
     `BUILD_IDENTITY` = short git describe/hash (with dirty marker if uncommitted).
3. **Debug signing key:** `./gradlew assembleDebug` signs with your machine's local
   `~/.android/debug.keystore`. The published prebuilt APK was signed with our host's
   auto-generated debug key (cert SHA-256 `cb8781a92108e7926a8793431296effbd79d8ac9fe743eb88e228c9a8d1eae33`); your build will have a
   different signer certificate and cannot update-install over ours without
   uninstalling first.

## 6. Native binaries inside the APK

Sesame runs helper binaries from `applicationInfo.nativeLibraryDir`, packaged under
`lib/arm64-v8a/*.so`. `android:extractNativeLibs=true` and upstream's
`packaging { jniLibs { useLegacyPackaging = true } }` produce **Deflate-compressed**
`.so` entries in the ZIP — this is correct AGP behavior, because Android's
PackageManager extracts them to `nativeLibraryDir` at install time. Do not "fix" this
by repacking uncompressed without also changing `extractNativeLibs`.

Bundled native files in the published APK (all byte-identical to the built `jniLibs`,
stripped before packaging):

| APK entry | Size (B) | ELF type | SHA-256 |
|---|---:|---|---|
| `lib/arm64-v8a/libdfprobe.so` | 5,488 | AArch64 shared object | `f5ddc879d5e17d02001b208802279b5a640e5514432ff8bdc9141eeb7d8d2f3f` |
| `lib/arm64-v8a/libextract.so` | 3,942,176 | AArch64 PIE (`/system/bin/linker64`), static liblzma | `4fbe26708717a317158e8f7b16a7206ff4606d49e35efb4a639f2ede3eea1467` |
| `lib/arm64-v8a/libghostlock.so` | 660,848 | AArch64 PIE (`/system/bin/linker64`) | `22b97fbd8f8d12c0d704833e5f204bd2cd825678d7ef2a9e8ab4b2beff69c489` |
| `lib/arm64-v8a/libghostlock32.so` | 637,896 | ELF32 ARM EABI5 static `EXEC` | `3776f4e25a4504583d8af95ca29a29fa8ac94458de1ea9cb8a72eafad24ee453` |
| `lib/arm64-v8a/libtimer.so` | 1,143,904 | AArch64 static `EXEC` | `88e9186c42276c55a322b509e738b1535ca9c0068bf5705b01b80a224e713147` |

## 7. Build-host strings embedded in prebuilt native binaries

Because the prebuilt `.so` files were compiled on an Android Bionic host without
`--remap-path-prefix` or linker `-rpath` cleanup (and are published byte-identical
to the verified local build so their pinned SHA-256 values stay valid):
- `DT_NEEDED` of `libdfprobe.so`, `libextract.so`, and `libghostlock.so` contains
  **only** standard Bionic libraries (`libc.so`, `libm.so`, `libdl.so`). None has
  `liblzma.so` as `DT_NEEDED`.
- Those three ELFs carry a `DT_RUNPATH` equal to the build host's linker default
  search dir (`/data/user/0/com.oc.ide/files/usr/bin/../../usr/lib`). That directory
  does not exist on a V2333 target (and is inaccessible to shell UIDs), so the
  Bionic dynamic linker simply skips it and resolves `libc.so`/`libm.so`/`libdl.so`
  from standard system paths. `libghostlock32.so` and `libtimer.so` are static
  executables with no `.dynamic` section.
- `libextract.so` (Rust) contains standard Rust panic `file!()` strings pointing at
  build-host cargo registry paths (`/data/user/0/com.oc.ide/files/.cargo/registry/...`).
  These are compile-time path strings only — no tokens, credentials, account names,
  or personal data are embedded.
