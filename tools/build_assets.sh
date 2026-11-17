#!/bin/sh
# Перезбирає 3D-ассети з Blender-скриптів і вшиває їх у index.html
set -e
cd "$(dirname "$0")/.."
BL="${BLENDER:-$HOME/Applications/Blender.app/Contents/MacOS/Blender}"
"$BL" -b --factory-startup -P tools/iqa_export.py -- assets/build/nordic.json assets/src/nordic_house.py assets/src/nordic_props.py 2>&1 | grep -E "IQA|OVER|Error|Traceback"
python3 tools/embed_assets.py
