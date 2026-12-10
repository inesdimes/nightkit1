"""Potion Hoarder narrator = Enes's OWN recordings (v3, 10 Dec 2026; ../hoarder/1.ogg .. 7.ogg, one per line, WhatsApp voice notes).
Same lines as ph.py, written as he said them (line 6 "you are"), so the word-pop subtitles match the voice.
  python tools/tts/voice_raw.py phr --folder ../hoarder --out phr      # FFmpeg PS1 narrator chain + split + build -> $TTS_DIR/phr/
  <chatterbox python> tools/tts/word_times.py phr"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ph
D=[(k,[((x[0].replace("you're terrified","you are terrified"),)+tuple(x[1:])) for x in s_]) for k,s_ in ph.D]
