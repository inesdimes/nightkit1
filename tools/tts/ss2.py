"""Voice for the 31 s re-cut of "Why do final bosses give a speech before the fight?" (ss2, 7 Dec 2026, Enes's spec).
Same pipeline + voice as ss.py (Kokoro bm_george -> ChatterboxVC Enes timbre). Changes vs ss.py:
  line 1 = the title question word for word ("... before the fight?", new sentence), line 3 = "He rehearsed it every night.
  A dramatic cape flip." ("Pauses. Hand gestures." cut for length), every pause inside a line <= 0.15 s.
Only sentence 1_0 is new; the others are copied from ss_src / ss_vc (same input + same VC seed = same take):
  python tools/tts/ss2.py prep                    # copy the reused sentences, Kokoro the new one -> $TTS_DIR/ss2n_src/1_0.wav
  <chatterbox python> tools/tts/vc.py ss2n        # VC the new sentence -> $TTS_DIR/ss2n_vc/1_0.wav
  python tools/tts/ss2.py build vc                # -> $TTS_DIR/ss2/ + script.json
  <chatterbox python> tools/tts/word_times.py ss2 # word timings for the word-pop subtitles"""
import os, sys, shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ss
TTS_DIR=ss.TTS_DIR; S=ss.S
D=[('1',[("Why do final bosses give a speech before the *fight*?",S,0.3,1.5,0)]),
   ('2',[("This one wrote his speech *thirty years* ago.",S,0.1,0.5,0)]),
   ('3',[("He rehearsed it every *night*.",S,0.1,0.5,0),("A dramatic *cape* flip.",S,0.1,0.5,0.08)]),
   ('4',[("Then the first hero arrived,",S,0.1,0.5,0),("and pressed *skip*.",S,0,0.5,0.08)]),
   ('5',[("So did the *next* one.",S,0.1,0.5,0),("And the next.",S,0,0.5,0.1)]),
   ('6',[("Until one knight walked in...",S*0.95,0,0.5,0),("and didn't press *anything*.",S*0.95,-0.1,0.5,0.08)]),
   ('7',[("The boss *froze*.",S,-0.1,0.5,0),("Nobody had ever heard his *second* sentence.",S,0.1,0.5,0.08)]),
   ('8',[("He spoke for *eleven minutes*.",S,0.1,0.5,0)]),
   ('9',[("When it ended, the knight *clapped*.",S,0.1,0.5,0)]),
   ('10',[("Then the fight began.",S,0,0.5,0),("He was too *happy* to dodge.",S,0.2,0.5,0.12)]),
   ('11',[("He lost in *one* hit.",S,0,0.5,0),("Best day of his *life*.",S*0.95,-0.3,1.0,0.06)])]
D=[(k,[(sx,sp,st-0.6,g,pause) for sx,sp,st,g,pause in s_]) for k,s_ in D]          # same pitch trim as ss.py
NAME='ss2'
REUSE={'3_1':'3_3'}                                  # ss2 sentence -> ss sentence file (the rest keep their names)
NEW=['1_0']
def prep():
    import emph
    from kokoro_onnx import Kokoro
    for mode in ('src','vc'):
        d=os.path.join(TTS_DIR,f'{NAME}_{mode}'); os.makedirs(d,exist_ok=True)
        for k,s_ in D:
            for i in range(len(s_)):
                nm=f'{k}_{i}'
                if nm in NEW: continue
                shutil.copy(os.path.join(TTS_DIR,f'ss_{mode}',REUSE.get(nm,nm)+'.wav'),os.path.join(d,nm+'.wav'))
    d=os.path.join(TTS_DIR,'ss2n_src'); os.makedirs(d,exist_ok=True)
    k=Kokoro(f'{TTS_DIR}/kokoro-dur.onnx',f'{TTS_DIR}/voices-v1.0.bin')
    for nm in NEW:
        key,i=nm.split('_'); sx,sp,st,g,pause=dict(D)[key][int(i)]
        y=emph.render(k,'bm_george',sp,'en-gb',sx,pitch=st,gain=g); y=emph.trim(y,0.01,120,360)
        import soundfile as sf
        sf.write(os.path.join(d,nm+'.wav'),y,emph.SR); shutil.copy(os.path.join(d,nm+'.wav'),os.path.join(TTS_DIR,f'{NAME}_src',nm+'.wav'))
        print('new',nm,round(len(y)/emph.SR,2),sx)
MAX_SIL=0.14                                       # Enes 7 Dec: no silence > 0.15 s anywhere in the voice (10 ms frames under -40 dB)
def squeeze(y,sr):
    """shorten every silent run inside a sentence to MAX_SIL (short crossfade at the join)"""
    import numpy as np
    fr=int(0.01*sr); n=len(y)//fr; db=20*np.log10(np.sqrt((y[:n*fr].reshape(n,fr)**2).mean(1))+1e-9)
    q=db-20*np.log10(np.abs(y).max()/0.95+1e-9)<=-34           # relative to the 0.95 peak; -34: the VC noise floor wobbles round -40
    v=np.where(~q)[0]
    if len(v)==0: return y
    keep=np.ones(len(y),bool); i=v[0]; xf=int(0.004*sr)
    while i<=v[-1]:
        if q[i]:
            j=i
            while j<=v[-1] and q[j]: j+=1
            if (j-i)/100>MAX_SIL: keep[(i*fr)+int(MAX_SIL/2*sr):(j*fr)-int(MAX_SIL/2*sr)]=False
            i=j
        else: i+=1
    return y[keep]
def collect():
    import soundfile as sf
    for nm in NEW: shutil.copy(os.path.join(TTS_DIR,'ss2n_vc',nm+'.wav'),os.path.join(TTS_DIR,f'{NAME}_vc',nm+'.wav'))
    d=os.path.join(TTS_DIR,f'{NAME}_vc')
    for f in sorted(os.listdir(d)):
        y,sr=sf.read(os.path.join(d,f)); y=y if y.ndim==1 else y.mean(1); z=squeeze(y,sr)
        if len(z)<len(y): sf.write(os.path.join(d,f),z,sr); print('squeezed',f,round((len(y)-len(z))/sr,2),'s')
if __name__=='__main__':
    if sys.argv[1]=='prep': prep()
    else:
        if sys.argv[2]=='vc': collect()
        ss.build(D,NAME,sys.argv[2])
