"""VC several seeds of chosen sentences and keep the take Whisper hears best (first word weighted: the 'Unpause' / 'Nice' lesson).
Run with the Chatterbox Python after vc.py:
  D:\\chatter\\Chatterbox-TTS-Server-2.0.0\\python_embedded\\python.exe tools/tts/vc_pick.py bh2 1_0,2_1 --seeds 8
Text per sentence comes from the voice module tools/tts/<name>.py (D list). Writes the winner to $TTS_DIR/<name>_vc/<s>.wav,
all takes to $TTS_DIR/<name>_vcx/<s>_s<seed>.wav."""
import os, sys, re, difflib, importlib, argparse
import numpy as np, soundfile as sf, torch, torchaudio
from scipy.signal import resample_poly
REPO=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
TTS_DIR=os.environ.get('TTS_DIR',os.path.join(REPO,'tts')); REF=os.environ.get('ENES_REF',os.path.join(REPO,'voice','enes_ref_main.wav'))
ap=argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('sents'); ap.add_argument('--seeds',type=int,default=8)
ap.add_argument('--pull',action='store_true',help='hear each take after the build pitch pull (ss.build mode vc)'); a=ap.parse_args()
mod=importlib.import_module(a.name); TXT={f'{k}_{i}':x[0].replace('*','') for k,ss in mod.D for i,x in enumerate(ss)}
def norm(s): return [w for w in re.sub(r"[^a-z0-9' ]",' ',s.lower().replace('-',' ')).split() if w]
from transformers import pipeline
asr=pipeline('automatic-speech-recognition',model='openai/whisper-small.en',device=0)
from chatterbox.vc import ChatterboxVC
vc=ChatterboxVC.from_pretrained('cuda')
def hear(w,sr):
    y=w.squeeze().cpu().numpy().astype(np.float64)
    if a.pull:                                            # the same pull ss.build applies (median f0 -> ref * 1.05, +-2.5 st)
        import emph, fp_check_lib as C
        y=resample_poly(y,emph.SR,sr); p_=C.f0(y,emph.SR); sr=emph.SR
        if len(p_)>=15:
            st_=float(np.clip(12*np.log2(C.REF*1.05/np.median(p_)),-2.5,2.5))
            if abs(st_)>0.15: y=emph.shape(y,st_,1.0,0.0)
    y=resample_poly(y,16000,sr).astype(np.float32)
    return asr({'raw':y,'sampling_rate':16000})['text']
xd=os.path.join(TTS_DIR,a.name+'_vcx'); os.makedirs(xd,exist_ok=True)
for s in a.sents.split(','):
    src=os.path.join(TTS_DIR,a.name+'_src',s+'.wav'); want=norm(TXT[s]); best=None
    for seed in [3000]+list(range(1,a.seeds)):
        torch.manual_seed(seed); w=vc.generate(src,target_voice_path=REF)
        if w.dim()==1: w=w.unsqueeze(0)
        got=norm(hear(w,vc.sr)); sc=difflib.SequenceMatcher(None,want,got).ratio()+(0.5 if got[:1]==want[:1] else 0.0)
        torchaudio.save(os.path.join(xd,f'{s}_s{seed}.wav'),w.cpu(),vc.sr); print(s,'seed',seed,round(sc,2),' '.join(got),flush=True)
        if best is None or sc>best[0]: best=(sc,seed,w)
        if sc>=1.5: break
    torchaudio.save(os.path.join(TTS_DIR,a.name+'_vc',s+'.wav'),best[2].cpu(),vc.sr); print('PICK',s,'seed',best[1],round(best[0],2),flush=True)
