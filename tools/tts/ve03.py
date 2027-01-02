"""void_ep03_gatekeeper (THE UNRENDERED VOID, part 3): KNIGHT + GOBLIN BOB + LORD VEX + MARROW, no narrator (Barnaby only giggles in the picture, he has no line in the brief).
Cast and steps: tools/tts/void_series.py; Bob = the synthetic BOB of tools/tts/uls.py (raspy, deadpan), unchanged."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from void_series import K, B, X, M, main
G = 'BOB'; SLUG = 'void_ep03_gatekeeper'
# id: speaker, subtitle text (the brief), text the model reads, tempo factor
LINES = {
 '01_k_wall': (K, "Ow! Who puts an INVISIBLE WALL in the middle of a FOREST?!", "Ow! Who puts an invisible wall in the middle of a forest?!", 1.0),
 '02_g_security': (G, "Map Edge Security. You're trying to go OUT OF BOUNDS, buddy. Nobody crosses without all FOUR trust plates lit.", "Map edge security. You're trying to go out of bounds, buddy. Nobody crosses without all four trust plates lit.", 1.10),
 '03_x_aside': (X, "Move ASIDE, goblin, before I -", "Move aside, goblin, before I...", 1.0),
 '04_g_behind': (G, "Check BEHIND you.", "Check behind you.", 1.0),
 '05_m_rocks': (M, "Great! Let's step on the GLOWING ROCKS before my RIBS get DELETED!", "Great! Let's step on the glowing rocks, before my ribs get deleted!", 1.0),
 '06_g_three': (G, "Alright, all THREE plates active - honestly shocked you idiots TRUSTED each other. Door's OPEN.", "Alright, all three plates active. Honestly shocked you idiots trusted each other. Door's open.", 1.0),
 '07_g_shift': (G, "Good luck OUT OF BOUNDS. My shift ends in TWELVE MINUTES.", "Good luck out of bounds. My shift ends in twelve minutes.", 1.0),
 '08_k_pouch': (K, "Wait - where's my GOLD POUCH?!", "Wait! Where's my gold pouch?!", 1.0),
 '09_x_jump': (X, "Argue LATER! JUMP!", "Argue later! Jump!", 1.0),
 '10_m_fall': (M, "I don't even have FALL DAMAGE resistance!", "I don't even have fall damage resistance!", 1.0)}
PICKS = {'01_k_wall': 't1', '02_g_security': 't3', '03_x_aside': 't4', '04_g_behind': 't0', '05_m_rocks': 't0', '06_g_three': 't5', '07_g_shift': 't0', '08_k_pouch': 't4', '09_x_jump': 't1', '10_m_fall': 't0'}      # clean Whisper reads, no stray syllables
if __name__ == '__main__': main(SLUG, LINES, PICKS, sys.argv, pause=22)
