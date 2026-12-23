#!/usr/bin/env bash
# Fetch Reachy Mini's URDF and meshes (Pollen Robotics, Apache-2.0) into assets/reachy_mini/src at a fixed commit.
# Needs git and git-lfs. Then convert it: scripts/import_reachy_mini.py (see README).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
COMMIT=6037158ef3fd794ac0e0a549647a337743880c42
DIR=src/reachy_mini/descriptions/reachy_mini/urdf
OUT=assets/reachy_mini/src
[ -e "$OUT" ] && { echo "$OUT already exists"; exit 0; }
git lfs version >/dev/null || { echo "install git-lfs first (the meshes are stored with it)" >&2; exit 1; }
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
export GIT_LFS_SKIP_SMUDGE=1
git init -q "$TMP/r"
git -C "$TMP/r" remote add origin https://github.com/pollen-robotics/reachy_mini
git -C "$TMP/r" fetch -q --depth 1 origin "$COMMIT"
git -C "$TMP/r" checkout -q FETCH_HEAD
git -C "$TMP/r" lfs pull --include "$DIR/assets/*.stl"
mkdir -p "$OUT/assets"
cp "$TMP/r/$DIR"/assets/*.stl "$OUT/assets/"
mv "$OUT/assets/5w_speaker.stl" "$OUT/assets/speaker_5w.stl"      # USD names can't start with a digit
sed -e 's#package://##' -e 's/5w_speaker/speaker_5w/g' "$TMP/r/$DIR/robot_no_collision.urdf" > "$OUT/reachy_mini.urdf"
echo "Reachy Mini is in $OUT"
