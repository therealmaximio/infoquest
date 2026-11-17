#!/bin/sh
# Перезбирає 3D-ассети з Blender-скриптів і вшиває їх у index.html
# Один пакет = один біом: assets/build/<біом>.json із assets/src/<префікс>_*.py
set -e
cd "$(dirname "$0")/.."
BL="${BLENDER:-$HOME/Applications/Blender.app/Contents/MacOS/Blender}"
pack() { out="$1"; shift; "$BL" -b --factory-startup -P tools/iqa_export.py -- "assets/build/$out.json" "$@" 2>&1 | grep -E "IQA|OVER|Error|Traceback"; }
pack nordic assets/src/nordic_house.py assets/src/nordic_props.py
pack japan assets/src/japanese_tea_house.py assets/src/japanese_pagoda.py assets/src/japanese_props.py
IQA_PFX=Plain pack japan_fence assets/src/japanese_fence_plain.py
IQA_PFX=A_ pack ancient assets/src/ancient_temple.py assets/src/ancient_tholos.py assets/src/ancient_props.py
IQA_PFX=D_ pack desert assets/src/desert_adobe_house.py assets/src/desert_dome_hut.py assets/src/desert_props.py
IQA_PFX=S_ pack school assets/src/school_buildings.py assets/src/school_props.py
python3 tools/embed_assets.py
