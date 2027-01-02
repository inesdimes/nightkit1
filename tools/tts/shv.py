"""Narrator for the FINALs of the 11 Dec Shorts batch (prison_start, tavern_rats, escort_speed) - Enes 11 Dec 2026, "0:00 hook" rewrite.
ONE voice for every line of all three videos (Enes: tone / thickness must never change between lines):
  Kokoro bm_george, the SAME speed + pitch + gain for every line, no per-word stress
  -> ChatterboxVC (Enes timbre) in ONE pass per video (tools/tts/vc_whole.py --seeds 1 = seed 3000 only, the approved "2b" seed),
     ONE reference (voice/enes_ref_main.wav)
  -> ONE pitch shift shared by all three videos (no per-line pitch pulls)
  -> projects/<slug>/audio/voice_raw/NN_<id>.wav, then scripts/voice_pipeline.py does the pad / trim / mix.
Steps (name = psv | trv | esv):
  python tools/tts/shv.py clean                                 # delete the old tts/<name>_* caches + voice_raw / voice_clean folders
  python tools/tts/shv.py src psv trv esv                       # Kokoro lines -> tts/<name>_src/<k>_0.wav
  <chatterbox python> tools/tts/vc_whole.py psv --seeds 1       # (same for trv, esv) -> tts/<name>_vc/<k>_0.wav
  python tools/tts/shv.py pitch psv trv esv                     # one shared shift -> projects/<slug>/audio/voice_raw/
"""
import os, sys, json, shutil, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(REPO, 'tts'))
SPEED = float(os.environ.get('SHV_SPEED', '1.20')); PITCH = -0.6; GAIN = 0.5          # the same for every line (ph.py trim: -0.6 st)
SLUG = {'psv': 'prison_start', 'trv': 'tavern_rats', 'esv': 'escort_speed',
        'qsv': 'quicksave_impulse', 'sqv': 'side_quest_addict', 'dsv': 'dialogue_skipper', 'wcv': 'wrong_class_loot'}
