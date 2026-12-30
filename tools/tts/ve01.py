"""void_ep01_silence (THE UNRENDERED VOID, part 1): BARNABY + KNIGHT + LORD VEX, no narrator. Cast and steps: tools/tts/void_series.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from void_series import K, B, X, main
SLUG = 'void_ep01_silence'
# id: speaker, subtitle text (the brief), text the model reads, tempo factor
LINES = {
 '01_b_stall': (B, "Hey! Get away from my POTS, you- WAIT, MY STALL?!", "Hey! Get away from my pots, you... wait, my stall?!", 0.96),
 '02_b_textures': (B, "He lost his TEXTURES! And his VOICE! Untextured customers can't buy POTIONS!", "He lost his textures! And his voice! Untextured customers can't buy potions!", 1.0),
 '03_k_hitbox': (K, "Stand back! I'll slay this dark- wait, why is there NO HEALTH BAR?!", "Stand back! I'll slay this dark... wait, why is there no health bar?!", 0.95),
 '04_b_thirteen': (B, "THIRTEEN villages gone already! Even the DUNGEON road is completely BLANK!", "Thirteen villages, gone already! Even the dungeon road is completely blank!", 1.0),
 '05_k_vex': (K, "LORD VEX?! You did this?! I'm at ONE HP, let's go!", "Lord Vex?! You did this?! I'm at one H P, let's go!", 0.95),
 '06_x_truce': (X, "It just erased my entire DUNGEON - and my BOSS MUSIC. Drop your sword, idiot... we need to TALK.", "It just erased my entire dungeon. And my boss music. Drop your sword, idiot. We need to talk.", 1.0)}
PICKS = {'01_b_stall': 't0', '02_b_textures': 't4', '03_k_hitbox': 't3', '04_b_thirteen': 't4', '05_k_vex': 't3', '06_x_truce': 't4'}      # by phrasing: a real stop before 'wait', a rising 'you did this?', the slowest Vex
if __name__ == '__main__': main(SLUG, LINES, PICKS, sys.argv)
