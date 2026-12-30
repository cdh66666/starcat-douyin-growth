#!/bin/bash
set -euo pipefail
id=$1
case "$id" in clock|cup|bud) ;; *) echo "Choose clock, cup or bud" >&2; exit 2 ;; esac
target=$(python3 tools/shorts/batch.py "$id" path)
mkdir -p build/shorts
python3 tools/check.py "$id" | tee "build/shorts/$id.qa"
python3 tools/play.py "$target/final.mp4" 16 | tee "build/shorts/$id.play"