# 13 Dec 2026 (Enes: 'tek tip temiz ABD Ingilizcesi anlatici'): the 3 new Shorts read the Kokoro source in an AMERICAN voice; same VC chain
KVOICE = {'qsv': ('am_michael', 'en-us'), 'sqv': ('am_michael', 'en-us'), 'dsv': ('am_michael', 'en-us'), 'wcv': ('am_michael', 'en-us')}
# (id, text Kokoro reads, subtitle text = Enes's wording)
LINES = {
 'prison_start': [
  ('01_hook', "You're already in jail. You didn't even pick a hairstyle yet.", None),
  ('02_setup', "No trial, no crime, just a welcome banner and a gift box.", "No trial, no crime - just a welcome banner and a gift box."),
  ('03_bob_arrives', "Two seconds later, a guard strolls right up to your cell...", "Two seconds later, a guard strolls right up to your cell."),
  ('04_mid_beat', "Hands you a rusty spoon... and opens a door that was never even locked.", None),
  ('05_twist', "Turns out you aren't a criminal. The kingdom just cut the budget for a tutorial tavern.", None),
  ('06_payoff', "So they dump every level-one hero in cell block A, and tell them to go kill god.", "So they dump every level-one hero in cell block A and tell them to go kill god."),
  ('07_loop', "Press New Game. Wake up. And somehow...", "Press New Game, wake up, and somehow...")],
 'tavern_rats': [
  ('01_hook', "You came to slay dragons... and they locked you in a basement with five rats.", None),
  ('02_setup', "The innkeeper acts panicked, begging for a hero to save his tavern.", None),
  ('03_rat_faceoff', "So, you march downstairs to fight five slightly angry rodents.", "So you march downstairs to fight five slightly angry rodents."),
  ('04_mid_beat', "Except it's not an infestation. Backstage crew drops off a fresh crate of rats every Tuesday.", None),
  ('05_twist', "Because if a level-one hero walks straight into the forest, a wolf deletes them in four seconds.", None),
  ('06_payoff', "These aren't monsters. They're unionized tutorial interns taking hits so you can level up.", None),
  ('07_loop', "Next time you enter a tavern, remember...", None)],
 'escort_speed': [
  ('01_hook', "This is the most evil speed in gaming history.", None),
  ('02_setup', "If you walk, the N.P.C. leaves you behind. If you sprint, you blow right past them.", "If you walk, the NPC leaves you behind. If you sprint, you blow right past them."),
  ('03_npc_stops', "Three steps ahead, and they freeze dead and stare at a wall.", None),
  ('04_mid_beat', "Your walk is two. Your run is five. They're locked at three point one, on purpose.", "Your walk is two. Your run is five. They're locked at three point one - on purpose."),
  ('05_twist', "It's not bad coding. The quest guild pays these guys by the hour.", None),
  ('06_payoff', "And two feet from the exit, they'll happily walk into a single pebble for twenty minutes.", None),
  ('07_loop', "Next time an escort quest hurts, look closely...", "Next time an escort quest hurts, look closely -")],
 'quicksave_impulse': [
  ('01_hook', "Hee just quicksaved in a peaceful village.", "He just quicksaved in a peaceful village."),
  ('02_setup', "Four hundred years of zero crime. Happy blacksmith. Innocent chickens.", None),
  ('03_double_save', "Then he hits quicksave a second time, just to be sure.", "Then he hits quicksave a second time - just to be sure."),
  ('04_midbeat', "Instant town-wide lockdown. Doors bolted. Chickens evacuated. Even the tavern cat pulls a dagger.", None),
  ('05_roast', "Every N.P.C. knows the truth: nobody quick-saves in town to be nice. You just bought a new sword.", "Every NPC knows the truth: nobody quicksaves in town to be nice. You just bought a new sword."),
  ('06_payoff', "One accidental chicken tap later, twelve guards, instant regret, reload save!", "One accidental chicken tap later - twelve guards, instant regret, reload save."),
  ('07_loop', "Zero consequences. Smile reset. And everyone freezes the exact second...", None)],
 'side_quest_addict': [
  ('01_hook', "The world is ending, so naturally, he went fishing.", "The world is ending - so naturally, he went fishing."),
  ('02_setup', "Flaming meteor overhead. Castle burning. Citizens begging for a hero.", None),
  ('03_contrast', "Meanwhile, he just caught a rusty boot worth one gold. Pure bliss.", None),
  ('04_midbeat', "Main quest? Ignored. Active objective: find forty-seven missing goblin *socks*.", "Main quest? Ignored. Active objective: find forty-seven missing goblin socks."),
  ('05_boss_roast', "Even the Final Boss checks his watch. Bro, forty-two hours. Are you seriously fishing?", "Even the Final Boss checks his watch. 'Bro, forty-two hours. Are you seriously fishing?'"),
  ('06_payoff', "Level ninety-nine later, he one-shots the boss with a golden fishing rod.", None),
  ('07_loop', "Apocalypse can wait. Question marks on the map cannot. Even, when...", "Apocalypse can wait. Question marks on the map cannot. Even when...")],
 'dialogue_skipper': [
  ('01_hook', "Hee mashed skip through the entire tutorial.", "He mashed skip through the entire tutorial."),
  ('02_setup', "One ancient wizard holding the only clue to beat the game.", None),
  ('03_mash', "Read one sentence? Never. Just pure, violent X-button mashing.", None),
  ('04_midbeat', "Then, hits R P G's cruelest trap: Did you understand? Default cursor: No, repeat all.", "Then hits RPG's cruelest trap: 'Did you understand?' Default cursor: No, repeat all."),
  ('05_trap', "Muscle memory fires. The wizard grins and slams down a book three times thicker.", None),
  ('06_payoff', "Five minutes later, he steps outside and whispers: Wait... where do I go?", "Five minutes later, he steps outside and whispers: 'Wait... where do I go?'"),
  ('07_loop', "Zero sympathy. You brought this on yourself the second...", None)],
 'wrong_class_loot': [   # 16 Dec 2026, Enes's brief (wrong_class_loot): 10 lines, loop "...keep spending" -> "Four hours on a boss"
  ('01_hook', "Four hours on a boss, for a... pink wizard wand?!", "Four hours on a boss - for a PINK wizard wand?!"),
  ('02_question', "Why do R P G bosses never drop loot for your class?", "Why do RPG bosses NEVER drop loot for your class?"),
  # 16 Dec: lines 01-02 + 04-10 come from the VC pass with 03 read "...outta swords." (seed 3000); 03 itself from the pass with "...outta swords!"
  # (the first pass said "out of sorts", the second broke 09/10) - both passes = same seed, same reference, whole narration (tts/wcv_vc2_keep/)
  ('03_backstage', "Because backstage, the loot goblin isn't actually outta swords!", "Because backstage, the loot goblin isn't actually out of swords."),
  ('04_on_purpose', "Hee hid yours, on purpose.", "He hid yours on purpose."),
  ('05_whiteboard', "A better sword just beats the next boss. A shiny, useless, wand?", "A better sword just beats the next boss. A shiny useless wand?"),
  ('06_warfare', "That's psychological warfare.", None),
  ('07_trap', "You try to leave it, then your brain whispers: what if I roll a Mage?", "You try to leave it - then your brain whispers: what if I roll a Mage?"),
  ('08_tetris', "So you dump three health potions to hoard a level ninety-nine wand you'll never equip.", None),
  ('09_lunch', "Twenty minutes of inventory Tettris, and the boss takes an early lunch.", "Twenty minutes of inventory Tetris - and the boss takes an early lunch."),
  ('10_loop', "They don't drop bad loot by accident. They do it so you'll keep spending...", "They don't drop bad loot by accident. They do it so you'll keep spending")],
 # 18 Dec 2026, Enes's 3-episode brief (Fri / Sat / Sun): 7 lines each, loop "...spend another" -> "Three hours", "...wasted" -> "Four hours",
 # "...and sprint" -> "Straight into solid rock"
 'skill_tree_phd': [
  ('01_hook', "Three hours on a skill-tree, just to get one-shotted by a skeleton?!", "Three hours on a skill tree - just to get ONE-SHOTTED by a skeleton?!"),
  ('02_question', "Why do R P G players get a P H D in math just to build a glass cannon?", "Why do RPG players get a PhD in math just to build a glass cannon?"),
  ('03_tunnel', "Because the second you see plus four percent damage, your brain deletes every defensive stat.", "Because the second you see 'plus four percent damage', your brain deletes every defensive stat."),
  ('04_sheet', "Four million, theoretical damage on a training dummy? Genius. Fourteen health? We'll just dodge.", "Four million theoretical damage on a training dummy? Genius. Fourteen health? We'll just dodge."),
  ('05_sneeze', "Then, you step outside with fourteen hundred nodes, and a level two skeleton, sneezes on you.", "Then you step outside with fourteen hundred nodes, and a level two skeleton sneezes on you."),
  ('06_denial', "Do... you put points into health? No. You blame the game, drop your shield, and hunt for two more percent damage.", "Do you put points into health? No. You blame the game, drop your shield, and hunt for two more percent damage."),
  ('07_loop', "You never fix your defenses. You just mutter one tiny tweak, and spend another...", "You never fix your defenses. You just mutter 'one tiny tweak' - and spend another")],
 'character_helmet': [
  ('01_hook', "Four hours, sculpting your jawline. Just to wear a rusty bucket?!", "Four hours sculpting your jawline - just to wear a RUSTY BUCKET?!"),
  ('02_question', "Why do R P G players, spend half a day in character creator just to hide their face?", "Why do RPG players spend half a day in character creator just to hide their face?"),
  ('03_sliders', "You spent forty minutes debating cheekbone symmetry and two different shades of hazel eyes.", None),
  ('04_equip', "Then... five minutes into the game, you loot a dented tin can with plus three defense.", "Then five minutes into the game, you loot a dented tin can with plus three defense."),
  ('05_free_will', "You could toggle, hide helmet. You have free will. Yet your goblin brain refuses to waste those stats.", "You could toggle 'hide helmet'. You have free will. Yet your goblin brain refuses to waste those stats."),
  ('06_cutscene', "So every tragic, emotional cutscene in this hundred-hour epic is now starring a walking trash can.", "So every tragic, emotional cutscene in this hundred-hour epic is now starring a walking trash can."),
  ('07_loop', "Stats always beat fashion, which is why you really wasted...", "Stats always beat fashion - which is why you really wasted")],
 'waterfall_check': [
  ('01_hook', "Straight into solid rock, and you're still gonna check the next waterfall?!", "Straight into solid rock - and you're STILL gonna check the next waterfall?!"),
  ('02_question', "Why do gamers lose all brain cells the second they see falling water?", "Why do gamers lose all brain cells the second they see falling water?"),
  ('03_pavlov', "Because one single game in nineteen ninety-seven hid a chest, back there, and we've been Pavlov's dogs ever since.", "Because one single game in nineteen ninety-seven hid a chest back there, and we've been Pavlov's dogs ever since."),
  ('04_log', "Even when there is a cave, there's no legendary sword. Just a tired goblin and an empty log book.", "Even when there IS a cave, there's no legendary sword - just a tired goblin and an empty logbook."),
  ('05_wall', "Forty-six empty waterfalls in a row, and you still whack the back wall just in case it's illusory.", "Forty-six empty waterfalls in a row, and you still whack the back wall just in case it's illusory."),
  ('06_pebble', "You find one useless damp pebble and immediately declare the entire detour, totally worth it.", "You find one useless damp pebble and immediately declare the entire detour totally worth it."),
  ('07_loop', "You can't walk past one. Your legs just lock on autopilot and sprint...", "You can't walk past one. Your legs just lock on autopilot and sprint")]}
