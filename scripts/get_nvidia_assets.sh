#!/usr/bin/env bash
# Download the NVIDIA models the scene uses (about 2.5 GB) from NVIDIA's public content bucket into assets/nvidia.
# Safe to run again: files that are already there are skipped.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
SR=Assets/Isaac/6.3/Isaac/SimReady
RES=$SR/Residential
exec python3 scripts/mirror_parallel.py \
  "$SR/Lighting/Residential/Candles/" \
  "$RES/Decor/Decor_Painting_A01/" "$RES/Decor/Decor_Photoframe_B02/" "$RES/Decor/Decor_Plant_Big_Potted_C01/" \
  "$RES/Decor/Decor_Vase_A01/" "$RES/Decor/Decor_WallClock_A01/" "$RES/Decor/Rugs/TextileDecor_Rug_A01/" \
  "$RES/Furnishing/Furniture_Couch_A01/" "$RES/Furnishing/Sofa_Soft_B01/" "$RES/Furnishing/Tables/Furniture_CoffeeTable_A01/" \
  "$RES/Kitchen/Dishware/Dishware_Mug_Vintage_A01/" "$RES/Kitchen/Dishware/Dishware_Plate_Small_B01/" "$RES/Personal_Items/Decor_Book_B02/" "$RES/Recreation/Toys/Toys_RubiksCube_A01/" \
  "Assets/Isaac/6.3/Isaac/IsaacLab/Robots/PollenRobotics/MicroDuck/" \
  "Assets/Isaac/5.1/NVIDIA/Materials/Base/Masonry/Brick_Wall_Red" "Assets/Isaac/5.1/NVIDIA/Materials/Base/Textiles/Linen_Beige" \
  "Assets/Isaac/5.1/NVIDIA/Materials/Base/Wood/Oak_Planks" "Assets/Isaac/5.1/NVIDIA/Materials/Base/Wood/Walnut" \
  "Assets/Vegetation/Trees/Colorado_Spruce" "Assets/Vegetation/Trees/materials/Spruce_needles.mdl" \
  "Assets/Vegetation/Trees/materials/TreeBark_10.mdl" "Assets/Vegetation/Trees/materials/textures/alter49_tree10_" \
  "Assets/Vegetation/Trees/materials/textures/spruce_needles.png" \
  "Assets/ArchVis/Residential/Lighting/Floor Lamps/"
