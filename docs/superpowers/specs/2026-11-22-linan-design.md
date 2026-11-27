# Lin'an — the new second leg of China (replaces Yamen)

## Why

The user did not like Yamen (the chained, burning fleet) and asked for a completely new layout with no
ships. They left the idea to me and approved this description in chat on 2026-11-22.

## What it is

**Lin'an, the Song capital, 1276** (today's Hangzhou), the city that fell after Xiangyang. A canal
city at dusk, lanterns lit. It is still China's second and last leg: same loadout (`chinaWeapons`),
same trip machinery, and beating its boss still ends China and sends the player home to Cairo.

### Layout (60 × 60, entered from the south, facing north)

- **South: the market street.** Flagstone street running north from where the player arrives, shops
  under curved tile roofs on both sides, stalls and lanterns. On the east side, a **two-storey
  teahouse** with a flat roof terrace reached by an outside stair: the player can climb it, and in
  wave 1 a crossbowman holds it.
- **Middle: the Grand Canal**, running east–west across the whole map in stone embankments, with
  matte water below street level. It can only be crossed on its **three arched bridges** (a wide
  main bridge on the street's line and two footbridges east and west). Moored sampans and willows.
- **North: the palace.** An open forecourt, then the **palace gatehouse** (red, double-roofed, a
  rocket rack on its top) and the paved **palace courtyard** with a bronze incense burner and the
  hall behind it. The boss is fought here.
- **Landmark:** a seven-tier pagoda in the north-east corner, visible from everywhere.

### Fights

- **Wave 1, the market:** infantry in the street, crossbowmen on the teahouse terrace and at the
  north end of the street.
- **Wave 2, the canal:** crossbowmen and fire-lancers holding the far embankment and the bridge tops,
  marines (now canal boatmen) and an armoured guard crossing toward the player.
- **Boss, the palace courtyard: THE PALACE MARSHAL** (the Admiral's model, which is a Song
  commander in jade and indigo with a dragon standard, nothing naval about it). His hazard is the
  map's set piece: **gunpowder fire-rockets** loosed from the gatehouse rack. Each one is a visible
  rocket on an arc that lands where the telegraph ring is, the way Xiangyang's trebuchet stone does.
  Below half health he enrages and calls them in pairs.

## What goes

The ships, the chained fleet, the fire that took hulls, the burning flagship and the Admiral as a
naval figure. Every reference to them in player-facing text (banners, the booth, the final boss's
"IT REMEMBERS THE ADMIRAL" phase, its arena monument, the README) is rewritten for Lin'an.

## Constraints (from how this engine works; see the China memory)

- Spawn points and the boss are placed by `insideCollider` sweeps, never by eye.
- Roof enemies hold position (they never path off a roof); everyone else uses the nav field.
- Canals are colliders with bridge gaps; bridges are ramp/plateau height zones whose meshes sit
  exactly on the zone heights.
- The map is batched by `mergeMap` like every map without moving set pieces (it has none).

## Calls I made (not asked)

- Two waves and a boss, matching every other leg since the v1.3 pacing change.
- The boss keeps the Admiral's model and HP (3,700); only name, place and hazard change.
- Internal names: `linanWorld`, `LINAN_*`, skin `palacemarshal`. `/tp yamen` keeps working as an alias.
