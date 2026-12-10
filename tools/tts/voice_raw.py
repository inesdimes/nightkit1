"""Enes's OWN narrator recordings -> a voice build (Enes, 10 Dec 2026: "TTS yerine kendi ses kayıtlarım").
One recording per LINE of tools/tts/<module>.py D (files taken in the order of the first number in their name: 1.ogg, Kayit (2).m4a, ...).
  python tools/tts/voice_raw.py phr --folder ../hoarder [--target 30]        # 1. clean + fit -> $TTS_DIR/phr/<line>.wav + script.json
  <chatterbox python> tools/tts/word_times.py phr                           # 2. Whisper word timings
  python tools/tts/voice_raw.py phr --finish                                # 3. sentence spans from the words (the scene places sentences)
Per line (the light PS1 narrator chain, Enes's spec - no robot effects, speech stays clear):
  1. FFmpeg highpass=f=90, lowpass=f=7500 (rumble / hiss out, a little 90s console warmth)
  2. FFmpeg acompressor + dynaudnorm (evens a flat read out, fills it)
  3. head / tail silence trimmed relative to the line's peak (-34 dB; a click < 50 ms is not speech), 0.10 s of clean air kept at each end;
     pauses INSIDE the line longer than MAX_PAUSE are shortened to it (crossfaded) - the reading keeps its breaths, loses the dead air
  4. if the lines together are still longer than --target seconds: FFmpeg atempo (pitch kept) by the same factor for every line
The final mix (-14 LUFS, true peak -1 dB) is done by tools/render_parts.py --tp -1.0."""
import os, sys, re, glob, subprocess, importlib, argparse, json
import numpy as np, soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
REPO=os.path.dirname(os.path.dirname(HERE))
TTS_DIR=os.environ.get('TTS_DIR',os.path.join(REPO,'tts'))
CHAIN='highpass=f=90,lowpass=f=7500,acompressor=threshold=-21dB:ratio=3:attack=8:release=180:makeup=2:knee=4,dynaudnorm=f=200:g=15:p=0.9:m=6:s=8'
SR=48000; AIR=0.10; MAX_PAUSE=0.22; FR=0.01
def ff(src,dst,af):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-ac','1','-ar',str(SR),'-af',af,'-c:a','pcm_s16le',dst],check=True)
def frames_db(y):
    fr=int(FR*SR); n=len(y)//fr; return 20*np.log10(np.sqrt((y[:n*fr].reshape(n,fr)**2).mean(1))+1e-9)-20*np.log10(np.abs(y).max()+1e-9),fr
