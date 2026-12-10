"""Voice for "Why do RPG players never use their best potions?" (ph = potion hoarder, 10 Dec 2026, Enes's Gemini brief).
Brief: briefs/potion_hoarder.md. Same narrator pipeline as bh2.py (Boss Heal): Kokoro bm_george -> ChatterboxVC Enes timbre.
Tone: serious / epic narrator for the hook, dry meta comedy after.
  python tools/tts/ph.py src                      # Kokoro sentences -> $TTS_DIR/ph_src/<key>_<i>.wav
  <chatterbox python> tools/tts/vc.py ph          # ChatterboxVC -> $TTS_DIR/ph_vc/
  <chatterbox python> tools/tts/vc_pick.py ph 1_0 --seeds 8 --pull   # the hook: keep the take Whisper hears best
  python tools/tts/ph.py build vc                 # squeeze pauses <= 0.14 s, assemble -> $TTS_DIR/ph/ + script.json
v2 (10 Dec, Gemini QA "two voices"): <chatterbox python> tools/tts/vc_whole.py ph --seeds 6 --force 1_0=2,3_0=1,6_1=5   (ONE VC pass)
  python tools/tts/ph.py build vcg                # squeeze + ONE global pitch shift, assemble
  <chatterbox python> tools/tts/word_times.py ph  # word timings for the word-pop subtitles
Per sentence: (text, speed, pitch semitones, gain dB, pause before s); *word* = stressed. Line windows (brief): 1 0.1-3.0, 2 3.1-7.6,
3 7.8-11.4, 4 11.6-16.2, 5 16.4-21.4, 6 21.6-26.2, 7 26.4-30.8."""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ss, ss2
TTS_DIR=ss.TTS_DIR
S=float(os.environ.get('PH_S','1.15'))
D=[('1',[("*Why* do R.P.G. players never use their best *potions*?",S*1.05,0.3,1.5,0)]),
   ('2',[("Every R.P.G. player follows one *sacred* rule.",S*0.98,0.1,0.5,0),("Never waste the *good* stuff.",S*0.94,-0.1,0.5,0.1)]),
   ('3',[("You're at *one* H.P.,",S,0.1,0.5,0),("facing the literal *final* boss.",S,0.0,0.5,0.06)]),
   ('4',[("Ninety-nine full-heal elixirs spill out...",S,0.1,0.5,0),("and you eat a *moldy* floor apple.",S*0.98,0.0,0.5,0.12)]),
   ('5',[("Even after the boss dies and the credits roll,",S,0.1,0.5,0),("you're still holding all *ninety-nine*.",S*0.97,0.0,0.5,0.06)]),
   ('6',[("Because deep down,",S*0.95,0.0,0.5,0),("you're terrified a secret phase *four* might need them.",S,0.0,0.5,0.08)]),
   ('7',[("Check your last save file right now,",S,0.1,0.5,0),("and ask yourself...",S*0.95,0.0,0.5,0.06)])]   # flows into line 1 on the loop
D=[(k,[(sx,sp,st-0.6,g,pause) for sx,sp,st,g,pause in s_]) for k,s_ in D]          # same pitch trim as ss.py (VC follows the source pitch)
NAME='ph'
def collect():
    import soundfile as sf
    d=os.path.join(TTS_DIR,f'{NAME}_vc')
    for f in sorted(os.listdir(d)):
        y,sr=sf.read(os.path.join(d,f)); y=y if y.ndim==1 else y.mean(1); z=ss2.squeeze(y,sr)
        if len(z)<len(y): sf.write(os.path.join(d,f),z,sr); print('squeezed',f,round((len(y)-len(z))/sr,2),'s')
def global_pull():
    """v2 (10 Dec): ONE pitch shift for the whole narration (per-sentence pulls made some lines sound like another speaker)"""
    import numpy as np, soundfile as sf, emph, fp_check_lib as C
    from scipy.signal import resample_poly
    d=os.path.join(TTS_DIR,f'{NAME}_vc'); o=os.path.join(TTS_DIR,f'{NAME}_vcg'); os.makedirs(o,exist_ok=True); Y={}; P=[]
    for f in sorted(os.listdir(d)):
        y,sr=sf.read(os.path.join(d,f)); y=y if y.ndim==1 else y.mean(1); y=ss2.squeeze(y,sr); y=resample_poly(y,emph.SR,sr); Y[f]=y; P+=list(C.f0(y,emph.SR))
    st_=float(np.clip(12*np.log2(C.REF*1.05/np.median(P)),-2.5,2.5)); print('global pitch shift',round(st_,2),'st')
    M=float(np.median(P))
    for f,y in Y.items():
        p_=C.f0(y,emph.SR); dv=float(12*np.log2(M/np.median(p_))) if len(p_)>=15 else 0.0
        sh=st_+(dv if abs(dv)>1.5 else 0.0)                                    # an outlier sentence goes to the narration's median
        if abs(dv)>1.5: print('  outlier',f,round(dv,2),'st -> pulled to the median')
        sf.write(os.path.join(o,f),emph.shape(y,sh,1.0,0.0) if abs(sh)>0.15 else y,emph.SR)
if __name__=='__main__':
    if sys.argv[1]=='src': ss.src(D,NAME)
    elif sys.argv[2]=='vcg': global_pull(); ss.build(D,NAME,'vcg')
    else:
        if sys.argv[2]=='vc': collect()
        ss.build(D,NAME,sys.argv[2])
