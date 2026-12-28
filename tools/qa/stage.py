"""A simulated player of a given skill fights one stage, from a fresh browser each trial.
   python3 tools/qa/stage.py <start|'/tp 2'|'/tp china 2 1'|"restartStage('boss', 1)"|...> idle,new,average,skilled
   (WEAPON=1 picks a weapon)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
BOT = r"""window.__h = {turn:%f, miss:%f, pause:%f, wait:0, last:null};
window.__human = function(dt){
  if(!player.alive) return;
  const wrap = a => ((a + Math.PI) %% (2*Math.PI) + 2*Math.PI) %% (2*Math.PI) - Math.PI;
  const live = bots.filter(b => b.alive && !b.dormant && !(b.nileWaitT > 0));
  const all = live.length ? live : bots.filter(b => b.alive && !b.dormant);
  if(!all.length){ keys['KeyW'] = false; return; }
  all.sort((p,q) => p.mesh.position.distanceTo(camera.position) - q.mesh.position.distanceTo(camera.position));
  const aimY = b => (b.groundY||0) + (inNileArea ? 0.45 : b.boss ? 1.8 : b.skin === 'scarab' ? 0.2 : b.skin === 'scorpion' ? 0.45 : b.skin === 'tiger' ? 0.55 : 1.05)*(b.scale||1);
  let b = null, aimAt = null;
  for(const c of all){
    for(const hy of [aimY(c), (c.groundY||0) + 1.55*(c.scale||1)]){
      const tp = new THREE.Vector3(c.mesh.position.x, hy, c.mesh.position.z), dir = tp.clone().sub(camera.position), L = dir.length();
      const h = firstHit(camera.position, dir.normalize(), L + 1); if(h && h.bot === c){ b = c; aimAt = hy; break; }
    }
    if(b) break;
  }
  keys['KeyW'] = !b && !inNileArea && __h.turn > 0;
  if(!b) b = all[0];
  if(b !== __h.last){ __h.last = b; __h.wait = __h.pause; }
  if(__h.wait > 0){ __h.wait -= dt; return; }
  const p = b.mesh.position, ty = aimAt !== null ? aimAt : aimY(b);
  const dx = p.x - camera.position.x, dz = p.z - camera.position.z;
  const dy = wrap(Math.atan2(-dx, -dz) - targetYaw), wp = Math.atan2(ty - camera.position.y, Math.hypot(dx, dz));
  const t = __h.turn*dt;
  targetYaw += Math.max(-t, Math.min(t, dy)); targetPitch += Math.max(-t, Math.min(t, wp - targetPitch));
  if(Math.abs(dy) < 0.05 && Math.abs(wp - targetPitch) < 0.05){
    const w = weapons[currentWeapon].userData, now = performance.now()*0.001;
    if(w.ammo <= 0 && !w.reloading && typeof reload === 'function') reload();
    if(!w.reloading && w.ammo > 0 && now - (window.__ls||0) > w.fireRate){ window.__ls = now;
      if(Math.random() < __h.miss){ const sy = targetYaw; yaw = targetYaw += 0.12; fire(); yaw = targetYaw = sy; }
      else { yaw = targetYaw; pitch = targetPitch; fire(); } }
  }
};
window.__runH = function(n){ for(let i=0;i<n;i++){ __human(1/60); __step(1000/60); } };0"""
WHO = {'idle': (0.0, 1.0, 999), 'new': (1.6, 0.45, 0.9), 'average': (2.5, 0.3, 0.5), 'skilled': (4.0, 0.1, 0.25)}
STAGE = "currentStage() + '/' + waveIdx + '/' + tripWave + '/' + tripLeg + '/' + tripCleared"
GO = sys.argv[1]
for name in sys.argv[2].split(','):
    G = Game(port=9610)
    try:
        G.g(BOT % WHO[name])
        G.g("window.__dmg = 0; window.__by = {}; window.__dp = damagePlayer; damagePlayer = function(d, f){ if(d < 9000 && player.alive && !godMode){ __dmg += d; let k = 'other'; if(f){ let best = 1e9; bots.forEach(b => { const q = Math.hypot(b.mesh.position.x-f.x, b.mesh.position.z-f.z); if(q < best){ best = q; k = b.skin; } }); } __by[k] = (__by[k]||0) + d; } __dp(d, f); }; 0")
        # a chat command ('/tp 2', '/tp nile', '/tp china 2 1') or any game call ("restartStage('boss', 1)")
        if GO.startswith('/'): G.g("chatRun(%s); closeChat(); tutStep = -1; 0" % json.dumps(GO))
        elif GO != 'start': G.g("%s; tutStep = -1; 0" % GO)
        if os.environ.get('WEAPON'): G.g("selectWeapon(%s); 0" % os.environ['WEAPON'])
        G.g("godMode = false; 0")
        st0 = G.g(STAGE)
        t = 0; minhp = 100; res = None
        while t < 240:
            G.js('__runH(120)'); t += 2
            s = json.loads(G.g("JSON.stringify({hp: Math.round(player.hp), alive: player.alive, n: bots.filter(b=>b.alive).length, st: %s})" % STAGE))
            minhp = min(minhp, s['hp'])
            if not s['alive']: res = 'DIED at %ds (%d left)' % (t, s['n']); break
            if s['st'] != st0: res = 'cleared in %ds' % t; break
        print('%-8s %-22s lowest hp %3d, damage %3d %s' % (name, res or 'timeout', minhp, G.g('__dmg'), G.g('JSON.stringify(__by)')), flush=True)
    finally:
        G.close()
