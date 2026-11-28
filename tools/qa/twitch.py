"""Twitching and overlap: per frame, how often enemies snap round (facing jumps > 0.35 rad in one frame), jerk back
and forth (a step reversing the last one by more than 3 cm), and stand inside one another (centres closer than 80%
of their two radii). python3 tools/qa/twitch.py "chatRun('/tp 3')" ...   (the player stands still, invulnerable)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
PROBE = r"""(()=>{ const s = {frames:0, snaps:{}, jerks:{}, overlapFrames:0}; const prev = new Map();
  for(let f=0; f<900; f++){
    __step(1000/60); s.frames++;
    const live = bots.filter(b => b.alive && !b.dormant);
    let ov = false;
    for(const b of live){
      const p = b.mesh.position, r = b.mesh.rotation.y, q = prev.get(b);
      if(q){ let dr = r - q.r; dr = Math.atan2(Math.sin(dr), Math.cos(dr));
        if(Math.abs(dr) > 0.35) s.snaps[b.skin] = (s.snaps[b.skin]||0) + 1;
        const vx = p.x - q.x, vz = p.z - q.z;
        if(q.vx !== undefined && (vx*q.vx + vz*q.vz) < 0 && Math.hypot(vx, vz) > 0.03 && Math.hypot(q.vx, q.vz) > 0.03) s.jerks[b.skin] = (s.jerks[b.skin]||0) + 1;
        prev.set(b, {r, x:p.x, z:p.z, vx, vz}); } else prev.set(b, {r, x:p.x, z:p.z});
      for(const c of live){ if(c === b) continue; const d = Math.hypot(c.mesh.position.x - p.x, c.mesh.position.z - p.z);
        if(d < 0.8*((b.radius||0.55) + (c.radius||0.55))) ov = true; }
    }
    if(ov) s.overlapFrames++;
  }
  return JSON.stringify(s); })()"""
G = Game(640, 400, port=9747)
try:
    for st in sys.argv[1:]:
        G.g("%s; if(typeof closeChat==='function') closeChat(); godMode = true; tutStep = -1; 0" % st)
        G.run(60, aim=False)
        print('%-28s %s' % (st, G.g(PROBE)), flush=True)
finally:
    G.close()
