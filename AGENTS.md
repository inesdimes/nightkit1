# Insert Disc 2 / nightkit - for Codex (and any agent besides Claude)

> **RETIRED 10 Dec 2026 (Enes): Codex is no longer used; Claude does story check, assets, build and render. Kept as history.**

Two agents work in this repo on Enes's PC: **Claude** (Claude Code) and **Codex**. Same rules for both.

## Read first
1. `CLAUDE.md` - house rules (Turkish answers to Enes, Windows/PowerShell, renders outside the repo, never commit videos,
   pull at start, commit + push at end, update `CONTINUE.md` and `ANALYTICS.md`).
2. `CONTINUE.md` - video table, open work, newest state.  `PIPELINE.md` - production + QA steps.
3. `.claude/skills/nightkit-short/` - the full recipe for a short (stop at every gate: brief -> Enes OK -> build -> stills -> render).
   Codex: `briefs/CODEX_RULES.md` - your rules for story, design and assets.
4. `WORKING.md` - **who is working on what right now** (the lock board below).

## Role split (Enes, 2 Dec 2026) - replaces option 1 of 1 Dec
**Codex writes the story, the design and the asset code; Claude builds and renders.** Rules: `briefs/CODEX_RULES.md`
(+ `briefs/GPT_STORY_RULES.txt` for the story). Flow: Codex pitches -> Enes OK -> Codex brief `briefs/<name>.md` + assets
`examples/<name>_assets.py` + preview + handoff note in `WORKING.md` -> Claude commits them `[codex]`, runs the rules filter
(fixes and reports any gap) -> Claude stages, voices, renders, thumbnails + captions -> Codex cross-reviews -> Enes.
Write the owner of each video (brief/assets: Codex, build: Claude) in the `CONTINUE.md` video table.

## Working together (set up 1 Dec 2026)
- **Lock board:** before you edit a script, brief, tool or shared module, add a line to `WORKING.md`
  (`agent | file(s) / video | since | what`). Remove it when you are done. Never edit a file the other agent has locked;
  leave a note under "Notes for the other agent" instead.
- **Shared modules** (`nightkit/*.py`: hd, fx, sfx, dragon, look, post, zraster ...) are used by every video: only
  backward-compatible changes (new functions / new optional parameters). Say what you changed in your commit message.
- **Git:** `git pull` before you start, small commits, `git push` after each finished step. Start commit messages with
  `[codex]` or `[claude]`. Never force-push, never rewrite history, never commit `renders/`, mp4/wav, or test PNGs.
- **One heavy render at a time** (the PC has one GPU/CPU budget): put `RENDER` in your `WORKING.md` line while a
  `tools/render_seq.py` job runs; wait if the other agent has one.
- **Cross-review:** before a video goes to Enes, the other agent reviews it: a 0.6 s contact sheet of the whole video
  (`TEST=...` stills), `tools/qa/overlap_qa.py`, `tools/qa/body_qa.py`, `tools/qa/check.py`. Bugs Enes keeps finding:
  props inside bodies, bodies through set pieces, faces covered or turned away, tiny unreadable subjects, eyes sliding.
- Enes's memory of decisions lives in `CONTINUE.md` + the briefs; write new standing rules there, not only in your own memory.
