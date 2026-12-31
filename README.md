# V2333 Temporary Root — Sesame Draft Profile & Patch

Research checkpoint and build recipe for **vivo Y18 (`V2333`, BBK `PD2327F_EX` / flavor `PD2327PF_EX`)**
on exact kernel **`5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918`**, based on
[`Haoyu-UT/sesame-root`](https://github.com/Haoyu-UT/sesame-root) commit
[`c414f26a3f6398254908017a00865b81e52c680d`](https://github.com/Haoyu-UT/sesame-root/commit/c414f26a3f6398254908017a00865b81e52c680d) (Apache-2.0).

> [!WARNING]
> **Experimental draft — static/offline verified only, NOT a proven working root chain.**
> - The bundled profile is an **upstream-retired** exact-kernel `timer`-only profile
>   (added in `6a37d0c`, retired in `c414f26a`) plus one added symbol offset
>   (`kernel.symbols.kptr_restrict = "0x279cde8"`). No exploit source logic is changed.
> - Upstream device-tested that base profile only on a **Qualcomm SM6450 vivo T3x 5G (`V2338`)**
>   sharing the kernel string ([issue #10](https://github.com/Haoyu-UT/sesame-root/issues/10):
>   1 `exit code=0` success, 2 `exit code=4` `core_ctl` failures). **V2333 is MediaTek MT6768**
>   and uses vivo `vr.ko` (experimental in Sesame).
> - **Root status: user-reported success with this APK — not independently verified.**
>   A user reported `"Vivo y18 worked root"` (~2026-12-31 15:45 UTC) and later stated that
>   they ran this APK and obtained root. It is recorded as a **user-reported success**, not
>   an independently confirmed result — no run log, exported report `.zip`, root-manager
>   details, or `su` output has been provided. `timer_test` probe mode is read-only and
>   cannot root a phone.

## Prebuilt APK (debug-signed)

Download from the [GitHub Release `v1.0-v2333-draft`](https://github.com/windowsclean/V2333-temproot/releases/tag/v1.0-v2333-draft) or use
`releases/Sesame-V2333-c414f26a-draft.apk` in this repo:

| Property | Value |
|---|---|
| File | `Sesame-V2333-c414f26a-draft.apk` (local build name `Sesame-V2333-c414f26a-private-untested.apk`, identical bytes) |
| Size | `24,786,206` bytes |
| SHA-256 | `596c8575fb890b5fdf2c76179ea4ccf411482ea9f2efd0be6c41dc098dee5f31` |
| Package / version | `com.sesame.app` — versionCode `1`, versionName `1.2` (`BUILD_IDENTITY="unknown"`) |
| App label | `Sesame V2333 Draft (Untested)` |
| SDK / ABI | minSdk 31, targetSdk 37, `arm64-v8a` only, `debuggable=true`, `extractNativeLibs=true` |
| Signature | **v2-only debug key** (`C=US, O=Android, CN=Android Debug`), cert SHA-256 `cb8781a92108e7926a8793431296effbd79d8ac9fe743eb88e228c9a8d1eae33` |
| Bundled profile SHA-256 | `527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c` (`profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`) |

Because it is signed with a local **debug** key (`CN=Android Debug`), it **cannot** be
installed as an update over an official/other-signed `com.sesame.app`. Uninstalling a
differently-signed conflicting package is **destructive to that app's local data** and
must only be done deliberately (see `docs/USAGE.md`).

## Safety rules (read before anything touches a phone)

1. **Exact target kernel only:** `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918`,
   fingerprint `vivo/V2333/V2333:16/BP2A.250605.031.A3_CS/compiler261112093403:user/release-keys`.
   Never run this APK or any extracted binary/profile on another phone or kernel
   (in particular never on an iQOO `I2405` / `6.6.127-android15-8-…` build host).
2. **Clean boot, one attempt per boot, explicit approval:** full manual reboot before any
   real attempt, explicit user approval immediately beforehand, and never a second run
   on the same boot.
3. **Never kill parked processes and never run `ksud unload`:** on a hit or several
   failure paths the timer holds a fake-credential kernel page or parked zombies;
   killing them can panic the kernel. Cleanup is always a **full manual reboot**.
4. **Prerequisites on target:** Shizuku running and granted with working uid-2000
   `UserService` (`u:r:shell:s0`), plus a supported KernelSU-family manager installed
   for `handoff` endgame. Check current state first — do not run a second chain on an
   already-rooted/parked boot.

See **[`docs/USAGE.md`](docs/USAGE.md)** for the full tested-by-reading workflow, UI
buttons, read-only `timer_test` probe, Export report, `vr.ko` handling, and CLI fallback.

## Repository layout

| Path | Contents |
|---|---|
| `patches/sesame-c414f26a-v2333-draft.patch` | Exact unified/git patch against upstream `c414f26a3f6398254908017a00865b81e52c680d` (5 files: profile, `index.conf`, `buildToolsVersion`, app label EN/ZH) |
| `profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf` | Standalone verified draft profile (byte-identical to the APK asset) |
| `releases/Sesame-V2333-c414f26a-draft.apk` | Prebuilt debug-signed APK (also a Release asset) |
| `scripts/fetch-upstream.sh` | Downloads pinned upstream tarball, verifies SHA-256, applies patch, checks profile SHA-256 |
| `scripts/validate_sesame_profile_static.py` | Offline Python static validator (HOCON fields, kallsyms offsets, `Image` u32 checks) |
| `docs/USAGE.md` | Detailed usage, prerequisites, failure codes, export/share, and safety guide |
| `docs/BUILD.md` | Exact build toolchain, local host shims used, and how to build your own APK |
| `docs/VERIFICATION.md` | Static Rust/Python validator results, APK badging/signature checks, target facts |
| `docs/profile-static-verify.log` | Captured Python validator output (`SUMMARY PASS=46 FAIL=0 WARN=0`) |
| `docs/profile-rust-verify.log` | Captured upstream Rust `--verify-profile` output (3 modes, `valid: true`) |
| `THIRD_PARTY_NOTICES.md` | Upstream license, attribution, and provenance |
| `SHA256SUMS` | SHA-256 manifest of every tracked file in this repository (run `sha256sum -c SHA256SUMS`) |

## Reproduce the patched source tree

Requires POSIX `sh`, `curl` or `wget`, `tar`, `sha256sum` (or `shasum`), and `git` or `patch`:

```sh
sh scripts/fetch-upstream.sh            # creates ./upstream-src/
# or choose a destination directory:
sh scripts/fetch-upstream.sh /path/to/sesame-src
```

The script verifies:
- upstream tarball SHA-256 `63832ee34ed453aac27dece3e92fbbdca19ef1f3a0aecc5cd9e9927d9fc9f105`
- patched bundled profile SHA-256 `527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c`

Then build (see `docs/BUILD.md` for SDK/NDK/Rust requirements and host notes):

```sh
cd upstream-src
LZMA_API_STATIC=1 ./gradlew :app:assembleDebug --no-daemon --no-configuration-cache
```

Note: upstream `generateBuildInfo` embeds the wall-clock build timestamp in every build,
so a freshly built APK's SHA-256 will intentionally differ from the prebuilt APK above.

## Offline profile validation

Extract `kallsyms.txt` and the decompressed kernel `Image` from your own official V2333
OTA `boot.img` (firmware images are **not** redistributed in this repo):

```sh
python3 scripts/validate_sesame_profile_static.py \
  profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf \
  --kallsyms /path/to/kallsyms.txt \
  --image /path/to/Image.decompressed
# Expected final line: SUMMARY PASS=46 FAIL=0 WARN=0
```

## License & attribution

Apache License 2.0 — see [`LICENSE`](LICENSE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
Upstream project: [`Haoyu-UT/sesame-root`](https://github.com/Haoyu-UT/sesame-root).
This repository is not affiliated with or endorsed by the upstream author.
