#!/bin/sh
# Download the latest wowsimcli (checksum-verified) and the item database into tools/wowsims/.cache.
# Re-run whenever wowsims ships a release: the CLI and the website should come from the same build.
# Needs curl, unzip and shasum (macOS) or sha256sum (Linux). On Windows, run it in WSL.
set -eu
DIR="$(cd "$(dirname "$0")" && pwd)/.cache"
mkdir -p "$DIR" && cd "$DIR"

case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) ASSET=wowsimcli_darwin_arm64.zip ;;
  Darwin-x86_64) ASSET=wowsimcli_darwin_amd64.zip ;;
  Linux-x86_64) ASSET=wowsimcli_linux_amd64.zip ;;
  Linux-aarch64) ASSET=wowsimcli_linux_arm64.zip ;;
  *) echo "unsupported platform: $(uname -s)-$(uname -m)" >&2; exit 1 ;;
esac

REL=https://github.com/wowsims/forever/releases/latest/download
curl -fsSL -o "$ASSET" "$REL/$ASSET"
curl -fsSL -o checksums.txt "$REL/checksums.txt"
if command -v sha256sum >/dev/null; then SHA="sha256sum"; else SHA="shasum -a 256"; fi
grep " $ASSET\$" checksums.txt | $SHA -c -
unzip -o -q "$ASSET" && rm "$ASSET" checksums.txt
xattr -d com.apple.quarantine wowsimcli 2>/dev/null || true

for f in db.json tooltips.json tooltips_extra.json; do
  curl -fsS -o "$f" "https://www.wowsims.com/forever/assets/database/$f"
done
./wowsimcli version
