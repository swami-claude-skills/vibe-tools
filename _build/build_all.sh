#!/bin/sh
# Rebuild index.html from tools.json. Usage: sh _build/build_all.sh SKILL_DIR   (vibe-dashboard skill folder, v2.3+)
# Then rebuild the audio overview:
#   python3 SKILL_DIR/scripts/stress_audio.py SKILL_DIR build index.html _build/narration.txt index.html
# No Mind Map (optional since vibe-dashboard v2.3.0; removed Dec 1, 2026).
set -e
SK="$1"; cd "$(dirname "$0")/.."
python3 _build/build_library.py "$SK"
python3 "$SK/scripts/fit_patch.py" index.html
python3 "$SK/scripts/visuals_patch.py" index.html
python3 "$SK/scripts/search_patch.py" index.html
python3 "$SK/scripts/names_patch.py" index.html _build/names.json
