"""Every stage of the game: reach it, fight a while, kill everything, report errors and state per stage."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
G = Game(907, 510, port=9594)
try:
    nw = G.g("COMBAT_WAVES")
    dests = json.loads(G.g("JSON.stringify(DESTINATIONS.filter(d=>d.legs&&d.legs.length).map(d=>({name:d.name.toLowerCase(), legs:d.legs.map(l=>({w:l.waves.length, boss:!!l.boss}))})))"))
    stages = [("chatRun('/tp %d')" % (i+1)) for i in range(nw)] + ["chatRun('/tp cairo')", "chatRun('/tp nile')"] + ["restartStage('boss', %d)" % n for n in (1, 3, 5)]
    for d in dests:
        for li, l in enumerate(d['legs']):
            stages += ["chatRun('/tp %s %d %d')" % (d['name'], li+1, w+1) for w in range(l['w'])]
            if l['boss']: stages.append("chatRun('/tp %s %d boss')" % (d['name'], li+1))
    bad = 0
    for st in stages:
        n0 = len(G.p.errors)
        G.g("%s; closeChat(); devMode = true; tutStep = -1; 0" % st)
        G.run(600)
        G.g("bots.forEach(b=>{ if(b.alive) damageBot(b,1e9,b.mesh.position); }); 0")
        G.run(400)
        s = json.loads(G.g("JSON.stringify({alive: bots.filter(b=>b.alive).length, stage: currentStage(), pending: pending, calls: renderer.info.render.calls})"))
        errs = [e for e in G.p.errors[n0:] if 'throttled' not in e]
        if errs: bad += 1
        print('%-34s %s%s' % (st, json.dumps(s), ('  ERRORS: %s' % errs[:2]) if errs else ''), flush=True)
    print('stages: %d, with errors: %d' % (len(stages), bad))
finally:
    G.close()
