#!/bin/sh
# fetch-upstream.sh - download pinned upstream sesame-root c414f26a, verify SHA-256,
# extract, and apply the V2333 draft patch.
# POSIX sh; works on Linux, macOS, Termux, and Android shells (run via: sh scripts/fetch-upstream.sh).
set -eu

UPSTREAM_REPO="Haoyu-UT/sesame-root"
UPSTREAM_COMMIT="c414f26a3f6398254908017a00865b81e52c680d"
TARBALL_SHA256="63832ee34ed453aac27dece3e92fbbdca19ef1f3a0aecc5cd9e9927d9fc9f105"
EXPECTED_PROFILE_SHA256="527999db4df5b8e570c25c1de5ff02c48ad7fbfec598b49f8b7052d5590d741c"
TARBALL_URL="https://codeload.github.com/${UPSTREAM_REPO}/tar.gz/${UPSTREAM_COMMIT}"
ROOT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
DEST_DIR="${1:-$ROOT_DIR/upstream-src}"
PATCH_FILE="$ROOT_DIR/patches/sesame-c414f26a-v2333-draft.patch"

sha256_of() {
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | awk '{print $1}'
    else
        shasum -a 256 "$1" | awk '{print $1}'
    fi
}

if [ -e "$DEST_DIR" ]; then
    echo "ERROR: destination already exists: $DEST_DIR" >&2
    echo "Remove it first or pass a different destination path as argument 1." >&2
    exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT INT TERM

echo "[1/4] Downloading upstream tarball $TARBALL_URL"
if command -v curl >/dev/null 2>&1; then
    curl -fL --retry 3 -o "$TMP_DIR/upstream.tar.gz" "$TARBALL_URL"
elif command -v wget >/dev/null 2>&1; then
    wget -O "$TMP_DIR/upstream.tar.gz" "$TARBALL_URL"
else
    echo "ERROR: need curl or wget" >&2
    exit 1
fi

GOT="$(sha256_of "$TMP_DIR/upstream.tar.gz")"
echo "[2/4] Tarball SHA-256: $GOT"
if [ "$GOT" != "$TARBALL_SHA256" ]; then
    echo "ERROR: tarball SHA-256 mismatch (expected $TARBALL_SHA256)" >&2
    exit 1
fi

mkdir -p "$TMP_DIR/extract"
tar -xzf "$TMP_DIR/upstream.tar.gz" -C "$TMP_DIR/extract"
SRC_DIR="$TMP_DIR/extract/sesame-root-$UPSTREAM_COMMIT"
[ -d "$SRC_DIR" ] || { echo "ERROR: unexpected tarball layout" >&2; exit 1; }

echo "[3/4] Applying V2333 draft patch"
cd "$SRC_DIR"
if command -v git >/dev/null 2>&1; then
    git apply -p1 "$PATCH_FILE"
else
    patch -p1 --no-backup-if-mismatch < "$PATCH_FILE"
fi
cd "$ROOT_DIR"

mkdir -p "$(dirname "$DEST_DIR")"
mv "$SRC_DIR" "$DEST_DIR"

GOT_PROFILE="$(sha256_of "$DEST_DIR/app/src/main/assets/kernel_profiles/5.10.246-android12-9-00032-gc8d19ae79d9f-ab15925918.conf")"
echo "[4/4] Bundled profile SHA-256: $GOT_PROFILE"
if [ "$GOT_PROFILE" != "$EXPECTED_PROFILE_SHA256" ]; then
    echo "ERROR: bundled profile SHA-256 mismatch" >&2
    exit 1
fi

cat <<EOF

Done. Patched source tree: $DEST_DIR

Next steps to build your own debug APK:
  1. Create $DEST_DIR/local.properties with:
       sdk.dir=/absolute/path/to/Android/Sdk
       ndk.dir=/absolute/path/to/Android/Sdk/ndk/<version>
     (or export ANDROID_HOME / ANDROID_NDK_HOME). Do NOT commit local.properties.
  2. Install JDK 21 (and JDK 25 if your Gradle runtime needs it), Rust with target
     aarch64-linux-android, make, and NDK clang toolchain.
  3. Build (from $DEST_DIR):
       LZMA_API_STATIC=1 ./gradlew :app:assembleDebug \\
         --no-daemon --no-configuration-cache
  4. Output APK is under $DEST_DIR/build/app/outputs/apk/debug/.

Note: upstream BuildInfo.kt embeds the wall-clock build time, so your freshly built
APK's SHA-256 will differ from the published prebuilt APK even with identical inputs.

See docs/BUILD.md and docs/USAGE.md for full details and safety rules.
EOF
