#!/usr/bin/env bash
# 13 Dec 2026: tools/short_final.sh (+ the bottom runner knight only with RUNNER=1, off since 14 Dec, CLAUDE.md s.11),
# the thumbnail copied to renders/<slug>/<slug>_thumb.png, then qa_check again on the file that ships.
#   bash tools/short_final_runner.sh <slug> <prefix>
set -e
SLUG=$1; PFX=$2; cd "$(dirname "$0")/.."
bash tools/short_final.sh $SLUG $PFX
R=../renders/$SLUG
if [ "${RUNNER:-0}" = 1 ]; then                                    # 14 Dec 2026: runner knight OFF by default (CLAUDE.md s.11)
  python scripts/progress_bar.py --input $R/${SLUG}_FINAL.mp4 --output $R/${SLUG}_FINAL_runner.mp4 --goal none
  mv -f $R/${SLUG}_FINAL_runner.mp4 $R/${SLUG}_FINAL.mp4
fi
cp -f $R/thumbnail.png $R/${SLUG}_thumb.png
[ "${RUNNER:-0}" = 1 ] && python scripts/progress_bar.py --preview $R/${SLUG}_FINAL.mp4 --sheet $R/${SLUG}_runner_check.png
python scripts/qa_check.py $R/${SLUG}_FINAL.mp4 --mode short
