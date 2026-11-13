#!/usr/bin/env bash
# Refresh the local OpenCode V2 documentation snapshot.
set -euo pipefail

DEST="${1:-$HOME/.config/opencode/docs/opencode}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

curl -fsSL https://opencode.ai/docs/llms.txt -o "$TMP/llms.txt"

# Build "url|relative-path" pairs from the official index.
grep -oE 'https://opencode\.ai/docs/[^)]*' "$TMP/llms.txt" | sort -u |
  while read -r url; do
    path="${url#https://opencode.ai/docs/}"
    path="${path%/}"
    [ -z "$path" ] && path="index"
    printf '%s|%s\n' "$url" "$path"
  done > "$TMP/urls.txt"

fetch_one() {
  local url path
  IFS='|' read -r url path <<< "$1"
  mkdir -p "$DEST/$(dirname "$path")"
  if curl -fsSL --retry 2 -H 'Accept: text/markdown' "$url" -o "$DEST/$path.md"; then
    printf 'ok   %s.md\n' "$path"
  else
    printf 'FAIL %s\n' "$url" >&2
  fi
}
export -f fetch_one
export DEST

xargs -d '\n' -P 8 -I{} bash -c 'fetch_one "$@"' _ {} < "$TMP/urls.txt"

cp "$TMP/llms.txt" "$DEST/llms.txt"
printf '\nSnapshot refreshed: %s\n' "$(date -Iseconds)"
