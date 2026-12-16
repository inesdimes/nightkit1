#!/usr/bin/env bash
# 13 Dec 2026: re-render only some parts of an sh_common Short (the 7-part split of tools/render_short.py), then concat + mix + runner + QA.
#   bash tools/short_repart.sh <slug> <prefix> "111:222 222:333"
set -e
SLUG=$1; PFX=$2; PARTS=$3; cd "$(dirname "$0")/.."
for p in $PARTS; do PART=$p python examples/$SLUG.py & done; wait
python tools/render_short.py examples/$SLUG.py --slug $SLUG --prefix $PFX --name ${SLUG}_bed_only --reuse
STING=""
if grep -q '^def build_sting' examples/$SLUG.py; then PART=sting python examples/$SLUG.py > /dev/null; STING="--sting out/${PFX}_sting.wav@0"; fi
python scripts/voice_pipeline.py --project $SLUG --mix --video out/${PFX}_video.mp4 --bed out/$PFX.wav $STING --out ../renders/$SLUG/${SLUG}_FINAL.mp4
R=../renders/$SLUG
if [ "${RUNNER:-0}" = 1 ]; then                                    # 14 Dec 2026: runner knight OFF by default (CLAUDE.md s.11)
  python scripts/progress_bar.py --input $R/${SLUG}_FINAL.mp4 --output $R/${SLUG}_FINAL_runner.mp4 --goal none
  mv -f $R/${SLUG}_FINAL_runner.mp4 $R/${SLUG}_FINAL.mp4
fi
python scripts/qa_check.py $R/${SLUG}_FINAL.mp4 --mode short