# 21 Dec 2026, Enes's Mon / Tue / Wed A/B/C brief. cheese_pause_dialogue = NO narrator: 2 characters talk (ids _k_ = KNIGHT, Enes clone,
# brighter; _b_ = FINAL BOSS, Kokoro am_onyx deep + gravel + dark arena reverb, tools/tts/cpd_voice.py). The other two: the usual clone narrator.
LINES.update({
 'cheese_pause_dialogue': [
  ('01_k_hook', "Woah! Hold on. Freeze right there.", "Whoa, hold on - freeze right there."),
  ('02_b_cheese', "Wait... are you eating raw cheese, in the middle of my swing?!", "Wait... are you eating RAW CHEESE in the middle of my swing?!"),
  ('03_k_math', "Bro, I had four health. Chill. Only forty-six wheels left.", None),
  ('04_b_keep', "Where were you even keeping, forty-seven wheels of cheddar?!", "Where were you even KEEPING forty-seven wheels of cheddar?!"),
  ('05_k_horse', "Right next to six greatswords, and my horse. Obviously.", "Right next to six greatswords and my horse. Obviously."),
  ('06_b_horse', "Your... horse?", None),
  ('07_b_quit', "That's it. I'm calling dungeon H R. Fight yourself.", "That's it. I'm calling dungeon HR. Fight yourself."),
  ('08_k_back', "Hey! Hey, get back here! I am full health now!", "Hey, hey, get back here! I am full health now -"),
  ('09_b_come', "Oh, come on!", "OH, COME ON -")],
 'stealth_crouch_18s': [
  ('01_hook', "Why do R P G guards go completely blind, the second you bend your knees?", "Why do RPG guards go completely blind the second you bend your knees?"),
  ('02_pot', "You're glowing under a torch, and just kicked an iron pot at ninety decibels.", "You're glowing under a torch and just kicked an iron pot at ninety decibels."),
  ('03_boot', "He literally steps on your boot, shrugs it off, and checks the empty air.", None),
  ('04_loop', "You shoot him in the forehead, he blames the wind, and lets you steal his armor, seriously,", "You shoot him in the forehead, he blames the wind, and lets you steal his armor - seriously,")],
 'fall_damage_crisis': [
  ('01_hook', "You didn't slip. You jumped off a three-hundred-foot cliff, on purpose.", "You didn't slip. You jumped off a three-hundred-foot cliff on purpose."),
  ('02_gravity', "Every single time you boot up a brand-new R P G, your first instinct is gravity science.", "Every single time you boot up a brand-new RPG, your first instinct is gravity science."),
  ('03_board', "No boss chased you. No treasure was down there. You just needed to verify gravity works.", None),
  ('04_checklist', "Two minutes into the tutorial, you've lost ninety-eight health, and you're genuinely proud of yourself.", "Two minutes into the tutorial, you've lost ninety-eight health - and you're genuinely proud of yourself."),
  ('05_campfire', "You survive on one H P, nod like a physicist, and immediately lock eyes with a tiny campfire.", "You survive on one HP, nod like a physicist, and immediately lock eyes with a tiny campfire."),
  ('06_loop', "You'll step straight into the fire, respawn on the ledge, and try to tell yourself,", "You'll step straight into the fire, respawn on the ledge, and try to tell yourself -")]})
