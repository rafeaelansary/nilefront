# CrazyGames listing — Nilefront

Paste-ready text for the developer portal. Last revised for v1.5.0 (resubmission after the 2026-09-28
"overall quality" rejection). Portal page:
https://developer.crazygames.com/games/a6428cd3-2d80-4229-a847-5c08aa61f72b

## Fixed by the portal (can't be changed here)

- **Name:** Nilefront
- **Category:** Shooting

## Form options

- **Progress Save:** selected — the game saves through the CrazyGames Data module (required when it does).
- **Upload:** HTML5 — drag the two files in `tools/portal/build/` (`index.html`, `three.min.js`) into the
  upload zone; CrazyGames' uploader refuses the zip. Build them first: `python3 tools/portal/build_portal.py`.
- **Covers and videos below:** deleted 2026-12-30 (they showed the old game); remake them before submitting: `make_covers.py` first, then `record.py`
- **Covers:** `tools/portal/covers/cover_1920x1080.png` (landscape), `cover_800x1200.png` (portrait),
  `cover_800x800.png` (square)
- **Preview videos:** `tools/portal/video/preview_1920x1080.mp4` (landscape) and `preview_1080x1620.mp4`
  (portrait). Both are required. Exactly 20 s, silent, H.264, ~25 MB and ~19 MB (the limit is 50 MB).
- **Orientation (mobile):** landscape

## Tags (max 5)

1 Player · 3D · FPS — plus two of the portal's own tags. Pick whichever of these its tag list offers,
in this order of preference: **Blocky** (or Voxel / Pixel), **Boss Battle** (or Boss Fight),
**History** (or Historical / Egypt). Only use tags the portal's dropdown actually lists.

## Description (plain text, no HTML)

Nilefront is a voxel first-person shooter that walks Egypt's own history — from the Old Kingdom pyramids to Ptolemaic Alexandria, the Roman frontier, and Mamluk Cairo — one wave of enemies and one boss at a time.

Once Cairo falls quiet, spend the stars you've earned on passage to the wider world: Olmec and Aztec Mexico, Viking Age Sweden, and Yuan China each add their own maps, their own enemies, and their own boss fights — with a new arsenal of weapons for every era and destination.

Walk every road and a gate opens to the final fight: a monument built from every boss you've beaten, guarding the way to a quiet stretch of the Nile where the whole journey ends.

Your progress saves automatically — press Continue to pick up where you left off. Mouse sensitivity, field of view, volume and graphics quality are all in Settings.

## Controls

Desktop
WASD — move, Space — jump
Mouse — look (click to lock the pointer)
Click — shoot
Right-click or hold Shift — scope (bow, sling) or raise a shield
1 / 2 / 3 or mouse wheel — switch weapon, R — reload
E — use the travel booth, the gate and inscriptions
P — pause and resume (Esc also pauses)
M or the speaker button — sound on/off
AZERTY keyboards: ZQSD to move

Mobile / touch
Left thumb — move, drag right side — look
FIRE — shoot (hold for automatic weapons), JUMP — jump
SCOPE — aim (bow, sling) or raise a shield
1 / 2 / 3 — switch weapon
BOOTH — open the travel booth when standing at it
❚❚ — pause, speaker button — sound on/off

## What changed since the rejected v1.1.0 (for the notes field, if there is one)

v1.5.0 (this upload):

- China's second leg is new: Lin'an, the Song capital — a canal city of arched bridges, a climbable teahouse
  terrace and a palace courtyard, ending on the Palace Marshal and the fire-rockets on his gatehouse roof. It
  replaces Yamen's chained fleet
- The Hydra fight is new from the ground up: a great temple half sunk in a marsh at dusk, green fires down the nave,
  broken columns and fallen drums to take cover behind, and a five-headed serpent that comes up out of the pool, strikes
  with one head at a time and goes down neck by neck. Its venom is a glob you can see in the air, a little over a
  second behind the warning ring
- The first and third bosses are new models. The Sandstone Colossus is a broken pharaoh in pale carved sandstone and a
  gold mask, held together by the light in its gaps: it pulls itself up off the tomb floor, opens wider the more it is hurt and
  comes to pieces at the end. The Colosseum Champion is a beast-fighter in a full-face bronze helmet and a lion's skin
