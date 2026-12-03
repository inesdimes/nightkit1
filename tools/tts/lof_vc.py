"""Enes 3 Dec: re-voice HIS recorded takes (Lost and Found) in the knight clone's timbre with ChatterboxVC, so his performance
(timing, pitch, the screams) stays but the voice matches every other knight line (reference tts/lof_refs/K_en.wav).
Inputs: tts/lof_vc_src/<key>.wav (his cleaned takes, written by tools/tts/lof_own.py's load()). Output: tts/lof_own/vc_<key>.wav.
Run with the Chatterbox embedded python:  D:\chatter\Chatterbox-TTS-Server-2.0.0\python_embedded\python.exe tools/tts/lof_vc.py"""
import os, glob, torch, torchaudio
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.path.join(REPO, 'tts', 'lof_refs', 'K_en.wav')
from chatterbox.vc import ChatterboxVC
vc = ChatterboxVC.from_pretrained('cuda')
for f in sorted(glob.glob(os.path.join(REPO, 'tts', 'lof_vc_src', '*.wav'))):
    torch.manual_seed(3000); w = vc.generate(f, target_voice_path=REF)
    w = w.unsqueeze(0) if w.dim() == 1 else w
    out = os.path.join(REPO, 'tts', 'lof_own', 'vc_' + os.path.basename(f)); torchaudio.save(out, w.cpu(), vc.sr)
    print(os.path.basename(f), round(w.shape[-1] / vc.sr, 2), flush=True)