SLUG.update({'cpk': 'cheese_pause_dialogue', 'scv': 'stealth_crouch_18s', 'fdv': 'fall_damage_crisis'})
KVOICE.update({'cpk': ('am_michael', 'en-us'), 'scv': ('am_michael', 'en-us'), 'fdv': ('am_michael', 'en-us')})
ONLY = {'cpk': '_k_'}            # cpk = the KNIGHT's lines only (the boss is not cloned)
SLUG.update({'stv': 'skill_tree_phd', 'chv': 'character_helmet', 'wfv': 'waterfall_check'})
KVOICE.update({'stv': ('am_michael', 'en-us'), 'chv': ('am_michael', 'en-us'), 'wfv': ('am_michael', 'en-us')})
SPEED_OF = {'wcv': 1.26}     # 16 Dec 2026: wrong_class_loot = 10 lines in a 31 s budget -> ~5 % faster, still the same speed for every line
# 26 Dec 2026 (barrel_fight, Enes approved the text): a mocking "congratulations" opener, the roast builds, the twist = he is the shop's business model;
# loop "...turn around, and" -> "Congratulations, genius."
LINES['barrel_fight'] = [
  ('01_hook', "Congratulations, genius. You just lost a fight to a barrel.", "Congratulations, genius. You just LOST A FIGHT to a BARREL."),
  ('02_apples', "It had no weapon. No health bar. It was full of apples.", None),
  ('03_punch', "A normal person stops when the sword breaks. You started punching.", None),
  ('04_total', "Fifty-nine barrels, bare hands, screaming. Total treasure: one coin, and a splinter.", "Fifty-nine barrels, bare hands, screaming. Total treasure: one coin and a splinter."),
  ('05_smile', "Now look at the shopkeeper. You're wrecking his store, and he's smiling.", "Now look at the shopkeeper. You're wrecking his store - and he's SMILING."),
  ('06_price', "Because an empty barrel costs him one gold. A new sword costs you five hundred.", "Because an empty barrel costs him one gold. A new sword costs YOU five hundred."),
  ('07_model', "You're not robbing him, champ. You're his entire business model.", None),
  ('08_loop', "And you still don't get it. You buy the sword, turn around, and,", "And you still don't get it. You buy the sword, turn around, and -")]
