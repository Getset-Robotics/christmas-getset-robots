#!/usr/bin/env bash
# Mirror NVIDIA asset folders (SimReady / ArchVis / Vegetation / Isaac) into ./assets/nvidia, keeping the S3 layout.
set -euo pipefail
B=https://omniverse-content-production.s3-us-west-2.amazonaws.com
DEST="$(cd "$(dirname "$0")/.." && pwd)/assets/nvidia"
list() { local tok="" r; while :; do
  r=$(curl -s "$B/?list-type=2&prefix=$1&max-keys=1000${tok:+&continuation-token=$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))' "$tok")}")
  echo "$r" | grep -oE "<Key>[^<]+" | sed 's/<Key>//' | grep -v '/\.thumbs/' | grep -v '/$' || true
  tok=$(echo "$r" | grep -oE "<NextContinuationToken>[^<]+" | sed 's/<NextContinuationToken>//' || true); [ -z "$tok" ] && break; done; }
for prefix in "$@"; do
  list "$prefix" | while read -r k; do
    out="$DEST/${k#Assets/}"; [ -s "$out" ] && continue; mkdir -p "$(dirname "$out")"
    curl -sf -o "$out" "$B/$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))' "$k")" || echo "FAIL $k"
  done
done
