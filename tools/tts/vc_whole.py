"""ONE consistent narrator: the whole narration goes through ChatterboxVC in ONE pass (Potion Hoarder v2, 10 Dec 2026).
Per-sentence VC (vc.py) conditions every sentence on its own; some came out an octave up / with a different colour, and viewers heard
"two voices". Here all Kokoro sentences of <name>_src are joined (0.35 s silence between), converted together for several seeds, cut back
at the known joins, and each seed is scored per sentence: Whisper words (first word weighted) + pitch stability (share of voiced frames
within +-3 semitones of the WHOLE narration's median). Per sentence the best take is kept; the winners -> $TTS_DIR/<name>_vc/<k>_<i>.wav.
Run with the Chatterbox Python:
  D:\\chatter\\Chatterbox-TTS-Server-2.0.0\\python_embedded\\python.exe tools/tts/vc_whole.py ph --seeds 6"""
import os, sys, re, glob, difflib, importlib, argparse, json
import numpy as np, soundfile as sf, torch, torchaudio
from scipy.signal import resample_poly
REPO=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
TTS_DIR=os.environ.get('TTS_DIR',os.path.join(REPO,'tts')); REF=os.environ.get('ENES_REF',os.path.join(REPO,'voice','enes_ref_main.wav'))
ap=argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('--seeds',type=int,default=6); ap.add_argument('--reuse',action='store_true'); ap.add_argument('--force',default='',help='k_i=seed,... (a take heard right by ear/Whisper)')
ap.add_argument('--lead',type=float,default=0.0,help='silence before the first sentence, s (11 Dec: VC swallows the very first word without it)')
ap.add_argument('--sil',type=float,default=0.35,help='silence between the sentences, s'); a=ap.parse_args()
FORCE={x.split('=')[0]:int(x.split('=')[1]) for x in a.force.split(',') if x}
mod=importlib.import_module(a.name); KEYS=[(f'{k}_{i}',x[0].replace('*','')) for k,ss in mod.D for i,x in enumerate(ss)]
import fp_check_lib as C
SIL=a.sil; DEV=os.environ.get('VC_DEVICE','cuda')            # 26 Dec 2026: VC_DEVICE=cpu when the GPU memory is taken (a game is open)
if os.environ.get('VC_THREADS'): torch.set_num_threads(int(os.environ['VC_THREADS']))
src=os.path.join(TTS_DIR,a.name+'_src'); parts=[]; spans=[]; pos=0; sr0=None
for nm,_ in KEYS:
    y,sr0=sf.read(os.path.join(src,nm+'.wav')); y=y if y.ndim==1 else y.mean(1)
    parts+=[y,np.zeros(int(SIL*sr0))]; spans.append((pos,pos+len(y))); pos+=len(y)+int(SIL*sr0)
whole=np.concatenate([np.zeros(int(a.lead*sr0))]+parts) if a.lead>0 else np.concatenate(parts); spans=[(s0+int(a.lead*sr0),s1+int(a.lead*sr0)) for s0,s1 in spans]; wp=os.path.join(TTS_DIR,a.name+'_whole_src.wav'); sf.write(wp,whole,sr0)
def norm(s): return [w for w in re.sub(r"[^a-z0-9' ]",' ',s.lower().replace('-',' ')).split() if w]
from transformers import pipeline
asr=pipeline('automatic-speech-recognition',model='openai/whisper-small.en',device=0 if DEV=='cuda' else -1)
from chatterbox.vc import ChatterboxVC
vc=ChatterboxVC.from_pretrained(DEV)
def cut(y,sr,i):
    """sentence i of the converted whole (VC keeps the timing; snap each edge to the quietest 10 ms within +-0.12 s)"""
    k=len(y)/len(whole); s0,s1=spans[i]
    def snap(t):
        c=int(t*k); w=int(0.12*sr); fr=int(0.01*sr); best=c; bv=1e9
        for j in range(max(0,c-w),min(len(y)-fr,c+w),fr):
            v=float((y[j:j+fr]**2).mean())
            if v<bv: bv=v; best=j
        return best
    a_=snap(s0-0.04*sr0) if s0>0 else 0; b_=snap(s1+0.04*sr0)
    z=y[a_:b_]; act=np.where(np.abs(z)>0.01*np.abs(z).max()+1e-4)[0]
    return z[max(0,act[0]-int(0.02*sr)):act[-1]+int(0.03*sr)] if len(act) else z
takes={}
for seed in [3000]+list(range(1,a.seeds)):
    fw=os.path.join(TTS_DIR,f'{a.name}_whole_vc_s{seed}.wav')
    if a.reuse and os.path.exists(fw): y,sr=sf.read(fw)
    else:
        torch.manual_seed(seed); w=vc.generate(wp,target_voice_path=REF); y=w.squeeze().cpu().numpy().astype(np.float64); sr=vc.sr
        sf.write(fw,y,sr)
    y16=resample_poly(y,16000,sr); p_all=C.f0(resample_poly(y,C.SR if hasattr(C,'SR') else 24000,sr),C.SR if hasattr(C,'SR') else 24000)
    med=float(np.median(p_all)) if len(p_all) else 120.0
    for i,(nm,txt) in enumerate(KEYS):
        z=cut(y,sr,i); h=asr({'raw':resample_poly(z,16000,sr).astype(np.float32),'sampling_rate':16000})['text']
        ref=norm(txt); got=norm(h); acc=difflib.SequenceMatcher(None,ref,got).ratio(); first=1.0 if got[:1]==ref[:1] else 0.0
        zz=resample_poly(z,C.SR if hasattr(C,'SR') else 24000,sr); p=C.f0(zz,C.SR if hasattr(C,'SR') else 24000)
        stab=float(np.mean(np.abs(12*np.log2(np.asarray(p)/med))<=3.0)) if len(p)>=10 else 0.0
        sc=acc+0.5*first+1.2*stab
        takes.setdefault(nm,[]).append((sc,seed,acc,first,stab,h,z,sr))
        print(f'{nm} seed {seed:4d} score {sc:.2f} acc {acc:.2f} first {first:.0f} stab {stab:.2f} | {h.strip()}',flush=True)
out=os.path.join(TTS_DIR,a.name+'_vc'); os.makedirs(out,exist_ok=True); pick={}
for nm,_ in KEYS:
    sc,seed,acc,first,stab,h,z,sr=max(takes[nm],key=lambda x:(x[1]==FORCE.get(nm),x[0]))
    sf.write(os.path.join(out,nm+'.wav'),z,sr); pick[nm]=dict(seed=seed,score=round(sc,2),stab=round(stab,2),heard=h.strip())
    print('PICK',nm,seed,round(sc,2),'stab',round(stab,2),'|',h.strip())
json.dump(pick,open(os.path.join(TTS_DIR,a.name+'_vc_pick.json'),'w'),indent=1)
