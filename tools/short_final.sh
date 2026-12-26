#!/usr/bin/env bash
# FINAL of a Short built on examples/sh_common.py with the clone narrator (11 Dec 2026):
#   picture (+ burned word-pop subtitles) and the music/sfx bed -> narrator mix (-9 dB ducking, -14 LUFS / -1 dBTP) -> qa_check.
#   bash tools/short_final.sh <slug> <prefix>          e.g.  bash tools/short_final.sh prison_start pst
# Needs projects/<slug>/audio/voice_clean (scripts/voice_pipeline.py --project <slug>) and voice_words.json (tools/tts/clip_words.py).
set -e
SLUG=$1; PFX=$2; cd "$(dirname "$0")/.."
python examples/$SLUG.py timings
python scripts/voice_pipeline.py --project $SLUG > /dev/null          # clip starts from the fresh timings.json
python tools/render_short.py examples/$SLUG.py --slug $SLUG --prefix $PFX --name ${SLUG}_bed_only --parts ${PARTS:-7}
STING=""                                                              # 12 Dec 2026: episodes with build_sting() get the 0.0 s hard SFX on top
if grep -q '^def build_sting' examples/$SLUG.py; then PART=sting python examples/$SLUG.py > /dev/null; STING="--sting out/${PFX}_sting.wav@0"; fi
python scripts/voice_pipeline.py --project $SLUG --mix --video out/${PFX}_video.mp4 --bed out/$PFX.wav $STING --out ../renders/$SLUG/${SLUG}_FINAL.mp4
python scripts/qa_check.py ../renders/$SLUG/${SLUG}_FINAL.mp4 --mode short
