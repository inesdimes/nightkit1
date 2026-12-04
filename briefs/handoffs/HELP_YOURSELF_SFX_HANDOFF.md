# Help Yourself v2 comedy SFX handoff

Companion to the Help Yourself asset, set and score kit. The files are 48 kHz PCM. Copy `examples/villageloot_sfx.py` to the checkout if placing from Python. The 20 named mono WAVs can also be placed directly in an editor. The two 45.0 s stereo WAVs are a nominal build-timing mock. `SFX_CUES.json` pairs final and build seconds with the default pan and gain.

## Mix with the scene

- Sync the clay shatter to the impact, the ring blip to the cure and STR change, and the cloud whoosh to the centre of the glide. The counter effect combines a rising cure sound and a falling strength sound at 4.5, 14.5, 17.5 and 22.0 final seconds.
- Put `hiccup_man` under the bedside hop, then animate the knight to `hiccup_knight`. Place clucks just as the chicken switches targets, with short pecks hand-placed on contact. The lightning cue at about 19.0 combines a small zap and a helmet ping. The sneeze and giggle are stylized synthesized sounds.
- At about 25.0, play the porcelain contact, the two-note `cannot_drop` blip and the returning doll's spring in that order. When using this UI blip, omit the `refusal` cue from `villageloot_music.score()` to avoid stacking two error hits. Retain the cure music stings lower under the four paired UI pips if both layers are used.
- Keep 25.8–27.2 final seconds clear for the look between the knight and the doll. The default comedy stem is silent here. The foley stem contains soft rain, a peck and a hiccup. Stop the boing before the pause so the look lands. Leave room for the knight's “Oh no.”
- Place the knitting tick at the handoff and once more in the final cottage. Line dry foley up with the picture and the existing VO. Apply the same 1.2× pitch-preserving speed change to the build mix as to the picture.

```python
from examples import villageloot_sfx as fx

stems = fx.mix((
    fx.Cue("pot_break", time=pot_impact_build, gain=.42, pan=.06),
    fx.Cue("exchange_ring", time=ring_cure_build, gain=.25),
), duration=scene_duration_build)
```

Use `fx.one_shot(name)` for independent mono placement or the example above for stereo stems. `python -m examples.villageloot_sfx <output>` exports the WAVs. API times are build seconds. The staged MP4 uses four existing test shots aligned to their visible gags. The MP3 demonstrates the timing and score at playback speed, without VO.

## QA

- Pass 1 checked the 20 one-shots and both stems. The helmet transient and error beep were the loudest events. Pass 2 lowered both, softened the high end on the zap, backed the drizzle level down, and gave the doll's head turn a lower resonance.
- Pass 2 dry-mix peak was −9.13 dBFS, with the comedy and foley stems at −9.25 and −9.33 dBFS. All WAV endpoints were zero and the transient scan found no jumps above six times the 5 ms local RMS threshold. The comedy stem measured silent through the 25.8–27.2 beat. Pose-level sync for the full VO edit and the final balance are for the production mix.
