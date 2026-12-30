"""npc_house_robbery (30 Dec 2026): the TWO in-world voices, no narrator.
  KNIGHT (_k_) = the series' synthetic knight (Kokoro am_puck reference -> ORIGINAL Chatterbox acting), same as inn_sleep_cure
  TOM    (_t_) = NEW: Kokoro bm_george reference -> Chatterbox, light drive = a raspy, fed-up peasant; TOMD = the same man, cold and deadpan (line 06)
Steps: python tools/tts/nhr.py refs ; <chatterbox python> tools/tts/nhr.py gen ; <chatterbox python> tools/tts/nhr.py pick ; python tools/tts/nhr.py build
-> projects/npc_house_robbery/audio/voice_raw/<id>.wav, then scripts/voice_pipeline.py --project npc_house_robbery + clip_words.py."""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uls
SLUG = 'npc_house_robbery'
uls.RAW = os.path.join(uls.T, 'nhr_raw'); uls.OUT = os.path.join(uls.REPO, 'projects', SLUG, 'audio', 'voice_raw')
for d in (uls.RAW, uls.OUT): os.makedirs(d, exist_ok=True)
uls.TAKES = int(os.environ.get('TAKES', '4')); uls.OVERRIDE = json.loads(os.environ.get('NHR_PICK', '{"01_k_greet": "t2", "02_t_urn": "t2", "07_k_missed": "t0"}'))
K, T, TD = 'KNIGHT', 'TOM', 'TOMD'
uls.CAST[T] = dict(v='bm_george', sp=1.12, st=0.8, ex=0.9, cfg=0.38, pitch=0.6, tempo=1.10, drive=0.30)
uls.CAST[TD] = dict(uls.CAST[T], ex=0.35, cfg=0.5, pitch=0.0, tempo=1.06, drive=0.25)
uls.REF_TEXT[T] = "Oh, for crying out loud, not again! I just swept this floor! Do you know how long it takes to make soup? Three hours! And then some lunatic walks in here and ruins everything!"
# id: speaker, subtitle text (the brief), text the model reads, tempo factor
uls.LINES = {
 '01_k_greet': (K, "Greetings, CITIZEN! Just checking your POTS for EVIL!", "Greetings, citizen! Just checking your pots for evil!", 1.0),
 '02_t_urn': (T, "That was my GRANDMOTHER'S URN! Get out of my house, you PSYCHO!", "That was my grandmother's urn! Get out of my house, you psycho!", 1.0),
 '03_k_law': (K, "Relax! If it wasn't FREE LOOT, your door would be LOCKED. Basic HERO LAW!", "Relax! If it wasn't free loot, your door would be locked. Basic hero law!", 1.0),
 '04_t_karma': (T, "You broke FIVE pots and stole my last TEN gold! How do you have MAX KARMA?!", "You broke five pots, and stole my last ten gold! How do you have max karma?!", 1.0),
 '05_k_tax': (K, "Hey, I killed FIVE RATS in your tavern last week! Call it a HERO TAX. Bye!", "Hey, I killed five rats in your tavern last week! Call it a hero tax. Bye!", 1.0),
 '06_t_latch': (TD, "Oh no. A tiny wooden LATCH. Guess you're TRAPPED FOREVER.", "Oh no. A tiny wooden latch. Guess you're trapped forever.", 1.0),
 '07_k_missed': (K, "Hey, UNLOCK it! Let me- ooh, missed a POT!", "Hey, unlock it! Let me, ooh! Missed a pot!", 1.0)}
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'refs':
        c = uls.CAST; uls.CAST = {T: c[T]}; uls.refs(); shutil.copy(os.path.join(uls.REF, T + '.wav'), os.path.join(uls.REF, TD + '.wav'))
    elif m == 'gen': uls.gen(sys.argv[2:])
    elif m == 'pick': uls.pick()
    else: uls.build()
