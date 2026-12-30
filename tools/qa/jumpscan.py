"""Jumping, on every map: what the player's own movement code does with a jump, without drawing a frame.
The block of animate() that moves the player is cut out of the build under test and called by itself, so this runs the
game's rules and not a copy of them. Three passes a map:
  low   every obstacle whose visible top is within a jump: run at it from each open side, jump, keep going. It counts as
        an invisible wall if the player was held back while their feet were already higher than its top.
  reach everywhere a run and a jump can get to: can the player get back, and is any of it inside something solid?
  fuzz  random runs across the map, jumping all the way. A lurch is a jump that stops following its own arc in mid-air
        (cut short, or thrown higher); a snap is a sideways move faster than running; head is the view going up through something overhead; stuck is boxed in with no way to leave, jumping included.
   python3 tools/qa/jumpscan.py [OUT.json]     ONLY=giza,linan picks maps; PORT=; PART=0/3 takes every third map"""
import sys, os, json, time
os.environ.setdefault('SEEDRANDOM', '1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game, DEFAULT_SRC
from maps import MAPS
if os.environ.get('ONLY'): MAPS = [m for m in MAPS if m[0] in os.environ['ONLY'].split(',')]
a, b = map(int, os.environ.get('PART', '0/1').split('/')); MAPS = MAPS[a::b]
src = open(os.environ.get('GSRC') or DEFAULT_SRC, encoding='utf-8').read()
A, B = "    const forward = new THREE.Vector3(Math.sin(yaw)", "    // auto-fire for automatic weapons while holding the mouse"
assert src.count(A) == 1 and src.count(B) == 1, 'animate() changed: update the markers in jumpscan.py'
STEP = src[src.index(A):src.index(B)]
JS = r"""
window.__move = function(dt, t){ if(player.alive){ %s } };
window.__js = {};
__js.key = (x,z) => Math.round((x+40)*4)*400 + Math.round((z+40)*4);
// everywhere that can be walked to from where the map puts you, on a quarter-metre grid
__js.walkable = function(){
  const S = 0.25, W = new Map(), q = [];
  const sx = Math.round(camera.position.x/S)*S, sz = Math.round(camera.position.z/S)*S;
  const add = (x,z,h) => { const k = __js.key(x,z); if(W.has(k) || Math.abs(x) > playClamp || Math.abs(z) > playClamp) return; const g = getTerrainHeight(x,z,h); if(insideCollider(x,z,0.45,h) || insideCollider(x,z,0.45,g)) return; if(__js.off(x,z)) return; W.set(k,g); q.push([x,z,g]); };
  for(let r=0;r<12 && !q.length;r++) for(let i=-r;i<=r;i++) for(let j=-r;j<=r;j++) add(sx+i*S, sz+j*S, playerHeight);
  for(let n=0;n<q.length;n++){ const [x,z,h] = q[n]; add(x+S,z,h); add(x-S,z,h); add(x,z+S,h); add(x,z-S,h); }
  __js.cells = q; return W;
};
__js.off = (x,z) => { if(inNileArea) return !(x > -2.7 && x < 2.7 && z > -4.6 && z < 5.5); if(fjordWorld.parent) return fjordNearestDeck(x,z,fjordDecks(false))[2] > 1e-8; return false; };
__js.near = (W,x,z,h) => { for(let i=-2;i<=2;i++) for(let j=-2;j<=2;j++){ const g = W.get(__js.key(Math.round(x*4)/4+i*0.25, Math.round(z*4)/4+j*0.25)); if(g !== undefined && Math.abs(g-h) < 1.6) return true; } return false; };
// everywhere a player can get to by running and jumping, and which of it they could not get back from (trap) or stands
// them inside something solid (inside). Needs a build whose collisions know how high the feet are.
__js.reach = function(){
  const S = 0.25, N = new Map(), q = [], out = {spots: 0, trap: 0, inside: 0, beyond: 0, trapAt: [], insideAt: [], beyondAt: []};
  const node = (x,z,h,from) => { const k = __js.key(x,z)*100 + Math.round(h*2); let n = N.get(k); if(!n){ n = {x,z,h,in:[]}; N.set(k,n); q.push(n); } if(from) n.in.push(from); return n; };
  const p0 = [Math.round(camera.position.x/S)*S, Math.round(camera.position.z/S)*S], W = __js.cells; const s0 = node(W[0][0], W[0][1], W[0][2]);
  for(let i=0;i<q.length;i++){ const n = q[i]; for(const [dx,dz] of [[S,0],[-S,0],[0,S],[0,-S]]){
    const x = n.x+dx, z = n.z+dz; if(Math.abs(x) > playClamp || Math.abs(z) > playClamp || __js.off(x,z)) continue;
    for(const f of [n.h, n.h+1.1]){ const walk = f === n.h && lowTopAt(n.x,n.z,n.h) === undefined;      // on foot, or at the top of a jump
      if(walk ? insideCollider(x,z,0.45,n.h,n.h) : insideCollider(x,z,0.45,n.h,f,true)) continue;
      const lt = lowTopAt(x,z,f), g = Math.max(walk ? getTerrainHeight(x,z,n.h) : getTerrainHeight(x,z,undefined,f), lt === undefined ? -9 : lt); if(insideCollider(x,z,0.45,g,g,true) && insideCollider(x,z,0.45,g)) continue; node(x,z,g,n); } } }
  const ok = new Set([s0]), b = [s0]; while(b.length) for(const m of b.pop().in) if(!ok.has(m)){ ok.add(m); b.push(m); }
  const add = (k,n) => { out[k]++; const l = out[k+'At']; if(l.length < 8 && !l.some(a => Math.hypot(a[0]-n.x,a[1]-n.z) < 3)) l.push([n.x,n.z,+n.h.toFixed(2)]); };
  // ground only a jump gets to, in patches of a few square metres or more (a crate's top is not one): over what barrier?
  const wk = new Set(); for(const c of W) for(let i=-3;i<=3;i++) for(let j=-3;j<=3;j++) wk.add(__js.key(c[0]+i*S,c[1]+j*S));
  const far = new Map(); for(const n of q) if(!wk.has(__js.key(n.x,n.z))) far.set(__js.key(n.x,n.z), n);
  out.beyond = 0; out.beyondAt = []; const done = new Set();
  for(const [k0,n0] of far){ if(done.has(k0)) continue; const c = [n0]; done.add(k0); let b = [n0.x,n0.z,n0.x,n0.z];
    for(let i=0;i<c.length;i++){ b = [Math.min(b[0],c[i].x),Math.min(b[1],c[i].z),Math.max(b[2],c[i].x),Math.max(b[3],c[i].z)]; for(const [dx,dz] of [[S,0],[-S,0],[0,S],[0,-S]]){ const k = __js.key(c[i].x+dx,c[i].z+dz); if(far.has(k) && !done.has(k)){ done.add(k); c.push(far.get(k)); } } }
    if(c.length > 40){ out.beyond += c.length; out.beyondAt.push([c.length, n0.x, n0.z, +n0.h.toFixed(2), 'in '+b.join(',')]); } }
  const G = worldGroups().filter(g => g.parent === scene), ray = new THREE.Raycaster(); ray.far = 100;
  const cast = (x,y,z,d) => { ray.ray.origin.set(x,y,z); ray.ray.direction.set(0,d,0); return ray.intersectObjects(G,true).filter(o => o.object.visible && o.object.material && !o.object.material.transparent && o.object.material.depthWrite !== false).map(o => o.point.y); };
  for(const n of q){ out.spots++; if(!ok.has(n)) add('trap', n);
    if(Math.round(n.x*4)%%3 || Math.round(n.z*4)%%3) continue;                // the rays are slow: one spot in nine
    const tops = cast(n.x,60,n.z,-1).filter(y => y > n.h+0.9); if(!tops.length) continue; const lo = Math.min(...tops), und = cast(n.x,n.h+0.3,n.z,1)[0];
    if(und === undefined || und > lo+0.01) add('inside', n); }
  return out;
};
__js.put = function(x,z,h,yw){ camera.position.set(x,h+1.7,z); playerHeight = h; jumpY = 0; jumpV = 0; vel.set(0,0,0); yaw = targetYaw = yw; pitch = targetPitch = 0; stuckTimer = wedgeTimer = netTimer = 0; shakeAmt = 0; lastPos.x = netAnchor.x = x; lastPos.z = netAnchor.z = z; if(typeof playerAir !== 'undefined') playerAir = false; };
__js.feet = () => camera.position.y - 1.7;
__js.jump = () => { if(jumpY <= 0 && jumpV === 0) jumpV = JUMP_V; };
// the highest thing drawn over a collider, above the ground beside it (undefined: nothing drawn there, or it is water)
__js.top = function(c){
  const ray = new THREE.Raycaster(); ray.ray.direction.set(0,-1,0); ray.far = 60; let top;
  const G = worldGroups().filter(g => g.parent === scene), n = v => Math.max(2, Math.min(9, Math.ceil(v/0.3)));
  const nx = n(c.x2-c.x1), nz = n(c.z2-c.z1);
  for(let i=0;i<nx;i++) for(let j=0;j<nz;j++){ ray.ray.origin.set(c.x1+(i+0.5)/nx*(c.x2-c.x1), 40, c.z1+(j+0.5)/nz*(c.z2-c.z1));
    const h = ray.intersectObjects(G, true).filter(o => o.object.visible && o.object.material && o.object.material.depthWrite !== false)[0]; if(!h) continue;
    if(h.object.material.transparent) return undefined; if(top === undefined || h.point.y > top) top = h.point.y; }
  return top;
};
__js.taller = (x,z,f) => activeColliders.some(c => { const a = x-Math.max(c.x1,Math.min(x,c.x2)), b = z-Math.max(c.z1,Math.min(z,c.z2)); if(a*a+b*b >= 0.2025) return false; if(c._t === undefined){ const t = __js.top(c); c._t = t === undefined ? 1e9 : t; } return c._t > f; });
__js.run = function(){
  clearBots(); const W = __js.walkable(), cells = __js.cells, dt = 1/60, apex = Math.min(1.06, JUMP_V*JUMP_V/2/JUMP_G);
  const out = {cells: cells.length, low: 0, runs: 0, cleared: 0, walls: 0, wallAt: [], lurch: 0, snap: 0, head: 0, out: 0, stuck: 0, at: []}; const up = new THREE.Raycaster(); up.ray.direction.set(0,1,0);
  const live = worldGroups().filter(g => g.parent === scene);
  Object.assign(out, typeof lowTopAt === 'function' ? __js.reach() : {spots: 0, trap: 0, inside: 0, beyond: 0, trapAt: [], insideAt: [], beyondAt: []});
  const D = [[1,0],[-1,0],[0,1],[0,-1]];
  // ---- low obstacles ----
  for(const c of activeColliders){ if(c.roofY != null || c.wall) continue;   // `wall`: the edge of the map, meant to stop a jump
    const top = __js.top(c), mx = (c.x1+c.x2)/2, mz = (c.z1+c.z2)/2; if(top === undefined) continue;
    let any = false, wall = false;
    for(const [dx,dz] of D){
      const half = dx ? (c.x2-c.x1)/2 : (c.z2-c.z1)/2, sx = mx-dx*(half+2.6), sz = mz-dz*(half+2.6);
      const g = W.get(__js.key(Math.round(sx*4)/4, Math.round(sz*4)/4)); if(g === undefined) continue;
      if(top-g < 0.2 || top-g > apex-0.06) continue;
      any = true; out.runs++; __js.put(sx,sz,g,Math.atan2(-dx,-dz)); keys['KeyW'] = true; let jumped = false, held = 0, done = false;
      for(let i=0;i<110 && !done;i++){ const px = camera.position.x, pz = camera.position.z;
        const d = -((px-mx)*dx + (pz-mz)*dz) - half;                       // metres short of its face
        if(!jumped && d < 1.9){ __js.jump(); jumped = true; }
        __move(dt, i*dt); const adv = (camera.position.x-px)*dx + (camera.position.z-pz)*dz;
        if(jumped && d < 0.6 && d > -half*2 && __js.feet() > top+0.02 && adv < 0.02 && !__js.taller(camera.position.x+dx*0.1, camera.position.z+dz*0.1, __js.feet())) held++;
        if((camera.position.x-mx)*dx + (camera.position.z-mz)*dz > -half) done = true; }
      keys['KeyW'] = false; if(done) out.cleared++; else if(held > 2) wall = true;
    }
    if(any){ out.low++; if(wall){ out.walls++; if(out.wallAt.length < 6) out.wallAt.push([+mx.toFixed(1), +mz.toFixed(1), +top.toFixed(2)]); } }
  }
  // ---- jumping all over the map ----
  let seed = 7; const rnd = () => (seed = (seed*16807)%%2147483647)/2147483647;
  const note = (k,x,z,v) => { out[k]++; if(out.at.filter(a => a[0] === k).length < 5) out.at.push([k, +x.toFixed(1), +z.toFixed(1), +v.toFixed(2)]); };
  for(let r=0;r<%d;r++){
    const [x,z,h] = cells[(rnd()*cells.length)|0]; let yw = rnd()*6.283; __js.put(x,z,h,yw); keys['KeyW'] = true; let lurched = false, still = 0;
    for(let i=0;i<360;i++){
      if(i%%45 === 44){ yw += (rnd()-0.5)*2.6; yaw = targetYaw = yw; } if(rnd() < 0.10) __js.jump();
      const px = camera.position.x, pz = camera.position.z, f = __js.feet(), v = jumpV, air = jumpY > 0 && v !== 0, u0 = getTerrainHeight(px,pz,playerHeight,f); __move(dt, i*dt);
      if(!player.alive){ note('out', px, pz, 0); player.alive = true; player.hp = 100; break; }
      const m = Math.hypot(camera.position.x-px, camera.position.z-pz), nf = __js.feet(), down = typeof playerAir !== 'undefined' ? !playerAir : jumpY <= 0;
      const u = Math.abs(getTerrainHeight(camera.position.x,camera.position.z,playerHeight,f) - u0), slope = u <= m*0.95+0.005 ? u : 0;   // a jump may ride a slope, not an edge
      if(m > 7.5*dt+0.12) note('snap', px, pz, m);
      if(air && !down && !lurched && Math.abs((nf-f) - (v*dt-0.5*JUMP_G*dt*dt)) > 0.05 + slope){ lurched = true; note('lurch', px, pz, (nf-f)/dt - v); } else if(down) lurched = false;
      still = m < 0.01 ? still+1 : 0;
      if(air && !down && nf > f && i%%2){ up.ray.origin.set(px, f+1.7, pz); up.far = nf-f+0.02; if(up.intersectObjects(live, true).some(o => o.object.visible && o.object.material && !o.object.material.transparent && o.object.material.depthWrite !== false)) note('head', px, pz, f+1.7); }
    }
    keys['KeyW'] = false; for(let i=0;i<60;i++) __move(dt, i*dt);         // let it land
    const X = camera.position.x, Z = camera.position.z, low = typeof lowTopAt === 'function' && lowTopAt(X, Z, __js.feet()+0.1) !== undefined;
    if(!low && !__js.near(W, X, Z, __js.feet())) note('out', X, Z, __js.feet());
    let best = 0; const F = playerHeight; for(let a=0;a<8;a++){ __js.put(X,Z,F,a*0.785); keys['KeyW'] = true; for(let i=0;i<50;i++){ if(i === 4) __js.jump(); __move(dt, i*dt); } keys['KeyW'] = false; best = Math.max(best, Math.hypot(camera.position.x-X, camera.position.z-Z)); }
    if(best < 1.0) note('stuck', X, Z, best);
  }
  return JSON.stringify(out);
};0""" % (STEP, int(os.environ.get('RUNS', '120')))
G = Game(907, 510, port=int(os.environ.get('PORT', '9660')) + a); rep = {}   # + a: parts run side by side, each in a browser of its own
try:
    for name, go in MAPS:
        t0 = time.time()
        G.g("inNileArea = false; player.alive = true; player.hp = 100; %s; if(typeof closeChat==='function') closeChat(); godMode = false; tutStep = -1; 0" % go); G.run(12, aim=False)
        G.g("solidifyLive(); 0"); G.g(JS); r = rep[name] = json.loads(G.g("__js.run()"))
        print('%-13s low obstacles %3d: invisible walls %3d, cleared %3d of %3d runs | lurches %3d  snaps %3d  head %2d  stuck %2d | of %d spots: no way back %d, inside something %d, ground only a jump reaches %d  (%.0fs)' % (name, r['low'], r['walls'], r['cleared'], r['runs'], r['lurch'], r['snap'], r['head'], r['stuck'], r['spots'], r['trap'], r['inside'], r['beyond'], time.time()-t0), flush=True)
        if os.environ.get('V'): print('      walls', r['wallAt'], 'fuzz', [a for a in r['at'] if a[0] != 'out'], 'trap', r['trapAt'], 'inside', r['insideAt'], 'beyond', r['beyondAt'], flush=True)
    t = {k: sum(r[k] for r in rep.values()) for k in ('low','walls','runs','cleared','lurch','snap','head','stuck','trap','inside')}; print('total', t)
finally:
    if len(sys.argv) > 1: json.dump(rep, open(sys.argv[1], 'w'), indent=1)
    G.close()
