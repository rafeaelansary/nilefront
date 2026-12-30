# Headless QA kit

Drives the real portal build in headless Chrome on the real GPU (macOS, Google Chrome, `pip3 install --user
websocket-client`). Build first: `python3 tools/portal/build_portal.py` (and `--target playgama`).

| script | what it checks |
|---|---|
| `sweep.py` | every stage of the game (/tp, bosses, trips): reach it, fight, kill, count console errors |
| `campaign.py` | the whole game through its own transitions, booth purchases included, to the Nile-bank ending |
| `stage.py STAGE SKILLS` | a simulated player (idle/new/average/skilled) fights one stage; STAGE is `start`, a chat command (`'/tp nile'`) or a game call (`"restartStage('boss', 1)"`); `WEAPON=1` picks a weapon |
| `opening.py OUTDIR [W H]` | the opening as a reviewer sees it: title, the swoop from PLAY, the era card, enemies rising, wave 1 (stills on the virtual clock) |
| `look.py OUT.png GO [frames] [W H]` | a still of any place: `GO` is a game call, e.g. `"chatRun('/tp nile')"` |
| `phone.py OUTDIR` | the title and the first seconds of wave 1 on three phone sizes (screenshots) |
| `continue.py` | reach a checkpoint, reload, press CONTINUE: lands there with no intro and no era card |
| `intro_skip.py` | cut the swoop from the title short with a key (or a touch with `PHONE=1`): HUD, weapon and FOV land |
| `zscan.py [OUT.json] [grid]` | overlapping surfaces (z-fighting) on every map, each pair named by the source lines that built it |
| `jumpscan.py [OUT.json]` | jumping on every map: low things that block a jump, lurches, throws, ground with no way back, ways out of the map. `V=1` lists the places, `PART=0/3` splits it |
| `zsum.py OUT.json` | zscan's report grouped by those source lines: one helper can cause dozens of overlaps |
| `texscan.py [OUT.json]` | stretched textures: faces whose texels come out lopsided or oversized in the world |
| `aiscan.py [OUT.json]` | enemy AI on every stage: walking in place, frozen out of reach, inside scenery, off the ground, out of the map, never attacking, melee landing from too far, hits through walls (player stands 12 s, then moves to the far side). `PART=0/4` splits the stages so four can run side by side, `PORT=` keeps two builds apart |

`maps.py` lists the places the scanners visit and the game call that gets there.
| `perf.py W H DPR` | median / p95 / worst frame time and draw calls on every map (`ONLY=giza\ w1,tomb` for some) |

Environment: `PHONE=1` emulates a phone held sideways (touch, phone UA); `SEEDRANDOM=1` seeds `Math.random`
so two page loads build identical scenery; `GSRC=path/to/index.html` picks the build (default: the
CrazyGames build in tools/portal/build); `NOMERGE=1` leaves scenery unbatched (the game's
`window.__nfNoMapMerge`), so objects keep their own geometry; `TRACE=1` records where each mesh was added to
the scene, which `harness.src_lines()` turns into lines of the repo's index.html; `NOTILE=1` turns off the
texel tiling of big faces (the game's `window.__nfNoTile`, see TILE_M), for before/after comparisons.

Things that decide whether a result means anything:
- Time is virtual (performance.now, requestAnimationFrame, setTimeout are replaced; setInterval is NOT), so
  the game's map warm-up runs on real time during a run. Under virtual time a time-sliced job never yields.
- The simulated player never seeks line of sight or dodges: it cannot judge raised archers or bosses on its
  own. Compare against an existing boss. China's first weapon is a sword: use `WEAPON=1`.
- Comparing two page loads needs `SEEDRANDOM=1`: scenery is scattered randomly per load.
- CSS animations (the era card, the HUD fading in) run on real time, not the virtual clock, so in a still
  they can lag behind or overlap text the game timed: an artifact of the capture, not of the game.