SLUG['bfv'] = 'barrel_fight'; KVOICE['bfv'] = ('am_michael', 'en-us'); SPEED_OF['bfv'] = float(os.environ.get('SHV_SPEED_BFV', '1.25'))
# 26 Dec 2026 (wrong_path, Enes approved the text): "look at this idiot" opener laughs WITH the viewer, the twist = the idiot is the viewer's own save file;
# loop "...Let's all take another" -> "Look at this idiot."
LINES['wrong_path'] = [
  ('01_hook', "Look at this idiot. He found the right way... and he's running from it.", "Look at THIS IDIOT. He found the RIGHT WAY - and he's running from it."),
  ('02_treasure', "Because if that's the right way, the wrong way might have treasure.", None),
  ('03_wall', "The wrong way has a wall. He's thrilled. Look how happy he is.", None),
  ('04_princess', "The princess has been screaming since lunch. He's on wall number four.", None),
  ('05_boss', "And the final boss? He's not even hiding. He painted that arrow himself.", "And the FINAL BOSS? He's not even hiding. He PAINTED that arrow himself."),
  ('06_safest', "He knows the safest place in the world is behind a sign that says, this way.", "He knows the safest place in the world is behind a sign that says 'this way'."),
  ('07_save', "Stop laughing. That's your save file.", "Stop laughing. That's YOUR save file."),
  ('08_loop', "Go on, press continue. Let's all take another,", "Go on, press continue. Let's all take another -")]
