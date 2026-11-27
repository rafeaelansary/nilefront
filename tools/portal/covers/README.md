# Store covers

The three covers CrazyGames asks for, made from the game itself — its own models, maps and renderer —
posed and lit for the purpose rather than screenshotted:

| file | size | CrazyGames slot |
|---|---|---|
| `cover_1920x1080.png` | 1920×1080 | Landscape (16:9) |
| `cover_800x1200.png`  | 800×1200  | Portrait (2:3) |
| `cover_800x800.png`   | 800×800   | Square (1:1) |
| `cover_1080x1920.png` | 1080×1920 | Playgama's portrait (9:16); same scene as the 2:3 one, wider lens (`src/tall.js`) |

The scene: a cast from each road the game walks — mummy and jackal (Egypt), minotaur (Greece), jaguar
knight (Aztec Mexico), berserkr (Viking Sweden), Song guard (China) — in front of the Colossus (Boss I),
on open desert north of the Giza pyramids at dusk. The only text is the name, as CrazyGames requires
(no "Play", no logos, no borders), in the title screen's own lettering.

## Regenerating

    python3 tools/portal/covers/src/make_covers.py

Needs macOS with Google Chrome (rendered headless on the real GPU) and Pillow; the logo is set in Cinzel Black from the bundled, OFL-licensed `src/Cinzel-wght.ttf`, the same typeface the game embeds. Each cover's
camera and cast is in `src/landscape.js`, `src/portrait.js`, `src/square.js`; the dusk lighting is
`src/look.js`. Re-run after any change to the models or the Egypt map, so the covers keep matching the game.
