"""Stretched textures on every map: for each textured face, how big one texel comes out in the world along the
texture's two axes. Lopsided texels (one axis several times the other) read as smeared streaks; oversized ones
as blur or giant blocks. Static: reads the geometry, draws nothing. Scenery unbatched (NOMERGE).
   python3 tools/qa/texscan.py [OUT.json]        ONLY=giza,linan picks maps"""
import sys, os, json, time
os.environ['NOMERGE'] = '1'; os.environ['TRACE'] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game, src_lines
from maps import MAPS
OUT = sys.argv[1] if len(sys.argv) > 1 else 'texscan.json'
JS = r"""
window.__texscan = function(){
  const names = {pyramidOverworld,greekOverworld,romanOverworld,islamicOverworld,mexicoOverworld,aztecOverworld,aztecMarketOverworld,
    swedenOverworld,ladogaOverworld,fjordWorld,xiangyangWorld,linanWorld,pyramidDungeon,greekDungeon,nileWorld,hydraArena,colosseumArena,
    ifritArena,nileBankWorld,agesArena};
  let G = null, wn = '?'; for(const k in names) if(names[k].parent === scene){ G = names[k]; wn = k; }
  if(!G) return JSON.stringify({world: '?', bad: []});
  const out = [], p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), p2 = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
  const dPu = new THREE.Vector3(), dPv = new THREE.Vector3();
  G.traverseVisible(o => {
    if(!o.isMesh || o.isInstancedMesh) return;
    const m = o.material; if(!m || Array.isArray(m) || !m.map || !m.map.image || !m.map.image.width) return;
    const g = o.geometry, pos = g.attributes.position, uv = g.attributes.uv; if(!pos || !uv) return;
    const tw = m.map.image.width * Math.abs(m.map.repeat.x), th = m.map.image.height * Math.abs(m.map.repeat.y);
    const idx = g.index ? g.index.array : null, nt = idx ? idx.length/3 : pos.count/3;
    let worst = null, area = 0;
    for(let t = 0; t < nt; t++){
      const a = idx ? idx[t*3] : t*3, b = idx ? idx[t*3+1] : t*3+1, c = idx ? idx[t*3+2] : t*3+2;
      p0.fromBufferAttribute(pos, a).applyMatrix4(o.matrixWorld); p1.fromBufferAttribute(pos, b).applyMatrix4(o.matrixWorld); p2.fromBufferAttribute(pos, c).applyMatrix4(o.matrixWorld);
      e1.subVectors(p1, p0); e2.subVectors(p2, p0);
      const A = e1.clone().cross(e2).length()/2; if(A < 1e-4) continue;
      const u1 = uv.getX(b)-uv.getX(a), v1 = uv.getY(b)-uv.getY(a), u2 = uv.getX(c)-uv.getX(a), v2 = uv.getY(c)-uv.getY(a);
      const det = u1*v2 - u2*v1; if(Math.abs(det) < 1e-9) continue;
      dPu.copy(e1).multiplyScalar(v2).addScaledVector(e2, -v1).divideScalar(det);   // metres per unit of u
      dPv.copy(e2).multiplyScalar(u1).addScaledVector(e1, -u2).divideScalar(det);   // metres per unit of v
      const su = dPu.length()/tw, sv = dPv.length()/th;                              // metres per texel along u, v
      const ratio = Math.max(su, sv)/Math.max(1e-6, Math.min(su, sv)), size = Math.max(su, sv);
      // the face's own size along u and v (a box face's uv runs 0..1 across it): a sliver, like the 14 cm edge of
      // a 60 m road slab, is stretched as badly as anything but nobody ever sees it, so both sides must be 0.8 m+
      const fu = dPu.length(), fv = dPv.length();
      area += A;
      if(Math.min(fu, fv) >= 0.8 && (!worst || ratio*Math.sqrt(A) > worst.score))
        worst = {score: ratio*Math.sqrt(A), ratio: +ratio.toFixed(2), texel: +size.toFixed(3), A: +A.toFixed(2), face: [+fu.toFixed(1), +fv.toFixed(1)]};
    }
    if(!worst || (worst.ratio < 3 && worst.texel < 0.3)) return;
    const b = new THREE.Box3().setFromObject(o), p = g.parameters || {};
    const dims = p.width !== undefined ? [p.width, p.height, p.depth] : p.radius !== undefined ? [p.radius] : [];
    out.push({ratio: worst.ratio, texel: worst.texel, A: worst.A, face: worst.face, area: +area.toFixed(1), geo: g.type + '(' + dims.map(v => +(+v).toFixed(2)).join(',') + ')',
      tex: m.map.image.width + 'x' + m.map.image.height + ' rep ' + (+m.map.repeat.x.toFixed(2)) + ',' + (+m.map.repeat.y.toFixed(2)),
      col: m.color ? m.color.getHexString() : '', bb: [b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z].map(v => +v.toFixed(2)),
      src: (window.__meshSrc && __meshSrc.get(o)) || ''});
  });
  out.sort((p, q) => q.ratio*Math.sqrt(q.A) - p.ratio*Math.sqrt(p.A));
  return JSON.stringify({world: wn, bad: out});
};0"""
if __name__ == '__main__':
    M = MAPS
    if os.environ.get('ONLY'): M = [m for m in MAPS if m[0] in os.environ['ONLY'].split(',')]
    G = Game(907, 510, port=9672)
    report = {}
    try:
        for name, go in M:
            G.g("%s; if(typeof closeChat==='function') closeChat(); tutStep = -1; godMode = true; 0" % go)
            G.run(30, aim=False)
            G.g(JS)
            r = json.loads(G.g('__texscan()'))
            report[name] = r
            print('%-13s %-22s %3d stretched faces' % (name, r['world'], len(r['bad'])), flush=True)
            for e in r['bad']:
                e['lines'] = src_lines(e.get('src'), G.site)
            for e in r['bad'][:8]:
                print('     ratio %5.1f  texel %.3f m  face %-12s %-20s col %s bb %s' % (e['ratio'], e['texel'], e['face'], e['tex'], e['col'], e['bb']), flush=True)
                for l in e['lines'][:2]: print('             ' + l, flush=True)
    finally:
        json.dump(report, open(OUT, 'w'), indent=1)
        G.close()