SLUG['wpv'] = 'wrong_path'; KVOICE['wpv'] = ('am_michael', 'en-us'); SPEED_OF['wpv'] = float(os.environ.get('SHV_SPEED_WPV', '1.13'))
# wpv VC (seed 3000, whole narration, on the CPU): lines 01-06 + 08 from pass 2 (1.13, "right way... and"; pass 1 said "right wing"),
# 07 from pass 1 (1.18; pass 2 dropped "that's your")
# VC passes (18 Dec, all seed 3000 / enes_ref_main, whole narration): stv 01-03 + 07 from pass 2 (tts/stv_vc_p2), 04-06 from pass 3
# ("Do... you put", "Four million,", "skeleton, sneezes"); chv 01 from pass 3 ("...jawline. Just to wear"), 02-07 from pass 2 (tts/chv_vc_p2);
# wfv = pass 2 (tts/wfv_vc_keep). Whisper on the picks: every word right except "for hours" (= four hours, homophone).
SPEED_OF.update({n: float(os.environ.get('SHV_SPEED_' + n.upper(), sp)) for n, sp in (('stv', '1.33'), ('chv', '1.31'), ('wfv', '1.32'))})
SPEED_OF.update({n: float(os.environ.get('SHV_SPEED_' + n.upper(), sp)) for n, sp in (('cpk', '1.25'), ('scv', '1.15'), ('fdv', '1.28'))})
# 18 Dec batch: the brief's ~105-110 words per episode must end at 29.5-31.5 s (hard cap 33) -> measured Kokoro sums 31.2 / 30.0 / 30.7 s at 1.30;
# one speed per video (every line of a video the same speed), gaps 0.10 s
# 28 Dec 2026 (overencumbered_401, Gemini brief): no narrator, 2 in-world voices built by tools/tts/ovr.py; only the subtitle texts live here
LINES['overencumbered_401'] = [
  ('01_k_hook', "Four hundred and ONE pounds?! I literally cannot MOVE!", None),
  ('02_b_spoon', "Bro, just drop ONE wooden spoon. You're carrying forty-seven of them.", None),
  ('03_k_mythic', "DROP them?! What if I need forty-seven spoons to craft a MYTHIC spoon later?!", None),
  ('04_b_sword', "You literally threw a Legendary Godslayer Sword on the floor to keep forty-six burnt brooms?!", None),
  ('05_k_crit', "That sword had BAD CRIT ROLLS! These spoons sell for two gold each!", None),
  ('06_b_town', "The nearest town is four miles away, dude.", None),
  ('07_k_roll', "I will dodge-roll all FOUR MILES before I drop a single spoon!", None),
  ('08_k_feather', "Wait - did I just pick up a FEATHER?!", None)]
# 29 Dec 2026 (inn_sleep_cure, Gemini brief): no narrator, 2 in-world voices built by tools/tts/isc.py; only the subtitle texts live here
LINES['inn_sleep_cure'] = [
  ('01_k_bed', "TEN GOLD for the bed! Wake me up at FULL HEALTH!", None),
  ('02_b_fire', "Dude, you're literally ON FIRE with THREE ARROWS in your ribs! Go to a healer!", None),
  ('03_k_nap', "Healers cost FIFTY gold, Bob. An inn nap cures EVERYTHING. Goodnight.", None),
  ('04_b_surgery', "TWELVE THOUSAND gold in emergency surgery - every single night - for a TEN-GOLD room?!", None),
  ('05_k_morning', "Ah! Nothing beats a good night's SLEEP. See ya, Bob!", None),
  ('06_b_raise', "That's it... tomorrow I'm raising the room to FIFTY gold.", None),
  ('07_b_four', "IT'S BEEN FOUR SECONDS -", None)]
# 30 Dec 2026 (npc_house_robbery, Gemini brief): no narrator, 2 in-world voices built by tools/tts/nhr.py; only the subtitle texts live here
LINES['npc_house_robbery'] = [
  ('01_k_greet', "Greetings, CITIZEN! Just checking your POTS for EVIL!", None),
  ('02_t_urn', "That was my GRANDMOTHER'S URN! Get out of my house, you PSYCHO!", None),
  ('03_k_law', "Relax! If it wasn't FREE LOOT, your door would be LOCKED. Basic HERO LAW!", None),
  ('04_t_karma', "You broke FIVE POTS and stole my last TEN GOLD! How do you have MAX KARMA?!", None),
  ('05_k_tax', "Hey, I killed FIVE RATS in your tavern last week! Call it a HERO TAX. Bye!", None),
  ('06_t_latch', "Oh no. A tiny wooden LATCH. Guess you're TRAPPED FOREVER.", None),
  ('07_k_missed', "Hey, UNLOCK it! Let me- ooh, missed a POT!", None)]