def trim_squeeze(y,ref):
    """ref = the same line after the filters only (before compressor / dynaudnorm lift the pauses): speech and pauses are found on it,
    the cuts are applied to y (same length)"""
    n_=min(len(y),len(ref)); y=y[:n_]; ref=ref[:n_]
    db,fr=frames_db(ref); sp=db>-34
    # speech = runs of >= 5 frames (a click is shorter)
    idx=np.where(sp)[0]; runs=[]; i=0
    while i<len(idx):
        j=i
        while j+1<len(idx) and idx[j+1]==idx[j]+1: j+=1
        if j-i+1>=5 or (runs and idx[i]-runs[-1][1]<30): runs.append((idx[i],idx[j]))
        i=j+1
    a,b=runs[0][0],runs[-1][1]+1
    s0,s1=max(0,a*fr-int(AIR*SR)),min(len(y),b*fr+int(AIR*SR)); y=y[s0:s1]; ref=ref[s0:s1]
    # squeeze inner pauses (quiet stretches between speech) to MAX_PAUSE
    db,fr=frames_db(ref); q=db<-34; keep=np.ones(len(y),bool); xf=int(0.006*SR); cut=0.0
    v=np.where(~q)[0]; i=v[0]
    while i<=v[-1]:
        if q[i]:
            j=i
            while j<=v[-1] and q[j]: j+=1
            L=(j-i)*FR
            if L>MAX_PAUSE: keep[i*fr+int(MAX_PAUSE/2*SR):j*fr-int(MAX_PAUSE/2*SR)]=False; cut+=L-MAX_PAUSE
            i=j
        else: i+=1
    return y[keep],cut
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('module'); ap.add_argument('--folder',default=os.path.join(REPO,'audio','voice_raw'))
    ap.add_argument('--out',default=None); ap.add_argument('--target',type=float,default=30.0); ap.add_argument('--finish',action='store_true')
    a=ap.parse_args(); out=a.out or a.module; od=os.path.join(TTS_DIR,out); os.makedirs(od,exist_ok=True); P=os.path.join(od,'script.json')
    sys.argv=['x','none']; m=importlib.import_module(a.module)
    if a.finish:                                   # 3. sentence spans from the word timings
        scr=json.load(open(P,encoding='utf-8')); scr['sent']={}
        for k,s_ in m.D:
            W=scr['words'][k]; n0=0; spans=[]
            for tx,*_ in s_:
                n=len(tx.replace('*','').split()); w=W[n0:n0+n]; n0+=n; spans.append([max(0.0,w[0][0]-0.04),w[-1][1]+0.04,tx.replace('*','')])
            yk,srk=sf.read(os.path.join(od,f'{k}.wav')); fr=int(0.01*srk)
            for i in range(1,len(spans)):                          # the join: the quietest 10 ms between the last word's start and the next word's start
                wl=W[sum(len(x[0].split()) for x in s_[:i])-1]; wn=W[sum(len(x[0].split()) for x in s_[:i])]
                lo,hi=int((wl[0]+0.15)*srk),int((wn[0]+0.06)*srk); cand=[(float((yk[j:j+fr]**2).mean()),j) for j in range(lo,max(lo+fr,hi-fr),fr//2)]
                mid=(min(cand)[1]+fr/2)/srk
                spans[i-1][1]=round(min(spans[i-1][1],mid),3); spans[i][0]=round(max(spans[i][0],mid),3)
                print(f'{k}.{i-1}|{k}.{i} cut at {mid:.2f} s (between "{wl[2]}" and "{wn[2]}", level {10*np.log10(min(cand)[0]+1e-12):.0f} dB)')
            spans[0][0]=0.0; spans[-1][1]=scr['dur'][k]
            scr['sent'][k]=[[round(x[0],3),round(x[1],3),x[2]] for x in spans]
        json.dump(scr,open(P,'w',encoding='utf-8'),indent=1,ensure_ascii=False); print('sentence spans written',P); sys.exit()
    files=[]
    for f in glob.glob(os.path.join(a.folder,'*')):
        g=re.search(r'(\d+)',os.path.basename(f))
        if g and os.path.isfile(f) and not f.lower().endswith(('.txt','.md')): files.append((int(g.group(1)),f))
    files=[f for _,f in sorted(files)]
    if len(files)!=len(m.D): raise SystemExit(f'{len(files)} recordings in {a.folder}; expected {len(m.D)} (one per line)')
    Y={}; tot=0.0
    for (k,s_),f in zip(m.D,files):
        tmp=os.path.join(od,f'_{k}.wav'); ff(f,tmp,CHAIN); y,_=sf.read(tmp); ff(f,tmp,CHAIN.split(',acompressor')[0]); r,_=sf.read(tmp); os.remove(tmp)
        raw=len(y)/SR; y,cut=trim_squeeze(y,r); Y[k]=y; tot+=len(y)/SR
        print(f'line {k}: {raw:.2f} s -> {len(y)/SR:.2f} s (dead air cut {cut:.2f} s)  <- {os.path.basename(f)}')
    tempo=max(1.0,min(1.3,tot/a.target)); print(f'lines together {tot:.2f} s -> atempo {tempo:.3f} (target {a.target} s)')
    txt={}; dur={}; sent={}
    for k,s_ in m.D:
        dst=os.path.join(od,f'{k}.wav'); sf.write(dst,Y[k]/np.abs(Y[k]).max()*0.95,SR)
        if tempo>1.001:
            tmp=dst+'.t.wav'; ff(dst,tmp,f'atempo={tempo:.4f}'); os.replace(tmp,dst)
        y,_=sf.read(dst); dur[k]=round(len(y)/SR,3); txt[k]=' '.join(x[0].replace('*','') for x in s_)
        sent[k]=[[0.0,dur[k],txt[k]]]                 # one span per line until --finish splits it at the words
    json.dump({'text':txt,'dur':dur,'sent':sent,'tempo':tempo},open(P,'w',encoding='utf-8'),indent=1,ensure_ascii=False)
    print('TOTAL',round(sum(dur.values()),2),'s ->',P)
