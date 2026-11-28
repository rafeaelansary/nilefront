"""Overlapping surfaces (z-fighting: two faces in the same plane, flickering through each other) on every map.
Each map is viewed from a grid of standing spots x 8 headings, and each view is drawn three times: as normal,
with the near plane nudged (shifts the depth buffer's rounding), and with ties resolved the other way (depth
test Less instead of LessEqual). Pixels that change between the three are depth ties; a ray through them
names the two faces, which must be within a depth step of each other AND parallel (an intersection line,
where two faces cross at an angle, also flickers but is not an overlap). Scenery is left unbatched
(NOMERGE) so the objects keep their own geometry and position.
   python3 tools/qa/zscan.py [OUT.json] [grid]        ONLY=giza,linan picks maps"""
import sys, os, json, time
os.environ['NOMERGE'] = '1'; os.environ['TRACE'] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game, src_lines
OUT = sys.argv[1] if len(sys.argv) > 1 else 'zscan.json'
GRID = int(sys.argv[2]) if len(sys.argv) > 2 else 6
from maps import MAPS
if os.environ.get('ONLY'): MAPS = [m for m in MAPS if m[0] in os.environ['ONLY'].split(',')]
JS = r"""
window.__zworld = function(){
  const names = {pyramidOverworld,greekOverworld,romanOverworld,islamicOverworld,mexicoOverworld,aztecOverworld,aztecMarketOverworld,
    swedenOverworld,ladogaOverworld,fjordWorld,xiangyangWorld,linanWorld,pyramidDungeon,greekDungeon,nileWorld,hydraArena,colosseumArena,
    ifritArena,nileBankWorld,agesArena};
  for(const k in names) if(names[k].parent === scene) return k;
  return '?';
};
window.__zprep = function(){
  clearBots(); gunGroup.visible = false; godMode = true;
  let x1=1e9, z1=1e9, x2=-1e9, z2=-1e9;
  for(const c of activeColliders){ x1=Math.min(x1,c.x1); z1=Math.min(z1,c.z1); x2=Math.max(x2,c.x2); z2=Math.max(z2,c.z2); }
  if(!(x2 > x1)){ x1=-20; z1=-20; x2=20; z2=20; }
  x1=Math.max(x1,-80); z1=Math.max(z1,-80); x2=Math.min(x2,80); z2=Math.min(z2,80);
  return JSON.stringify({world: __zworld(), x1, z1, x2, z2});
};
const _zdesc = o => {
  const g = o.geometry, p = g.parameters || {}, wp = new THREE.Vector3(); o.getWorldPosition(wp);
  const m = o.material; let path = [], q = o; while(q && q !== scene){ if(q.name) path.push(q.name); q = q.parent; }
  const dims = p.width !== undefined ? [p.width, p.height, p.depth] : p.radius !== undefined ? [p.radius] : p.radiusTop !== undefined ? [p.radiusTop, p.radiusBottom, p.height] : [];
  return {id: o.id, geo: g.type.replace('BufferGeometry','') + '(' + dims.filter(v => v !== undefined).map(v => +(+v).toFixed(2)).join(',') + ')',
    pos: [wp.x, wp.y, wp.z].map(v => +v.toFixed(2)), rot: [o.rotation.x, o.rotation.y, o.rotation.z].map(v => +v.toFixed(2)),
    col: m.color ? m.color.getHexString() : '', tex: m.map && m.map.image ? m.map.image.width + 'x' + m.map.image.height : '',
    po: m.polygonOffset ? [m.polygonOffsetFactor, m.polygonOffsetUnits] : 0, side: m.side, tr: m.transparent ? 1 : 0, path: path.join('/'),
    bb: (() => { const b = new THREE.Box3().setFromObject(o); return [b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z].map(v => +v.toFixed(2)); })(),
    verts: g.attributes.position ? g.attributes.position.count : 0, src: (window.__meshSrc && __meshSrc.get(o)) || ''};
};
window.__zray = function(nx, ny){
  const rc = new THREE.Raycaster(); rc.setFromCamera({x: nx, y: ny}, camera); rc.near = camera.near; rc.far = 600;
  const hits = [];
  scene.traverseVisible(o => {
    if(!o.isMesh) return;
    const m = o.material; if(!m || Array.isArray(m)) return;
    if(m.visible === false || m.colorWrite === false || (m.transparent && m.opacity < 0.05)) return;
    (o.isInstancedMesh ? THREE.InstancedMesh.prototype.raycast : THREE.Mesh.prototype.raycast).call(o, rc, hits);
  });
  if(hits.length < 2) return null;
  hits.sort((p, q) => p.distance - q.distance);
  const A = hits[0], B = hits[1], d = A.distance;
  const tol = Math.max(0.03, 3*d*d/(camera.near*16777216));   // a few steps of a 24-bit depth buffer at that range
  if(B.distance - d > tol || !A.face || !B.face) return null;
  const nA = A.face.normal.clone().applyMatrix3(new THREE.Matrix3().getNormalMatrix(A.object.matrixWorld)).normalize();
  const nB = B.face.normal.clone().applyMatrix3(new THREE.Matrix3().getNormalMatrix(B.object.matrixWorld)).normalize();
  if(Math.abs(nA.dot(nB)) < 0.9) return null;            // faces crossing at an angle: an intersection line, not an overlap
  return {pt: [A.point.x, A.point.y, A.point.z].map(v => +v.toFixed(2)), dist: +d.toFixed(1), gap: +(B.distance - d).toFixed(4),
          n: [nA.x, nA.y, nA.z].map(v => +v.toFixed(2)),
          a: _zdesc(A.object), b: _zdesc(B.object)};
};
window.__ztop = function(x, z){ const g0 = getTerrainHeight(x, z, 0), g1 = getTerrainHeight(x, z, 99); return g1 > g0 + 0.5 ? g1 : -1e9; };
window.__zscanAt = function(x, z, heads, pitch, level){
  const gl = renderer.getContext(), cv = renderer.domElement, W = cv.width, H = cv.height;
  if(!window.__zbuf || __zbuf.W !== W || __zbuf.H !== H) window.__zbuf = {W, H, a: new Uint8Array(W*H*4), b: new Uint8Array(W*H*4), c: new Uint8Array(W*H*4)};
  const Z = __zbuf, gy = getTerrainHeight(x, z, level ? 99 : 0);   // level 1: the highest surface you can stand on there
  if(insideCollider(x, z, 0.35, gy)) return '[]';
  camera.position.set(x, gy + 1.7, z);
  const mats = new Set(); scene.traverse(o => { if(o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => mats.add(m)); });
  const ml = [...mats], near0 = camera.near, out = [];
  for(let h = 0; h < heads; h++){
    camera.rotation.set(pitch, h/heads*Math.PI*2, 0, 'YXZ'); camera.updateMatrixWorld();
    renderer.render(scene, camera); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, Z.a);
    camera.near = near0*1.017; camera.updateProjectionMatrix();
    renderer.render(scene, camera); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, Z.b);
    camera.near = near0; camera.updateProjectionMatrix();
    const saved = ml.map(m => m.depthFunc); ml.forEach(m => m.depthFunc = THREE.LessDepth);
    renderer.render(scene, camera); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, Z.c);
    ml.forEach((m, i) => m.depthFunc = saved[i]);
    const CS = 8, cw = Math.ceil(W/CS), ch = Math.ceil(H/CS), cnt = new Uint16Array(cw*ch), first = new Int32Array(cw*ch).fill(-1);
    for(let i = 0, p = 0; i < W*H; i++, p += 4){
      const db = Math.abs(Z.a[p]-Z.b[p]) + Math.abs(Z.a[p+1]-Z.b[p+1]) + Math.abs(Z.a[p+2]-Z.b[p+2]);
      const dc = Math.abs(Z.a[p]-Z.c[p]) + Math.abs(Z.a[p+1]-Z.c[p+1]) + Math.abs(Z.a[p+2]-Z.c[p+2]);
      if(db > 24 || dc > 24){ const k = ((((i / W) | 0) / CS) | 0)*cw + (((i % W) / CS) | 0); if(cnt[k]++ === 0) first[k] = i; }
    }
    const cells = []; for(let k = 0; k < cnt.length; k++) if(cnt[k] >= 6) cells.push(k);
    cells.sort((p, q) => cnt[q] - cnt[p]);
    for(const k of cells.slice(0, 12)){
      const i = first[k], px = i % W, py = (i / W) | 0;
      const pair = __zray((px + 0.5)/W*2 - 1, (py + 0.5)/H*2 - 1);
      if(pair) out.push(Object.assign({cnt: cnt[k], cam: [+x.toFixed(1), +z.toFixed(1), h]}, pair));
    }
  }
  return JSON.stringify(out);
};0"""
G = Game(907, 510, port=9670)
report = {}
try:
    G.js("window.__rnStub = 1")
    for name, go in MAPS:
        t0 = time.time(); n0 = len(G.p.errors)
        G.g("%s; if(typeof closeChat==='function') closeChat(); tutStep = -1; godMode = true; 0" % go)
        G.run(90, aim=False)
        G.g(JS)
        info = json.loads(G.g('__zprep()'))
        G.run(2, aim=False)
        pairs = {}
        for gi in range(GRID):
            for gj in range(GRID):
                x = info['x1'] + (gi + 0.5)*(info['x2'] - info['x1'])/GRID
                z = info['z1'] + (gj + 0.5)*(info['z2'] - info['z1'])/GRID
                passes = [(-0.12, 0), (0.30, 0)]                       # eye level looking a little down, then up
                if G.g("__ztop(%f, %f)" % (x, z)) > -1e8: passes.append((-0.12, 1))   # and from the roof/wall top there
                found_here = []
                for pitch, level in passes: found_here += json.loads(G.g("__zscanAt(%f, %f, 8, %f, %d)" % (x, z, pitch, level)))
                for f in found_here:
                    key = tuple(sorted([f['a']['id'], f['b']['id']]))
                    e = pairs.get(key)
                    if not e: pairs[key] = dict(f, views=1, px=f['cnt'])
                    else: e['views'] += 1; e['px'] += f['cnt']
        found = sorted(pairs.values(), key=lambda e: -e['px'])
        for e in found:
            for s in ('a', 'b'): e[s]['lines'] = src_lines(e[s].get('src'), G.site)
        report[name] = {'world': info['world'], 'pairs': found, 'errors': G.p.errors[n0:][:3]}
        print('%-13s %-22s %3d overlapping pairs  (%.0fs)' % (name, info['world'], len(found), time.time() - t0), flush=True)
        for e in found[:8]:
            print('     %5d px %2d views  at %-22s n %-16s gap %.4f' % (e['px'], e['views'], e['pt'], e['n'], e['gap']), flush=True)
            for s in ('a', 'b'):
                o = e[s]
                print('         %s %-16s col %s tex %-7s bb %s po %s' % (s, o['geo'], o['col'], o['tex'], o['bb'], o['po']), flush=True)
                for l in o['lines'][:2]: print('             ' + l, flush=True)
finally:
    json.dump(report, open(OUT, 'w'), indent=1)
    G.close()