# 30 Dec 2026 (void_ep01_silence, THE UNRENDERED VOID part 1, Gemini brief): no narrator, 3 in-world voices built by tools/tts/ve01.py; only the subtitle texts live here
LINES['void_ep01_silence'] = [
  ('01_b_stall', "Hey! Get away from my POTS, you- WAIT, MY STALL?!", None),
  ('02_b_textures', "He lost his TEXTURES! And his VOICE! Untextured customers can't buy POTIONS!", None),
  ('03_k_hitbox', "Stand back! I'll slay this dark- wait, why is there NO HEALTH BAR?!", None),
  ('04_b_thirteen', "THIRTEEN villages gone already! Even the DUNGEON road is completely BLANK!", None),
  ('05_k_vex', "LORD VEX?! You did this?! I'm at ONE HP, let's go!", None),
  ('06_x_truce', "It just erased my entire DUNGEON - and my BOSS MUSIC. Drop your sword, idiot... we need to TALK.", None)]
# 1 Jan 2027 (void_ep02_alliance, THE UNRENDERED VOID part 2, Gemini brief): no narrator, 4 in-world voices built by tools/tts/ve02.py; only the subtitle texts live here
LINES['void_ep02_alliance'] = [
  ('01_k_forty', 'Team up with YOU?! You killed me FORTY times!', None),
  ('02_x_cheese', 'You paused my FINAL PHASE to eat FORTY-EIGHT wheels of CHEESE!', None),
  ('03_m_arrows', 'Ten years guarding your tower for ZERO GOLD - and the Void just deleted my infinite ARROWS!', None),
  ('04_x_missed', "Wait... you're the guy who MISSED every single shot?", None),
  ('05_b_gold', 'Shut up, all of you! Nobody has a MAP except me - and healing POTIONS are now FIVE HUNDRED GOLD!', None),
  ('06_k_ending', 'FIVE HUNDRED?! The world is literally ENDING!', None),
  ('07_b_supply', 'Supply and DEMAND!', None),
  ('08_m_two', "If I'm burning my last TWO arrows to save this world, you owe me BACK PAY!", None),
  ('09_k_where', "Wait - if SWORDS don't work on the Void, where are we even GOING?", None),
  ('10_x_edge', "The Void isn't coming from INSIDE the kingdom. It's leaking from the EDGE of the MAP.", None),
  ('11_x_cross', 'To stop it... we have to cross the INVISIBLE WALL.', None),
  ('12_k_nobody', 'Wait - NOBODY can cross the INVISIBLE WALL!', None)]
# 2 Jan 2027 (void_ep03_gatekeeper, THE UNRENDERED VOID part 3, Gemini brief): no narrator, 4 in-world voices built by tools/tts/ve03.py; only the subtitle texts live here
LINES['void_ep03_gatekeeper'] = [
  ('01_k_wall', 'OW! Who puts an INVISIBLE WALL in the middle of a FOREST?!', None),
  ('02_g_security', "Map Edge Security. You're trying to go OUT of BOUNDS, buddy. Nobody crosses without all FOUR trust plates lit.", None),
  ('03_x_aside', 'Move ASIDE, goblin, before I -', None),
  ('04_g_behind', 'Check BEHIND you.', None),
  ('05_m_rocks', "Great! Let's step on the GLOWING ROCKS before my RIBS get DELETED!", None),
  ('06_g_three', "Alright, all THREE plates active - honestly shocked you idiots TRUSTED each other. Door's OPEN.", None),
  ('07_g_shift', 'Good luck OUT of BOUNDS. My shift ends in TWELVE MINUTES.', None),
  ('08_k_pouch', "Wait - where's my GOLD POUCH?!", None),
  ('09_x_jump', 'Argue LATER! JUMP!', None),
  ('10_m_fall', "I don't even have FALL DAMAGE resistance!", None)]
