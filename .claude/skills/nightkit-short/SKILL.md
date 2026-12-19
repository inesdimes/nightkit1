---
name: nightkit-short
description: Production order for a new Insert Disc 2 short (or a revision) in this repo. Use when Enes sends a brief or asks to fix / shorten / re-render a video.
---
# Making a short (nightkit)

Read `CONTINUE.md` and `PIPELINE.md` first. Reuse existing models, sets and tools; never rewrite what did not change.
Stop at every gate marked STOP, show the result in a few lines and wait for Enes.

0a. **Rules filter** (Enes, 27 Nov 2026) - every story Enes sends (Gemini since 10 Dec, GPT, Codex or his own; also briefs Enes already approved - since 2 Dec 2026 Codex writes story + design + assets, see `briefs/CODEX_RULES.md`) is checked against `briefs/GPT_STORY_RULES.txt`
   (sections 2-4 + the self-check). Claude completes whatever is missing or weak itself, without asking, and lists in a few lines
   what was added / changed and why (zero-warm-up absurd first line (12 Dec, replaces "spoken title question first") + the title question as the cover, stakes + urgency in 3 s, re-hook every 5-7 s, head fake, frame 1, hook by 2 s, loop, length, pinned-comment question; no question spoken at the end).
   Since 12 Dec 2026 also check CLAUDE.md s.8-10 (they replace "first line asks the title question word for word"):
   frame 0 = hero close/medium + action or oddity (no empty room / lone sign), one hard retro SFX in the first 0.1 s,
   2-4 word / 2-line hook text readable in 0.3 s, narrator starts at 0.0-0.1 s and hits the absurd in the first 4 words;
   at least 2 of the 4 hidden engagement baits (count/stat slip, 0.8-1.0 s pause-to-read board with an absurd last item,
   blue PS1 two-choice box for the last 2.5-3 s in the top 10-25 % (19 Dec 2026; was 18-22 %; default = 3-row `sh_common.ChoiceStack`) with >= 8 % side margins, a light jab at one player type);
   no plain "like & subscribe" begging; dynamic end: payoff -> loop <= 0.40 s, last word -> cut 0.12-0.15 s, 28-35 s total.
   s.11 (DISABLED by default since 14 Dec 2026, Enes: no runner overlay until he says otherwise; RUNNER=1 in the runner scripts re-enables it):
   formerly every Short carried the outlined pixel knight running along the bottom edge (`scripts/progress_bar.py`, feet y 98.8 %, no drawn bar,
   `Runner(DUR).apply(arr, t)` or `--input/--output`); keep the y 89.7-98.8 % band free of other 2D text; the top layout is not changed.
0. **Script lint** - `python tools/qa/script_lint.py <narration>`; read the hints (pace, hook, pivot, last line).
1. **Plan** - a short feasibility plan: what is reused, what is new (models, set), cameras, timing, audio. STOP.
2. **Asset lock** - one function per character / prop / set (PIPELINE phase 1). Preview them yourself with
   `TEST=t1,t2 python examples/<script>.py` (writes test.png).
3. **Manifest + QA** - `QA = dict(...)` at the end of the script; `python tools/qa/scene_qa.py examples/<script>.py`.
   Fix only failing scenes (`--scenes id1,id2`). Look at the sheets yourself; show Enes only changed scenes, few frames.
4. **Draft render** - `PART=a:b` in parallel + `PART=audio`, concat, mux with `loudnorm=I=-14:TP=-1.5`.
5. **Critique** - `python tools/qa/critique.py <draft.mp4> --name <script> --round N`, look at the sheet, fill the
   scores in `reviews/<script>.md`. Fix the top 3, re-render, next round. All scores >= 8, at most 3 rounds. STOP.
6. **Final check** - `python tools/qa/check.py <final.mp4> --script examples/<script>.py` must pass; read its frame-scan WARN lines (black, frozen, pops) by eye.
7. **Deliver** - send the MP4 (videos are not committed). ALWAYS (Enes, 25 Nov 2026), unasked, after every render: EN + TR thumbnails
   (`python tools/thumb.py frame <script> <t_build> <out> "TEXT|y|R,G,B|scale" ...`; avoid İ Ş Ç Ğ Ö Ü in thumbnail text, they shrink in the
   pixel font) and `captions/<name>.md` (YouTube title + description, TikTok, Instagram, hashtags, pinned comment; English channel + İkinci Diski Takınız; hashtags: 3-5 only = brand #pleaseinsertdisc2 / #ikincidiskitakiniz first, 2 niche (#ps1 #retrogaming / #retrooyun), 1-2 topic; no generic #shorts #funny #memes), commit the script + tools + review log, update the video
   table in `CONTINUE.md`. If a shared model changed: `python tools/qa/regress.py compare`, report what changed.

Rules: rendering is procedural only (no AI video or image generation); UI and subtitles are 2D overlays; subtitles
match the spoken words (default since 30 Nov: one-word pop captions `look.WordPop`, timings from `tools/tts/word_times.py`, no box);
the video never ends on a spoken question (Enes 30 Nov): last story line, then cut back to frame 1; the comment question lives only in the pinned comment; Claude cannot listen, so sound is described by measurement and judged by Enes.