- The first boss has his own tomb: sand-coloured stone, painted walls, lotus columns and seated kings, a ceiling
  of gold stars, and a winged sun over the pedestal he stepped down from
- The Great Sphinx is carved anew: a lion lying down in weathered beds of sandstone, its feet patched with old masonry,
  a calm face with the nose broken away, and a striped headcloth with a little of its paint left
- Every enemy in Egypt is a new model, in the tomb's own sand, linen and gold: mummies with half a gilded mask left, jackal
  guards with a real bow or a cowhide shield, scarabs that carry the sun, a scorpion whose claws and tail work. On the
  Nile the crocodiles and hippos swim, where they used to stand on the water, and open their jaws at the rail; there are
  three hippos now, not two, and they come from three sides
- Rome's manticore is a new model: a scarred arena lion with a dark red mane, folded wings, and a scorpion's tail whose
  spikes are gone after a throw and grow back
- Rome's basilisk is a new model: a king cobra in an emperor's crown of gold rays, which slithers, spreads a wine-red
  hood and rears before it spits. The war hounds trot, pant and bite in turn, where they used to slide on stiff legs
- Every enemy and every boss walks properly now: feet stay where they are put down, bodies lean and turn with the stride,
  they breathe and look about while they wait, and they draw back before they strike. The griffin, the minotaur, Medusa,
  the wargs and the last boss used to slide about like chess pieces, and the first boss's feet went through the floor
- Headshots count wherever a head is drawn; on the Song officers and the Xiuhcoatl Bearer they never did. Halberds strike
  with the blade and shields are held in front of the arm
- The Fjord's troll always comes for you: behind a mast there was a spot where he stopped and never attacked
- The ledges on both sides of the Great Sphinx and the plinth of the valley temple are solid: enemies go round them, where
  they used to walk through
- The river on the last map no longer pulses between two blues
- Rome has a brighter sky, pale at the horizon, with white clouds
- Rome's arena has four open gates now, so it is no longer a safe place to stand, and enemies everywhere come up to
  a hiding place instead of losing the player
- Jumping works the way it looks: anything low enough can be jumped over or landed on (crates, kerbs, benches, stair rails used
  to be walls to the sky), a jump keeps its arc past the edge of a roof or a stair, tight corners no longer shake the
  player, and the jump is a little higher
- Every weapon is remade in one style, the Dane Axe's: smooth wooden shafts with leather wraps and gold rings, and chunky stepped
  blocks where the work is done, with a bright edge. Same damage, speed and ammo as before.
- The khopesh is modelled on the bronze ones in museums: ebony in a short handle, a straight shank, and a curved blade sharp on
  the outside, with a little hook at the tip
- Giza is rebuilt: plain coursed limestone walls on a granite foot, tapered rose granite obelisks with signs cut down them, a
  winged sun over the gate, and a new temple, tombs, houses, columns, pool and palms. The Nile crossing now runs at the same golden hour, past a river temple, a village and the
  pyramids, under a painted sail.
- Every melee weapon has real swings of its own (cuts, chops, stabs, a shield bash) with a streak off the edge and a moment
  of bite when it lands; enemies rock back when hit, and their own blows cross your view so you see them coming.
- The Aztec shield comes up in front of you when you raise it, where it used to slide away to the side.
- The was-sceptre is a new model, held upright: the god's animal in profile with its drooping snout and square ears, a forked
  foot, and the magic glowing under its chin
- The blowgun is slimmer, with a proper bone and jade sight, red cord, and its spare darts tied to the cane
- The Hunnish bow's string stays tied to its tips and pulls back into a V as you draw, and the limbs bend toward you
- Mexico's jaguar and Sweden's wolf are rebuilt: a heavy cat with real rosettes and a jade collar, and a lean wolf with a frosted
  mane; both snarl, lunge and lash their tails