def D_of(name):
    """the ss.py / vc_whole.py shape: [(key, [(text, speed, pitch, gain, pause)])], one sentence item per line"""
    sp = SPEED_OF.get(name, SPEED)
    return [(lid, [(tx, sp, PITCH, GAIN, 0)]) for lid, tx, _ in LINES[SLUG[name]] if ONLY.get(name, '') in lid]
def sub_text(slug): return [(lid, sub or tx) for lid, tx, sub in LINES[slug]]

def clean():
    for name, slug in SLUG.items():
        for p in glob.glob(os.path.join(TTS_DIR, name + '*')):
            (shutil.rmtree if os.path.isdir(p) else os.remove)(p); print('removed', p)
        for sub in ('voice_raw', 'voice_clean'):
            p = os.path.join(REPO, 'projects', slug, 'audio', sub)
            if os.path.isdir(p): shutil.rmtree(p); print('removed', p)
def src(names):
    import ss
    for name in names:
        if name not in KVOICE: ss.src(D_of(name), name); continue
        import emph, soundfile as sf
        from kokoro_onnx import Kokoro
        vo, lang = KVOICE[name]; d = os.path.join(TTS_DIR, name + '_src'); os.makedirs(d, exist_ok=True); DUR = f'{TTS_DIR}/kokoro-dur.onnx'
        k = Kokoro(DUR, f'{TTS_DIR}/voices-v1.0.bin')
        for lid, items in D_of(name):
            sx, sp, st, g, _ = items[0]; y = emph.render(k, vo, sp, lang, sx, pitch=st, gain=g); y = emph.trim(y, 0.01, 120, 360)
            sf.write(os.path.join(d, f'{lid}_0.wav'), y, emph.SR); print(name, lid, round(len(y) / emph.SR, 2), sx)
def pitch(names):
    import numpy as np, soundfile as sf, emph, ss2, fp_check_lib as C
    from scipy.signal import resample_poly
    Y = {}; P = []
    for name in names:
        d = os.path.join(TTS_DIR, f'{name}_vc')
        for lid, _ in D_of(name):
            y, sr = sf.read(os.path.join(d, f'{lid}_0.wav')); y = y if y.ndim == 1 else y.mean(1)
            y = resample_poly(ss2.squeeze(y, sr), emph.SR, sr); Y[(name, lid)] = y; P += list(C.f0(y, emph.SR))
    med = float(np.median(P)); st_ = float(np.clip(12 * np.log2(C.REF * 1.05 / med), -2.5, 2.5))
    print(f'pooled median f0 {med:.1f} Hz, reference {C.REF:.1f} Hz -> ONE shift {st_:+.2f} st for every line of {", ".join(names)}')
    rep = {}
    for (name, lid), y in Y.items():
        z = emph.shape(y, st_, 1.0, 0.0) if abs(st_) > 0.15 else y
        p_ = C.f0(z, emph.SR); dv = float(12 * np.log2(np.median(p_) / (C.REF * 1.05))) if len(p_) >= 15 else float('nan')
        slug = SLUG[name]; od = os.path.join(REPO, 'projects', slug, 'audio', 'voice_raw'); os.makedirs(od, exist_ok=True)
        sf.write(os.path.join(od, f'{lid}.wav'), z.astype(np.float32), emph.SR, subtype='PCM_24')
        rep.setdefault(slug, {})[lid] = dict(dur=round(len(z) / emph.SR, 2), f0_median=round(float(np.median(p_)), 1) if len(p_) else None, st_from_target=round(dv, 2))
        print(f'  {slug:13s} {lid:16s} {len(z) / emph.SR:5.2f} s  f0 {rep[slug][lid]["f0_median"]} Hz ({dv:+.2f} st from the target)')
    json.dump(dict(shift_st=round(st_, 3), pooled_f0=round(med, 1), lines=rep), open(os.path.join(TTS_DIR, 'shv_pitch.json'), 'w'), indent=1)
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'clean': clean()
    elif cmd == 'src': src(sys.argv[2:])
    elif cmd == 'pitch': pitch(sys.argv[2:])
