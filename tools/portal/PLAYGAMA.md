# Playgama submission — Nilefront

Paste-ready text and files for the Playgama developer console. Moderation is manual, usually 1-5 business
days; they send feedback within about 24 hours. Rules checked against the Playgama wiki (game requirements,
game self-check, game checklist), November 2026.

## Build

    python3 tools/portal/build_portal.py --target playgama

Upload `tools/portal/dist/NILEFRONT-v<version>-playgama.zip`. It holds three files at the archive root:
`index.html`, `three.min.js` and `playgama-bridge-config.json` (about 0.8 MB zipped). The Bridge SDK
(v2, stable) loads from Playgama's CDN, as their docs recommend.

## Form

- **Title:** Nilefront
- **Genre:** Action (shooter). If the form offers Shooter, pick that.
- **Languages:** English only. Do not tick any other language: every declared language has to be fully
  translated, and untranslated text is one of their most common rejection reasons.
- **Orientation:** Landscape. On a phone held upright the game asks the player to rotate.
- **Covers:**
  - (All deleted 2026-12-30 (they showed the old game); remake them before submitting with `make_covers.py`)
  - Landscape 1920×1080: `tools/portal/covers/cover_1920x1080.png`
  - Portrait 1080×1920: `tools/portal/covers/cover_1080x1920.png` (Playgama's size; CrazyGames uses 800×1200)
  - Square 800×800: `tools/portal/covers/cover_800x800.png`

## Description (at least 100 characters)

Nilefront is a blocky first-person shooter through Egypt's history. Fight waves of mummies, jackal archers
and giant scorpions around the pyramids of Giza, cross the Nile under attack from crocodiles and hippos,
then take on a stone colossus, the Lernaean Hydra and the champion of the Colosseum. Every era hands you
its own weapons — bow and khopesh, sling and javelin, harpoon and more.

Once Cairo is quiet, spend the stars you have earned on journeys to Aztec Mexico, Viking Sweden and Yuan
China — from the siege of Xiangyang to the canals of Lin'an — each with its own maps, enemies, weapons and
boss fights. Clear every road to open the final gate.

Progress saves automatically. Sensitivity, field of view, volume and graphics quality are in Settings.

## Controls

Desktop: WASD move · Space jump · Mouse look · Click shoot · Right-click or Shift scope (bow, sling) or raise
a shield · 1 2 3 or the wheel switch weapon · R reload · E use · P or the PAUSE button pause · M or the
speaker button mute. AZERTY keyboards use ZQSD.

Touch: left thumb move · drag the right side to look · FIRE · JUMP · SCOPE · 1 2 3 · BOOTH · pause button.

## How the game meets their rules

| Their rule | In the game |
|---|---|
| Bridge SDK integrated, initialised before anything else | `PG` in index.html: the title waits for `bridge.initialize()` |
| `game_ready` sent when the game can be played | sent the moment PLAY becomes clickable |
| Progress saved through Bridge Storage, never localStorage | `store` routes every save to `bridge.storage` on Playgama |
| Sound pauses during ads and when the window is hidden | ad open → world paused and silent; hidden tab → paused and muted |
| Platform pause and audio events honoured | `pause_state_changed` pauses, `audio_state_changed` mutes |
| Ads only through the Bridge, at natural breaks, not at the start | interstitial only after a stage is cleared or after a death, never in the first fight |
| A mute button | speaker button top-left (always on screen) and the M key |
| A pause button | PAUSE top-left |
| Every popup can be closed | pause (RESUME), settings (DONE), booth (CLOSE) |
| No external analytics, no registration, no outside links or ads | none in the game |
| No developer console or cheats in the release | off whenever a portal SDK is present |
| index.html at the archive root, Latin file names, under the size limits | 3 files, about 2.6 MB unzipped |
| No realistic violence or gore | blocky enemies break into cubes; no blood |
| Original name, art and music | all made for the game; fonts are OFL-licensed |

## Not checked here

- Real ads: off Playgama's site the Bridge runs a stand-in that reports ads as unsupported, so an actual ad
  break has only been simulated. Open the game from the console's preview link and clear a stage (the Nile
  crossing is the first place one can appear) to see one.
- After upload, play the published link once: their checklist asks for exactly that.
