"""Median / p95 / worst frame time and draw calls on every map: python3 tools/qa/perf.py 1920 1080 2"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
W, H, DSF = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
MEAS = r"""window.__meas = function(n){
  const gl = renderer.getContext(), px = new Uint8Array(4), rr = renderer.render;
  let rt = 0; renderer.render = function(s,c){ const t=__rn(); rr(s,c); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); rt += __rn()-t; };
  const tot = [], ren = [];
  for(let i=0;i<n;i++){ rt = 0; const t=__rn(); __aimStep(true, ((i>>5)&1)===1); __step(1000/60); tot.push(__rn()-t); ren.push(rt); }
  renderer.render = rr;
  const s = a => a.slice().sort((x,y)=>x-y), med = a => s(a)[a.length>>1], p95 = a => s(a)[Math.floor(a.length*0.95)];
  return JSON.stringify({total:+med(tot).toFixed(1), p95:+p95(tot).toFixed(1), max:+Math.max(...tot).toFixed(0), render:+med(ren).toFixed(1), calls: renderer.info.render.calls});
};0"""
G = Game(W, H, DSF, port=9578)
try:
    if os.environ.get('THROTTLE'): G.p.call('Emulation.setCPUThrottlingRate', rate=float(os.environ['THROTTLE']))   # a phone's CPU
    G.g(MEAS)
    places = [('giza w1', None), ('nile', "chatRun('/tp nile')"), ('wave2', "chatRun('/tp 2')"), ('tomb', "restartStage('boss', 1)"), ('greece', "chatRun('/tp 3')"), ('rome', "chatRun('/tp 5')"),
              ('cairo hub', "chatRun('/tp cairo')"), ('mexico', "chatRun('/tp mexico 1 1')"), ('birka', "chatRun('/tp sweden 1 1')"), ('xiangyang', "chatRun('/tp china 1 1')"),
              ('linan w1', "chatRun('/tp china 2 1')"), ('linan boss', "chatRun('/tp china 2 boss')")]
    if os.environ.get('ONLY'): places = [x for x in places if x[0] in os.environ['ONLY'].split(',')]
    for name, go in places:
        if go: G.g("%s; closeChat(); tutStep = -1; 0" % go)
        G.g("devMode = true; 0"); G.g('__meas(90)')
        a = json.loads(G.g('__meas(240)'))
        print('%-10s %5.1f ms (p95 %5.1f, max %4d)  render %5.1f | draws %4d' % (name, a['total'], a['p95'], a['max'], a['render'], a['calls']), flush=True)
    print('errors:', G.p.errors[:5], flush=True)
finally:
    G.close()