- The Skerry Troll has a weak spot: a blue stone in the middle of his chest. Each hit on it takes a quarter of his health, so four finish him
- Fixed: the chips that fly off a struck enemy could stop your next shot
- The xiphos, pugio and saif are smaller and sit lower: their points ran off the top of the screen
- The throwing seaxes stand up in the hand, one in front and the spares fanned beside it, fewer as you throw them (they lay flat,
  out of view)
- Held weapons no longer throw dark triangles of shadow across their own blades
- Weapons sit in the same order everywhere: 1 is the one you aim with, 2 melee, 3 the other. After a death you come back
  holding the weapon you held, with full ammo, on the trips as well as at home
- Health comes back a little slower: after 3 seconds, not 2.5
- Fairer fights: the three bosses of the campaign fire slower and hit softer than they did, each harder than the last, and
  the waves of Greece and Rome hit softer too
- Enemies standing on raised ground (Xiangyang's wall, any roof or bridge) no longer lean forward toward the
  street; they stand upright and can be hit where they appear to be
- A speaker button and the M key mute the game from anywhere
- Smoother on every map: scenery is drawn in a few dozen batches instead of one draw per block (Giza went
  from about 1,100 draws a frame to 150, the Cairo hub from 380 to 70), enemies are batched limb by limb,
  and Birka's snow is one batch instead of 140
- A machine that still cannot hold the frame rate is switched to FAST graphics by itself, with a note on
  screen; HIGH stays available in Settings
- One look throughout: hard-edged, lighter shadows in place of soft dark ones; matte water with blocky
  ripples in place of a glossy sheen; torches and braziers no longer wash the sand yellow or put white
  glowing patches on the Nile in daylight
- The opening: five enemies in front of you instead of three scattered across the map, hitting softer in
  the first two waves; a three-card tutorial (move, shoot, follow the red arrows) with the reload and
  weapon-switch hints shown once each, when they first matter
- A new title screen: Giza at golden hour, a slow glide up the processional way toward the Sphinx with
  birds over the pyramids and dust in the low sun; the controls card moved behind a CONTROLS button
- PLAY flies the camera down from the title shot into the player's eyes, the place and age appear in big
  lettering ("GIZA · The Old Kingdom · 2560 BC") over a drum stroke, and the HUD fades in as you land
- Wave 1's enemies rise out of the sand one at a time, the furthest first, instead of all standing there
  at once; on phones they wait a little longer, and the first seconds show no text but the place's name
- Phones: a cleaner screen (icon-only pause, smaller health bar and ammo, bigger FIRE, no keyboard card)
- The Nile crossing opens facing the bow and the open river, with the first crocodiles in view, instead
  of staring into the sail
- The first boss's tomb is lit like a tomb: dark walls and torchlight, with the sun coming down through the
  collapsed apex onto the Sandstone Colossus, which wakes with the floor bursting round its feet
- No more flickering surfaces anywhere: 170 places where two faces sat in the same plane were found by a scan of
  every map and fixed; big walls and floors no longer stretch their textures into smears
- New enemy weapons, one per era, thrown on a real arc you can see coming and step out of: Egypt's jackal
  spearmen throw javelins, the manticore looses a fan of tail spikes, Viking berserkers hurl spinning axes, and
  the Song fire-lance corps lob thunderclap bombs that mark where they will land. Jackal archers now carry bows
- Smarter enemies: melee enemies keep coming even out of sight, strike from arm's length instead of from three
  metres off, and the widest beasts can finally reach you; troops on walls and roofs can see over their parapets;
  shots in flight stop at walls; shooters across a canal close in to a firing spot instead of marching off on a
  hundred-metre detour; nothing walks on the spot against a wall any more; and the quick creatures are quick
  (the scarab swarm, the scorpion, wolves and hounds), with the berserkr speeding up as he is wounded
- Giza rebuilt around its fights: a columned temple court on a raised floor, a mastaba to climb for high ground,
  a market street of striped-awning stalls, and a limestone processional way; oil jars to shoot that blow
  enemies off their feet (and set each other off)
- Smoother on phones: the stutter as new enemies arrived (their pathfinding grid being built) and the first
  appearance of each effect are gone
- The Nile crossing is fair: the animals share one bite every 1.8 seconds instead of taking turns with no
  gap, which could take a slow player from full health to nothing in 12 seconds
- Enemy markers shrink as an enemy closes in, instead of covering it and half the screen at the boat's rail
- Ordinary enemies and the held weapon no longer cast shadows on some maps and not others

v1.4.0:

- Dying restarts the wave, Nile crossing or boss you died on, at full health with the weapon you held. It used
  to send you back to the start of the era: die in wave 2 and you replayed wave 1 and the whole Nile first.
  Continue resumes at that same point.
- Difficulty: enemy damage per hit no longer climbs with every wave (wave 6 enemies hit for 28 against
  100 HP, an elite Medusa for 38). Later waves still get harder through numbers, health, speed and aim.
- Enemies find their way to you round walls, through doorways and up ramps, instead of walking in place
  against scenery; shooters with no line of fire close in, so a wave no longer ends with a hunt for the last
  one or two
- The scarab swarm can be hit by a shot into the pack, not only on its 15 cm beetles
- Props you could walk through (about 250 rocks, barrels, fences, stalls, the Sphinx's paws) are solid
- No more half-second freezes the first time a map with its own lamps or fires appears: shaders compile
  in the background; texture memory cut by two thirds
- Sharp at all times: resolution no longer drops below the screen's own on a slower second (FAST still may)
- Giza's road is staggered paving instead of a checkerboard, the red temple stone is a fine grain instead of
  static, and the slab in front of the Sphinx is gone; flickering seams fixed on seven maps
- Nile crocodiles and hippos lie in the water at the rail and bite, instead of clipping onto the deck
- Same game at every refresh rate: automatic weapons fire at their set rate and the jump reaches the same
  height at 60, 144 and 165 Hz
- The [E] prompts use drawn icons instead of emoji

v1.3.0:

- New sky: the blotchy painted clouds are gone — a clean gradient with blocky voxel clouds that drift
- Music: every region has its own score (an Egyptian maqam over modern drums and synths, a Roman march,
  Aztec slit drums, Viking drones, Chinese pentatonic), rising from calm to fight to boss
- Settings menu on the title and pause screens: mouse sensitivity, invert look, field of view, master /
  music / effects volume, and a FAST graphics mode for weaker devices
- Title screen shows the game: a slow camera over the first map instead of a dark overlay
- Interface redrawn in two embedded typefaces, with drawn icons in the HUD instead of emoji
- Fixed: a large flat square flashed over the screen on every bow, sling or thrown-weapon shot
- Faster pacing: two waves before every boss instead of three, in Egypt and on every destination
- Shots you can see: arrows, bolts, darts, javelins, harpoons, sling stones, thrown blades and energy bolts
  now fly from the weapon to what they hit (enemy shots too, and misses fly past); arrows stick in walls
- Weapons reload themselves when the magazine runs dry (touch had no reload button at all)
- The first bow is held bigger and canted, its top tip on screen and clear of the crosshair and the HUD,
  instead of running off the top edge with its string down the side
- The Giza processional way is laid basalt paving again (a name clash had swapped in a noisy texture)
- Emoji replaced by drawn icons throughout (warnings, boss bar, booth, stars), so the game looks the same
  on Windows, macOS, ChromeOS and phones
- Fixed: pausing with P left the mouse captured, so the pause menu could not be clicked
- Developer console and admin shortcuts removed from this build (C,C no longer opens anything)
- Travel booth has a CLOSE button and a touch hint; key captions follow AZERTY layouts
- iOS: audio resumes on the next tap after an interruption

v1.2.0:

- Title screen with a controls card, a loading state, and a first-run tutorial
- Saved progress (CrazyGames Data module) with Continue / New Game
- CrazyGames SDK: gameplay start/stop, happytime on boss kills, completion %, mute setting
- Frame rate: 3–4x faster on every map (lighting baked; adaptive resolution on slow devices)
- Game feel: enemies break apart on death, hit and kill markers, damage direction, screen shake, UI sounds
- Mobile: weapon buttons no longer run off landscape phones; title screen fits short screens
- New cover art
