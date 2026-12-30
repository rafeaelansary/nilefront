"""Enemy AI audit on every stage. The player stands at the start for 12 s (invulnerable, not shooting), then is
moved to the far side of the map for 12 s, so every enemy has to find them twice. Every enemy is sampled each
half second and flagged for: walking in place (legs going, body not moving), frozen (standing still out of
reach, not a posted guard or a boss), inside scenery, floating or sunk, out of the map, never attacking at all.
Every hit on the player is checked for melee landing from too far away, and for damage arriving while a wall
stands between the attacker and the player. python3 tools/qa/aiscan.py [OUT.json]     ONLY=giza,linan picks,
PART=0/4 splits the stages so four can run side by side, PORT= is needed to scan two builds at once"""
import sys, os, json, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
OUT = sys.argv[1] if len(sys.argv) > 1 else 'aiscan.json'
PROBE = r"""
window.__ai = {t: 0, dmg: [], shots: {}};
if(!window.__dpAI){ window.__dpAI = damagePlayer;
  damagePlayer = function(d, from){
    if(from && d < 9000){
      // who: a shot carries its shooter (see the queueHit wrapper below); a melee strike passes the attacker's own
      // live position object; anything else (boulders, rockets, quakes) goes to whoever stands nearest
      let best = window.__aiAttacker || null, kind = best ? 'shot' : 'other', bd = 1e9;
      if(!best) bots.forEach(b => { if(b.mesh && b.mesh.position === from){ best = b; kind = 'melee'; } });
      if(!best) bots.forEach(b => { if(!b.mesh || !b.alive) return; const q = Math.hypot(b.mesh.position.x-from.x, b.mesh.position.z-from.z); if(q < bd){ bd = q; best = b; } });
      if(best && !best.__id) best.__id = ++window.__aiN;   // attacked before it was ever sampled
      const cp = camera.position, rec = {t: __ai.t, d, kind, skin: best ? best.skin : '?', wt: best ? best.weaponType : '?', boss: !!(best && best.boss), id: best ? best.__id : -1,
        h: +Math.hypot(cp.x-from.x, cp.z-from.z).toFixed(2), r: best ? +(best.radius || 0.55*(best.scale||1)).toFixed(2) : 0};
      if(best){ const c = new THREE.Vector3(best.mesh.position.x, (best.groundY||0) + (best.boss ? 2.9 : 1.2), best.mesh.position.z), dir = cp.clone().sub(c), L = dir.length(); dir.normalize();
        const h = firstHit(c, dir, L, best.mesh); rec.blocked = !!(h && !h.bot && h.dist < L - 1.2); }
      __ai.dmg.push(rec);
    }
    return __dpAI(d, from);
  };
  window.__ssAI = spawnShot;
  spawnShot = function(kind, from, to, color, stick){
    let best = null, bd = 2.0;
    bots.forEach(b => { if(!b.mesh || !b.alive) return; const q = Math.hypot(b.mesh.position.x-from.x, b.mesh.position.z-from.z); if(q < bd){ bd = q; best = b; } });
    if(best) __ai.shots[best.__id] = (__ai.shots[best.__id]||0) + 1;
    window.__aiLastShooter = best;
    return __ssAI(kind, from, to, color, stick);
  };
  window.__tlAI = throwLob;
  throwLob = function(b, kind){ if(b){ if(!b.__id) b.__id = ++window.__aiN; __ai.shots[b.__id] = (__ai.shots[b.__id]||0) + 1; } return __tlAI(b, kind); };
  window.__qhAI = queueHit;
  queueHit = function(delay, fn){
    const shooter = window.__aiLastShooter; window.__aiLastShooter = null;
    return __qhAI(delay, function(){ window.__aiAttacker = shooter; try { return fn.apply(this, arguments); } finally { window.__aiAttacker = null; } });
  };
}
window.__aiN = window.__aiN || 0;
window.__aiBounds = function(){
  let x1=1e9, z1=1e9, x2=-1e9, z2=-1e9;
  for(const c of activeColliders){ x1=Math.min(x1,c.x1); z1=Math.min(z1,c.z1); x2=Math.max(x2,c.x2); z2=Math.max(z2,c.z2); }
  if(!(x2 > x1)){ x1=-30; z1=-30; x2=30; z2=30; }
  return {x1, z1, x2, z2};
};
window.__aiSample = function(){
  const out = [], B = __aiBounds();
  bots.forEach(b => {
    if(!b.mesh || !b.alive || b.dormant) return;
    if(!b.__id) b.__id = ++__aiN;
    const p = b.mesh.position, gy = getTerrainHeight(p.x, p.z, b.groundY||0), r = b.radius || 0.55*(b.scale||1);
    const c = new THREE.Vector3(p.x, (b.groundY||0) + (b.boss ? 2.9 : 1.2), p.z), dir = camera.position.clone().sub(c), L = dir.length(); dir.normalize();
    const h = firstHit(c, dir, L+1, b.mesh), los = !h || !!h.bot || h.dist >= L - 1.2;
    out.push({id: b.__id, skin: b.skin, wt: b.weaponType, boss: !!b.boss, hold: !!b.hold || b.waitT > 0, x: +p.x.toFixed(2), y: +p.y.toFixed(2), z: +p.z.toFixed(2),
      mv: b.moving||0, gy: +gy.toFixed(2), hov: b.mesh.userData.hoverBase !== undefined, los,
      inC: insideCollider(p.x, p.z, Math.max(0.05, r*0.45), b.groundY||0), d: +Math.hypot(camera.position.x-p.x, camera.position.z-p.z).toFixed(2),
      nan: !isFinite(p.x+p.y+p.z), oob: !inNileArea && (p.x < B.x1-1 || p.x > B.x2+1 || p.z < B.z1-1 || p.z > B.z2+1)});
  });
  return JSON.stringify(out);
};
// somewhere free on the far side of the map from where the player stands now
window.__aiFar = function(){
  const B = __aiBounds(), cp = camera.position; let best = null, bd = -1;
  for(let i=0;i<7;i++) for(let j=0;j<7;j++){
    const x = B.x1 + (i+0.5)*(B.x2-B.x1)/7, z = B.z1 + (j+0.5)*(B.z2-B.z1)/7, gy = getTerrainHeight(x, z, 0);
    if(insideCollider(x, z, 0.6, gy)) continue;
    const q = Math.hypot(x-cp.x, z-cp.z); if(q > bd){ bd = q; best = [x, gy, z]; }
  }
  if(best){ camera.position.set(best[0], best[1]+1.7, best[2]); playerHeight = best[1]; vel.set(0,0,0); }
  return JSON.stringify(best);
};0"""
part, parts = [int(v) for v in os.environ.get('PART', '0/1').split('/')]
G = Game(907, 510, port=int(os.environ.get('PORT', '9681')) + part)   # two runs on one port would drive the same page
report = {}
try:
    nw = G.g("COMBAT_WAVES")
    dests = json.loads(G.g("JSON.stringify(DESTINATIONS.filter(d=>d.legs&&d.legs.length).map(d=>({name:d.name.toLowerCase(), legs:d.legs.map(l=>({w:l.waves.length, boss:!!l.boss}))})))"))
    stages = [("chatRun('/tp %d')" % (i+1)) for i in range(nw)] + ["chatRun('/tp cairo')", "chatRun('/tp nile')"] + ["restartStage('boss', %d)" % n for n in (1, 3, 5)]
    for d in dests:
        for li, l in enumerate(d['legs']):
            stages += ["chatRun('/tp %s %d %d')" % (d['name'], li+1, w+1) for w in range(l['w'])]
            if l['boss']: stages.append("chatRun('/tp %s %d boss')" % (d['name'], li+1))
    if os.environ.get('ONLY'): stages = [s for s in stages if any(k in s for k in os.environ['ONLY'].split(','))]
    for st in stages[part::parts]:
        n0 = len(G.p.errors)
        G.g("%s; if(typeof closeChat==='function') closeChat(); devMode = true; tutStep = -1; 0" % st)
        G.g(PROBE)
        G.run(150, aim=False)                      # let a wave rise / settle before watching
        samples = []
        far = None
        for k in range(48):                        # 24 s in half-second steps
            if k == 24: far = G.g("__aiFar()")
            G.js('__run(30,false)'); G.g("__ai.t = %f; 0" % ((k+1)*0.5))
            samples.append(json.loads(G.g('__aiSample()')))
        dmg = json.loads(G.g("JSON.stringify(__ai.dmg)")); shots = json.loads(G.g("JSON.stringify(__ai.shots)"))
        # ---- per enemy ----
        track = collections.defaultdict(list)
        for k, frame in enumerate(samples):
            for s in frame: track[s['id']].append((k, s))
        issues = []
        for bid, seq in track.items():
            s0 = seq[0][1]; who = '%s#%d(%s)' % (s0['skin'], bid, s0['wt'])
            wip = run = frozen = frun = 0; inC = flo = oob = nan = 0
            for (k, s), (k2, s2) in zip(seq, seq[1:]):
                mvd = ((s2['x']-s['x'])**2 + (s2['z']-s['z'])**2) ** 0.5
                if s['mv'] and mvd < 0.12 and k2 == k+1: run += 1; wip = max(wip, run)
                else: run = 0
                reach = 4.0 if s['wt'] == 'knife' else 31
                if not s['mv'] and mvd < 0.05 and not s['hold'] and not s['boss'] and (s['d'] > reach or not s['los']): frun += 1; frozen = max(frozen, frun)
                else: frun = 0
            for k, s in seq:
                inC += s['inC']; oob += s['oob']; nan += s['nan']
                if not s['hov'] and abs(s['y'] - s['gy']) > 0.35: flo += 1
            hits = sum(1 for d in dmg if d.get('id') == bid); fired = shots.get(str(bid), 0)
            if wip >= 4: issues.append('%s walks in place %.1fs at (%.1f,%.1f)' % (who, wip*0.5, seq[-1][1]['x'], seq[-1][1]['z']))
            if frozen >= 8: issues.append('%s frozen %.1fs out of reach (last d %.1f, los %s) at (%.1f,%.1f)' % (who, frozen*0.5, seq[-1][1]['d'], seq[-1][1]['los'], seq[-1][1]['x'], seq[-1][1]['z']))
            if inC >= 2: issues.append('%s inside scenery in %d samples at (%.1f,%.1f)' % (who, inC, [s for k, s in seq if s['inC']][0]['x'], [s for k, s in seq if s['inC']][0]['z']))
            if flo >= 2: f = [s for k, s in seq if not s['hov'] and abs(s['y']-s['gy']) > 0.35][0]; issues.append('%s off the ground (y %.2f vs ground %.2f) in %d samples' % (who, f['y'], f['gy'], flo))
            if oob: issues.append('%s out of the map in %d samples' % (who, oob))
            if nan: issues.append('%s NaN position' % who)
            if sum(not s['hold'] for k, s in seq) >= 40 and hits == 0 and fired == 0:   # (a wave's later ones hold back at first: waitT)
                issues.append('%s never attacked in %.0fs (closest %.1f m)' % (who, len(seq)*0.5, min(s['d'] for k, s in seq)))
        melee_far = [d for d in dmg if d.get('kind') == 'melee' and not d['boss'] and d['h'] - d['r'] > 2.2]
        blocked = [d for d in dmg if d.get('blocked')]
        if melee_far: issues.append('melee hits from %d..%.1f m past the body (%s)' % (len(melee_far), max(d['h']-d['r'] for d in melee_far), ','.join(sorted(set(d['skin'] for d in melee_far)))))
        if blocked: issues.append('%d hits landed with a wall in between (%s)' % (len(blocked), ','.join(sorted(set(d['skin'] for d in blocked)))))
        errs = [e for e in G.p.errors[n0:] if 'throttled' not in e]
        if errs: issues.append('console errors: %s' % errs[:2])
        report[st] = {'issues': issues, 'enemies': len(track), 'hits': len(dmg), 'far': far}
        print('%-34s %2d enemies %3d hits  %s' % (st, len(track), len(dmg), 'OK' if not issues else ''), flush=True)
        for i in issues: print('      - ' + i, flush=True)
        G.g("bots.forEach(b=>{ if(b.alive) damageBot(b,1e9,b.mesh.position); }); 0"); G.run(60, aim=False)
finally:
    json.dump(report, open(OUT, 'w'), indent=1)
    G.close()
