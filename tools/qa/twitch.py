"""Twitching: per enemy kind, per second alive, how often it wobbles. python3 tools/qa/twitch.py "chatRun('/tp 3')" ...
MOVE=1 walks the player round a 4 m circle (invulnerable), which is how most twitching shows; without it they stand.
Under about 1/s is a body following a moving player; the Greek minotaur stuck in a pocket was ~10/s (2026-11-29).
 yawFlip: turning direction reverses while turning faster than 0.6 rad/s
 posFlip: walking direction turns >100 deg between frames while moving > 0.4 m/s
 yJit:    vertical step reverses with each step > 1 cm
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
PROBE = r"""(()=>{ const S = {}; const prev = new Map(); const cx = camera.position.x, cz = camera.position.z; const MOVE = %s;
  const add = (k, f) => { S[k] = S[k] || {sec:0, yawFlip:0, posFlip:0, yJit:0}; S[k][f] += f === 'sec' ? 1/60 : 1; };
  for(let f=0; f<900; f++){
    if(MOVE){ const a = f/60*0.8; keys['KeyW'] = false; camera.position.x = cx + Math.cos(a)*4; camera.position.z = cz + Math.sin(a)*4; }
    __step(1000/60);
    for(const b of bots){ if(!b.alive || b.dormant) continue; const k = b.skin + (b.boss?'*':'');
      const p = b.mesh.position, r = b.mesh.rotation.y, q = prev.get(b); add(k, 'sec');
      if(q){ let dr = r - q.r; dr = Math.atan2(Math.sin(dr), Math.cos(dr)); const vx = p.x - q.x, vz = p.z - q.z, vy = p.y - q.y;
        if(q.dr !== undefined && dr*q.dr < 0 && Math.abs(dr) > 0.01 && Math.abs(q.dr) > 0.01) add(k, 'yawFlip');
        if(q.vx !== undefined){ const s1 = Math.hypot(vx, vz), s0 = Math.hypot(q.vx, q.vz);
          if(s1 > 0.0067 && s0 > 0.0067 && (vx*q.vx + vz*q.vz)/(s1*s0) < -0.17) add(k, 'posFlip'); }
        if(q.vy !== undefined && vy*q.vy < 0 && Math.abs(vy) > 0.01 && Math.abs(q.vy) > 0.01) add(k, 'yJit');
        prev.set(b, {r, x:p.x, y:p.y, z:p.z, dr, vx, vz, vy}); } else prev.set(b, {r, x:p.x, y:p.y, z:p.z});
    }
  }
  const o = {}; for(const k in S){ const s = S[k]; o[k] = 'yaw ' + (s.yawFlip/s.sec).toFixed(1) + '/s pos ' + (s.posFlip/s.sec).toFixed(1) + '/s y ' + (s.yJit/s.sec).toFixed(1) + '/s'; }
  return JSON.stringify(o); })()"""
G = Game(640, 400, port=9748)
try:
    for st in sys.argv[1:]:
        G.g("%s; if(typeof closeChat==='function') closeChat(); godMode = true; tutStep = -1; 0" % st)
        G.run(120, aim=False)
        print('%-26s %s' % (st, G.g(PROBE % ('true' if os.environ.get('MOVE') else 'false'))), flush=True)
finally:
    G.close()
