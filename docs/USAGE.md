# How to use — `Sesame-V2333-c414f26a-draft.apk`

> **Status: EXPERIMENTAL DRAFT — STATIC/OFFLINE VERIFIED ONLY — ROOT USER-REPORTED (UNVERIFIED).**
> This APK and its bundled draft profile were **never run by the author on any
> device** (not on V2333, not on any other phone). Only build, static profile
> verification, and offline APK verification were performed by the author.
> Upstream did not ship this profile in release builds: it was added in commit
> `6a37d0c` and retired in `c414f26a`, and is re-added here with one added symbol
> offset (`kernel.symbols.kptr_restrict`).
>
> **User-reported root note (user-reported, not independently verified):** on
> 2026-12-31 (~15:45 UTC) a user reported `"Vivo y18 worked root"` and stated they ran
> this APK. No Sesame run log/export, root-manager identity, `su` output, or SELinux
> state was supplied, so this is recorded as a **user-reported success** without
> independent log proof. (`timer_test` probe mode is read-only and does not root a
> device.) Reproducible logs and `su -c 'id; getenforce; uname -r'` evidence are still
> wanted to confirm it as verified.
>
> **Artifact identity**
> - Release asset: `Sesame-V2333-c414f26a-draft.apk` (also in this repo at
>   `releases/Sesame-V2333-c414f26a-draft.apk`)
> - Local build archive name (identical bytes, same SHA-256):
>   `Sesame-V2333-c414f26a-draft.apk`
> - Size: `24,786,206` bytes
> - SHA-256: `596c8575fb890b5fdf2c76179ea4ccf411482ea9f2efd0be6c41dc098dee5f31`
> - App label: `Sesame V2333 Draft (Untested)` (also in Chinese locale resources)
> - Package: `com.sesame.app`, versionCode `1` / versionName `1.2`
>   (`BUILD_IDENTITY="unknown"`, built from source tarball without `.git`)
> - `minSdk 31` / `targetSdk 37` / `compileSdk 37`, `arm64-v8a` only,
>   `debuggable=true`, `extractNativeLibs=true`
> - Signer: v2-only, local AGP debug key, DN `C=US, O=Android, CN=Android Debug`,
>   cert SHA-256 `cb8781a92108e7926a8793431296effbd79d8ac9fe743eb88e228c9a8d1eae33`
>   (**not** an upstream Sesame release key — signature conflicts with any
>   differently-signed `com.sesame.app` already installed)
> - Bundled profile: `assets/kernel_profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`,
>   SHA-256 `527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c`
>   (byte-identical to this repo's `profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`).
>   Selected automatically by exact `uname -r` via `assets/kernel_profiles/index.conf`
>   (under the `# PRIVATE UNTESTED` comment line). `devices = null`,
>   `pipeline_order = ["timer"]`, `mode="timer"` (`timer_kdp` only when `config.kdp`,
>   which is false here), `endgame="handoff"`.
>
> **Hard safety rules (apply to every section below)**
> 1. **V2333 target only.** Never install this APK or run `libtimer.so`,
>    `libextract.so`, or any bundled binary/offset on the host phone iQOO `I2405`
>    (`6.6.127-android15-8-...`) or any other device.
> 2. No target install or exploit run without **explicit user approval immediately
>    beforehand**, a **full manual clean reboot**, and **one attempt per boot**.
> 3. **Never kill parked processes** (`timer` / child / helper processes left
>    behind on a hit or failure). A hit holds the fake-credential kernel page and
>    failed runs hold failed-plant zombies; killing them can panic the kernel.
>    Cleanup is always a **full manual reboot** (power menu → Restart, or hold
>    power to force a real power cycle), never "force stop" and retry.
> 4. Nothing in this guide was executed on a phone by the author. Everything below
>    was verified by reading the exact patched `c414f26a` source tree built into
>    this APK (see `BUILD.md` to produce that tree).

---

## 1. Read this first: what is and is not ready on the target today

V2333 device-report facts at build time (2026-12-31 read-only report; see
`VERIFICATION.md` §Target facts for full identifiers):

- Target: **vivo Y18 (`V2333`)**, MT6768, Android 16 / OriginOS 6, build
  `PD2327PF_EX_A_16.2.15.0.W20.V000L1`, patch `2026-11-01`, kernel
  `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918` — exact match to the
  bundled profile `release` string and to the recovery OTA `Image.decompressed`
  (`ed231ddc…`).
- Bootloader locked, verified boot green, `persist.sys.is_root=0`, **no root and
  no KernelSU-family manager installed**.
- Shizuku **13.6.0** is installed and its permission is **granted** to the
  collector, but the collector's uid-2000 deep shell run failed in the collector
  itself (`java.lang.IllegalArgumentException: process hasn't exited`,
  `ShizukuRemoteProcess.exitValue` ← `waitForProcess:1715` ← `readProcessWithTimeout:620`).
  Therefore SELinux enforcing state, tracefs access as uid 2000, slab geometry,
  and CPU/core_ctl state are **unmeasured** on target (`getenforce` was denied at
  app UID; tracefs is `gid=3012` and unreadable at app UID).
- **Upstream support caveat:** the base profile was only device-tested upstream
  on a **Qualcomm SM6450 vivo T3x 5G (`V2338`)** sharing the same kernel release
  string (issue #10: 1 `exit code=0` success, 2 `exit code=4` core_ctl failures).
  V2333 is **MediaTek MT6768** with `vr.ko` (`4f263d7d…`, experimental in Sesame).
  `hooks_defend` / `mem_hooks` are absent from the extracted `vendor_boot.img`.
  DirtyFrag issue #127 failed on an older V2333 patch (`2026-09-01`).

**Practical consequence (from the pre-root-report 2026-12-31 state):** on that
report, tapping Run could not reach root handoff because two target-side
prerequisites were missing: (1) a supported root-manager app for the handoff
endgame, and (2) verified working uid-2000 Shizuku `UserService` execution on
this MTK + Shizuku 13.6.0 ROM. If the phone is now rooted by another tool, **do
not run a second exploit chain on that boot** — finish with a full manual reboot
and only evaluate on a fresh, unrooted boot.

---

## 2. Prerequisites on the V2333 target (before any Run)

### 2.1 Shizuku running, granted, and UserService working

1. Open **Shizuku** on the V2333 → tap **Start** (via wireless debugging pairing
   or `adb shell sh /sdcard/Android/data/moe.shizuku.privileged.api/start.sh`
   from a PC — follow the Shizuku app's own instructions). Rebooting the phone
   stops Shizuku until started again.
2. Open Sesame and grant it Shizuku permission when prompted (or in Shizuku →
   **Authorized applications** → enable `Sesame V2333 Draft (Untested)`).
3. The main screen status must show **`Shizuku ready`** (`ShizukuStatus.READY`).
   The timer route always runs through Shizuku `UserService` (uid 2000,
   `u:r:shell:s0`, `Seccomp: 0`), even if the Settings/Run-settings Shizuku toggle
   is off (`onRunTimer` checks live `repository.shizukuShellStatus()`).

**MTK + Shizuku 13.6.0 specific trap (found in Sesame's own code):**
`ShizukuExploitRunner.kt` (lines 258–261) explicitly warns:
`hint: if Shizuku is 13.6.0 on an MTK/HyperOS ROM its UserService is broken; 13.5.4 works`
(referencing RikkaApps/Shizuku #2048 and #1198: 13.6.0's UserService starter can
die in `LoadedApk.makeApplicationInner` on some MTK ROMs, surfacing only as a
UserService bind timeout). V2333 is **MT6768 + Shizuku 13.6.0**, so:
- If a probe or run logs `<s> error: Shizuku UserService did not connect after N attempts`
  and `<s> hint: if Shizuku is 13.6.0 on an MTK/HyperOS ROM its UserService is broken; 13.5.4 works`
  and returns exit/verdict `-2` (`NotStarted`), the tool **never launched** (no
  kernel code ran, and for a real Run `PrefTimerAttemptBoot` is cleared
  automatically). Downgrading/replacing Shizuku with **13.5.4** (installed via
  adb/Shizuku shell after explicit user approval; starting Shizuku again) is the
  code-documented remedy.
- Do **not** rely on the Device Collector's "deep scan" button to test this — that
  collector has its own `exitValue()` bug. Test UserService with Sesame's safe
  `timer_test` probe (§4) instead.

### 2.2 Verify uid-2000 shell state read-only (recommended before any Run)

From a working uid-2000 shell on the V2333 (Shizuku `rish` / Shizuku shell app,
or `adb shell` over USB/Wi-Fi — all run as uid 2000 `shell`), collect read-only:

```sh
id
cat /proc/self/status | grep -E 'Seccomp|Cap'
getenforce                      # or: cat /sys/fs/selinux/enforce
ls -ld /sys/kernel/tracing /sys/kernel/debug/tracing 2>&1
grep -E 'posix_timers_cache|cred_jar|task_struct' /proc/slabinfo
cat /sys/devices/system/cpu/online
ls /sys/devices/system/cpu/cpu*/cpufreq 2>/dev/null | head
ls /sys/module | grep -E '^(vr|hooks_defend|mem_hooks|kernelsu)$'
```

What Sesame's `GhostlockUserService.runTimerBlocking` itself enforces before
running the timer binary (source-verified):
- process uid **must be 2000** (`uid=2000`);
- `Seccomp` in `/proc/self/status` **must be `0`** (otherwise it throws/refuses
  and returns `NotStarted`/setup failure — no kernel write);
- work directory `/data/local/tmp/ghostlock-app` must be creatable/writable by
  shell.

### 2.3 Install a supported root manager (required for `endgame="handoff"`)

The timer's fake endgame temporarily opens a permissive SELinux window for the
manager's `ksud` late-load; the app **preflights** this before starting `libtimer.so`.

Target KMI derivation (`tools/extract_rs/src/handoff.rs` `parse_kmi` on `uname -r`):
`5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918` → **`android12-5.10`**.

How Sesame resolves handoff managers (`handoff.rs`, shared by app and CLI):
- Built-in KernelSU-family priority (`BUILTIN`):
  `me.weishu.kernelsu.pr`, `me.weishu.kernelsu`, `com.rifsxd.ksunext`,
  `com.resukisu.resukisu`, `org.bakasu.bakasu`, `com.kowx712.supermanager`.
  Also probed (`EXTRA`): `com.sukisu.ultra` (SukiSU Ultra). Also recognized
  Magisk (`MAGISK_PACKAGES`): `com.topjohnwu.magisk`, `io.github.vvb2060.magisk`.
- A KSU candidate is `suitable` only if its `ksud` (in native libs or APK zip
  `lib/` entries) contains **late-load support** and **`--allow-shell`** support,
  and its bundled `_kernelsu.ko` KMI assets (or supported-KMI list) match
  `android12-5.10` (`reason = "provides android12-5.10"` or compatible fallback).
- `com.sukisu.ultra` with a `ksud` lacking late-load is reported infeasible
  (`installed; no late-load-capable ksud in its libs` / not suitable), not
  treated as a working handoff.
- Magisk candidates are feasible when `libmagisk.so`, `libmagiskinit.so`, and
  `libmagiskpolicy.so` are present (`binaries present (magisk, magiskinit, magiskpolicy)`).

**Recommended choice:** a current official **KernelSU (`me.weishu.kernelsu`)**
release whose `ksud` supports `late-load` + `--allow-shell` and whose APK bundles
`android12-5.10_kernelsu.ko`. Do **not** install random modified managers; check
in the app UI after install that preflight passes.

> Note: KernelSU's manager app can normally be installed as a regular APK
> without unlocked bootloader, but its `ksud late-load` still needs the kernel
> module (`android12-5.10_kernelsu.ko`) to load into this vivo kernel via the
> exploit's temporary root/permissive window. Kernel module load compatibility
> with MT6768 vendor hooks (`vr.ko`, etc.) is unproven on this device.

### 2.4 OriginOS / Android permissions and settings

- **App-list access** (OriginOS / vivo TAF 108-2022 restriction, declared in
  `AndroidManifest.xml` as `com.android.permission.GET_INSTALLED_APPS`, plus
  `QUERY_ALL_PACKAGES`):
  - If preflight fails with app-list restriction (`APP_LIST_RESTRICTED`), the app
    shows **`Allow app-list access`** / message about allowing “read app list”
    (`Open this app’s permissions and allow “read app list”, then run again.` or
    `Allow the app-list permission, then run again.`). Tap **Allow** (or
    **Open settings**) and grant "read app list" / installed-apps visibility to
    Sesame, then return.
  - Important: a preflight `Blocked` result in `runTimerNow()` logs
    `<s> error: no feasible root manager` plus each reason, shows the preflight
    dialog (`Install a root manager` / `Install a supported root manager, then run again.`
    for `NO_ROOT_MANAGER`, or the app-list prompt), and **returns before
    `beginOperation()` and before `PrefTimerAttemptBoot` is armed**. So tapping
    Run while manager/app-list prerequisites are missing is refused cleanly
    without touching the kernel and **does not** consume the boot's timer attempt.
- **Notifications** (`POST_NOTIFICATIONS`): if prompted (`Allow notifications?` /
  `Allow notifications to keep the run alive in the background; the run still works if denied.`),
  tap **Allow**. Denying does not stop the run, but you lose foreground-service
  status and result notifications.
- Keep the phone **unlocked, screen on, and Sesame in the foreground** for the
  whole run (the app also holds `KeepScreenAwake` and starts foreground service
  `RunStatusService` with notification `Sesame is running` /
  `Attack in progress; keep the app in the foreground.`). Disable battery
  optimization for Sesame if OriginOS kills background activities aggressively
  (optional, manual).

---

## 3. Installing the APK on V2333 (target only)

First confirm you are operating the **V2333** (`getprop ro.product.model` →
`V2333`, `uname -r` → `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918`).
Never install on any other device.

Option A — on-device file manager:
1. Copy `Sesame-V2333-c414f26a-draft.apk` to the V2333 (e.g. `Download/`).
2. Verify SHA-256 on target if possible (`sha256sum` → must equal
   `596c8575fb890b5fdf2c76179ea4ccf411482ea9f2efd0be6c41dc098dee5f31`).
3. Tap the APK → allow "Install unknown apps" for your file manager when Android
   prompts → **Install**.

Option B — from uid-2000 shell (adb / Shizuku shell):
```sh
pm install -r /path/to/Sesame-V2333-c414f26a-draft.apk
```

**Signature conflict:** our APK is signed by local debug cert `cb8781a9…`. If a
public/upstream-signed `com.sesame.app` is already installed, Android returns
`INSTALL_FAILED_UPDATE_INCOMPATIBLE` (or `INSTALL_FAILED_CONFLICTING_PROVIDER`).
**Do not uninstall or replace an existing Sesame installation without explicit
user approval.**

---

## 4. Safe read-only checks before any exploit run

### 4.1 UI status sanity check (no exploit code run)

Open **Sesame V2333 Draft (Untested)**:
- Top/kernel status should read **`Supported`** and **`Profile ready`**
  (`kernel_supported` / `kernel_profile_ready`) because `uname -r` matches the
  bundled `index.conf` entry.
- Route detail should show **`Builtin · timer (via Shizuku)`**
  (`HomeScreen.statusCopy` joins `source` = `home_source_builtin` (`Builtin`),
  `route` = `route_choice_timer_label` (`%1$s (via Shizuku)` with `routeName="timer"`) and `magisk` = null with `" · "`). With `routeCandidates`
  containing only `timer`, the multi-route picker card is hidden — **that is
  expected**, not a missing-profile bug.
- **Do NOT tap `Generate profile`** (parses boot/OTA images via URL/file import)
  and **do NOT use `Load config` / `Import profile`** or `Share offsets` — the
  verified exact-kernel profile is already bundled and selected. Do **not**
  switch to GhostLock module chain or DirtyFrag — this profile has only
  `pipeline_order = ["timer"]`.

### 4.2 Recommended safe native probe (`timer_test` — read-only)

This debug APK is `debuggable=true` and `.ui.MainActivity` is `exported=true`.
From uid-2000 shell on V2333 (after starting Shizuku and granting Sesame):

```sh
am start -n com.sesame.app/.ui.MainActivity --ez timer_test true
```

What this runs (source-verified: `MainActivity.kt:120–124` →
`GhostlockViewModel.runTimerProbeCheck()` → `AndroidGhostlockRepository.runTimerProbe()`
→ `ShizukuExploitRunner.runTimer(document, "probe", emptyList(), …)` →
`GhostlockUserService.runTimerBlocking` mode `"probe"` → `timer.c` `probe_main`):
- Shizuku UserService copies `nativeLibraryDir/libtimer.so` to
  `/data/local/tmp/ghostlock-app/timer` (chmod `0700`) and writes
  `timer-profile.json` (chmod `0600`), then executes:
  `timer --profile timer-profile.json --guard-neutralise=auto --verdict-stderr probe`
  with `uid=2000` and `Seccomp=0`.
- Native `probe_main` (`timer.c:7066`) **only reads and checks access**:
  - prints `uname = <release>` and `origin = device` (stdout);
  - `probe_slab()`: reads `/proc/slabinfo` and for each of `posix_timers_cache`,
    `cred_jar`, `task_struct` found prints four **stdout** lines
    `slab.<cache>.objsize = <n>`, `slab.<cache>.objects = <n>`,
    `slab.<cache>.objperslab = <n>`, `slab.<cache>.pagesperslab = <n>`.
    If `/proc/slabinfo` is unreadable or any of the 3 caches are missing, it only
    emits a `# /proc/slabinfo ...` **stderr** note via `probe_note` — it does
    **not** fail the probe;
  - `probe_config()`: reads `/proc/config.gz` via zlib (`gzopen`) for the 9 keys
    (`CONFIG_POSIX_TIMERS`, `CONFIG_TRACEPOINTS`, `CONFIG_FTRACE`,
    `CONFIG_TRACING`, `CONFIG_SLUB`, `CONFIG_KALLSYMS`, `CONFIG_DEBUG_INFO_BTF`,
    `CONFIG_SECURITY_SELINUX`, `CONFIG_HZ`) and prints
    `config.<KEY> = <value>` (`n` for `# CONFIG_X is not set`), plus stderr note
    `# /proc/config.gz read, N symbols emitted`. Unreadable `/proc/config.gz`
    only emits a `# /proc/config.gz unreadable: ...` note — does **not** fail;
  - `probe_trace()`: **only calls `access()`** (never opens, never writes,
    never enables an event; `TR` = `/sys/kernel/tracing`) on
    `/sys/kernel/tracing` (`R_OK|X_OK`),
    `/sys/kernel/tracing/events/kmem/rss_stat/trigger` (`W_OK`), and
    `/sys/kernel/tracing/per_cpu/cpu0/trace_pipe_raw` (`R_OK`), logging stderr
    `# tracefs: dir=ok|missing trigger_write=ok|denied raw_read=ok|denied`;
  - loads the JSON profile document (`timer_profile_load`) and checks
    `profile.release == uname -r`, logging
    `# profile matches the running kernel (5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918)`
    and exits `0` (returns `1` only on `uname()` failure, profile load failure,
    or release mismatch).
- **What it never does:** no `kernel.symbols.kptr_restrict` write, no `hooks_defend`
  or `vr.ko` interaction (those live in the `--run` contract path), no tracefs
  trigger/event write, no timer arming, no POSIX timer plants, no fake cred, no
  SELinux write, no parking, no reboot.
- **Preflight & boot guard:** `runTimerProbe` does **not** call manager preflight
  (`GhostlockUserService` comment: *"probe reads and validates the document; it
  never reaches the root handoff, so a missing manager must not block the delivery gate"*)
  and does **not** read or write `PrefTimerAttemptBoot` — running the probe
  **does not consume** the boot's single timer attempt. It does require Shizuku
  `READY` (`-2` / `<b> timer probe exit=-2` if Shizuku is not ready or UserService
  fails to bind).

**How to read the probe output on screen (important quirk):**
- Success looks like: `uname = 5.10.246-…`, `config.*` lines, `# profile matches
  the running kernel …`, and finally **`<b> timer probe exit=0`**.
- Because `GhostlockUserService.runTimerBlocking` shares its exit-note formatter
  between probe and real runs, after a clean `probe_main` exit `0` it **also prints**
  a generic line `<b> timer verdict=0 (success; the parked helper holds the fake cred page until reboot (expected))`.
  **In `timer_test` mode that note is misleading boilerplate** — it is just
  reporting process exit code `0`. Nothing is parked and no root was obtained
  from a probe. The real probe success signal is `<b> timer probe exit=0` plus
  the `uname`/`config`/`#` lines above.
- `<b> timer probe exit=-2` (`NotStarted`): Shizuku not `READY` or UserService
  didn't connect (look for the 13.6.0-on-MTK hint line → consider Shizuku 13.5.4).
- `<b> timer probe exit=1`: profile JSON load failed (`[-] ...`), profile release
  mismatch (`[-] profile release ... does not match ...`), repo-side missing
  profile document (`<s> error: no timer profile for ...`), UserService/setup
  exception (check `<s> error: …`), or uncaught exception in
  `runTimerProbeCheck` (`<s> error: …`). Missing `/proc/slabinfo` entries,
  unreadable `/proc/config.gz`, or `denied` tracefs `access()` results only show
  up as `#` notes and still exit `0` — read those `#` notes separately to judge
  whether a real run's prerequisites are present.
- Raw probe artifacts on target live under `/data/local/tmp/ghostlock-app/`
  (`timer`, `timer-profile.json`, and tailed `timer-<timestamp>.log`).

### 4.3 Debug intent extras to NEVER use

- `--ez timer_run true` (`runTimerRouteCheck` in `GhostlockViewModel.kt:1661`):
  **bypasses** `onRunTimer()`'s `timerRunAllowed()` pre-check and UI preflight
  dialog flow, `beginOperation()`, `KeepScreenAwake`, and `RunStatusService`
  foreground notification, and skips outcome dialogs (it only calls
  `repository.preflight` then `repository.runTimerRoute` and logs
  `<b> timer run exit=$code`). Note `repository.runTimerRoute` still enforces
  `TimerBootContract` internally, but using the intent extra loses UI lifecycle
  and user-dialog protection. Use the UI **Run** button instead.
- `--ez probe_check true` / `--ez preflight_check true`: these belong to the
  **DirtyFrag** probe/preflight paths, not the timer route. Never use them here.
- Any GhostLock native/module chain extras: not part of this profile.

### 4.4 Advanced options / Run settings (`Safe mode, Shizuku, vr.ko`) — keep defaults

Leave all switches at their defaults (do not toggle experimental overrides):
- **Shizuku toggle** off is fine (timer is Shizuku-only regardless), leaving it
  on/default is also fine.
- **`vr.ko` tag clear: keep on Auto.**
  - Source-verified (`src/core/vrko/vrko_tag.h`, `timer.c` `vrko_clear_child`):
    on kernel major `< 6` (V2333 is **5.10**), Auto decides `clear=0` with
    `reason=auto-kernel-major`. The log will show
    `[+] vr.ko tag clear: mode=auto recommended=0 effective=0 kernel_major=5 ... reason=auto-kernel-major`
    and **no write is performed**. Per `vrko_tag.h`, 5.10 `vr.ko` modules have
    no tag core (`tag A` / tag B layout is a newer `vr.ko` ABI).
  - Forcing **ON** on 5.10 would unnecessarily write 8 zero bytes at
    `task->thread_info.flags` (clearing tag A and `TIF_SYSCALL_TRACEPOINT` along
    with unrelated flag bits) and parks forever if that write fails
    (`park_forever("vr.ko tag clear failed")`). Do not force it on.

---

## 5. The single timer attempt (UI **Run**) — only with explicit approval

**Gate checklist before tapping Run (all must be true):**
- [ ] Explicit user approval for this exact target attempt obtained.
- [ ] Target confirmed `V2333` / exact kernel `5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918`.
- [ ] **Full manual clean reboot** done after the last boot (and after any prior
      run/park/probe experiment where you want a clean baseline).
- [ ] Shizuku started again **after** that reboot, Sesame Shizuku permission
      granted, UI shows `Shizuku ready` (and `timer_test` probe already passed
      `timer probe exit=0`).
- [ ] Supported root manager installed (§2.3) and app-list permission allowed
      (§2.4), so preflight can pass (`NO_ROOT_MANAGER` and `APP_LIST_RESTRICTED`
      are resolved).
- [ ] Run settings `vr.ko` = Auto; `pipeline_order = ["timer"]` untouched.
- [ ] Phone awake, unlocked, charger/power stable, Sesame in foreground.

### How to start

Open **Sesame** → tap **`Run`** (`action_run`). (If Shizuku is not `READY`, the
button reads **`Set up Shizuku`** or shows a Shizuku blocker dialog instead.)

### What happens inside (source-verified)

1. `onRunTimer()`:
   - profile must be present;
   - live Shizuku status must be `READY` (else dialog `Shizuku is required` /
     `Start Shizuku` / `Grant Shizuku access`, no state change);
   - `timerRunAllowed()` checks `PrefTimerAttemptBoot != currentBootId`
     (`/proc/sys/kernel/random/boot_id`). If equal: logs
     `<s> a timer attempt already ran on this boot; reboot before retrying` and
     shows **`Reboot first`** (`A timer attempt already ran on this boot; reboot and try again.`) — no kernel touch.
2. `runTimerNow()` → `repository.preflight(useShizuku = true)`:
   - runs `libextract.so --resolve-handoff` via Shizuku over installed manager
     packages; if `Blocked`, logs `<s> error: no feasible root manager` and
     reasons, shows preflight dialog, returns **without** arming
     `PrefTimerAttemptBoot` and **without** running `libtimer.so`.
3. On `PreflightResult.Passed`: `beginOperation()`, `KeepScreenAwake(true)`,
   `RunStatusService.start` (`Sesame is running` / `Attack in progress; keep the app in the foreground.`),
   log header `==== start timer route ====` and risk line
   `<s> a miss parks the tool and needs a reboot; SELinux stays permissive until then`
   (there is **no** separate consent dialog on timer start — these log lines
   are the risk notice).
4. `repository.runTimerRoute(plan)`:
   - **re-checks `TimerBootContract.allowsRun`** (returns `Refused = 4` with
     `<s> error: a timer attempt already ran on this boot; reboot before retrying`
     if already used);
   - **writes `PrefTimerAttemptBoot = <current bootId>` BEFORE launching the tool**
     (so even if app/UserService dies after launch, same-boot retry is refused);
   - cuts run document (`RunDocumentCutter.cut`) with `mode="timer"`
     (`timer_kdp` only if `config.kdp`, false here), `endgame="handoff"`,
     `release=<exact release>`, writes sidecars `timer-profile.json`,
     `profile.conf`, `profile.meta`, logs
     `<s> timer document <N>B sha256=<…> mode=timer` and handoff plan lines;
   - calls Shizuku `GhostlockUserService.runTimerBlocking`, which logs run
     environment (`uid=2000`, `Seccomp=0` check, scheduler/core_ctl/cpuset lines),
     stages handoff targets (`stageHandoffTargets` → `timer-targets.txt`), stages
     guard assets, stamps `run.json`, and starts:
     `/data/local/tmp/ghostlock-app/timer --run /data/local/tmp/ghostlock-app/run.json`
     with `TIMER_OBS_HIST=1` (debug build arm-observer histogram).

### Native guard & vivo behaviour on V2333 (`--run` mode)

- `g_guard_neutralise = 1` with `auto = 1` initially from the run contract; then
  `guard_stage_parent_resolve(…, "hooks_defend", …)` calls
  `hd_auto_enable("hooks_defend")` (`src/core/guard/hooks_defend.c:942`).
  Because **`hooks_defend` is absent on V2333**, auto mode logs
  `guard neutralise auto: fake enable=0 reason=absent (…)` and sets
  `g_guard_neutralise = 0` — cleanly **skipping `hooks_defend` neutralisation**.
- Consequently `kernel.symbols.kptr_restrict` is **never written at runtime**
  on V2333 (`g_kptr_restrict` is only used inside `if (g_guard_neutralise)`).
  It is still required in the profile format by `--vivo` validation and was
  verified against exact kallsyms/Image: offset `0x279cde8` + image base
  `0xffffffc008000000` = `0xffffffc00a79cde8` (`kptr_restrict` in the kallsyms
  extracted from the official OTA `boot.img`, raw u32 `== 0` in the decompressed
  kernel `Image`; firmware dumps are not redistributed here), same image-relative convention as
  other bundled 5.10 profiles. If run on a device/module set where `hooks_defend`
  auto-detection behaved differently, behaviour would differ — another reason
  this build is strictly V2333-only and untested.
- `vrko_clear_child` runs in the fake endgame before cred plant, but with Auto
  on 5.10 it performs **no write** (§4.4).

### Verdicts, dialogs, notifications, and what to do after each

`libtimer.so` reports terminal outcome as `GLKVERDICT 1 <code>` (`0, 1, 2, 4, 5`
accepted by `TimerVerdict.parseRecord`; `3` = `NoVerdict` from the UserService
watchdog/timeout or exit fallback; `-2` = `NotStarted` from Shizuku/UserService
not launching the tool). In the UI (`runTimerNow` + `finishRunStatus`):

| Code | Meaning (`TimerVerdict`) | On-screen log result line | Dialog | Notification / status & required action |
|---|---|---|---|---|
| `0` | `Success` — hit | `result: timer route completed`, `exit code=0` | None on `0` | UI/notification become success (`Root active` / `KernelSU loaded and SELinux restored.`) **only if** log also has root evidence (`KSU_LOADED` or `fake cred page held` without `child did not reach euid 0` / `child report missing`, or `HANDOFF-SUMMARY handoff=ok` / `KernelSU ready` / `root manager ready` / `RESULT=OK`); otherwise `RunStatus.Failure` and `Run finished` / `Root was not obtained. Open the app for the log.` Also logs `<b> timer verdict=0 (success; the parked helper holds the fake cred page until reboot (expected))`. **Timer stays parked** holding the fake-cred page. |
| `4` | `LayoutLost` (CPU refused; also repo `Refused`) | `result: timer route did not start (not enough usable CPUs)` | `Timer route did not start` / `Not enough usable CPUs. Reboot, then retry.` | Notification title `Run finished` (since `rooted=false`) with text `Timer route did not start: not enough usable CPUs. Reboot, then retry.`. Tool exits `4` before planting (layout lost); repo `Refused` means boot guard already used. **Full manual reboot** before any further action. |
| `5` | `TimingMiss` — auto retune exhausted | `result: timer route failed (timing rendezvous missed)` | `Timer write timing missed` / `The timer route could not land its write in time and automatic tuning ran out. Reboot before trying again; export the report if it happens again.` | Notification title `Run finished` with text `Timer route failed: the write timing missed; reboot before retrying.`. Boot is dirty; tool may park. **Full manual reboot**; export report first. |
| `1` | `CleanFailure` (or exception in `runTimerRoute` / UserService pre-launch caught → `1`) | `result: timer route failed (exit code=1)` | `Reboot first` / `A timer attempt already ran on this boot; reboot and try again.` | Notification title `Run finished` / text `Root was not obtained. Open the app for the log.`. `PrefTimerAttemptBoot` **stays armed** (only `-2` clears it). Check `<s> error: …` lines: if it was a UserService pre-launch setup failure (e.g. `no handoff target could be staged` or `Seccomp`/`uid` refusal), kernel wasn't touched, but the app still requires reboot to clear the boot guard. **Full manual reboot.** |
| `2` | `ParkedFailure` | `result: timer route failed (exit code=2)` | `Reboot first` / same message | Notification `Run finished` / `Root was not obtained. Open the app for the log.`. `<b> timer verdict=2 (failed; the parked helper holds the failed plants until reboot)`. **Never kill parked processes.** **Full manual reboot.** |
| `3` | `NoVerdict` (watchdog timeout / wedged / unparsed verdict protocol) | `result: timer route failed (exit code=3)` | `Reboot first` / same message | Notification `Run finished` / `Root was not obtained…`. Logs `<s> error: timer produced no verdict in <N>s` or `<s> error: timer verdict pipe was not understood; reboot before retrying`, `<b> timer verdict=3 (no verdict; reboot before retrying)`. Assume wedged/dirty. **Full manual reboot.** |
| `-2` | `NotStarted` — Shizuku not `READY` or UserService failed to connect after retries | `result: timer route failed (exit code=-2)` | **None** (`NotStarted -> Unit`) | Repo **clears `PrefTimerAttemptBoot`** automatically (`<b> timer verdict=-2 (not started; the boot is unchanged)`). Investigate Shizuku/UserService logs first (MTK 13.6.0 hint → Shizuku 13.5.4); fix cause before another attempt. Do not hammer retry. |
| Other non-zero | e.g. exception mapped to `1` (or unexpected exit code surfaced) | `result: timer route failed (exit code=<code>)` | `Reboot first` (for all codes other than `0`, `4`, `5`, `-2`) | Treated as failed/dirty by UI (`RunStatus.Failure`). **Full manual reboot.** |

Additional post-run notes:
- **If root succeeded (`Root active` / `Open KernelSU manager` button):**
  - KernelSU root and manager module are **temporary until reboot**.
  - Leave the parked timer/helper processes **running** until you intentionally
    reboot. Do not run `ksud unload` or force-stop the exploit processes.
  - In KernelSU manager, verify superuser access (`su` from uid-2000 shell should
    give `uid=0(root)` with KernelSU SELinux context once policy allows).
  - If you see **`Reboot recommended`** (`The run changed SELinux capabilities; network traffic may be blocked. Reboot.`),
    SELinux policy capabilities were altered and the post-root policy load did
    not repair them: export logs, then do a normal manual reboot (root will be
    lost — expected).
- **If the phone rebooted/panicked by itself during or after the run:**
  - Do not immediately tap Run again. After reboot, open Shizuku (start it),
    open Sesame, and **Export report** (§6). The app may show a generic
    **`Previous run interrupted`** (`The last run was interrupted (the device may have rebooted); check it and retry.`)
    banner/notice — **ignore the word "retry"**; a kernel panic reboot is a failed
    outcome, not permission to loop attempts. Apply the pivot rule if chains fail
    twice at the same stage or three iterations yield no new target evidence.
- **Strict per-boot rule:** `PrefTimerAttemptBoot` is stored in Sesame's private
  SharedPreferences and keyed to `/proc/sys/kernel/random/boot_id`. It resets
  automatically on a real reboot (new `boot_id`). Do not edit app prefs or
  reinstall the app to bypass a same-boot refusal.

---

## 6. Exporting logs and reports (note: format is `.zip`, not `.txt`)

All Sesame UI run/probe logs and run artifacts are saved by the app and exported
as **one `.zip` archive**. Use this rather than screenshots alone.

1. On the Sesame home screen, tap **Export report** (subtitle:
   `Logs, crash evidence and the current profile`; `Share offsets` is only for
   sharing profile constants, not run logs).
2. Dialog **`Attach a system bug report?`** offers:
   - **`Export without a bug report`** — fastest; exports app/run logs, crash
     evidence (tombstones/ANR traces the app can read), and profile sidecars
     immediately. Choose this first after any failure or reboot.
   - **`Attach a bug report (recommended)`** — includes kernel log / system state
     via a system bugreport. Three ways to supply it:
     - **`Generate via Shizuku`** → `Start (about 2 minutes)` — runs bugreport
       through Shizuku. Requires Shizuku running; otherwise app warns
       `Shizuku is not running; start it and export again to include the kernel log`.
       (Note: `dumpsys bugreport` may still be limited on locked retail builds;
       if Shizuku generation fails or takes too long, fall back to
       `Export without a bug report`.)
     - `Developer options` → `“Take bug report” → “Full report” → “Report”; some ROMs omit the entry.`
       → share the resulting system `bugreport-*.zip` into Sesame (manifest
       accepts `SEND` of `application/zip` / `application/octet-stream`), or
       Import it in the dialog.
     - PC `adb bugreport report.zip` → push to phone and use **Import bug report**
       (app keeps boot facts and kernel logs from it).
3. Finish with **`Choose location`** (save `.zip` where you pick via SAF) or
   **`Share report`** (shares the single `.zip` via `ACTION_SEND`).

Privacy note: system bugreports and kernel/app logs can contain device serials,
Android ID, account names, IMEI/phone numbers, Wi-Fi SSIDs/MACs, IP addresses,
and installed package lists. Review before uploading publicly. Send to your
analysis workspace/chat privately for review.

---

## 7. Advanced manual alternative: CLI `execute.sh` via uid-2000 shell (not recommended first)

The APK also bundles CLI scripts (`assets/cli/execute.sh` + `_common.sh`) and
`libextract.so` (`lib/arm64-v8a/libextract.so`, executable PIE binary) plus
`libtimer.so` and `assets/kernel_profiles/`.

**Why this is the fallback, not step 1:**
- `execute.sh` has **no `TimerBootContract` one-attempt-per-boot guard** and
  **no UI preflight enforcement** — *you* must enforce clean boot and one
  attempt manually.
- It needs an extracted on-disk tree on **executable storage** (`/data/local/tmp`),
  never `/sdcard` (`noexec` on Android FUSE).
- If `--shell` / `--endgame shell` is used non-interactively, it skips manager
  handoff and drops to an interactive uid-0 shell while **SELinux stays permissive
  until reboot** — dangerous and pointless for unattended runs.

### How it works (verified from `assets/cli/execute.sh` and `_common.sh`)

1. Unzip the APK on V2333 into `/data/local/tmp/sesame` (using a shell with
   `unzip` or extracting via app/PC and `adb push`), keeping directory layout:
   - `lib/arm64-v8a/libtimer.so`, `libextract.so` (and other `.so`s)
   - `assets/cli/execute.sh`, `_common.sh`, etc.
   - `assets/kernel_profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf`
     (and `index.conf` / other assets referenced by `--include-dir "$ASSETS"`).
   `_common.sh` runs `chmod 755` on `lib/*.so` during setup (`ghostlock_setup`).
2. Keep screen awake over USB while running: `svc power stayon usb` (restore to
   `svc power stayon false` afterwards).
3. Run from **uid-2000 shell** (Shizuku `rish`/`sh` or `adb shell`), non-interactively
   with explicit flags and positional profile path (positional `<profile.conf>`
   is supported — arg parser assigns the first non-option argument to `PROFILE`;
   if omitted it prompts `Profile (.conf):` on stdin):

   ```sh
   P=/data/local/tmp/sesame/assets/kernel_profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf
   sh /data/local/tmp/sesame/assets/cli/execute.sh --route timer "$P"
   ```

   (`--help` lists flags: `--shell`, `--endgame handoff|shell`, `--mode OPERATION`,
   `--route ROUTE`, `--carrier CARRIER`, `--lock-source LOCK`, plus positional `<profile.conf>`.)

4. What `execute.sh` does:
   - runs `libextract.so --cut-run "$P" --include-dir … --allow-pipeline ghostlock
     --allow-pipeline timer --endgame handoff --run-work-dir … --out work/run.json`;
   - resolves `backend` from `run.json` (`libtimer.so` → `lib/arm64-v8a/libtimer.so`);
   - writes `work/handoff-manifest.json` via `pm path` for the 9 packages
     (`me.weishu.kernelsu.pr`, `me.weishu.kernelsu`, `com.rifsxd.ksunext`,
     `com.resukisu.resukisu`, `org.bakasu.bakasu`, `com.kowx712.supermanager`,
     `com.sukisu.ultra`, `com.topjohnwu.magisk`, `io.github.vvb2060.magisk`), runs
     `libextract.so --resolve-handoff … --apply-run work/run.json --stage-dir work/handoff-stage --out work/handoff.json`;
   - starts `libtimer.so --run work/run.json` in background redirecting stdout/stderr
     to `work/execute.log`, tails `work/execute.log` live, polls for `GLKVERDICT 1 <code>`
     every 0.1 s up to **600 s** (6000 iterations). If no verdict within 600 s:
     prints `error: timer produced no verdict record within 600s (log: …)` and exits `1`
     **without killing the timer**;
   - on a verdict record: prints `handoff: ok` (if `HANDOFF-SUMMARY handoff=ok`
     appears in log) and `timer verdict=<code> (log: …)`, and exits with that
     `<code>` (0 hit, 1 clean fail, 2 parked fail, 4 layout lost, 5 timing miss).
     Its sed parser `s/^GLKVERDICT 1 \([0-9][0-9]*\)[[:space:]]*$/\1/p` accepts
     any non-negative integer (unlike app `TimerVerdict.parseRecord`, which
     filters to `0,1,2,4,5`), so `3` would also be returned if ever emitted.
   - The parked timer/child are intentionally left running after `execute.sh`
     returns (comment in script: *"the tool parks on a hit and on several
     failures, so it never exits on those paths… return without killing the
     parked holder"*).

5. Logs and cleanup:
   - Main log: `/data/local/tmp/sesame/work/execute.log`; debug dir: `work/debug/`;
     run doc: `work/run.json`; handoff output: `work/handoff.json`.
   - Pull logs to your analysis workspace before rebooting if possible (copy
     readable files out as uid 2000). Bugreport/pstore after a panic reboot
     requires root/bugreport access as in §6.
   - After a **full manual reboot** (never before, while processes are parked),
     `/data/local/tmp/sesame` can be removed with `rm -rf /data/local/tmp/sesame`
     from uid-2000 shell to reclaim space.
   - Same discipline applies: V2333 only, explicit approval, full clean manual
     reboot, **one attempt per boot** (CLI will happily run again on the same
     boot if *you* run it again — do not), never kill parked processes, never
     run on any non-V2333 phone (such as an iQOO `I2405` build host).

---

## 8. Quick reference: commands and locations

| Item | Value |
|---|---|
| Package / launcher activity | `com.sesame.app` / `com.sesame.app.ui.MainActivity` |
| App label | `Sesame V2333 Draft (Untested)` |
| Safe read-only timer probe (uid-2000 shell, Shizuku started & granted) | `am start -n com.sesame.app/.ui.MainActivity --ez timer_test true` |
| Probe success line | `<b> timer probe exit=0` (ignore the shared `timer verdict=0 (success; the parked helper…)` note in probe mode) |
| Real attempt (only after all gates) | UI button **`Run`** |
| Never use | `--ez timer_run true`, `--ez probe_check true`, `--ez preflight_check true`, `vr.ko` tag clear forced ON, `Generate profile` / `Load config` for this flow |
| Shizuku UserService timer work dir on target | `/data/local/tmp/ghostlock-app/` |
| App one-attempt-per-boot key | `PrefTimerAttemptBoot` vs `/proc/sys/kernel/random/boot_id` (`Refused = 4` in repo, UI pre-check dialog `Reboot first`) |
| Report export | Home **Export report** → `Export without a bug report` (fast) or `Attach a bug report (recommended)` → `Choose location` / `Share report` (`.zip`) |
| Never test on | Any non-V2333 device, including iQOO `I2405` (`6.6.127-android15-8-…`) |
