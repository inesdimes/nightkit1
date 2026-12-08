"""Voice for "Why do final bosses let you heal mid-fight?" (bh2 = boss heal, 7 Dec 2026, Enes's spec). Brief: briefs/boss_heal.md.
NOTE: tools/tts/bh.py is the voice of the posted Boss Waits short (1 Dec) - kept untouched; this one is bh2 (tts/bh2/).
Same narrator pipeline as ss2.py (Skip Speech v2, approved 7 Dec): Kokoro bm_george -> ChatterboxVC Enes timbre. Dry, meta comedy.
  python tools/tts/bh2.py src                     # Kokoro sentences -> $TTS_DIR/bh2_src/<key>_<i>.wav
  <chatterbox python> tools/tts/vc.py bh2         # ChatterboxVC -> $TTS_DIR/bh2_vc/
  python tools/tts/bh2.py build vc                # squeeze pauses <= 0.14 s, assemble -> $TTS_DIR/bh2/ + script.json
  <chatterbox python> tools/tts/word_times.py bh2 # word timings for the word-pop subtitles
Per sentence: (text, speed, pitch semitones, gain dB, pause before s); *word* = stressed. Line windows (Enes): 1 0.1-2.5, 2 2.5-9.2,
3 9.2-12.5, 4 12.5-18.5, 5 18.5-25.5, 6 25.5-29.2, 7 29.2-31.5."""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ss, ss2
TTS_DIR=ss.TTS_DIR
S=float(os.environ.get('BH2_S','1.12'))
D=[('1',[("*Why* do final bosses let you heal *mid-fight*?",S*1.13,0.3,1.5,0)]),
   ('2',[("Three H.P.",S*1.09,0.1,0.5,0),("You chug *twelve* potions right in his face.",S*0.94,0.1,0.5,0.06),
         ("Eat an entire wheel of *cheese*.",S*1.09,0.1,0.5,0.06),("He doesn't swing *once*.",S*1.09,-0.1,0.5,0.06)]),
   ('3',[("Players think it's *honor*.",S,0.1,0.5,0),("Ancient warrior code.",S*0.95,0.0,0.5,0.14)]),
   ('4',[("No.",S,-0.2,0.5,0),("That armor weighs four hundred *pounds*.",S,0.1,0.5,0.08),("His lower back is *screaming*.",S,0.1,0.5,0.08)]),
   ('5',[("The second you heal, he's stretching behind his *cape*.",S,0.1,0.5,0),("Popping *painkillers*.",S,0.0,0.5,0.08),
         ("Begging his knees to *hold*.",S,0.0,0.5,0.08)]),
   ('6',[("He's not *polite*.",S,0.0,0.5,0),("He just needs five seconds to *breathe*.",S*0.97,-0.1,0.5,0.08)]),
   ('7',[("Just stop and ask yourself...",S*0.97,0.0,0.5,0)])]    # v2 (8 Dec, Enes): flows into line 1 on the loop
D=[(k,[(sx,sp,st-0.6,g,pause) for sx,sp,st,g,pause in s_]) for k,s_ in D]          # same pitch trim as ss.py (VC follows the source pitch)
NAME='bh2'
def collect():
    import soundfile as sf
    d=os.path.join(TTS_DIR,f'{NAME}_vc')
    for f in sorted(os.listdir(d)):
        y,sr=sf.read(os.path.join(d,f)); y=y if y.ndim==1 else y.mean(1); z=ss2.squeeze(y,sr)
        if len(z)<len(y): sf.write(os.path.join(d,f),z,sr); print('squeezed',f,round((len(y)-len(z))/sr,2),'s')
if __name__=='__main__':
    if sys.argv[1]=='src': ss.src(D,NAME)
    else:
        if sys.argv[2]=='vc': collect()
        ss.build(D,NAME,sys.argv[2])
