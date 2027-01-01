"""void_ep02_alliance (THE UNRENDERED VOID, part 2): KNIGHT + LORD VEX + MARROW + BARNABY, no narrator. Cast and steps: tools/tts/void_series.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from void_series import K, B, X, M, main
SLUG = 'void_ep02_alliance'
# id: speaker, subtitle text (the brief), text the model reads, tempo factor
LINES = {
 '01_k_forty': (K, "Team up with YOU?! You killed me FORTY times!", "Team up with you?! You killed me forty times!", 1.06),
 '02_x_cheese': (X, "You paused my FINAL PHASE to eat FORTY-EIGHT wheels of CHEESE!", "You paused my final phase, to eat forty eight wheels of cheese!", 1.07),
 '03_m_arrows': (M, "Ten years guarding your tower for ZERO GOLD - and the Void just deleted my infinite ARROWS!", "Ten years guarding your tower for zero gold! And the Void just deleted my infinite arrows!", 1.16),
 '04_x_missed': (X, "Wait... you're the guy who MISSED every single shot?", "Wait. You're the guy who missed every single shot?", 1.04),
 '05_b_gold': (B, "Shut up, all of you! Nobody has a MAP except me - and healing POTIONS are now FIVE HUNDRED GOLD!", "Shut up, all of you! Nobody has a map except me! And healing potions are now five hundred gold!", 1.13),
 '06_k_ending': (K, "FIVE HUNDRED?! The world is literally ENDING!", "Five hundred?! The world is literally ending!", 1.08),
 '07_b_supply': (B, "Supply and DEMAND!", "Supply and demand!", 1.0),
 '08_m_two': (M, "If I'm burning my last TWO arrows to save this world, you owe me BACK PAY!", "If I'm burning my last two arrows to save this world, you owe me back pay!", 1.06),
 '09_k_where': (K, "Wait - if SWORDS don't work on the Void, where are we even GOING?", "Wait, if swords don't work on the Void, where are we even going?", 1.04),
 '10_x_edge': (X, "The Void isn't coming from INSIDE the kingdom. It's leaking from the EDGE of the MAP.", "The Void isn't coming from inside the kingdom. It's leaking, from the edge of the map.", 1.06),
 '11_x_cross': (X, "To stop it... we have to cross the INVISIBLE WALL.", "To stop it, we have to cross the invisible wall.", 1.04),
 '12_k_nobody': (K, "Wait - NOBODY can cross the INVISIBLE WALL!", "Wait! Nobody can cross the invisible wall!", 1.02)}
PICKS = {'01_k_forty': 't3', '02_x_cheese': 't3', '03_m_arrows': 't0', '04_x_missed': 't5', '05_b_gold': 't5', '06_k_ending': 't2', '07_b_supply': 't2', '08_m_two': 't0', '09_k_where': 't2', '10_x_edge': 't1', '11_x_cross': 't1', '12_k_nobody': 't0'}      # clean Whisper reads, the tightest acting (the brief packs 125 words into 32 s)
if __name__ == '__main__': main(SLUG, LINES, PICKS, sys.argv, pause=18)
